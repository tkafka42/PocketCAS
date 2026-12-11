# PocketCAS

![Quasar](https://img.shields.io/badge/Quasar-2-1976D2)
![Vue](https://img.shields.io/badge/Vue-3-42b883)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-SymPy-009688)
![PWA](https://img.shields.io/badge/PWA-offline%20ready-F28C28)
![License](https://img.shields.io/badge/license-GPL--3.0-green)

<img src="public/icons/icon-512x512.png" align="right" width="150" alt="PocketCAS logo">

A computer algebra system for your pocket. Type a calculation, take a photo of it or write it on the screen with your finger. PocketCAS recognises it, solves it symbolically and keeps everything in a notebook that also works offline.

It is a Progressive Web App, so it installs on any phone straight from the browser. The commands are the same as on the TI-Nspire™ CX CAS (`solve`, `factor`, `expand`, `d`, `∫`, …), with the same syntax, so you can practise for maths exams without the handheld.

<br clear="right">

> **Status: work in progress.** School project for the subject "Eigene PWA" at an Austrian HTL. Calculator, all CAS commands, camera scan, drawing pad, notebook with full CRUD, offline sync and the Docker setup are done. Speech input, the sensor modes (angle, GPS map, motion series), notifications and the end-to-end tests are next.

> **Disclaimer:** Not affiliated with, endorsed by or sponsored by Texas Instruments. TI-Nspire is a trademark of Texas Instruments Incorporated. Only the command names are the same; the app has its own name, logo and look.

## Table of Contents

- [Screenshots](#screenshots)
- [What it can do](#what-it-can-do)
- [How it works](#how-it-works)
- [Design decisions](#design-decisions)
  - [Recognition always ends in an editable field](#recognition-always-ends-in-an-editable-field)
  - [Preprocessing before Pix2Text](#preprocessing-before-pix2text)
  - [Reusing the complex_calc engine](#reusing-the-complex_calc-engine)
  - [Offline first](#offline-first)
  - [Look and feel](#look-and-feel)
- [Getting started](#getting-started)
- [Development](#development)
- [Tests](#tests)
- [Project structure](#project-structure)
- [Roadmap](#roadmap)
- [How I use AI in this project](#how-i-use-ai-in-this-project)
- [License](#license)

## Screenshots

| Calculator | Notebook | Scan |
|---|---|---|
| <img src="docs/images/calculator-portrait.png" width="240" alt="Calculator in portrait"> | <img src="docs/images/notebook-portrait.png" width="240" alt="Notebook with saved tasks"> | <img src="docs/images/scan-portrait.png" width="240" alt="Scan page with photo and drawing pad"> |

<img src="docs/images/calculator-landscape-dark.png" width="740" alt="Calculator in landscape, dark mode">

*In landscape the keypad moves to the left and the history to the right. Dark mode has its own palette.*

## What it can do

- **Calculator:** CAS-style keypad with a number layer and a function layer, both fully visible in portrait and landscape without scrolling. Online, the SymPy server returns exact results (fractions, roots, π) plus a decimal value. Offline, math.js calculates numerically.
- **All 303 commands from complex_calc:** searchable in the command picker ("Mehr"), for example `solve(x^2-4=0,x)`, `factor(x^2-5x+6)`, `d(x^3,x)`, `∫(x^2,x,0,1)` and systems like `solve(x+y=3 and x-y=1,{x,y})`. If the variable is missing, the app fills it in. Errors come back in plain German ("Klammer nicht geschlossen") instead of a stack trace. Full list: [`docs/FEATURES.md`](docs/FEATURES.md).
- **Camera scan:** photo → upload → Pix2Text → LaTeX → calculator syntax. Only the expression is on the paper; you pick the command in the app. Multi-line equation systems work too.
- **Drawing pad:** write with finger or stylus (multi-touch). The drawing goes through the same recognition as a photo.
- **Notebook:** every calculation is saved with its input source, photo, raw recognition, corrected expression, command and result. Create, read, edit (recalculates), delete, search and filter by command or source.
- **Offline:** installable, app shell precached, notebook readable offline. Changes made offline wait in a queue and sync when the connection is back. Features that need the server are greyed out with a tooltip that says why.
- **Update prompt:** when a new version is ready, a banner offers "Neu laden".
- **Vibration with meaning:** different patterns for solved, syntax error, no solution and sync finished. Can be turned off in the settings.
- **Responsive:** burger menu on phones, icon rail from 600 px, full navigation on desktop. Checked at 360×640, 390×844, 844×390, 820×1180 and 1366×800, light and dark.

The UI is in German, because that is the language I use at school.

## How it works

```
 phone / browser                                 server (Docker Compose)
┌──────────────────────────────┐        ┌────────────────────────────────────┐
│ Quasar PWA                   │        │ Caddy  (HTTPS, serves the PWA)     │
│  keypad · camera · drawing   │ /api   │   │                                │
│  Pinia stores                ├───────►│ FastAPI                            │
│  Dexie (IndexedDB) + outbox  │        │   ├─ SymPy engine (sandboxed)      │
│  math.js (offline)           │        │   ├─ Pix2Text  (loaded once)       │
│  Service Worker (Workbox)    │        │   └─ Postgres  (tasks) + uploads/  │
└──────────────────────────────┘        └────────────────────────────────────┘
```

1. A calculation starts on the keypad, as a photo or on the drawing pad.
2. Photos and drawings go to `POST /api/recognize`. The server cleans up the image, runs Pix2Text and turns the LaTeX into calculator syntax.
3. You check and correct the expression, pick a command and send it to `POST /api/evaluate`.
4. The result (LaTeX + decimal) is shown with KaTeX and saved in the notebook: first in IndexedDB, then through the outbox to `POST /api/tasks`.

| Method | Endpoint | What it does |
|---|---|---|
| `POST` | `/api/recognize` | upload an image → LaTeX, expression, suggested command |
| `POST` | `/api/evaluate` | expression + command → result as text, LaTeX and decimal |
| `GET` | `/api/commands` | catalogue of all commands |
| `GET` | `/api/tasks` | load the notebook |
| `POST` | `/api/tasks` | create a task (the client sends the UUID, so offline creation works) |
| `PUT` | `/api/tasks/{id}` | change a task, optionally recalculate it |
| `DELETE` | `/api/tasks/{id}` | delete a task and its image |
| `GET` | `/api/images/{id}` | serve a photo or drawing |

## Design decisions

### Recognition always ends in an editable field

Handwriting recognition is never 100 % right. So the recognised expression always lands in a text field first, and nothing is calculated before you have looked at it. If the model is unsure (low score, suspiciously long output), a warning appears above the field.

### Preprocessing before Pix2Text

Pix2Text is trained on clean, cropped formulas. A phone photo of a sheet of paper is neither. Before recognition the server converts the image to greyscale, removes uneven lighting (divides by a blurred background), stretches the contrast and crops to the ink.

I measured it on 68 test images (17 school formulas, each as clean print, on grid paper, in pencil and as a photo):

| | with preprocessing | without |
|---|---:|---:|
| hit rate | **99 %** | 78 % |
| time per image | 0.42 s | 3.7 s |

Without cropping, Pix2Text often got stuck repeating itself on the photo-like images. Details and the real handwriting test: [`docs/OCR_SPIKE.md`](docs/OCR_SPIKE.md).

No LLM is used anywhere: Pix2Text for recognition, SymPy and math.js for the maths.

### Reusing the complex_calc engine

[complex_calc](https://github.com/tkafka42/complex_calc) is my desktop CAS for Linux with handheld-style commands. Its engine is copied into `server/cas/engine/` instead of rewriting it, so PocketCAS gives the same answers. The server runs it in a separate worker process with CPU and memory limits, so a runaway calculation cannot freeze the API. Only the engine came over; the interface is completely new.

PyTorch (needed by Pix2Text) is pinned to the CPU-only build. That cut the Python environment from 6.6 GB to 2.2 GB, and the server has no GPU anyway.

### Offline first

The notebook lives in IndexedDB, so it opens instantly and works without a connection. Every change is written locally first and put into an outbox. When the server is reachable, the outbox is sent in order. On a conflict the newer change wins ("last change wins"). Deleted tasks keep a tombstone on the server, so they don't come back during sync.

The service worker precaches the app shell, uses `NetworkFirst` for `GET /api/tasks` (3 s timeout, then the cached copy) and `CacheFirst` for images. A new version only takes over after you confirm the update banner, so nothing reloads in the middle of a calculation.

### Look and feel

The mood is a quiet place to study: squared paper, chalkboard, pencil.

| | Colour | Use |
|---|---|---|
| Chalkboard blue | `#1E3A5F` | header, main buttons |
| Orange | `#F28C28` | results, Enter key, active navigation (always with dark text) |
| Paper white | `#F7F5F0` | background with a subtle 24 px grid |
| Ink | `#1B2430` | text |

Every text/background pair reaches WCAG AA (at least 4.5:1). Fonts: **Roboto** for the interface, **JetBrains Mono** for formulas and keys, **KaTeX** fonts for results. All of them are bundled with the app, so they also work offline. The logo is a trouser pocket with an italic *x* (the letter shape comes from Liberation Serif, SIL OFL 1.1, converted to a path); the editable SVG is in `design/`. The colour and font specification is in [`abgabe2/PocketCAS-Colors-and-Fonts.pdf`](abgabe2/PocketCAS-Colors-and-Fonts.pdf).

## Getting started

You need Docker with the Compose plugin.

```bash
git clone https://github.com/tkafka42/PocketCAS.git
cd PocketCAS
cp .env.example .env        # set the passwords and SITE_ADDRESS
docker compose up -d --build
```

Then open <http://localhost> and log in with `APP_PASSWORD` from `.env`.

| Service | What it does |
|---|---|
| `web` | Caddy: serves the PWA and forwards `/api` to the server |
| `api` | FastAPI with the SymPy engine and Pix2Text. Runs the Alembic migrations on start. The Pix2Text model (115 MB) is downloaded when the image is built |
| `db` | Postgres 18 |

**HTTPS on a server:** set `SITE_ADDRESS=pocketcas.example.com` in `.env` and open ports 80 and 443. Caddy gets the certificate automatically. Camera, microphone, GPS and motion sensors only work over HTTPS (or on `localhost`).

## Development

```bash
# server (Python 3.12 via uv, needs a running Postgres)
cd server
cp ../.env.example .env     # point DATABASE_URL to your database
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --port 8000

# frontend (second terminal), /api is proxied to port 8000
npm install
npm run dev
```

After changing `design/logo.svg`, regenerate the icons (needs `rsvg-convert` from librsvg):

```bash
for s in 128 192 256 384 512; do rsvg-convert -w $s design/logo.svg -o public/icons/icon-${s}x${s}.png; done
rsvg-convert -w 512 design/logo-maskable.svg -o public/icons/icon-maskable-512x512.png
rsvg-convert -w 512 design/logo-monochrome.svg -o public/icons/icon-monochrome-512x512.png
for s in 16 32 96 128; do rsvg-convert -w $s design/logo.svg -o public/icons/favicon-${s}x${s}.png; done
for s in 120 152 167 180; do rsvg-convert -w $s design/logo-maskable.svg -o public/icons/apple-icon-${s}x${s}.png; done
```

## Tests

```bash
cd server
TEST_DATABASE_URL=postgresql+psycopg://…/pocketcas_test uv run pytest   # 464 tests
```

The tests empty the test database, so always use a separate, empty one. They cover every CAS command with the examples from `docs/FEATURES.md`, the REST API, upload and recognition (with a fake model) and the LaTeX converter.

Measure the recognition hit rate (needs the real model, takes about a minute):

```bash
cd server
uv run python scripts/eval_ocr.py --compare             # your own photos in tests/ocr_samples/
uv run python scripts/eval_ocr.py --synthetic --compare # generated test images
```

## Project structure

| Path | What it does |
|---|---|
| `src/pages/` | pages: calculator, scan, notebook, measure, settings, imprint |
| `src/layouts/MainLayout.vue` | header, responsive navigation, offline chip, update banner |
| `src/components/CalculatorKeypad.vue` | keypad with number and function layer |
| `src/components/CommandPicker.vue` | searchable list of all commands |
| `src/components/MathOutput.vue` | formula output with KaTeX |
| `src/stores/notebook.js` | notebook store: IndexedDB, outbox and sync |
| `src/stores/commands.js` | command catalogue, cached for offline use |
| `src/db/index.js` | IndexedDB schema (Dexie) |
| `src/api/client.js` | REST client with German error messages |
| `src/utils/cas.js` | calculate: SymPy server online, math.js offline |
| `src/utils/images.js` | downscale photos, export the drawing as PNG |
| `src/css/quasar.variables.scss` | colour scheme |
| `src-pwa/sw/custom-sw.js` | service worker: precache, runtime caching, update on confirm |
| `src-pwa/manifest.json` | web app manifest |
| `server/app/` | FastAPI: routes, schemas, database models, auth |
| `server/cas/` | engine from complex_calc and the sandboxed worker |
| `server/ocr/` | preprocessing, Pix2Text, LaTeX → calculator syntax |
| `server/migrations/` | Alembic migrations |
| `design/` | logo as editable SVG (normal, maskable, monochrome) |
| `public/icons/` | icons in every size, generated from the SVG |
| `compose.yaml`, `Dockerfile`, `Caddyfile` | deployment |
| `docs/` | feature inventory, OCR measurements, points checklist |

## Roadmap

- [x] Layout, logo, colour scheme, dark mode
- [x] Responsive layouts for phone (portrait and landscape), tablet and desktop
- [x] Service worker with Workbox, update banner
- [x] Keypad calculator with math.js offline
- [x] FastAPI + Postgres + Docker Compose with Caddy
- [x] All 303 commands from complex_calc
- [x] Notebook with full CRUD, IndexedDB and offline queue
- [x] Camera scan and drawing pad with Pix2Text
- [ ] Measure the hit rate on real handwriting
- [ ] Speech input (Web Speech API)
- [ ] Angle meter (device orientation), e.g. tree height with `tan`
- [ ] GPS mode: corner points → distance and area, polygon on a Leaflet map
- [ ] Motion series with regression (linear, quadratic, sine) and plot
- [ ] Function plots with pinch zoom, zeros and extrema
- [ ] Notifications after offline sync and for finished scans
- [ ] End-to-end tests with Playwright

## How I use AI in this project

Full honesty: most of the code in this project was written by Claude Code (an AI coding assistant), following a detailed brief I wrote in [`CLAUDE.md`](CLAUDE.md). I set the requirements, the design direction and the priorities, tested the app and made every commit myself.

Things that are mine:
- the idea, the feature list and the design brief (colours, mood, logo concept)
- the CAS engine, which comes from my earlier project complex_calc (also built together with Claude, see its README)
- testing and deciding what goes into each commit

The rules I gave the AI: no LLM inside the app (recognition and maths run on Pix2Text, SymPy and math.js), say clearly when something doesn't work, and measure instead of guessing (see the OCR measurements and the screenshot checks).

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). The CAS engine in `server/cas/engine/` comes from complex_calc, which uses the same license.
