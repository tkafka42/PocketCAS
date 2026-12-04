# Punkte: Stand der Bewertungskriterien

Stand: 04.12.2026, nach Meilenstein 2. Status: `offen` / `teilweise` / `fertig`.

## MUST (65)

| Pkt | Kriterium | Status | Wo | Vorführen |
| ---: | --- | --- | --- | --- |
| 5 | Service Worker wird geladen | fertig | `src-pwa/sw/custom-sw.js`, `src-pwa/register-sw.js` | DevTools → Application → Service Workers: „activated“ |
| 5 | App installierbar, Manifest vollständig | fertig | `src-pwa/manifest.json` | DevTools → Manifest ohne Warnung; „App installieren“ |
| 5 | CRD oder CRU (eine Liste) | teilweise | `src/pages/NotebookPage.vue`, `src/stores/notebook.js` | Heft: anlegen, bearbeiten, löschen (noch LocalStorage, Server ab M3) |
| 5 | Eigenes Logo, Arbeitsdatei, Auflösungen, im Manifest | fertig | `design/logo*.svg`, `public/icons/` | 7 Icons inkl. maskable und monochrom |
| 5 | Eigenes Farbschema (Manifest) | fertig | `manifest.json` (`theme_color`, `background_color`), `src/css/quasar.variables.scss` | Tafelblau/Orange/Papier, Kontrast AA geprüft |
| 5 | Workbox mit Caching statischer Inhalte | fertig | `custom-sw.js`: `precacheAndRoute` | Offline neu laden → App startet |
| 5 | Sensor + persistente Speicherung, Pinia | offen | M3/M4: Kamera-Scan | – |
| 5 | Responsive (Hoch, Quer, Menü-Wechsel) | fertig | `src/layouts/MainLayout.vue`, `src/pages/CalculatorPage.vue` | < 600 px Burger, 600–1023 Icon-Leiste, ab 1024 volle Navigation; Rechner quer: Tasten links |
| 10 | Responsive++ (keine Scrollbalken, gute Platznutzung) | fertig | `CalculatorPage.vue` (`style-fn`, Grid mit `1fr`) | 5 Größen × hell/dunkel ohne Überlauf (`responsive-check`) |
| 5 | Schönes Design, Kontrast | fertig | `src/css/app.scss`, `contrast.mjs` | Alle Farbpaare ≥ 4.5:1 |
| 5 | Core-Funktionen funktionieren | teilweise | Rechner numerisch fertig; CAS-Befehle ab M3 | – |
| 5 | Sinnvolle Git-Commits | teilweise | Git-Verlauf | – |

## Plus

| Pkt | Kriterium | Status | Wo |
| ---: | --- | --- | --- |
| 5 | Datei-Upload | offen | M3: `/api/recognize` |
| 10 | E2E-Tests | offen | M4: `e2e/` |
| 5 | Volles CRUD | teilweise | Server: `server/app/api/tasks.py` (fertig, getestet); Client-Anbindung M3 |
| 5 | Eigener REST-Server | teilweise | `server/app/` (FastAPI, 417 Tests grün); Client-Anbindung M3 |
| 5 | DB-Anbindung (Postgres) | teilweise | `server/app/database.py`, Alembic-Migration |
| 5 | Workbox für REST-GET | teilweise | `custom-sw.js`: `NetworkFirst` für `/api/tasks`, `CacheFirst` für `/api/images/`; prüfbar, sobald der Client die API nutzt |
| 25 | 5 zusätzliche Sensoren | offen | M4 |
| 5 | Update-Funktionalität | fertig | `src/utils/appUpdate.js`, `register-sw.js`, Banner in `MainLayout.vue` | 
| 5 | Offline-Status-Handling | fertig | `src/composables/useOnline.js`, Offline-Chip, Server-Befehle im Rechner ausgegraut mit Tooltip |
| 5 | IndexedDB | offen | M3: Dexie |
| 5–15 | Offline-CUD | offen | M4 |
| 5 | LocalStorage als Zwischenspeicher | offen | M4: Offline-Delete |
| 5 | Outputs (Vibration mit Bedeutung) | teilweise | `src/utils/feedback.js`: Muster für gelöst, Syntaxfehler, keine Lösung, Sync |
| 10 | Karte | offen | M4 |
| 5 | Background Local Notification | offen | M4 |

## Summe

- **Sicher fertig:** 45 (MUST: Service Worker, Manifest, Logo, Farben, Workbox, Responsive, Responsive++, Design) + 10 (Update, Offline-Status) = **55**
- **Geplant:** 180
