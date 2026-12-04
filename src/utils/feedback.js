import { useSettingsStore } from '@/stores/settings'

/**
 * Vibrationsmuster mit Bedeutung (in ms: vibrieren, Pause, vibrieren, …).
 * Jedes Ereignis fühlt sich anders an, damit man es ohne Hinsehen erkennt.
 */
export const VIBRATION_PATTERNS = {
  solved: [30], // kurz: gelöst
  syntaxError: [40, 60, 40], // doppelt: Eingabe prüfen
  noSolution: [150], // lang: keine Lösung
  syncDone: [20, 40, 20, 40, 20], // dreifach: Offline-Änderungen gespeichert
}

/** Vibriert mit dem Muster des Ereignisses, wenn erlaubt und unterstützt. */
export function vibrate(event) {
  const pattern = VIBRATION_PATTERNS[event]
  if (!pattern || !('vibrate' in navigator)) return false
  if (!useSettingsStore().vibration) return false
  return navigator.vibrate(pattern)
}
