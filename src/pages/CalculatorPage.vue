<template>
  <q-page class="calc-page" :style-fn="fillViewport">
    <div class="calc-layout">
      <!-- Anzeige: letzte Aufgaben + aktuelle Eingabe -->
      <section class="calc-display paper-card" aria-label="Anzeige">
        <ol ref="historyRef" class="calc-history" data-test="calc-history">
          <li v-if="!recentEntries.length" class="calc-history__empty">
            Tippe eine Rechnung oder Gleichung ein. Mit „solve“ wird gelöst, mit „Mehr“ gibt es alle Befehle.
          </li>
          <li
            v-for="entry in recentEntries"
            :key="entry.id"
            class="calc-history__item"
            tabindex="0"
            :title="'Tippen übernimmt den Ausdruck'"
            @click="reuse(entry)"
            @keydown.enter="reuse(entry)"
          >
            <div class="calc-history__input">
              <span v-if="entry.command" class="calc-history__command">{{ entry.command }}</span>
              <span class="calc-history__expression math">{{ entry.expression }}</span>
            </div>
            <div class="calc-history__result">
              <MathOutput :latex="entry.resultLatex" :text="entry.resultText ?? 'offen'" />
              <span v-if="usefulDecimal(entry.resultDecimal, entry.resultText)" class="calc-history__decimal math">≈ {{ entry.resultDecimal }}</span>
            </div>
          </li>
        </ol>

        <q-linear-progress v-if="busy" indeterminate color="accent" class="calc-progress" />
        <div class="calc-input">
          <span v-if="command" class="calc-input__command">{{ command }}(</span>
          <input
            ref="inputRef"
            v-model="expression"
            class="calc-input__field math"
            :inputmode="$q.platform.is.mobile ? 'none' : 'text'"
            autocomplete="off"
            spellcheck="false"
            :placeholder="placeholder"
            aria-label="Eingabe"
            data-test="calc-input"
            @keydown.enter.prevent="execute"
          />
          <span v-if="command" class="calc-input__command">)</span>
        </div>
        <div class="calc-preview math" aria-live="polite">{{ preview }}</div>
      </section>

      <!-- Bedienung: Befehl wählen + Tastenfeld -->
      <section class="calc-controls">
        <div class="calc-commands" role="radiogroup" aria-label="Befehl">
          <span v-for="option in commandOptions" :key="option.key" class="calc-commands__slot">
            <q-btn
              unelevated
              no-caps
              :label="option.label"
              :icon-right="option.more ? 'expand_more' : undefined"
              :disable="option.disabled"
              :class="['calc-commands__btn', { 'calc-commands__btn--active': option.active }]"
              :role="option.more ? undefined : 'radio'"
              :aria-checked="option.more ? undefined : option.active"
              :data-command="option.key"
              @click="option.more ? (pickerOpen = true) : (command = option.value)"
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

    <CommandPicker v-model="pickerOpen" @select="command = $event" />
  </q-page>
</template>

<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useQuasar } from 'quasar'
import CalculatorKeypad from '@/components/CalculatorKeypad.vue'
import CommandPicker from '@/components/CommandPicker.vue'
import MathOutput from '@/components/MathOutput.vue'
import { OFFLINE_REASON, useOnline } from '@/composables/useOnline'
import { QUICK_COMMANDS, useCommandsStore } from '@/stores/commands'
import { useNotebookStore } from '@/stores/notebook'
import { evaluateExpression } from '@/utils/calculator'
import { calculate, usefulDecimal } from '@/utils/cas'
import { vibrate } from '@/utils/feedback'

const $q = useQuasar()
const notebook = useNotebookStore()
const commands = useCommandsStore()
const { online } = useOnline()

const expression = ref('')
const command = ref(null)
const busy = ref(false)
const pickerOpen = ref(false)
const inputRef = ref(null)
const historyRef = ref(null)

/** Befehle, die ohne Server gehen (math.js): nur „Rechnen“ und die Offline-Befehle des Katalogs. */
function worksOffline(name) {
  return !name || Boolean(commands.find(name)?.offline)
}

