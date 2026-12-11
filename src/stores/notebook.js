import { defineStore } from 'pinia'
import { LocalStorage } from 'quasar'
import { api } from '@/api/client'
import { db } from '@/db'

/** Eingabequellen einer Aufgabe, passend zum Datenmodell am Server. */
export const INPUT_SOURCES = {
  keypad: { label: 'Tastenfeld', icon: 'dialpad' },
  camera: { label: 'Kamera', icon: 'photo_camera' },
  draw: { label: 'Zeichnung', icon: 'draw' },
  speech: { label: 'Sprache', icon: 'mic' },
  angle: { label: 'Winkel', icon: 'architecture' },
  gps: { label: 'GPS', icon: 'location_on' },
  motion: { label: 'Messreihe', icon: 'vibration' },
}

/** Felder, die zum Server gehen (alles andere bleibt lokal). */
const SERVER_FIELDS = [
  'inputSource', 'rawRecognition', 'expression', 'command', 'arguments',
  'resultText', 'resultLatex', 'resultDecimal', 'measurements',
]

// Heft aus Abgabe 1 (LocalStorage) wird einmalig übernommen.
const LEGACY_KEY = 'pocketcas.notebook.v1'

// Läuft gerade eine Übertragung, warten weitere Aufrufe auf dieselbe.
let runningFlush = null

function createId() {
  if (crypto.randomUUID) return crypto.randomUUID()
  // Fallback für alte Browser ohne randomUUID (UUID v4 aus Zufallszahlen)
  return '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, (c) =>
    (c ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (c / 4)))).toString(16),
  )
}

function nowIso() {
  return new Date().toISOString()
}

function toPayload(task) {
  const payload = { id: task.id, createdAt: task.createdAt, updatedAt: task.updatedAt, imageId: task.imageId ?? null }
  for (const field of SERVER_FIELDS) payload[field] = task[field] ?? (field === 'arguments' ? [] : null)
  return payload
}

function emptyTask(fields) {
  const now = nowIso()
  return {
    id: createId(),
    inputSource: 'keypad',
    rawRecognition: null,
    command: null,
    arguments: [],
    resultText: null,
    resultLatex: null,
    resultDecimal: null,
    measurements: null,
    hasImage: Boolean(fields.imageId),
    imageId: null,
    createdAt: now,
    updatedAt: now,
    ...fields,
  }
}

