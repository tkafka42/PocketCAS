<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Scannen</h1>
        <p class="page-subtitle">Rechnung fotografieren oder direkt auf den Bildschirm schreiben</p>
      </div>
    </div>

    <div class="scan-layout">
      <section class="paper-card scan-source">
        <q-tabs v-model="mode" dense no-caps active-color="primary" indicator-color="accent" align="justify">
          <q-tab name="camera" icon="photo_camera" label="Foto" />
          <q-tab name="draw" icon="draw" label="Zeichnen" />
        </q-tabs>
        <q-separator />

        <div v-if="mode === 'camera'" class="scan-frame karo-paper">
          <img v-if="photoUrl" :src="photoUrl" alt="Aufgenommenes Foto" class="scan-frame__image" />
          <div v-else class="scan-frame__hint">
            <q-icon name="photo_camera" size="40px" />
            <p>Eine Aufgabe pro Foto, deutlich und in einer Zeile geschrieben.</p>
          </div>
        </div>

        <div v-else class="scan-frame karo-paper">
          <canvas
            ref="canvasRef"
            class="scan-canvas"
            aria-label="Zeichenfläche"
            @pointerdown="startStroke"
            @pointermove="continueStroke"
            @pointerup="endStroke"
            @pointerleave="endStroke"
          />
        </div>

        <div class="scan-source__actions">
          <template v-if="mode === 'camera'">
            <q-btn
              color="primary"
              icon="photo_camera"
              :label="photoUrl ? 'Neues Foto' : 'Foto aufnehmen'"
              no-caps
              unelevated
              @click="fileInput.click()"
            />
            <input
              ref="fileInput"
              type="file"
              accept="image/*"
              capture="environment"
              class="hidden"
              @change="onPhotoSelected"
            />
          </template>
          <q-btn v-else outline color="primary" icon="layers_clear" label="Leeren" no-caps @click="clearCanvas" />
        </div>
      </section>

      <section class="paper-card scan-form">
        <h2 class="section-title">Erkannte Rechnung</h2>
        <p class="text-caption text-secondary-ink scan-form__hint">
          Die Handschrift-Erkennung (Pix2Text) folgt im nächsten Schritt. Bis dahin kannst du den
          Ausdruck hier selbst eintragen.
        </p>
        <q-input v-model="expression" outlined label="Ausdruck" input-class="math" placeholder="z. B. 20 + x = 2" />
        <q-select
          v-model="command"
          :options="commandOptions"
          emit-value
          map-options
          outlined
          label="Befehl"
          class="q-mt-md"
        />
        <q-btn
          class="full-width q-mt-md"
          color="accent"
          text-color="dark"
          icon="auto_fix_high"
          label="Lösen und ins Heft speichern"
          no-caps
          unelevated
          :disable="!expression.trim()"
          @click="save"
        />
      </section>
    </div>
  </q-page>
</template>

<script setup>
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useQuasar } from 'quasar'
import { useRouter } from 'vue-router'
import { useOnline } from '@/composables/useOnline'
import { QUICK_COMMANDS } from '@/stores/commands'
import { useNotebookStore } from '@/stores/notebook'
import { calculate } from '@/utils/cas'
import { vibrate } from '@/utils/feedback'

const $q = useQuasar()
const router = useRouter()
const notebook = useNotebookStore()
const { online } = useOnline()

const mode = ref('camera')
const photoUrl = ref(null)
const fileInput = ref(null)
const canvasRef = ref(null)
const expression = ref('')
const command = ref('solve')
const commandOptions = [...QUICK_COMMANDS, 'zeros'].map((value) => ({ value: value ?? '', label: value ?? 'Rechnen' }))

function onPhotoSelected(event) {
  const [file] = event.target.files
  if (!file) return
  if (photoUrl.value) URL.revokeObjectURL(photoUrl.value)
  photoUrl.value = URL.createObjectURL(file)
}

// --- Zeichenfläche (wird in Abgabe 4 zur Multi-Touch-Eingabe ausgebaut) ---
let drawing = false

function setupCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ratio = window.devicePixelRatio || 1
  canvas.width = canvas.clientWidth * ratio
  canvas.height = canvas.clientHeight * ratio
  const ctx = canvas.getContext('2d')
  ctx.scale(ratio, ratio)
  ctx.lineWidth = 3
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.strokeStyle = $q.dark.isActive ? '#e8edf3' : '#1b2430'
}

function pointFrom(event) {
  const rect = canvasRef.value.getBoundingClientRect()
  return { x: event.clientX - rect.left, y: event.clientY - rect.top }
}

function startStroke(event) {
  drawing = true
  canvasRef.value.setPointerCapture(event.pointerId)
  const ctx = canvasRef.value.getContext('2d')
  const { x, y } = pointFrom(event)
  ctx.beginPath()
  ctx.moveTo(x, y)
}

function continueStroke(event) {
  if (!drawing) return
  const ctx = canvasRef.value.getContext('2d')
  const { x, y } = pointFrom(event)
  ctx.lineTo(x, y)
  ctx.stroke()
}

function endStroke() {
  drawing = false
}

function clearCanvas() {
  const canvas = canvasRef.value
  canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height)
}

watch(mode, async (value) => {
  if (value === 'draw') {
    await nextTick()
    setupCanvas()
  }
})

onBeforeUnmount(() => {
  if (photoUrl.value) URL.revokeObjectURL(photoUrl.value)
})

async function save() {
  const outcome = await calculate({ expression: expression.value, command: command.value || null, online: online.value })
  if (!outcome.ok) {
    vibrate('syntaxError')
    $q.notify({ message: outcome.message, color: 'negative', icon: 'error_outline' })
    return
  }
  await notebook.create({
    inputSource: mode.value,
    expression: outcome.expression,
    command: command.value || null,
    resultText: outcome.resultText,
    resultLatex: outcome.resultLatex,
    resultDecimal: outcome.resultDecimal,
  })
  vibrate(outcome.status === 'no_solution' ? 'noSolution' : 'solved')
  router.push({ name: 'notebook' })
}
</script>

<style lang="scss" scoped>
.scan-layout {
  display: grid;
  gap: 12px;
  grid-template-columns: minmax(0, 1fr);
}

@media (min-width: 600px) and (orientation: landscape), (min-width: 900px) {
  .scan-layout {
    grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
    align-items: start;
  }
}

.scan-source {
  overflow: hidden;
}

.scan-frame {
  position: relative;
  height: clamp(200px, 42vh, 420px);
  display: flex;
  align-items: center;
  justify-content: center;
}

// Querformat am Handy: alles ohne Scrollen sichtbar
@media (orientation: landscape) and (max-height: 500px) {
  .scan-frame {
    height: max(110px, calc(100dvh - 236px));
  }
  .scan-source__actions {
    padding: 8px;
  }
  .scan-form__hint {
    display: none;
  }
}

.scan-frame__image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.scan-frame__hint {
  text-align: center;
  color: $secondary;
  padding: 0 24px;
}

.scan-canvas {
  width: 100%;
  height: 100%;
  touch-action: none;
  cursor: crosshair;
}

.scan-source__actions {
  display: flex;
  justify-content: center;
  padding: 12px;
}

.scan-form {
  padding: 16px;
}

.hidden {
  display: none;
}
</style>
