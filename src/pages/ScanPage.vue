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
          <q-tab name="camera" icon="photo_camera" label="Foto" data-test="tab-camera" />
          <q-tab name="draw" icon="draw" label="Zeichnen" data-test="tab-draw" />
        </q-tabs>
        <q-separator />

        <div v-if="mode === 'camera'" class="scan-frame karo-paper">
          <img v-if="photoUrl" :src="photoUrl" alt="Aufgenommenes Foto" class="scan-frame__image" />
          <div v-else class="scan-frame__hint">
            <q-icon name="photo_camera" size="40px" />
            <p>Nur den Ausdruck fotografieren, deutlich geschrieben. Den Befehl wählst du danach.</p>
          </div>
        </div>

        <div v-else class="scan-frame karo-paper">
          <canvas
            ref="canvasRef"
            class="scan-canvas"
            aria-label="Zeichenfläche: mit Finger oder Stift schreiben"
            data-test="draw-canvas"
            @pointerdown="startStroke"
            @pointermove="continueStroke"
            @pointerup="endStroke"
            @pointercancel="endStroke"
          />
          <p v-if="!strokes.length" class="scan-frame__overlay">Hier mit Finger oder Stift schreiben</p>
        </div>

        <div class="scan-source__actions">
          <template v-if="mode === 'camera'">
            <span>
              <q-btn
                color="primary"
                icon="photo_camera"
                :label="photoUrl ? 'Neues Foto' : 'Foto aufnehmen'"
                no-caps
                unelevated
                :disable="!online || busy"
                @click="cameraInput.click()"
              />
              <q-tooltip v-if="!online">{{ OFFLINE_REASON }}</q-tooltip>
            </span>
            <span>
              <q-btn
                outline
                color="primary"
                icon="image"
                label="Bild wählen"
                no-caps
                :disable="!online || busy"
                @click="fileInput.click()"
              />
              <q-tooltip v-if="!online">{{ OFFLINE_REASON }}</q-tooltip>
            </span>
            <input ref="cameraInput" type="file" accept="image/*" capture="environment" class="hidden" @change="onPhotoSelected" />
            <input
              ref="fileInput"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              class="hidden"
              data-test="file-input"
              @change="onPhotoSelected"
            />
          </template>
          <template v-else>
            <q-btn flat color="primary" icon="undo" label="Zurück" no-caps :disable="!strokes.length" @click="undoStroke" />
            <q-btn flat color="primary" icon="layers_clear" label="Leeren" no-caps :disable="!strokes.length" @click="clearCanvas" />
            <span>
              <q-btn
                unelevated
                color="primary"
                icon="document_scanner"
                label="Erkennen"
                no-caps
                :disable="!online || busy || !strokes.length"
                data-test="recognize-drawing"
                @click="recognizeDrawing"
              />
              <q-tooltip v-if="!online">{{ OFFLINE_REASON }}</q-tooltip>
            </span>
          </template>
        </div>
      </section>

      <section ref="formRef" class="paper-card scan-form" data-test="scan-form">
        <h2 class="section-title">Erkannte Rechnung</h2>

        <div v-if="busy" class="scan-form__busy" role="status">
          <q-linear-progress indeterminate color="accent" />
          <span>Erkenne die Handschrift …</span>
        </div>

        <template v-else-if="recognition">
          <div class="scan-form__raw">
            <span class="scan-form__label">Gelesen:</span>
            <MathOutput :latex="recognition.rawLatex" :text="recognition.rawLatex" />
          </div>
          <q-banner
            v-for="warning in recognition.warnings"
            :key="warning"
            dense
            rounded
            class="scan-form__warning"
          >
            <template #avatar><q-icon name="warning_amber" /></template>
            {{ warning }}
          </q-banner>
        </template>

        <p v-else class="text-secondary-ink scan-form__hint">
          Nach dem Scan steht der erkannte Ausdruck hier und lässt sich korrigieren. Du kannst ihn auch selbst eintippen.
        </p>

        <q-input
          v-model="expression"
          outlined
          autogrow
          stack-label
          label="Ausdruck (bearbeitbar)"
          input-class="math"
          placeholder="z. B. x^2 − 5x + 6 = 0"
          data-test="scan-expression"
          :disable="busy"
        />

        <div class="scan-form__commands" role="radiogroup" aria-label="Befehl">
          <span v-for="option in commandOptions" :key="option.key">
            <q-btn
              unelevated
              no-caps
              dense
              :label="option.label"
              :icon-right="option.more ? 'expand_more' : undefined"
              :disable="option.disabled"
              :class="['scan-command', { 'scan-command--active': option.active }]"
              :data-command="option.key"
              @click="option.more ? (pickerOpen = true) : (command = option.value)"
            />
            <q-tooltip v-if="option.disabled">{{ OFFLINE_REASON }}</q-tooltip>
          </span>
        </div>

        <q-btn
          class="full-width"
          color="accent"
          text-color="dark"
          icon="auto_fix_high"
          label="Lösen und ins Heft speichern"
          no-caps
          unelevated
          :loading="solving"
          :disable="!expression.trim() || busy"
          data-test="scan-solve"
          @click="save"
        />
      </section>
    </div>

    <CommandPicker v-model="pickerOpen" @select="command = $event" />
  </q-page>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useQuasar } from 'quasar'