export const useNotebookStore = defineStore('notebook', {
  state: () => ({
    entries: [],
    loaded: false,
    syncing: false,
    pendingCount: 0,
    pendingIds: [],
    lastError: null,
  }),

  getters: {
    // Als Datum vergleichen: Server (+00:00) und Browser (Z) schreiben Zeitstempel verschieden
    sortedEntries: (state) =>
      [...state.entries].sort((a, b) => Date.parse(b.createdAt) - Date.parse(a.createdAt)),
    count: (state) => state.entries.length,
  },

  actions: {
    async refresh() {
      this.entries = await db.tasks.toArray()
      const outbox = await db.outbox.toArray()
      this.pendingCount = outbox.length
      this.pendingIds = [...new Set(outbox.map((item) => item.taskId))]
    },

    /** Lädt das Heft aus IndexedDB und übernimmt alte Einträge aus Abgabe 1. */
    async init() {
      if (this.loaded) return
      const legacy = LocalStorage.getItem(LEGACY_KEY)
      if (Array.isArray(legacy) && legacy.length) {
        await db.transaction('rw', db.tasks, db.outbox, async () => {
          for (const old of legacy) {
            const task = emptyTask({
              id: old.id,
              inputSource: old.inputSource ?? 'keypad',
              expression: old.expression,
              command: old.command === 'evaluate' ? null : old.command,
              resultText: old.result ?? null,
              measurements: old.measurements ?? null,
              createdAt: old.createdAt,
              updatedAt: old.updatedAt ?? old.createdAt,
            })
            await db.tasks.put(task)
            await db.outbox.add({ op: 'create', taskId: task.id })
          }
        })
      }
      LocalStorage.remove(LEGACY_KEY)
      await this.refresh()
      this.loaded = true
    },

    /** Legt eine Aufgabe an (lokal sofort, am Server sobald möglich). */
    async create(fields) {
      const task = emptyTask(fields)
      await db.transaction('rw', db.tasks, db.outbox, async () => {
        await db.tasks.put(task)
        await db.outbox.add({ op: 'create', taskId: task.id })
      })
      await this.refresh()
      this.flush()
      return task
    },

    /** Ändert eine Aufgabe. Mit recalculate rechnet der Server das Ergebnis neu. */
    async update(id, changes, { recalculate = false } = {}) {
      const task = await db.tasks.get(id)
      if (!task) return null
      const updated = { ...task, ...changes, updatedAt: nowIso() }
      await db.transaction('rw', db.tasks, db.outbox, async () => {
        await db.tasks.put(updated)
        await db.outbox.add({ op: 'update', taskId: id, recalculate })
      })
      await this.refresh()
      this.flush()
      return updated
    },

    /** Löscht eine Aufgabe (lokal sofort, am Server inklusive Bild). */
    async remove(id) {
      await db.transaction('rw', db.tasks, db.outbox, async () => {
        await db.tasks.delete(id)
        await db.outbox.add({ op: 'delete', taskId: id, updatedAt: nowIso() })
      })
      await this.refresh()
      this.flush()
    },

    /**
     * Schickt die Warteschlange der Reihe nach an den Server.
     * Netzwerkfehler: anhalten, später erneut. Konflikt: der Server-Stand gewinnt.
     * @returns {Promise<number>} Anzahl der übertragenen Änderungen
     */
    async flush() {
      if (runningFlush) return runningFlush
      runningFlush = this._flushQueue().finally(() => {
        runningFlush = null
      })
      return runningFlush
    },

    async _flushQueue() {
      let done = 0
      this.syncing = true
      try {
        for (;;) {
          const item = await db.outbox.orderBy('seq').first()
          if (!item) break
          try {
            await this._send(item)
          } catch (error) {
            if (error.isNetwork || error.status === 401 || error.status >= 500) {
              this.lastError = error.message
              break // später erneut versuchen, nichts verwerfen
            }
            await this._resolveRejected(item, error)
          }
          await db.outbox.delete(item.seq)
          done += 1
        }
        if (done) this.lastError = null
      } finally {
        this.syncing = false
        await this.refresh()
      }
      return done
    },

    async _send(item) {
      if (item.op === 'delete') {
        await api(`/tasks/${item.taskId}`, { method: 'DELETE', query: { updatedAt: item.updatedAt } })
        return
      }
      const task = await db.tasks.get(item.taskId)
      if (!task) return // inzwischen lokal gelöscht, das Löschen folgt in der Warteschlange
      const saved = item.op === 'create'
        ? await api('/tasks', { method: 'POST', body: toPayload(task) })
        : await api(`/tasks/${task.id}`, {
          method: 'PUT',
          body: { ...toPayload(task), recalculate: item.recalculate },
        })
      await this._storeIfNotPending(saved, item.seq)
    },

    /** Antwort übernehmen, außer es wartet schon eine neuere lokale Änderung. */
    async _storeIfNotPending(saved, seq) {
      const newer = await db.outbox.where('taskId').equals(saved.id).filter((o) => o.seq > seq).count()
      if (!newer && (await db.tasks.get(saved.id))) await db.tasks.put(saved)
    },

    async _resolveRejected(item, error) {
      if (error.code === 'CONFLICT' && error.details.current) {
        // Letzte Änderung gewinnt: Der Server ist neuer, also seinen Stand übernehmen.
        await db.tasks.put(error.details.current)
      } else if (error.code === 'TASK_DELETED' || error.code === 'NOT_FOUND') {
        await db.tasks.delete(item.taskId)
      } else {
        // z. B. ungültige Daten: nicht endlos wiederholen, aber melden
        this.lastError = error.message
      }
    },

    /** Holt den Server-Stand und gleicht ihn mit dem lokalen Heft ab. */
    async pull() {
      const remote = await api('/tasks')
      const pending = new Set((await db.outbox.toArray()).map((item) => item.taskId))
      const remoteIds = new Set(remote.map((task) => task.id))
      await db.transaction('rw', db.tasks, async () => {
        for (const task of remote) {
          if (!pending.has(task.id)) await db.tasks.put(task)
        }
        // Am Server gelöscht (z. B. auf einem anderen Gerät) und lokal unverändert
        const stale = (await db.tasks.toArray()).filter((t) => !remoteIds.has(t.id) && !pending.has(t.id))
        await db.tasks.bulkDelete(stale.map((t) => t.id))
      })
      await this.refresh()
    },

    /** Erst lokale Änderungen senden, dann den Server-Stand holen. */
    async sync() {
      const sent = await this.flush()
      try {
        await this.pull()
      } catch (error) {
        this.lastError = error.message
      }
      return sent
    },
  },
})
