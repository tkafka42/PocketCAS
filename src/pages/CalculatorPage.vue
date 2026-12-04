<template>
  <q-page class="calc-page" :style-fn="fillViewport">
    <div class="calc-layout">
      <!-- Anzeige: letzte Aufgaben + aktuelle Eingabe -->
      <section class="calc-display paper-card" aria-label="Anzeige">
        <ol ref="historyRef" class="calc-history">
          <li v-for="entry in recentEntries" :key="entry.id" class="calc-history__item">
            <span class="calc-history__command">{{ commandLabel(entry.command) }}</span>
            <span class="calc-history__expression math">{{ entry.expression }}</span>
            <span class="calc-history__result math">{{ entry.result ?? 'offen' }}</span>
          </li>
        </ol>

        <div class="calc-input">
          <span v-if="command !== 'evaluate'" class="calc-input__command">{{ command }}(</span>
          <input
            ref="inputRef"
            v-model="expression"
            class="calc-input__field math"
            inputmode="none"
            autocomplete="off"
            spellcheck="false"
            placeholder="Ausdruck eingeben"
            aria-label="Eingabe"
            @keydown.enter.prevent="execute"
          />
          <span v-if="command !== 'evaluate'" class="calc-input__command">)</span>
        </div>
        <div class="calc-preview math" aria-live="polite">{{ preview }}</div>
      </section>

      <!-- Bedienung: Befehl wählen + Tastenfeld -->
      <section class="calc-controls">
        <div class="calc-commands" role="radiogroup" aria-label="Befehl">
          <span v-for="option in commandOptions" :key="option.value" class="calc-commands__slot">
            <q-btn
              unelevated
              no-caps
              :label="option.label"
              :disable="option.disabled"
              :class="['calc-commands__btn', { 'calc-commands__btn--active': command === option.value }]"
              role="radio"
              :aria-checked="command === option.value"
              :data-command="option.value"
              @click="command = option.value"
            />
            <q-tooltip v-if="option.disabled">{{ OFFLINE_REASON }}</q-tooltip>
          </span>
        </div>
        <div class="calc-keypad">
          <CalculatorKeypad
            @insert="insert"
            @backspace="backspace"
            @clear="clear"
            @execute="execute"
          />
        </div>
      </section>
    </div>
  </q-page>
</template>

<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useQuasar } from 'quasar'
import { OFFLINE_REASON, useOnline } from '@/composables/useOnline'
import { vibrate } from '@/utils/feedback'
import CalculatorKeypad from '@/components/CalculatorKeypad.vue'
import { COMMANDS, useNotebookStore } from '@/stores/notebook'
import { evaluateExpression } from '@/utils/calculator'

const $q = useQuasar()
const notebook = useNotebookStore()
const { online } = useOnline()

const expression = ref('')
const command = ref('evaluate')
const inputRef = ref(null)
const historyRef = ref(null)

const commandOptions = computed(() =>
  Object.entries(COMMANDS).map(([value, { label, needsServer }]) => ({
    value,
    label,
    disabled: needsServer && !online.value,
  })),
)

// Neueste Rechnung immer sichtbar halten
function scrollHistoryToEnd() {
  nextTick(() => {
    const list = historyRef.value
    if (list) list.scrollTop = list.scrollHeight
  })
}
onMounted(scrollHistoryToEnd)
watch(() => notebook.count, scrollHistoryToEnd)

// Geht die Verbindung verloren, fällt der Rechner auf numerisches Rechnen zurück.
watch(online, (isOnline) => {
  if (!isOnline && COMMANDS[command.value].needsServer) command.value = 'evaluate'
})

const recentEntries = computed(() => notebook.sortedEntries.slice(0, 6).reverse())

const preview = computed(() => {
  if (command.value !== 'evaluate' || !expression.value.trim()) return ''
  const outcome = evaluateExpression(expression.value)
  return outcome.ok ? `= ${outcome.result}` : ''
})

function commandLabel(key) {
  return key === 'evaluate' ? '' : key
}

// Seite füllt genau die sichtbare Höhe, damit das Tastenfeld nie scrollt
function fillViewport(offset) {
  return { height: offset ? `calc(100dvh - ${offset}px)` : '100dvh' }
}

function insert(text) {
  expression.value += text
}

