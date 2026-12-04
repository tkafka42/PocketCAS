# PocketCAS

Ein Computer-Algebra-System für die Hosentasche – als Progressive Web App mit Quasar.
Rechnungen eintippen, fotografieren oder auf den Bildschirm schreiben, lösen und im Heft sammeln.

Schulprojekt „Eigene PWA“ · Talha Yigit

## Was die App kann (Stand: Zwischenabgabe)

- **Rechner** mit Tastenfeld (Zahlen- und Funktionsebene). Online rechnet der eigene SymPy-Server exakt
  (Brüche, Wurzeln, π) und zusätzlich als Dezimalzahl, offline rechnet math.js numerisch.
- **Alle 303 Befehle** aus complex_calc, durchsuchbar im Befehls-Wähler („Mehr“). Die Befehle heißen
  wie am TI-Nspire CX CAS und haben dieselbe Syntax, z. B. `solve(x^2-4=0,x)`, `factor(x^2-5x+6)`,
  `d(x^3,x)`, `∫(x^2,x,0,1)`. Fehlt bei `solve`, `d` oder `∫` die Variable, ergänzt die App sie.
- **Heft** mit vollem CRUD: Jede Rechnung wird gespeichert, lässt sich suchen, nach Befehl und Quelle
  filtern, bearbeiten (wird neu gerechnet) und löschen. Lokal in IndexedDB (Dexie), am Server in Postgres.
  Änderungen laufen über eine Warteschlange, Konflikte löst „letzte Änderung gewinnt“.
- **PWA:** installierbar, offline nutzbar (Workbox-Precache, `NetworkFirst` für das Heft),
  Update-Hinweis „Neue Version verfügbar“, Offline-Anzeige, Server-Befehle offline ausgegraut mit Tooltip.
- **Vibration mit Bedeutung:** eigene Muster für gelöst, Syntaxfehler, keine Lösung und Sync.
- Dark Mode, responsive von 360 px Handy bis Desktop, Hoch- und Querformat.

## Starten mit Docker Compose

Voraussetzung: Docker mit Compose-Plugin.

```bash
cp .env.example .env      # Passwörter und SITE_ADDRESS eintragen
docker compose up -d --build
```

Danach läuft die App unter <http://localhost>. Anmelden mit `APP_PASSWORD` aus `.env`.

| Dienst | Inhalt |
| --- | --- |
| `web` | Caddy: liefert die PWA aus und leitet `/api` an den Server weiter |
| `api` | FastAPI mit SymPy-Rechenkern, führt beim Start die Alembic-Migrationen aus |
| `db` | Postgres 18 |

**HTTPS am Server:** In `.env` `SITE_ADDRESS=pocketcas.example.at` setzen, Ports 80 und 443 freigeben.
Caddy holt das Zertifikat automatisch. Kamera, Mikrofon, GPS und Bewegungssensoren laufen im Browser
nur über HTTPS (oder `localhost`).

## Entwicklung ohne Docker

```bash
# Server (Python 3.12 über uv, braucht ein laufendes Postgres)
cd server
cp ../.env.example .env   # DATABASE_URL auf die eigene Datenbank setzen
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --port 8000

# Frontend (zweites Terminal), /api wird an Port 8000 weitergeleitet
npm install
npm run dev
```

## Tests

```bash
cd server && TEST_DATABASE_URL=postgresql+psycopg://…/pocketcas_test uv run pytest
```

Die Tests leeren die Testdatenbank, daher immer eine eigene, leere Datenbank verwenden.

## Projektstruktur

| Ordner / Datei | Inhalt |
| --- | --- |
| `design/` | Logo als SVG-Arbeitsdatei (normal, maskable, monochrom) |
| `public/icons/` | aus dem SVG erzeugte Icons in allen Größen |
| `src-pwa/manifest.json` | Web-App-Manifest (Name, Farben, Icons) |
| `src-pwa/sw/custom-sw.js` | Service Worker: Precache, `NetworkFirst` für `/api/tasks`, Update erst nach Bestätigung |
| `src/api/client.js` | Zugriff auf die REST-API mit deutschen Fehlermeldungen |
| `src/db/index.js` | IndexedDB (Dexie): Heft und Warteschlange |
| `src/utils/cas.js` | Rechnen: online SymPy-Server, offline math.js |
| `src/components/CommandPicker.vue` | durchsuchbare Liste aller Befehle |
| `src/components/MathOutput.vue` | Formeldarstellung mit KaTeX |
| `server/` | FastAPI, SymPy-Rechenkern (`server/cas/`), Postgres über SQLAlchemy und Alembic |
| `compose.yaml`, `Dockerfile`, `Caddyfile` | Betrieb mit Docker Compose |
| `src/css/quasar.variables.scss` | Farbschema |
| `src/layouts/MainLayout.vue` | Kopfzeile und responsive Navigation |
| `src/pages/` | Seiten der App |
| `src/components/CalculatorKeypad.vue` | Tastenfeld |
| `src/stores/notebook.js` | Pinia-Store für das Heft: IndexedDB + Sync mit dem Server |
| `src/stores/commands.js` | Befehlskatalog vom Server, offline aus dem Zwischenspeicher |
| `src/stores/settings.js` | Pinia-Store für Einstellungen |
| `src/utils/calculator.js` | numerische Berechnung mit math.js |

## Icons neu erzeugen

Nach einer Änderung an `design/logo.svg` (benötigt `rsvg-convert` aus librsvg):

```bash
for s in 128 192 256 384 512; do rsvg-convert -w $s design/logo.svg -o public/icons/icon-${s}x${s}.png; done
rsvg-convert -w 512 design/logo-maskable.svg -o public/icons/icon-maskable-512x512.png
rsvg-convert -w 512 design/logo-monochrome.svg -o public/icons/icon-monochrome-512x512.png
for s in 16 32 96 128; do rsvg-convert -w $s design/logo.svg -o public/icons/favicon-${s}x${s}.png; done
for s in 120 152 167 180; do rsvg-convert -w $s design/logo-maskable.svg -o public/icons/apple-icon-${s}x${s}.png; done
```

## Nächste Schritte

- Kamera-Scan mit Pix2Text (`/api/recognize`), Foto-Upload
- Abgabe 4: Sensoren (Zeichenfläche, Sprache, Winkel, GPS + Karte, Messreihe), Offline-CUD mit Benachrichtigung, E2E-Tests

Das Logo verwendet die Kursiv-Form des Buchstabens „x“ aus der Schrift Liberation Serif (SIL Open Font License).
