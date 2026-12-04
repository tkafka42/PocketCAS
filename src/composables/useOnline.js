import { readonly, ref } from 'vue'

// Ein gemeinsamer Zustand für die ganze App, statt pro Komponente eigene Listener.
const online = ref(typeof navigator === 'undefined' ? true : navigator.onLine)

if (typeof window !== 'undefined') {
  window.addEventListener('online', () => (online.value = true))
  window.addEventListener('offline', () => (online.value = false))
}

/** Grund für ausgegraute Funktionen, die den Server brauchen. */
export const OFFLINE_REASON = 'Offline: Dafür braucht PocketCAS den Server. Numerisch rechnen geht weiter.'

/** Reaktiver Online-Status (navigator.onLine + online/offline-Events). */
export function useOnline() {
  return { online: readonly(online) }
}
