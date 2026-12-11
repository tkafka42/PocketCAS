# Punkte: Stand der Bewertungskriterien

Stand: 04.12.2026, Meilenstein 3 inkl. Kamera-Scan. Status: `offen` / `teilweise` / `fertig`.

## MUST (65)

| Pkt | Kriterium | Status | Wo | Vorführen |
| ---: | --- | --- | --- | --- |
| 5 | Service Worker wird geladen | fertig | `src-pwa/sw/custom-sw.js`, `src-pwa/register-sw.js` | DevTools → Application → Service Workers: „activated“ |
| 5 | App installierbar, Manifest vollständig | fertig | `src-pwa/manifest.json` | DevTools → Manifest ohne Warnung; „App installieren“ |
| 5 | CRD oder CRU (eine Liste) | fertig | `src/pages/NotebookPage.vue`, `src/stores/notebook.js` | Rechnen → Eintrag im Heft; Bearbeiten; Löschen |
| 5 | Eigenes Logo, Arbeitsdatei, Auflösungen, im Manifest | fertig | `design/logo*.svg`, `public/icons/` | 7 Icons inkl. maskable und monochrom |
| 5 | Eigenes Farbschema (Manifest) | fertig | `manifest.json`, `src/css/quasar.variables.scss` | Tafelblau/Orange/Papier, Kontrast AA geprüft |
| 5 | Workbox mit Caching statischer Inhalte | fertig | `custom-sw.js`: `precacheAndRoute` | Offline neu laden → App startet |
| 5 | Sensor + persistente Speicherung, Pinia | fertig | Kamera: `src/pages/ScanPage.vue` → `POST /api/recognize` (`server/app/api/recognize.py`), Foto unter `uploads/`, Aufgabe mit `imageId` in Pinia/IndexedDB/Postgres | Scannen → Foto → Lösen → im Heft mit Foto |
| 5 | Responsive (Hoch, Quer, Menü-Wechsel) | fertig | `src/layouts/MainLayout.vue`, `src/pages/CalculatorPage.vue` | < 600 px Burger, 600–1023 Icon-Leiste, ab 1024 volle Navigation; Rechner quer: Tasten links |
| 10 | Responsive++ (keine Scrollbalken, gute Platznutzung) | fertig | `CalculatorPage.vue` (`style-fn`, Grid mit `1fr`) | 5 Größen × hell/dunkel ohne Überlauf (`responsive-check`) |
| 5 | Schönes Design, Kontrast | fertig | `src/css/app.scss`, `contrast.mjs` | Alle Farbpaare ≥ 4.5:1, Ergebnisse mit KaTeX |
| 5 | Core-Funktionen funktionieren | fertig | Rechner, 303 CAS-Befehle, Heft, Scan (Foto + Zeichnung). Trefferquote für echte Handschrift noch nicht gemessen (`docs/OCR_SPIKE.md`) | `solve`, `factor`, `d`, `∫` im Rechner; Scan eines Fotos |
| 5 | Sinnvolle Git-Commits | fertig | Git-Verlauf (9 Commits nach Meilenstein 2) | `git log` |

## Plus

| Pkt | Kriterium | Status | Wo |
| ---: | --- | --- | --- |
| 5 | Datei-Upload | fertig | `ScanPage.vue` (verkleinert im Browser, `src/utils/images.js`) → `POST /api/recognize` → `server/app/images.py` speichert unter `uploads/`, Pfad in `tasks.image_path`; Anzeige über `GET /api/images/{id}` |
| 10 | E2E-Tests | offen | M4: `e2e/` (Abläufe bisher von Hand mit Playwright geprüft) |
| 5 | Volles CRUD (U und D) | fertig | Client: `notebook.js` (`update`, `remove`), Server: `server/app/api/tasks.py`; Bearbeiten rechnet neu |
| 5 | Eigener REST-Server | fertig | `server/app/` (FastAPI), 464 Tests grün |
| 5 | DB-Anbindung (Postgres) | fertig | `server/app/database.py`, `server/migrations/`, Compose-Dienst `db` |
| 5 | Workbox für REST-GET | fertig | `custom-sw.js`: `NetworkFirst` für `/api/tasks` (geprüft: offline `GET /api/tasks` → 200 aus dem Cache), `CacheFirst` für `/api/images/` |
| 5 | Zusatzsensor Multi-Touch | fertig | Zeichenfläche in `ScanPage.vue`: jeder Finger zeichnet eigenen Strich (Pointer Events), Zeichnung als PNG am Server, erkannt und gerechnet, im Heft mit Bild. Pinch-Zoom im Graph folgt |
| 20 | weitere Sensoren (Mikrofon, Lage, GPS, Bewegung) | offen | M4 |
| 5 | Update-Funktionalität | fertig | `src/utils/appUpdate.js`, `register-sw.js`, Banner in `MainLayout.vue` |
| 5 | Offline-Status-Handling | fertig | `src/composables/useOnline.js`, Offline-Chip; ausgegraut mit Tooltip: Server-Befehle (Rechner, Befehls-Wähler, Scan), Foto/Erkennen im Scan, Sync/Abmelden |
| 5 | IndexedDB | fertig | `src/db/index.js` (Dexie): Tabellen `tasks` und `outbox` |
| 5–15 | Offline-CUD | teilweise | Warteschlange `outbox` in `notebook.js`: offline anlegen, ändern, löschen, Sync beim Wiederverbinden, „letzte Änderung gewinnt“ (geprüft). Fehlt: Benachrichtigung nach Sync |
| 5 | LocalStorage als Zwischenspeicher | teilweise | Befehlskatalog offline aus LocalStorage (`commands.js`); Offline-Delete-Vormerkung folgt in M4 |
| 5 | Outputs (Vibration mit Bedeutung) | teilweise | `src/utils/feedback.js`: gelöst, Syntaxfehler, keine Lösung im Einsatz; „Sync fertig“ folgt mit der Notification |
| 10 | Karte | offen | M4 |
| 5 | Background Local Notification | offen | M4 |

## Summe

- **Sicher fertig:** MUST 65 + Plus 45 (Upload, CRUD, REST, DB, Workbox-GET, Multi-Touch, Update, Offline-Status, IndexedDB) = **110**
- **Teilweise, bald fertig:** Offline-CUD 5–15, LocalStorage 5, Vibration 5
- **Geplant:** 180

## Abgaben (eigene Punkte der Zwischenabgaben)

| Punkte | Abgabe | Status | Wo |
| ---: | --- | --- | --- |
| 20 | 4 Screenshots: Hochformat, Hochformat mit offenem Menü, Querformat, Impressum | Code fertig | Startseite zeigt 5 Heft-Einträge (`src/pages/CalculatorPage.vue`), Logo in Kopfzeile und im offenen Menü (`src/layouts/MainLayout.vue`), Impressum (`src/pages/ImprintPage.vue`) schreibt „PocketCAS erstellt von Talha Yigit“ in die Konsole, `src-pwa/register-sw.js` meldet „Service Worker aktiv … Workbox-Precache … mit N Dateien“ |
| 10 | GitHub-Repository mit Einladung (thomaspsik, richardw16) | offen (macht Talha) | – |
