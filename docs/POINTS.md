# Punkte: Stand der Bewertungskriterien

Stand: 04.12.2026, Meilenstein 3 (ohne Kamera-Scan). Status: `offen` / `teilweise` / `fertig`.

## MUST (65)

| Pkt | Kriterium | Status | Wo | Vorführen |
| ---: | --- | --- | --- | --- |
| 5 | Service Worker wird geladen | fertig | `src-pwa/sw/custom-sw.js`, `src-pwa/register-sw.js` | DevTools → Application → Service Workers: „activated“ |
| 5 | App installierbar, Manifest vollständig | fertig | `src-pwa/manifest.json` | DevTools → Manifest ohne Warnung; „App installieren“ |
| 5 | CRD oder CRU (eine Liste) | fertig | `src/pages/NotebookPage.vue`, `src/stores/notebook.js` | Rechnen → Eintrag im Heft; Bearbeiten; Löschen |
| 5 | Eigenes Logo, Arbeitsdatei, Auflösungen, im Manifest | fertig | `design/logo*.svg`, `public/icons/` | 7 Icons inkl. maskable und monochrom |
| 5 | Eigenes Farbschema (Manifest) | fertig | `manifest.json`, `src/css/quasar.variables.scss` | Tafelblau/Orange/Papier, Kontrast AA geprüft |
| 5 | Workbox mit Caching statischer Inhalte | fertig | `custom-sw.js`: `precacheAndRoute` | Offline neu laden → App startet |
| 5 | Sensor + persistente Speicherung, Pinia | offen | nächster Schritt: Kamera-Scan (wartet auf Testfotos) | – |
| 5 | Responsive (Hoch, Quer, Menü-Wechsel) | fertig | `src/layouts/MainLayout.vue`, `src/pages/CalculatorPage.vue` | < 600 px Burger, 600–1023 Icon-Leiste, ab 1024 volle Navigation; Rechner quer: Tasten links |
| 10 | Responsive++ (keine Scrollbalken, gute Platznutzung) | fertig | `CalculatorPage.vue` (`style-fn`, Grid mit `1fr`) | 5 Größen × hell/dunkel ohne Überlauf (`responsive-check`) |
| 5 | Schönes Design, Kontrast | fertig | `src/css/app.scss`, `contrast.mjs` | Alle Farbpaare ≥ 4.5:1, Ergebnisse mit KaTeX |
| 5 | Core-Funktionen funktionieren | teilweise | Rechner + 303 CAS-Befehle + Heft fertig; Scan fehlt | `solve`, `factor`, `d`, `∫` im Rechner |
| 5 | Sinnvolle Git-Commits | fertig | Git-Verlauf (9 Commits nach Meilenstein 2) | `git log` |

## Plus

| Pkt | Kriterium | Status | Wo |
| ---: | --- | --- | --- |
| 5 | Datei-Upload | offen | nächster Schritt: `/api/recognize` |
| 10 | E2E-Tests | offen | M4: `e2e/` (Abläufe bisher von Hand mit Playwright geprüft) |
| 5 | Volles CRUD (U und D) | fertig | Client: `notebook.js` (`update`, `remove`), Server: `server/app/api/tasks.py`; Bearbeiten rechnet neu |
| 5 | Eigener REST-Server | fertig | `server/app/` (FastAPI), 418 Tests grün |
| 5 | DB-Anbindung (Postgres) | fertig | `server/app/database.py`, `server/migrations/`, Compose-Dienst `db` |
| 5 | Workbox für REST-GET | fertig | `custom-sw.js`: `NetworkFirst` für `/api/tasks` (geprüft: offline `GET /api/tasks` → 200 aus dem Cache) |
| 25 | 5 zusätzliche Sensoren | offen | M4 |
| 5 | Update-Funktionalität | fertig | `src/utils/appUpdate.js`, `register-sw.js`, Banner in `MainLayout.vue` |
| 5 | Offline-Status-Handling | fertig | `src/composables/useOnline.js`, Offline-Chip, Server-Befehle im Rechner, Befehls-Wähler und Einstellungen ausgegraut mit Tooltip |
| 5 | IndexedDB | fertig | `src/db/index.js` (Dexie): Tabellen `tasks` und `outbox` |
| 5–15 | Offline-CUD | teilweise | Warteschlange `outbox` in `notebook.js`: offline anlegen, ändern, löschen, Sync beim Wiederverbinden, „letzte Änderung gewinnt“ (geprüft). Fehlt: Benachrichtigung nach Sync |
| 5 | LocalStorage als Zwischenspeicher | teilweise | Befehlskatalog offline aus LocalStorage (`commands.js`); Offline-Delete-Vormerkung folgt in M4 |
| 5 | Outputs (Vibration mit Bedeutung) | teilweise | `src/utils/feedback.js`: gelöst, Syntaxfehler, keine Lösung im Einsatz; „Sync fertig“ folgt mit der Notification |
| 10 | Karte | offen | M4 |
| 5 | Background Local Notification | offen | M4 |

## Summe

- **Sicher fertig:** MUST 55 (alles außer Sensor und Core) + Plus 35 (CRUD, REST, DB, Workbox-GET, Update, Offline-Status, IndexedDB) = **90**
- **Teilweise, bald fertig:** Core 5, Sensor 5, Upload 5, Offline-CUD 5–15, LocalStorage 5, Vibration 5
- **Geplant:** 180