function backspace() {
  expression.value = expression.value.replace(/ ?[^ ] ?$/, '')
}

function clear() {
  expression.value = ''
}

function execute() {
  const input = expression.value.trim()
  if (!input) return

  if (COMMANDS[command.value].needsServer) {
    // Symbolische Befehle löst ab Abgabe 3 der SymPy-Server
    notebook.addEntry({ expression: input, command: command.value, inputSource: 'keypad' })
    $q.notify({
      message: `„${command.value}“ wurde im Heft gespeichert und wird gelöst, sobald der Server angebunden ist.`,
      icon: 'cloud_queue',
      color: 'primary',
    })
    vibrate('solved')
    expression.value = ''
    return
  }

  const outcome = evaluateExpression(input)
  if (!outcome.ok) {
    vibrate('syntaxError')
    $q.notify({ message: outcome.error, icon: 'error_outline', color: 'negative' })
    return
  }

  notebook.addEntry({ expression: input, command: 'evaluate', result: outcome.result, inputSource: 'keypad' })
  vibrate('solved')
  expression.value = ''
}
</script>

<style lang="scss" scoped>
.calc-page {
  padding: 12px;
  overflow: hidden;
}

// Hochformat: Anzeige oben, Bedienung unten
.calc-layout {
  height: 100%;
  display: grid;
  grid-template-rows: minmax(0, 1fr) minmax(0, 1.45fr);
  gap: 12px;
}

// Querformat: Bedienung links, Anzeige rechts
@media (orientation: landscape) {
  .calc-layout {
    grid-template-rows: minmax(0, 1fr);
    grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  }
  .calc-controls {
    order: -1;
  }
}

// Desktop: Tastenfeld nicht beliebig groß, die Anzeige bekommt den Rest
@media (orientation: landscape) and (min-width: 1024px) {
  .calc-layout {
    grid-template-columns: minmax(0, 520px) minmax(0, 1fr);
  }
}

.calc-display {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 12px 14px;
}

.calc-history {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  margin: 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
}

// Wenige Einträge stehen unten bei der Eingabe; viele lassen sich ganz nach oben scrollen
.calc-history__item:first-child {
  margin-top: auto;
}

.calc-history__item {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 4px 0;
  border-bottom: 1px dashed $grid-line;
  font-size: 0.95rem;

  .body--dark & {
    border-color: #2c3b4e;
  }
}

.calc-history__command {
  flex: 0 0 52px;
  color: $secondary;
  font-size: 0.75rem;
}

.calc-history__expression {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
}

.calc-history__result {
  margin-left: auto;
  font-weight: 600;
  color: $primary;
  white-space: nowrap;

  .body--dark & {
    color: $accent;
  }
}

.calc-input {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-top: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  border: 2px solid $primary;
  background: #fff;

  .body--dark & {
    background: #1f2b3a;
    border-color: $accent;
  }
}

.calc-input__command {
  color: $secondary;
  font-family: var(--font-math);
}

.calc-input__field {
  flex: 1;
  min-width: 0;
  border: 0;
  outline: 0;
  background: transparent;
  font-size: 1.3rem;
  color: inherit;
}

.calc-preview {
  min-height: 1.5em;
  padding: 4px 4px 0;
  text-align: right;
  color: $secondary;
  font-size: 1.05rem;
}

.calc-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 0;
}

.calc-commands {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 4px;
  padding: 4px;
  flex-shrink: 0;
  border: 1px solid $grid-line;
  border-radius: 12px;
  background: #fff;

  .body--dark & {
    background: #16212e;
    border-color: #2c3b4e;
  }
}

.calc-commands__slot {
  display: flex;
  min-width: 0;
}

.calc-commands__btn {
  flex: 1;
  min-width: 0;
  min-height: 36px;
  padding: 0 2px;
  border-radius: 8px;
  font-family: var(--font-math);
  font-size: clamp(0.75rem, 3.4vw, 0.9rem);
  color: $primary;

  :deep(.q-btn__content) {
    flex-wrap: nowrap;
    white-space: nowrap;
  }

  .body--dark & {
    color: #cfe0f3;
  }
}

.calc-commands__btn--active {
  background: $primary;
  color: #fff;

  .body--dark & {
    background: $accent;
    color: $ink;
  }
}

.calc-keypad {
  flex: 1;
  min-height: 0;
}
</style>
