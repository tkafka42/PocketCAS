<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Heft</h1>
        <p class="page-subtitle">{{ notebook.count }} gespeicherte Aufgaben</p>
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

    <div v-if="notebook.count === 0" class="empty-state paper-card">
      <q-icon name="menu_book" size="48px" color="secondary" />
      <p>Noch keine Aufgaben. Rechne etwas im Rechner oder scanne eine Aufgabe.</p>
      <q-btn color="primary" label="Zum Rechner" no-caps unelevated :to="{ name: 'calculator' }" />
    </div>

    <div v-else class="entry-grid">
      <article v-for="entry in notebook.sortedEntries" :key="entry.id" class="entry-card paper-card">
        <header class="entry-card__head">
          <q-icon :name="sourceOf(entry).icon" size="18px" class="entry-card__source" />
          <span>{{ sourceOf(entry).label }}</span>
          <span class="entry-card__date">{{ formatDate(entry.createdAt) }}</span>
        </header>

        <div class="entry-card__body">
          <q-chip dense square color="primary" text-color="white" class="entry-card__command">
            {{ entry.command === 'evaluate' ? 'Rechnen' : entry.command }}
          </q-chip>
          <div class="math entry-card__expression">{{ entry.expression }}</div>
          <div class="math entry-card__result" :class="{ 'entry-card__result--open': !entry.result }">
            {{ entry.result ?? 'noch nicht gelöst' }}
          </div>
        </div>

        <footer class="entry-card__actions">
          <q-btn flat dense no-caps icon="edit" label="Bearbeiten" color="primary" @click="openEditor(entry)" />
          <q-btn flat dense no-caps icon="delete_outline" label="Löschen" color="negative" @click="confirmDelete(entry)" />
        </footer>
      </article>
    </div>

    <!-- Am Handy: schwebender Button statt Kopfzeilen-Button -->
    <q-page-sticky position="bottom-right" :offset="[16, 16]" class="xs">
      <q-btn fab color="accent" text-color="dark" icon="add" aria-label="Neue Aufgabe" :to="{ name: 'calculator' }" />
    </q-page-sticky>

    <q-dialog v-model="editorOpen">
      <q-card class="editor-card">
        <q-card-section>
          <div class="text-h6">Aufgabe bearbeiten</div>
        </q-card-section>
        <q-card-section class="q-gutter-md">
          <q-select
            v-model="draft.command"
            :options="commandOptions"
            emit-value
            map-options
            outlined
            label="Befehl"
          />
          <q-input v-model="draft.expression" outlined label="Ausdruck" input-class="math" autofocus />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat no-caps label="Abbrechen" v-close-popup />
          <q-btn unelevated no-caps color="primary" label="Speichern" @click="saveEdit" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useQuasar } from 'quasar'
import { COMMANDS, INPUT_SOURCES, useNotebookStore } from '@/stores/notebook'
import { evaluateExpression } from '@/utils/calculator'

const $q = useQuasar()
const notebook = useNotebookStore()

const commandOptions = Object.entries(COMMANDS).map(([value, { label }]) => ({ value, label }))
const dateFormatter = new Intl.DateTimeFormat('de-AT', { dateStyle: 'medium', timeStyle: 'short' })

const editorOpen = ref(false)
const draft = reactive({ id: null, expression: '', command: 'evaluate' })

function sourceOf(entry) {
  return INPUT_SOURCES[entry.inputSource] ?? INPUT_SOURCES.keypad
}

function formatDate(iso) {
  return dateFormatter.format(new Date(iso))
}

function openEditor(entry) {
  Object.assign(draft, { id: entry.id, expression: entry.expression, command: entry.command })
  editorOpen.value = true
}

function saveEdit() {
  let result = null
  if (draft.command === 'evaluate') {
    const outcome = evaluateExpression(draft.expression)
    if (!outcome.ok) {
      $q.notify({ message: outcome.error, color: 'negative', icon: 'error_outline' })
      return
    }
    result = outcome.result
  }
  notebook.updateEntry(draft.id, { expression: draft.expression, command: draft.command, result })
  editorOpen.value = false
  $q.notify({ message: 'Aufgabe aktualisiert', color: 'positive', icon: 'check' })
}

function confirmDelete(entry) {
  $q.dialog({
    title: 'Aufgabe löschen?',
    message: `„${entry.expression}“ wird aus dem Heft entfernt.`,
    cancel: { label: 'Abbrechen', flat: true, noCaps: true },
    ok: { label: 'Löschen', color: 'negative', unelevated: true, noCaps: true },
  }).onOk(() => {
    notebook.removeEntry(entry.id)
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
