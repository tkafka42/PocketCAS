<template>
  <!-- eslint-disable-next-line vue/no-v-html -- KaTeX erzeugt sicheres HTML (trust: false) -->
  <span v-if="html" class="math-output" :class="{ 'math-output--block': block }" v-html="html" />
  <span v-else class="math-output math">{{ text }}</span>
</template>

<script setup>
import { computed } from 'vue'
import katex from 'katex'
import 'katex/dist/katex.min.css'

const props = defineProps({
  latex: { type: String, default: null },
  // Ersatz, wenn kein LaTeX da ist oder KaTeX es nicht darstellen kann
  text: { type: String, default: '' },
  block: { type: Boolean, default: false },
})

const html = computed(() => {
  if (!props.latex) return null
  try {
    // \displaystyle: Brüche in voller Größe, auch in einer Zeile
    return katex.renderToString(`\\displaystyle ${props.latex}`, {
      displayMode: props.block,
      throwOnError: true,
      trust: false,
      output: 'htmlAndMathml',
    })
  } catch {
    return null
  }
})
</script>

<style lang="scss" scoped>
.math-output {
  max-width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  display: inline-block;
  vertical-align: middle;
  scrollbar-width: thin;

  :deep(.katex) {
    font-size: 1.05em;
  }
}

.math-output--block {
  display: block;

  :deep(.katex-display) {
    margin: 0;
  }
}
</style>
