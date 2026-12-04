import { register } from 'register-service-worker'
import { waitingWorker } from '@/utils/appUpdate'

register(import.meta.env.QUASAR_SERVICE_WORKER_FILE, {
  ready(registration) {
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
