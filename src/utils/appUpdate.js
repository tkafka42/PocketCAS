import { ref } from 'vue'

/**
 * Service Worker der neuen Version, der auf die Bestätigung wartet.
 * Wird von src-pwa/register-sw.js gesetzt und vom Update-Banner gelesen.
 */
export const waitingWorker = ref(null)

let reloading = false

/** Aktiviert die wartende Version und lädt die App danach neu. */
export function applyUpdate() {
  const worker = waitingWorker.value
  if (!worker) return
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (reloading) return
    reloading = true
    window.location.reload()
  })
  worker.postMessage({ type: 'SKIP_WAITING' })
}