import { useRouter } from 'vue-router'
import { api } from '@/api/client'
import CommandPicker from '@/components/CommandPicker.vue'
import MathOutput from '@/components/MathOutput.vue'
import { OFFLINE_REASON, useOnline } from '@/composables/useOnline'
import { useCommandsStore } from '@/stores/commands'
import { useNotebookStore } from '@/stores/notebook'
import { calculate } from '@/utils/cas'
import { vibrate } from '@/utils/feedback'
import { canvasToPng, downscaleImage } from '@/utils/images'

const $q = useQuasar()
const router = useRouter()
const notebook = useNotebookStore()
const commands = useCommandsStore()
const { online } = useOnline()

const mode = ref('camera')
const photoUrl = ref(null)
const cameraInput = ref(null)
const fileInput = ref(null)
const canvasRef = ref(null)
const formRef = ref(null)

const expression = ref('')
const command = ref('solve')
const recognition = ref(null)
const busy = ref(false)
const solving = ref(false)
const pickerOpen = ref(false)

const QUICK = [null, 'solve', 'factor', 'expand', 'zeros']

const commandOptions = computed(() => {
  const quick = QUICK.map((value) => ({
    key: value ?? 'evaluate',
    value,
    label: value ?? 'Rechnen',
    active: command.value === value,
    disabled: !online.value && Boolean(value) && !commands.find(value)?.offline,
  }))
  const custom = command.value && !QUICK.includes(command.value)
  return [...quick, { key: 'more', more: true, label: custom ? command.value : 'Mehr', active: custom }]
})

// --- Erkennung (Foto und Zeichnung gehen durch dieselbe Pipeline am Server) ---
async function recognize(blob, filename) {
  busy.value = true
  recognition.value = null
  try {
    const form = new FormData()
    form.append('file', blob, filename)
    const result = await api('/recognize', { method: 'POST', body: form })
    recognition.value = result
    expression.value = result.expression
    if (result.command) command.value = result.command // Befehl stand auf dem Papier
    // Am Handy steht das Ergebnis unter der Zeichenfläche: dorthin scrollen
    await nextTick()
    formRef.value?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
    vibrate(result.warnings.length ? 'syntaxError' : 'solved')
  } catch (error) {
    vibrate('syntaxError')
    $q.notify({ message: error.message, color: 'negative', icon: 'error_outline' })
  } finally {
    busy.value = false
  }
}

async function onPhotoSelected(event) {
  const [file] = event.target.files
  event.target.value = '' // dasselbe Foto erneut wählbar
  if (!file) return
  if (photoUrl.value) URL.revokeObjectURL(photoUrl.value)
  photoUrl.value = URL.createObjectURL(file)
  const blob = await downscaleImage(file)
  await recognize(blob, 'foto.jpg')
}

async function recognizeDrawing() {
  const blob = await canvasToPng(canvasRef.value)
  await recognize(blob, 'zeichnung.png')
}

// --- Zeichenfläche (Multi-Touch: jeder Finger zeichnet seinen eigenen Strich) ---
const strokes = ref([]) // Punkte relativ zur Größe (0–1), damit Drehen/Größenänderung nichts zerstört
const activeStrokes = new Map()
let resizeObserver = null

function strokeColor() {
  return $q.dark.isActive ? '#e8edf3' : '#1b2430'
}

function setupCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ratio = window.devicePixelRatio || 1
  canvas.width = Math.max(1, Math.round(canvas.clientWidth * ratio))
  canvas.height = Math.max(1, Math.round(canvas.clientHeight * ratio))
  redraw()
}

function context() {
  const canvas = canvasRef.value
  const ctx = canvas.getContext('2d')
  const ratio = window.devicePixelRatio || 1
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0)
  // Dicker Strich: wird besser erkannt als ein dünner
  ctx.lineWidth = Math.max(3, Math.min(6, canvas.clientWidth / 150))
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.strokeStyle = strokeColor()
  return ctx
}

