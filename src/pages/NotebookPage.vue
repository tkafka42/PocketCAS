<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Heft</h1>
        <p class="page-subtitle">
          {{ countLabel }}
          <span v-if="notebook.pendingCount" class="pending-note">
            · {{ notebook.pendingCount }} {{ notebook.pendingCount === 1 ? 'Änderung wartet' : 'Änderungen warten' }} auf den Server
          </span>
        </p>
      </div>
      <q-btn
        color="accent"
        text-color="dark"
        icon="add"
        label="Neue Aufgabe"
        no-caps
        unelevated
        :to="{ name: 'calculator' }"
        class="gt-xs"
      />
    </div>

    <div v-if="notebook.count" class="filters">
      <q-input
        v-model="search"
        dense
        outlined
        clearable
        placeholder="Suchen"
        aria-label="Im Heft suchen"
        class="filters__search"
        data-test="notebook-search"
      >
        <template #prepend><q-icon name="search" /></template>
      </q-input>
      <q-select
        v-model="commandFilter"
        :options="commandFilterOptions"
        dense
        outlined
        emit-value
        map-options
        options-dense
        label="Befehl"
        class="filters__select"
      />
      <q-select
        v-model="sourceFilter"
        :options="sourceFilterOptions"
        dense
        outlined
        emit-value
        map-options
        options-dense
        label="Quelle"
        class="filters__select"
      />
    </div>

    <div v-if="notebook.count === 0" class="empty-state paper-card">
      <q-icon name="menu_book" size="48px" color="secondary" />
      <p>Noch keine Aufgaben. Rechne etwas im Rechner oder scanne eine Aufgabe.</p>
      <q-btn color="primary" label="Zum Rechner" no-caps unelevated :to="{ name: 'calculator' }" />
    </div>

    <div v-else-if="!filteredEntries.length" class="empty-state paper-card">
      <q-icon name="search_off" size="48px" color="secondary" />
      <p>Keine Aufgabe passt zu Suche und Filter.</p>
      <q-btn outline color="primary" label="Filter zurücksetzen" no-caps @click="resetFilters" />
    </div>

    <div v-else class="entry-grid">
      <article
        v-for="entry in filteredEntries"
        :key="entry.id"
        class="entry-card paper-card"
        data-test="notebook-entry"
      >
        <header class="entry-card__head">
          <q-icon :name="sourceOf(entry).icon" size="18px" />
          <span>{{ sourceOf(entry).label }}</span>
          <q-icon
            v-if="notebook.pendingIds.includes(entry.id)"
            name="cloud_upload"
            size="16px"
            class="entry-card__pending"
            aria-label="Noch nicht am Server"
          >
            <q-tooltip>Noch nicht am Server gespeichert</q-tooltip>
          </q-icon>
          <span class="entry-card__date">{{ formatDate(entry.createdAt) }}</span>
        </header>

        <button
          v-if="entry.imageId"
          type="button"
          class="entry-card__image"
          :aria-label="`${sourceOf(entry).label} groß anzeigen`"
          @click="shownImage = entry"
        >
          <img :src="imageUrl(entry)" alt="" loading="lazy" />
        </button>

        <div class="entry-card__body">
          <q-chip dense square color="primary" text-color="white" class="entry-card__command">
            {{ entry.command ?? 'Rechnen' }}
          </q-chip>
          <div class="math entry-card__expression">{{ entry.expression }}</div>
          <div class="entry-card__result" :class="{ 'entry-card__result--open': !entry.resultText }">
            <MathOutput v-if="entry.resultText" :latex="entry.resultLatex" :text="entry.resultText" />
            <span v-else>noch nicht gelöst</span>
          </div>
          <div v-if="usefulDecimal(entry.resultDecimal, entry.resultText)" class="entry-card__decimal math">
            ≈ {{ entry.resultDecimal }}
          </div>
        </div>

        <footer class="entry-card__actions">
          <q-btn flat dense no-caps icon="edit" label="Bearbeiten" color="primary" @click="openEditor(entry)" />
          <q-btn
            flat
            dense
            no-caps
            icon="delete_outline"
            label="Löschen"
            color="negative"
            data-test="delete-entry"
            @click="confirmDelete(entry)"
          />
        </footer>
      </article>
    </div>

    <!-- Am Handy: schwebender Button statt Kopfzeilen-Button -->
    <q-page-sticky position="bottom-right" :offset="[16, 16]" class="xs">
      <q-btn fab color="accent" text-color="dark" icon="add" aria-label="Neue Aufgabe" :to="{ name: 'calculator' }" />
    </q-page-sticky>

    <q-dialog :model-value="!!shownImage" @update:model-value="shownImage = null">
      <q-card class="image-card">
        <img v-if="shownImage" :src="imageUrl(shownImage)" :alt="`${sourceOf(shownImage).label}: ${shownImage.expression}`" />
        <q-card-section v-if="shownImage?.rawRecognition" class="image-card__raw">
          <span class="text-secondary-ink">Erkannt:</span>
          <span class="math">{{ shownImage.rawRecognition }}</span>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat no-caps label="Schließen" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="editorOpen">
      <q-card class="editor-card" data-test="editor">
        <q-form @submit.prevent="saveEdit">
          <q-card-section>
            <h2 class="section-title q-mb-none">Aufgabe bearbeiten</h2>
          </q-card-section>
          <q-card-section class="editor-card__fields">
            <q-select
              v-model="draft.command"
              :options="editorCommandOptions"
              emit-value
              map-options
              outlined
              use-input
              input-debounce="0"
              label="Befehl"
              @filter="filterEditorCommands"
            />
            <q-input
              v-model="draft.expression"
              outlined
              autogrow
              label="Ausdruck"
              input-class="math"
              autofocus
              :error="!!draft.error"
              :error-message="draft.error"
              data-test="editor-expression"
            />
          </q-card-section>
          <q-card-actions align="right" class="editor-card__actions">
            <q-btn flat no-caps label="Abbrechen" v-close-popup />
            <q-btn
              type="submit"
              unelevated
              no-caps
              color="accent"
              text-color="dark"
              icon="refresh"
              label="Neu rechnen und speichern"
              :loading="draft.busy"
            />
          </q-card-actions>
        </q-form>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useQuasar } from 'quasar'
