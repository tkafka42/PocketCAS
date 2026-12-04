# PocketCAS

Ein Computer-Algebra-System für die Hosentasche – als Progressive Web App mit Quasar.
Rechnungen eintippen, fotografieren oder auf den Bildschirm schreiben, lösen und im Heft sammeln.

Schulprojekt „Eigene PWA“ · Talha Yigit

## Stand: Abgabe 1 (Skeleton + Design)

- Quasar (Vue 3, Vite) im PWA-Modus mit eigenem Service Worker (Workbox, `InjectManifest`)
- Layout mit Navigation: Burger-Menü im Hochformat, Icon-Leiste ab 600 px, volle Navigation ab 1024 px
- Seiten: Rechner, Scannen, Heft, Messen, Einstellungen
- Rechner mit Tastenfeld, numerische Berechnung offline mit math.js
- Heft als Pinia-Store mit Testdaten (anlegen, anzeigen, bearbeiten, löschen), gespeichert im LocalStorage
- Eigenes Logo (`design/logo.svg`) und Farbschema (Tafelblau + Orange)
- Dark Mode und Vibration als Einstellungen

## Entwicklung

```bash
npm install
npm run dev      # Entwicklungsserver im PWA-Modus
npm run build    # Produktions-Build nach dist/pwa
```

Den Build lokal testen (Service Worker braucht `localhost` oder HTTPS):

```bash
npx http-server dist/pwa -p 4173
```

## Projektstruktur

| Ordner / Datei | Inhalt |
| --- | --- |
| `design/` | Logo als SVG-Arbeitsdatei (normal, maskable, monochrom) |
| `public/icons/` | aus dem SVG erzeugte Icons in allen Größen |
| `src-pwa/manifest.json` | Web-App-Manifest (Name, Farben, Icons) |
| `src-pwa/sw/custom-sw.js` | Service Worker mit Workbox-Precaching |
| `src/css/quasar.variables.scss` | Farbschema |
| `src/layouts/MainLayout.vue` | Kopfzeile und responsive Navigation |
| `src/pages/` | Seiten der App |
| `src/components/CalculatorKeypad.vue` | Tastenfeld |
| `src/stores/notebook.js` | Pinia-Store für das Heft |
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

- Abgabe 2: Responsive-Feinschliff, Workbox-Caching erweitern, Update-Hinweis
- Abgabe 3: FastAPI-Server mit Pix2Text und SymPy, Postgres, Foto-Upload, IndexedDB
- Abgabe 4: Sensoren (Zeichenfläche, Sprache, Winkel, GPS + Karte, Messreihe), Offline-CUD, E2E-Tests

Das Logo verwendet die Kursiv-Form des Buchstabens „x“ aus der Schrift Liberation Serif (SIL Open Font License).