function drawStroke(ctx, points) {
  const canvas = canvasRef.value
  const w = canvas.clientWidth
  const h = canvas.clientHeight
  ctx.beginPath()
  points.forEach(([x, y], i) => (i ? ctx.lineTo(x * w, y * h) : ctx.moveTo(x * w, y * h)))
  if (points.length === 1) ctx.lineTo(points[0][0] * w + 0.1, points[0][1] * h)
  ctx.stroke()
}

function redraw() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = context()
  ctx.clearRect(0, 0, canvas.clientWidth, canvas.clientHeight)
  for (const points of strokes.value) drawStroke(ctx, points)
}

function relativePoint(event) {
  const rect = canvasRef.value.getBoundingClientRect()
  return [(event.clientX - rect.left) / rect.width, (event.clientY - rect.top) / rect.height]
}

function startStroke(event) {
  canvasRef.value.setPointerCapture(event.pointerId)
  const points = [relativePoint(event)]
  activeStrokes.set(event.pointerId, points)
  strokes.value.push(points)
  drawStroke(context(), points)
}

function continueStroke(event) {
  const points = activeStrokes.get(event.pointerId)
  if (!points) return
  const last = points[points.length - 1]
  const next = relativePoint(event)
  points.push(next)
  drawStroke(context(), [last, next])
}

function endStroke(event) {
  activeStrokes.delete(event.pointerId)
}

function undoStroke() {
  strokes.value.pop()
  redraw()
}

function clearCanvas() {
  strokes.value = []
  redraw()
}

watch(mode, async (value) => {
  if (value !== 'draw') return
  await nextTick()
  setupCanvas()
  resizeObserver?.disconnect()
  resizeObserver = new ResizeObserver(setupCanvas)
  resizeObserver.observe(canvasRef.value)
})

watch(() => $q.dark.isActive, redraw)

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  if (photoUrl.value) URL.revokeObjectURL(photoUrl.value)
})

// --- Lösen und speichern ---
async function save() {
  solving.value = true
  try {
    const outcome = await calculate({ expression: expression.value, command: command.value, online: online.value })
    if (!outcome.ok) {
      vibrate('syntaxError')
      $q.notify({ message: outcome.message, color: 'negative', icon: 'error_outline' })
      return
    }
    await notebook.create({
      inputSource: mode.value,
      imageId: recognition.value?.imageId ?? null,
      rawRecognition: recognition.value?.rawLatex ?? null,
      expression: outcome.expression,
      command: command.value,
      resultText: outcome.resultText,
      resultLatex: outcome.resultLatex,
      resultDecimal: outcome.resultDecimal,
    })
    vibrate(outcome.status === 'no_solution' ? 'noSolution' : 'solved')
    $q.notify({ message: `Gespeichert: ${outcome.resultText}`, color: 'positive', icon: 'check' })
    router.push({ name: 'notebook' })
  } finally {
    solving.value = false
  }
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

.scan-frame__overlay {
  position: absolute;
  inset: auto 0 12px;
  margin: 0;
  text-align: center;
  color: $secondary;
  font-size: 0.8rem;
  pointer-events: none;

  .body--dark & {
    color: #9fb4cc;
  }
}

.scan-canvas {
  width: 100%;
  height: 100%;
  touch-action: none;
  cursor: crosshair;
}

.scan-source__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  padding: 12px;
}

.scan-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;

  .section-title {
    margin: 0;
  }
}

.scan-form__busy {
  display: flex;
  flex-direction: column;
  gap: 8px;
  color: $secondary;
}

.scan-form__raw {
  display: flex;
  align-items: baseline;
  gap: 8px;
  min-width: 0;
}

.scan-form__label {
  flex-shrink: 0;
  font-size: 0.8rem;
  color: $secondary;

  .body--dark & {
    color: #9fb4cc;
  }
}

.scan-form__warning {
  background: #fff4e0;
  color: #6b4500;

  .body--dark & {
    background: #3a2c12;
    color: #ffd79a;
  }
}

.scan-form__hint {
  margin: 0;
}

.scan-form__commands {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.scan-command {
  min-height: 36px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid $grid-line;
  font-family: var(--font-math);
  color: $primary;

  .body--dark & {
    border-color: #2c3b4e;
    color: #cfe0f3;
  }
}

.scan-command--active {
  background: $primary;
  border-color: $primary;
  color: #fff;

  .body--dark & {
    background: $accent;
    border-color: $accent;
    color: $ink;
  }
}

.hidden {
  display: none;
}
</style>
