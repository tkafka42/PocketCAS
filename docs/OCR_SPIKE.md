# OCR-Spike: Pix2Text für PocketCAS

Stand: 04.12.2026. Gemessen mit `server/scripts/eval_ocr.py`, Modell Pix2Text 1.1.7 (`LatexOCR`), CPU.

> **Wichtig:** Alle Zahlen hier stammen von **synthetischen** Bildern (gedruckte Formeln, künstlich gestört).
> Die Trefferquote für echte Handschrift fehlt noch: Dafür braucht es die 15 Fotos unter
> `server/tests/ocr_samples/` (siehe unten). Handschrift wird schlechter abschneiden als Druckschrift.

## Aufbau

```
Foto / Zeichnung
  → load_image: Format prüfen (JPEG/PNG/WebP), EXIF-Drehung korrigieren
  → encode_for_storage: max. 2000 px, ohne EXIF (kein GPS-Ort) nach uploads/<uuid>.jpg|png
  → prepare_for_ocr: Graustufen, max. 1600 px, Hintergrund ausgleichen (Bild / weichgezeichnete Kopie),
    Kontrast strecken, auf die Schrift zuschneiden
  → Pix2Text LatexOCR → LaTeX + Score
  → parse_latex: Zeilen trennen, LaTeX → PocketCAS-Syntax, Befehl auf dem Papier erkennen, Warnungen
```

| Datei | Aufgabe |
| --- | --- |
| `server/ocr/preprocess.py` | Laden, Speichern, Vorverarbeitung |
| `server/ocr/recognizer.py` | Modell einmal laden (Hintergrund-Thread), threadsicher erkennen |
| `server/ocr/latex.py` | LaTeX → Ausdruck (`\frac`, `\sqrt[n]`, `\root…\of`, `\int`, `\lim`, `\log_b`, Systeme, …) |
| `server/ocr/pipeline.py` | Zusammenspiel, Befehl vorwählen, Warnungen |
| `server/app/api/recognize.py` | `POST /api/recognize`, `GET /api/images/{id}` |

## Testbilder (synthetisch)

`server/scripts/make_synthetic_samples.py` rendert 17 typische Schulaufgaben (Gleichungen, Brüche, Wurzeln,
Potenzen, Integral, Gleichungssystem, Steckbrief-Bedingung, Baumhöhe mit tan) in 4 Stilen:

| Stil | Beschreibung |
| --- | --- |
| `clean` | Druckschrift auf hellem Papier |
| `grid` | Karopapier, 3° schräg, leicht unscharf, Rauschen |
| `pencil` | blasse „Bleistift“-Schrift, Schatten, −2° schräg, unscharf, mehr Rauschen |
| `photo` | wie ein Handyfoto: kleine Formel auf 2400×1800-Blatt, Schatten, JPEG |

## Ergebnisse

### Verlauf

| Schritt | Bilder | Treffer mit Vorverarbeitung | ohne |
| --- | ---: | ---: | ---: |
| 1. erster Lauf (3 Stile) | 51 | 42 (82 %) | 45 (88 %) |
| 2. Übersetzer erweitert, Kontrast sanfter, Stil `photo` dazu | 68 | **67 (99 %)** | 53 (78 %) |

Ø Erkennungszeit: 0,42 s pro Bild mit Vorverarbeitung, 3,7 s ohne (bei großen Fotos rechnet das Modell
lange und erzeugt oft Endlosschleifen). Das Laden des Modells dauert beim allerersten Mal ca. 70 s
(Download, 115 MB), danach ca. 10–20 s.

### Erkenntnisse aus Lauf 1 → Änderungen

| Fehler | Ursache | Änderung |
| --- | --- | --- |
| `\root3 \of{2 7}` statt Wurzel | Pix2Text nutzt die alte TeX-Schreibweise | `\root n \of {x}` → `root(x,n)` |
| `lx+y=3 and …` | Leerzeichen in `\begin{array} {l}` | Spaltenangabe robust entfernen |
| `f({\bf1})` | alter Schriftschalter `\bf` | `\bf`, `\rm`, `\it` … ignorieren |
| `38^{\circ}` | Grad als Hochzahl | → `38°` |
| `\nu` statt `°` (Bleistift) | Kontrast-Streckung löschte das dünne Grad-Zeichen | Streckung bis 250 statt 235 |

Mit Vorverarbeitung war Lauf 1 schlechter als ohne (82 % zu 88 %), weil die Bilder schon eng zugeschnitten
waren und die Streckung zu hart war. Nach der Korrektur und mit realistischen Fotos (`photo`) dreht sich das
klar: **99 % zu 78 %**. Die Vorverarbeitung bleibt deshalb aktiv.

### Verbleibender Fehler (Lauf 2)

| Bild | erwartet | erkannt |
| --- | --- | --- |
| `tree_height-pencil.png` | `12*tan(38°)+1.6` | `12*tan(38ν)+1.6` (Grad-Zeichen als ν, Score 0,99) |

Der hohe Score zeigt: Auch sichere Erkennungen können falsch sein. Deshalb steht das Ergebnis in der App
**immer** in einem bearbeitbaren Feld, bevor gerechnet wird.

### Ohne Vorverarbeitung (Lauf 2, Auszug)

Bei allen 17 `photo`-Bildern versagt die Erkennung ohne Zuschneiden: Wiederholungsschleifen
(`4x^6+4x^6+…`), erfundene Zeilen, `\fbox{…}`. Scores dabei 0,5–0,9.

### Warnungen in der App

- Score < 0,85 → „Die Erkennung ist unsicher. Bitte den Ausdruck genau prüfen.“
  (richtige Erkennungen lagen bei ≥ 0,96, Fehlerkennungen meist bei 0,5–0,9)
- LaTeX länger als 300 Zeichen → gleiche Warnung (Wiederholungsschleife)
- nicht übersetzbares LaTeX → Rohtext bleibt im Feld, Warnung mit Grund

## LaTeX → SymPy

Der Übersetzer erzeugt keine SymPy-Objekte, sondern Text in der Syntax des Tastenfelds. Den parst der
Rechenkern wie jede getippte Eingabe, mit denselben Prüfungen und deutschen Fehlermeldungen.
`server/tests/test_ocr_latex.py` prüft 18 echte Rohausgaben und dass der Rechenkern das Ergebnis versteht.

## Offen: echte Handschrift

1. 15 Fotos nach `server/tests/ocr_samples/` legen (gemischt: Karo- und weißes Papier, Kuli und Bleistift,
   schräg fotografiert, einzelne Gleichungen, Gleichungssysteme, `f(1)=0`).
2. Zu jedem Foto `<name>.expected.txt` mit dem erwarteten Ausdruck in PocketCAS-Syntax, z. B. `x^2-5x+6=0`.
3. `cd server && uv run python scripts/eval_ocr.py --compare`
4. Ergebnis hier eintragen. Wenn die Quote unter ca. 70 % liegt: Binarisierung, Entzerren, dickerer Strich
   in der Zeichenfläche, Hinweis „einzeilig und deutlich schreiben“, erst danach andere Modelle.
