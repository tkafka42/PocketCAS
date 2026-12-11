"""Trefferquote der Formelerkennung messen (Pix2Text + Vorverarbeitung + Übersetzung).

Läuft über alle Bilder mit einer Datei <name>.expected.txt daneben und zählt:
  exakt      – Ausdruck stimmt zeichengenau (ohne Leerzeichen und *)
  äquivalent – mathematisch gleich (SymPy), z. B. (x^2)/2 statt x^2/2
  falsch     – mit Rohausgabe zur Analyse

Aufruf:
  uv run python scripts/eval_ocr.py                    # echte Fotos (tests/ocr_samples/)
  uv run python scripts/eval_ocr.py --synthetic        # synthetische Bilder
  uv run python scripts/eval_ocr.py --compare          # mit und ohne Vorverarbeitung
"""

import argparse
import os
import sys
import time
from pathlib import Path

import sympy as sp

os.environ.setdefault("TQDM_DISABLE", "1")  # keine Fortschrittsbalken pro Bild

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cas.engine.core.session import Session, Settings  # noqa: E402
from ocr.pipeline import parse_latex  # noqa: E402
from ocr.preprocess import load_image, prepare_for_ocr  # noqa: E402
from ocr.recognizer import FormulaRecognizer  # noqa: E402

SAMPLES = Path(__file__).resolve().parents[1] / "tests" / "ocr_samples"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def plain(text: str) -> str:
    return text.replace(" ", "").replace("*", "").replace("·", "")


def _value(text: str):
    session = Session(settings=Settings(), input_provider=lambda prompt, is_string: None)
    return session.evaluate(text)


def _as_differences(value) -> list:
    """Gleichung a=b → a-b; System → Liste; Ausdruck → er selbst."""
    if isinstance(value, sp.And):
        return [d for arg in value.args for d in _as_differences(arg)]
    if isinstance(value, sp.Equality):
        return [value.lhs - value.rhs]
    return [value]


def equivalent(found: str, expected: str) -> bool:
    try:
        a, b = _as_differences(_value(found)), _as_differences(_value(expected))
    except Exception:  # noqa: BLE001 - nicht auswertbar heißt nicht äquivalent
        return False
    if len(a) != len(b):
        return False
    try:
        for left, right in zip(a, b, strict=True):
            if sp.simplify(left - right) != 0 and sp.simplify(left + right) != 0:
                return False
    except TypeError:  # z. B. true/false statt Gleichung
        return False
    return True


def samples(synthetic: bool) -> list[tuple[Path, str]]:
    folder = SAMPLES / "synthetic" if synthetic else SAMPLES
    found = []
    for path in sorted(folder.iterdir()):
        expected = path.with_name(path.stem + ".expected.txt")
        if path.suffix.lower() in IMAGE_SUFFIXES and expected.exists():
            found.append((path, expected.read_text(encoding="utf-8").strip()))
    return found


def run(recognizer: FormulaRecognizer, items, preprocess: bool) -> dict:
    stats = {"exact": 0, "equivalent": 0, "wrong": [], "seconds": 0.0}
    for path, expected in items:
        image, _ = load_image(path.read_bytes())
        prepared = prepare_for_ocr(image) if preprocess else image.convert("RGB")
        start = time.perf_counter()
        recognition = recognizer.recognize(prepared)
        stats["seconds"] += time.perf_counter() - start
        expression = parse_latex(recognition.latex, recognition.score).expression
        if plain(expression) == plain(expected):
            stats["exact"] += 1
        elif equivalent(expression, expected):
            stats["equivalent"] += 1
        else:
            stats["wrong"].append((path.name, expected, expression, recognition.latex, recognition.score))
    return stats


def report(label: str, stats: dict, total: int) -> None:
    hits = stats["exact"] + stats["equivalent"]
    print(f"\n## {label}\n")
    print("| Bilder | exakt | äquivalent | Treffer gesamt | falsch | Ø Zeit |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: |")
    print(
        f"| {total} | {stats['exact']} | {stats['equivalent']} | **{hits} ({hits / total:.0%})** "
        f"| {len(stats['wrong'])} | {stats['seconds'] / total:.2f} s |"
    )
    if stats["wrong"]:
        print("\n| Bild | erwartet | erkannt | Pix2Text roh | Score |")
        print("| --- | --- | --- | --- | ---: |")
        for name, expected, expression, latex, score in stats["wrong"]:
            cell = latex.replace("|", "\\|")
            print(f"| {name} | `{expected}` | `{expression}` | `{cell}` | {score} |")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--synthetic", action="store_true", help="synthetische statt echter Bilder")
    parser.add_argument("--compare", action="store_true", help="auch ohne Vorverarbeitung messen")
    args = parser.parse_args()

    items = samples(args.synthetic)
    if not items:
        sys.exit("Keine Testbilder mit .expected.txt gefunden.")
    recognizer = FormulaRecognizer()
    recognizer.start()
    if not recognizer.wait(600):
        sys.exit("Pix2Text konnte nicht geladen werden.")

    report("Mit Vorverarbeitung", run(recognizer, items, preprocess=True), len(items))
    if args.compare:
        report("Ohne Vorverarbeitung", run(recognizer, items, preprocess=False), len(items))


if __name__ == "__main__":
    main()
