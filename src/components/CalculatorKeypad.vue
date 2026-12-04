<template>
  <div class="keypad" role="group" :aria-label="layer === 'basic' ? 'Tastenfeld: Zahlen' : 'Tastenfeld: Funktionen'">
    <button
      v-for="(key, index) in keys"
      :key="`${layer}-${index}`"
      type="button"
      class="keypad__key"
      :class="[`keypad__key--${key.kind}`, { 'keypad__key--active': key.action === 'layer' && layer === 'functions' }]"
      :aria-label="key.ariaLabel ?? key.label"
      :data-key="key.label"
      @click="onPress(key)"
    >
      <q-icon v-if="key.icon" :name="key.icon" size="22px" />
      <span v-else>{{ key.label }}</span>
    </button>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const emit = defineEmits(['insert', 'backspace', 'clear', 'execute'])

// Die Tasten fügen genau die Schreibweise ein, die auch der CAS-Server versteht.
// kind: digit | operator | function | action | execute
const shared = {
  clear: { label: 'AC', kind: 'action', action: 'clear', ariaLabel: 'Alles löschen' },
  open: { label: '(', kind: 'function', insert: '(' },
  close: { label: ')', kind: 'function', insert: ')' },
  backspace: { label: '⌫', kind: 'action', action: 'backspace', icon: 'backspace', ariaLabel: 'Zeichen löschen' },
  divide: { label: '÷', kind: 'operator', insert: ' ÷ ', ariaLabel: 'Geteilt' },
  times: { label: '×', kind: 'operator', insert: ' × ', ariaLabel: 'Mal' },
  minus: { label: '−', kind: 'operator', insert: ' − ', ariaLabel: 'Minus' },
  plus: { label: '+', kind: 'operator', insert: ' + ', ariaLabel: 'Plus' },
  equals: { label: '=', kind: 'function', insert: ' = ', ariaLabel: 'Gleich (für Gleichungen)' },
  execute: { label: 'EXE', kind: 'execute', action: 'execute', icon: 'keyboard_return', ariaLabel: 'Ausführen' },
}

const layouts = {
  basic: [
    shared.clear, shared.open, shared.close, shared.backspace, shared.divide,
    { label: 'x', kind: 'function', insert: 'x' },
    { label: '7', kind: 'digit', insert: '7' },
    { label: '8', kind: 'digit', insert: '8' },
    { label: '9', kind: 'digit', insert: '9' },
    shared.times,
    { label: 'xⁿ', kind: 'function', insert: '^', ariaLabel: 'Hoch' },
    { label: '4', kind: 'digit', insert: '4' },
    { label: '5', kind: 'digit', insert: '5' },
    { label: '6', kind: 'digit', insert: '6' },
    shared.minus,
    { label: '√', kind: 'function', insert: '√(', ariaLabel: 'Wurzel' },
    { label: '1', kind: 'digit', insert: '1' },
    { label: '2', kind: 'digit', insert: '2' },
    { label: '3', kind: 'digit', insert: '3' },
    shared.plus,
    shared.equals,
    { label: '0', kind: 'digit', insert: '0' },
    { label: '.', kind: 'digit', insert: '.', ariaLabel: 'Komma' },
    { label: 'f(x)', kind: 'layer', action: 'layer', ariaLabel: 'Funktionstasten zeigen' },
    shared.execute,
  ],
  functions: [
    shared.clear, shared.open, shared.close, shared.backspace, shared.divide,
    { label: 'sin', kind: 'function', insert: 'sin(', ariaLabel: 'Sinus' },
    { label: 'cos', kind: 'function', insert: 'cos(', ariaLabel: 'Kosinus' },
    { label: 'tan', kind: 'function', insert: 'tan(', ariaLabel: 'Tangens' },
    { label: 'π', kind: 'function', insert: 'π', ariaLabel: 'Pi' },
    shared.times,
    { label: 'ln', kind: 'function', insert: 'ln(', ariaLabel: 'Natürlicher Logarithmus' },
    { label: 'log', kind: 'function', insert: 'log(', ariaLabel: 'Zehnerlogarithmus' },
    { label: 'ℯˣ', kind: 'function', insert: 'ℯ^(', ariaLabel: 'e hoch' },
    { label: 'x²', kind: 'function', insert: '^2', ariaLabel: 'Quadrat' },
    shared.minus,
    { label: 'y', kind: 'function', insert: 'y' },
    { label: ',', kind: 'function', insert: ',', ariaLabel: 'Beistrich (trennt Argumente)' },
    { label: '°', kind: 'function', insert: '°', ariaLabel: 'Grad' },
    { label: '|x|', kind: 'function', insert: 'abs(', ariaLabel: 'Betrag' },
    shared.plus,
    shared.equals,
    { label: 'n!', kind: 'function', insert: '!', ariaLabel: 'Fakultät' },
    { label: 'ℯ', kind: 'function', insert: 'ℯ', ariaLabel: 'Eulersche Zahl' },
    { label: '123', kind: 'layer', action: 'layer', ariaLabel: 'Zahlentasten zeigen' },
    shared.execute,
  ],
}

const layer = ref('basic')
const keys = computed(() => layouts[layer.value])

function onPress(key) {
  if (key.action === 'layer') {
    layer.value = layer.value === 'basic' ? 'functions' : 'basic'
  } else if (key.insert) {
    emit('insert', key.insert)
  } else {
    emit(key.action)
  }
}
</script>

<style lang="scss" scoped>
.keypad {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  grid-template-rows: repeat(5, 1fr);
  gap: 8px;
  height: 100%;
  min-height: 0;
}

.keypad__key {
  min-height: 0;
  border: 1px solid $grid-line;
  border-radius: 12px;
  background: #fff;
  color: $ink;
  font: inherit;
  font-size: clamp(1rem, 2.6vh, 1.35rem);
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.12s, transform 0.08s;
  -webkit-tap-highlight-color: transparent;

  &:active {
    transform: scale(0.96);
  }

  &:focus-visible {
    outline: 3px solid $accent;
    outline-offset: 1px;
  }
}

.keypad__key--operator,
.keypad__key--function {
  background: #e8eef5;
  color: $primary;
}

.keypad__key--layer {
  background: $primary;
  border-color: $primary;
  color: #fff;
  font-family: var(--font-math);
}

.keypad__key--action {
  background: #f3e9e3;
  color: #8a3b12;
}

.keypad__key--execute {
  background: $accent;
  border-color: #d9761a;
  color: $ink;
  font-weight: 700;
}

.body--dark {
  .keypad__key {
    background: #1f2b3a;
    border-color: #2c3b4e;
    color: #e8edf3;
  }
  .keypad__key--operator,
  .keypad__key--function {
    background: #243a55;
    color: #cfe0f3;
  }
  .keypad__key--layer {
    background: #3e6a96;
    border-color: #3e6a96;
    color: #fff;
  }
  .keypad__key--action {
    background: #3b2a22;
    color: #f3c6a8;
  }
  .keypad__key--execute {
    background: $accent;
    color: $ink;
  }
}
</style>
