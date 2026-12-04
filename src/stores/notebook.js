import { defineStore } from 'pinia'
import { LocalStorage } from 'quasar'

// Abgabe 1: Das Heft wird vorerst im LocalStorage gespeichert.
// Ab Abgabe 3 kommen IndexedDB (offline) und der REST-Server dazu.
const STORAGE_KEY = 'pocketcas.notebook.v1'

/** Eingabequellen einer Aufgabe – passend zum Datenmodell im Scope. */
export const INPUT_SOURCES = {
  camera: { label: 'Kamera', icon: 'photo_camera' },
  draw: { label: 'Zeichnung', icon: 'draw' },
  keypad: { label: 'Tastenfeld', icon: 'dialpad' },
  speech: { label: 'Sprache', icon: 'mic' },
  angle: { label: 'Winkel', icon: 'architecture' },
  gps: { label: 'GPS', icon: 'location_on' },
  motion: { label: 'Messreihe', icon: 'vibration' },
}

/** CAS-Befehle, die die App kennt. */
export const COMMANDS = {
  evaluate: { label: 'Rechnen', needsServer: false },
  solve: { label: 'solve', needsServer: true },
  factor: { label: 'factor', needsServer: true },
  expand: { label: 'expand', needsServer: true },
  simplify: { label: 'simplify', needsServer: true },
}

function createId() {
  return crypto.randomUUID ? crypto.randomUUID() : String(Date.now() + Math.random())
}

function daysAgo(days, hours = 0) {
  return new Date(Date.now() - days * 86400000 - hours * 3600000).toISOString()
}

/** Testdaten, damit das Heft in Abgabe 1 nicht leer ist. */
export function createSampleEntries() {
  return [
    {
      inputSource: 'camera',
      command: 'solve',
      expression: '20 + x = 2',
      result: 'x = −18',
      createdAt: daysAgo(0, 1),
    },
    {
      inputSource: 'keypad',
      command: 'factor',
      expression: 'x^2 − 5x + 6',
      result: '(x − 2)(x − 3)',
      createdAt: daysAgo(0, 5),
    },
    {
      inputSource: 'camera',
      command: 'solve',
      expression: 'f(1) = 0, f(2) = 1, f(3) = 2',
      result: 'f(x) = x − 1',
      createdAt: daysAgo(1),
    },
    {
      inputSource: 'angle',
      command: 'evaluate',
      expression: '12 · tan(38°) + 1.6',
      result: '10.98',
      createdAt: daysAgo(2),
      measurements: { angleDeg: 38 },
    },
    {
      inputSource: 'speech',
      command: 'expand',
      expression: '(a + b)^2',
      result: 'a² + 2ab + b²',
      createdAt: daysAgo(4),
    },
  ].map((entry) => ({
    id: createId(),
    imagePath: null,
    measurements: null,
    updatedAt: entry.createdAt,
    ...entry,
  }))
}

export const useNotebookStore = defineStore('notebook', {
  state: () => ({
    entries: LocalStorage.getItem(STORAGE_KEY) ?? createSampleEntries(),
  }),

  getters: {
    sortedEntries: (state) =>
      [...state.entries].sort((a, b) => b.createdAt.localeCompare(a.createdAt)),
    count: (state) => state.entries.length,
  },

  actions: {
    persist() {
      LocalStorage.set(STORAGE_KEY, this.entries)
    },

    addEntry({ expression, command = 'evaluate', result = null, inputSource = 'keypad', measurements = null }) {
      const now = new Date().toISOString()
      const entry = {
        id: createId(),
        inputSource,
        imagePath: null,
        expression,
        command,
        result,
        measurements,
        createdAt: now,
        updatedAt: now,
      }
      this.entries.push(entry)
      this.persist()
      return entry
    },

    updateEntry(id, changes) {
      const entry = this.entries.find((e) => e.id === id)
      if (!entry) return null
      Object.assign(entry, changes, { updatedAt: new Date().toISOString() })
      this.persist()
      return entry
    },

    removeEntry(id) {
      this.entries = this.entries.filter((e) => e.id !== id)
      this.persist()
    },

    resetToSamples() {
      this.entries = createSampleEntries()
      this.persist()
    },
  },
})