import MathOutput from '@/components/MathOutput.vue'
import { useOnline } from '@/composables/useOnline'
import { useCommandsStore } from '@/stores/commands'
import { INPUT_SOURCES, useNotebookStore } from '@/stores/notebook'
import { calculate, usefulDecimal, withDefaultVariable } from '@/utils/cas'
import { vibrate } from '@/utils/feedback'

const $q = useQuasar()
const notebook = useNotebookStore()
const commands = useCommandsStore()
const { online } = useOnline()

const dateFormatter = new Intl.DateTimeFormat('de-AT', { dateStyle: 'medium', timeStyle: 'short' })

// --- Bilder (Foto oder Zeichnung, vom Service Worker offline zwischengespeichert) ---
const shownImage = ref(null)

function imageUrl(entry) {
  return `/api/images/${entry.imageId}`
}

// --- Suche und Filter (lokal, funktioniert auch offline) ---
const search = ref('')
const commandFilter = ref('all')
const sourceFilter = ref('all')

const commandFilterOptions = computed(() => {
  const used = [...new Set(notebook.entries.map((e) => e.command ?? ''))].sort()
  return [
    { value: 'all', label: 'Alle Befehle' },
    ...used.map((name) => ({ value: name, label: name || 'Rechnen' })),
  ]
})

const sourceFilterOptions = [
  { value: 'all', label: 'Alle Quellen' },
  ...Object.entries(INPUT_SOURCES).map(([value, { label }]) => ({ value, label })),
]

const filteredEntries = computed(() => {
  const needle = (search.value ?? '').trim().toLowerCase()
  return notebook.sortedEntries.filter((entry) => {
    if (commandFilter.value !== 'all' && (entry.command ?? '') !== commandFilter.value) return false
    if (sourceFilter.value !== 'all' && entry.inputSource !== sourceFilter.value) return false
    if (!needle) return true
    return [entry.expression, entry.resultText, entry.command].some((text) => text?.toLowerCase().includes(needle))
  })
})

const countLabel = computed(() => {
  const total = notebook.count
  const shown = filteredEntries.value.length
  const word = total === 1 ? 'Aufgabe' : 'Aufgaben'
  return shown === total ? `${total} ${word}` : `${shown} von ${total} ${word}`
})

function resetFilters() {
  search.value = ''
  commandFilter.value = 'all'
  sourceFilter.value = 'all'
}

function sourceOf(entry) {
  return INPUT_SOURCES[entry.inputSource] ?? INPUT_SOURCES.keypad
}

function formatDate(iso) {
  return dateFormatter.format(new Date(iso))
}

// --- Bearbeiten ---
const editorOpen = ref(false)
const draft = reactive({ id: null, expression: '', command: null, error: '', busy: false })
const commandNeedle = ref('')

const editorCommandOptions = computed(() => {
  const needle = commandNeedle.value.toLowerCase()
  const names = commands.list.map((c) => c.name).filter((name) => name.toLowerCase().includes(needle))
  const options = names.slice(0, 50).map((name) => ({ value: name, label: name }))
  if (draft.command && !names.includes(draft.command)) options.unshift({ value: draft.command, label: draft.command })
  return [{ value: '', label: 'Rechnen' }, ...options]
})

