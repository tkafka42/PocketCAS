import { register } from 'register-service-worker'
import { waitingWorker } from '@/utils/appUpdate'

register(import.meta.env.QUASAR_SERVICE_WORKER_FILE, {
  ready(registration) {
    logWorkboxStatus(registration)
    // Falls beim Start schon eine neue Version wartet (App war geschlossen)
    if (registration.waiting && navigator.serviceWorker.controller) {
      waitingWorker.value = registration.waiting
    }
  },

  updated(registration) {
    // Neue Version ist installiert und wartet: Banner anzeigen
    waitingWorker.value = registration.waiting
  },

  error(err) {
    console.warn('Service Worker konnte nicht registriert werden:', err)
  },
})

// Zeigt in der Konsole, dass der Service Worker mit Workbox läuft und was im Precache liegt
async function logWorkboxStatus(registration) {
  try {
    const names = await caches.keys()
    const precache = names.find((name) => name.startsWith('workbox-precache'))
    const files = precache ? (await (await caches.open(precache)).keys()).length : 0
    console.info(
      `Service Worker aktiv (${registration.active?.scriptURL ?? 'sw.js'}), ` +
        `Workbox-Precache „${precache ?? 'wird angelegt'}“ mit ${files} Dateien, ` +
        `Caches: ${names.join(', ')}`,
    )
  } catch {
    console.info('Service Worker mit Workbox aktiv')
  }
}
