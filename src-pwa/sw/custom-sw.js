/*
 * Service Worker von PocketCAS (workboxMode: 'InjectManifest').
 *
 * - Precache der App-Shell (statische Inhalte)
 * - NetworkFirst für GET /api/tasks, damit das Heft offline lesbar bleibt
 * - CacheFirst für Bilder aus /api/images
 * - Update erst nach Bestätigung durch die App (SKIP_WAITING)
 */

import { clientsClaim } from 'workbox-core'
import { NavigationRoute, registerRoute } from 'workbox-routing'
import { cleanupOutdatedCaches, createHandlerBoundToURL, precacheAndRoute } from 'workbox-precaching'
import { CacheFirst, NetworkFirst, StaleWhileRevalidate } from 'workbox-strategies'
import { CacheableResponsePlugin } from 'workbox-cacheable-response'
import { ExpirationPlugin } from 'workbox-expiration'

clientsClaim()

// Neue Version wartet, bis die App das Update per Nachricht bestätigt.
self.addEventListener('message', (event) => {
  if (event.data?.type === 'SKIP_WAITING') self.skipWaiting()
})

const precacheManifest = self.__WB_MANIFEST
precacheAndRoute(precacheManifest)

self.addEventListener('activate', () => {
  console.info(`[PocketCAS SW] Workbox aktiv: ${precacheManifest.length} Dateien im Precache`)
})
cleanupOutdatedCaches()

const okOnly = new CacheableResponsePlugin({ statuses: [200] })

// Heft: zuerst Netz, nach 3 s oder offline die zuletzt geladene Liste.
registerRoute(
  ({ url, request }) => request.method === 'GET' && url.pathname.startsWith('/api/tasks'),
  new NetworkFirst({
    cacheName: 'api-tasks',
    networkTimeoutSeconds: 3,
    plugins: [okOnly, new ExpirationPlugin({ maxEntries: 50 })],
  }),
)

// Befehlsliste ändert sich selten: sofort aus dem Cache, im Hintergrund aktualisieren.
registerRoute(
  ({ url, request }) => request.method === 'GET' && url.pathname === '/api/commands',
  new StaleWhileRevalidate({ cacheName: 'api-commands', plugins: [okOnly] }),
)

// Fotos und Zeichnungen ändern sich nie, nur ihre Einträge werden gelöscht.
registerRoute(
  ({ url, request }) => request.method === 'GET' && url.pathname.startsWith('/api/images/'),
  new CacheFirst({
    cacheName: 'api-images',
    plugins: [okOnly, new ExpirationPlugin({ maxEntries: 100, maxAgeSeconds: 60 * 60 * 24 * 60 })],
  }),
)

if (import.meta.env.QUASAR_PROD) {
  // Alle Seiten der App (Hash-Router) laufen über index.html, auch offline.
  registerRoute(
    new NavigationRoute(createHandlerBoundToURL(import.meta.env.QUASAR_PWA_FALLBACK_HTML), {
      denylist: [
        new RegExp(import.meta.env.QUASAR_PWA_SERVICE_WORKER_REGEX),
        /workbox-(.)*\.js$/,
        /^\/api\//,
      ],
    }),
  )
}