function filterEditorCommands(value, update) {
  update(() => {
    commandNeedle.value = value
  })
}

function openEditor(entry) {
  Object.assign(draft, { id: entry.id, expression: entry.expression, command: entry.command ?? '', error: '', busy: false })
  editorOpen.value = true
}

async function saveEdit() {
  draft.busy = true
  draft.error = ''
  try {
    const outcome = await calculate({ expression: draft.expression, command: draft.command || null, online: online.value })
    if (outcome.ok) {
      await notebook.update(draft.id, {
        expression: outcome.expression,
        command: draft.command || null,
        resultText: outcome.resultText,
        resultLatex: outcome.resultLatex,
        resultDecimal: outcome.resultDecimal,
      })
      vibrate(outcome.status === 'no_solution' ? 'noSolution' : 'solved')
      $q.notify({ message: 'Aufgabe neu gerechnet und gespeichert', color: 'positive', icon: 'check' })
    } else if (outcome.code === 'OFFLINE') {
      // Offline gespeichert, der Server rechnet beim Synchronisieren neu
      await notebook.update(
        draft.id,
        {
          expression: withDefaultVariable(draft.expression.trim(), draft.command || null),
          command: draft.command || null,
          resultText: null,
          resultLatex: null,
          resultDecimal: null,
        },
        { recalculate: true },
      )
      $q.notify({ message: 'Gespeichert. Gerechnet wird, sobald du online bist.', icon: 'cloud_queue' })
    } else {
      vibrate('syntaxError')
      draft.error = outcome.message
      return
    }
    editorOpen.value = false
  } finally {
    draft.busy = false
  }
}

// --- Löschen ---
function confirmDelete(entry) {
  $q.dialog({
    title: 'Aufgabe löschen?',
    message: `„${entry.expression}“ wird aus dem Heft entfernt.`,
    cancel: { label: 'Abbrechen', flat: true, noCaps: true },
    ok: { label: 'Löschen', color: 'negative', unelevated: true, noCaps: true },
  }).onOk(async () => {
    await notebook.remove(entry.id)
    $q.notify({ message: 'Aufgabe gelöscht', icon: 'delete_outline' })
  })
}
</script>

<style lang="scss" scoped>
.entry-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
  padding-bottom: 80px;
}

.entry-card {
  display: flex;
  flex-direction: column;
  padding: 12px 14px 6px;
}

.entry-card__head {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.8rem;
  color: $secondary;
}

.entry-card__date {
  margin-left: auto;
}

.entry-card__body {
  flex: 1;
  padding: 8px 0;
}

.entry-card__command {
  margin: 0 0 6px;
  font-family: var(--font-math);
}

.entry-card__expression {
  font-size: 1.1rem;
  word-break: break-word;
}

.entry-card__result {
  margin-top: 4px;
  font-size: 1.15rem;
  font-weight: 600;
  color: $primary;

  .body--dark & {
    color: $accent;
  }
}

.entry-card__decimal {
  font-size: 0.85rem;
  color: $secondary;

  .body--dark & {
    color: #9fb4cc;
  }
}

.entry-card__pending {
  color: #9a6700; // Bernstein, 4.9:1 auf Weiß

  .body--dark & {
    color: $warning;
  }
}

.pending-note {
  white-space: nowrap;
}

.filters {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr) minmax(0, 1fr);
  gap: 8px;
  margin-bottom: 12px;
  max-width: 880px;

  @media (max-width: 599px) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);

    .filters__search {
      grid-column: 1 / -1;
    }
  }
}

.filters :deep(.q-field__control) {
  background: #fff;

  .body--dark & {
    background: #16212e;
  }
}

.entry-card__image {
  display: block;
  margin: 8px 0 0;
  padding: 0;
  border: 1px solid $grid-line;
  border-radius: 10px;
  overflow: hidden;
  background: #fff;
  cursor: zoom-in;

  img {
    display: block;
    width: 100%;
    height: 96px;
    object-fit: contain;
  }

  .body--dark & {
    border-color: #2c3b4e;
  }
}

.image-card {
  width: min(720px, 94vw);

  img {
    display: block;
    width: 100%;
    max-height: 70dvh;
    object-fit: contain;
    background: #fff;
  }
}

.image-card__raw {
  display: flex;
  gap: 8px;
  overflow-wrap: anywhere;
}

.editor-card__fields {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.editor-card__actions {
  padding: 0 16px 16px;
  gap: 8px;
}

.entry-card__result--open {
  font-weight: 400;
  font-style: italic;
  color: $secondary;
}

.entry-card__actions {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
  border-top: 1px solid $grid-line;
  padding-top: 4px;

  .body--dark & {
    border-color: #2c3b4e;
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 32px 16px;
  text-align: center;
}

.editor-card {
  width: min(480px, 92vw);
}
</style>