const commandOptions = computed(() => {
  const quick = QUICK_COMMANDS.map((value) => ({
    key: value ?? 'evaluate',
    value,
    label: value ?? 'Rechnen',
    active: command.value === value,
    disabled: !online.value && !worksOffline(value),
  }))
  const custom = command.value && !QUICK_COMMANDS.includes(command.value)
  return [
    ...quick,
    { key: 'more', more: true, label: custom ? command.value : 'Mehr', active: custom, disabled: false },
  ]
})

const placeholder = computed(() => {
  if (command.value === 'solve') return 'z. B. x^2 − 4 = 0'
  if (command.value) return 'Ausdruck'
  return 'Ausdruck eingeben'
})

const recentEntries = computed(() => notebook.sortedEntries.slice(0, 12).reverse())

const preview = computed(() => {
  if (command.value || !expression.value.trim()) return ''
  const outcome = evaluateExpression(expression.value)
  return outcome.ok ? `≈ ${outcome.result}` : ''
})

// Seite füllt genau die sichtbare Höhe, damit das Tastenfeld nie scrollt
function fillViewport(offset) {
  return { height: offset ? `calc(100dvh - ${offset}px)` : '100dvh' }
}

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
  if (!isOnline && !worksOffline(command.value)) command.value = null
})

function insert(text) {
  expression.value += text
}

function backspace() {
  expression.value = expression.value.replace(/ ?[^ ] ?$/, '')
}

function clear() {
  expression.value = ''
}

function reuse(entry) {
  expression.value = entry.expression
  command.value = entry.command
}

async function execute() {
  const input = expression.value.trim()
  if (!input || busy.value) return
  busy.value = true
  try {
    const outcome = await calculate({ expression: input, command: command.value, online: online.value })
    if (!outcome.ok) {
      vibrate('syntaxError')
      $q.notify({ message: outcome.message, icon: 'error_outline', color: 'negative' })
      return
    }
    await notebook.create({
      inputSource: 'keypad',
      expression: outcome.expression,
      command: command.value,
      resultText: outcome.resultText,
      resultLatex: outcome.resultLatex,
      resultDecimal: outcome.resultDecimal,
    })
    if (outcome.status === 'no_solution') {
      vibrate('noSolution')
      $q.notify({ message: 'Keine Lösung.', icon: 'block', color: 'primary' })
    } else {
      vibrate('solved')
    }
    expression.value = ''
  } finally {
    busy.value = false
  }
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
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 4px 12px;
  padding: 6px 4px;
  border-bottom: 1px dashed $grid-line;
  border-radius: 6px;
  cursor: pointer;

  &:hover,
  &:focus-visible {
    background: rgba($primary, 0.05);
    outline: none;
  }

  .body--dark & {
    border-color: #2c3b4e;

    &:hover,
    &:focus-visible {
      background: rgba(255, 255, 255, 0.04);
    }
  }
}

.calc-history__empty {
  margin-top: auto;
  padding: 8px 4px;
  color: $secondary;
  font-size: 0.9rem;

  .body--dark & {
    color: #9fb4cc;
  }
}

.calc-history__input {
  display: flex;
  align-items: baseline;
  gap: 8px;
  min-width: 0;
}

.calc-history__command {
  color: $secondary;
  font-size: 0.8rem;
  font-family: var(--font-math);

  .body--dark & {
    color: #9fb4cc;
  }
}

.calc-history__expression {
  min-width: 0;
  overflow-wrap: anywhere;
}

.calc-history__result {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-left: auto;
  max-width: 100%;
  font-weight: 600;
  color: $primary;

  .body--dark & {
    color: $accent;
  }
}

.calc-history__decimal {
  font-weight: 400;
  font-size: 0.8rem;
  color: $secondary;
  white-space: nowrap;

  .body--dark & {
    color: #9fb4cc;
  }
}

.calc-progress {
  margin-top: 8px;
  border-radius: 2px;
}

.calc-input {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-top: 8px;
  padding: 8px 12px;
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
