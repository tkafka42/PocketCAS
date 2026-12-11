"""Erzeugt synthetische Testbilder für die Formelerkennung (gedruckte Formeln, verschieden gestört).

Ersetzt keine echten Handschrift-Fotos: Die liegen unter tests/ocr_samples/ (Hauptordner).
Aufruf: uv run python scripts/make_synthetic_samples.py
"""

import io
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "tests" / "ocr_samples" / "synthetic"

# (Name, mathtext-Zeilen, erwarteter Ausdruck in PocketCAS-Syntax)
FORMULAS = [
    ("quadratic", [r"x^2-5x+6=0"], "x^2-5x+6=0"),
    ("linear", [r"20+x=2"], "20+x=2"),
    ("fraction_eq", [r"\frac{x}{2}+3=7"], "x/2+3=7"),
    ("sqrt_eq", [r"\sqrt{x+4}=3"], "√(x+4)=3"),
    ("cubic", [r"2x^3-4x"], "2x^3-4x"),
    ("binomial", [r"(x+1)^2"], "(x+1)^2"),
    ("fractions", [r"\frac{1}{3}+\frac{1}{4}"], "1/3+1/4"),
    ("both_sides", [r"3x-7=2x+5"], "3x-7=2x+5"),
    ("square", [r"x^2+2x+1"], "x^2+2x+1"),
    ("tree_height", [r"12\cdot\tan(38^\circ)+1.6"], "12*tan(38°)+1.6"),
    ("exponential", [r"e^{2x}=5"], "ℯ^(2x)=5"),
    ("sine", [r"\sin(x)=0.5"], "sin(x)=0.5"),
    ("condition", [r"f(1)=0"], "f(1)=0"),
    ("rational", [r"\frac{x^2-1}{x+1}"], "(x^2-1)/(x+1)"),
    ("integral", [r"\int_0^1 x^2\,dx"], "∫(x^2,x,0,1)"),
    ("cube_root", [r"\sqrt[3]{27}"], "root(27,3)"),
    ("system", [r"x+y=3", r"x-y=1"], "x+y=3 and x-y=1"),
]

STYLES = {
    "clean": {"font": "dejavusans", "grid": False, "angle": 0, "blur": 0, "ink": 20, "shadow": 0, "noise": 0},
    "grid": {"font": "cm", "grid": True, "angle": 3, "blur": 1.0, "ink": 35, "shadow": 0, "noise": 4},
    "pencil": {"font": "stix", "grid": True, "angle": -2, "blur": 1.4, "ink": 95, "shadow": 60, "noise": 9},
    # wie ein Handyfoto: kleine Formel auf einem großen Blatt, Schatten und Rauschen
    "photo": {"font": "cm", "grid": True, "angle": 1.5, "blur": 1.2, "ink": 45, "shadow": 70, "noise": 6,
              "sheet": (2400, 1800)},
}


def render_line(tex: str, font: str) -> Image.Image:
    plt.rcParams["mathtext.fontset"] = font
    figure = plt.figure(figsize=(0.01, 0.01))
    figure.text(0, 0, f"${tex}$", fontsize=44)
    buffer = io.BytesIO()
    figure.savefig(buffer, dpi=110, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(figure)
    return Image.open(buffer).convert("RGBA")


def paper(size: tuple[int, int], grid: bool) -> Image.Image:
    sheet = Image.new("RGB", size, (247, 245, 240))
    if grid:
        draw = ImageDraw.Draw(sheet)
        for x in range(0, size[0], 28):
            draw.line([(x, 0), (x, size[1])], fill=(196, 206, 222), width=1)
        for y in range(0, size[1], 28):
            draw.line([(0, y), (size[0], y)], fill=(196, 206, 222), width=1)
    return sheet


def compose(lines: list[str], style: dict, rng: random.Random) -> Image.Image:
    rendered = [render_line(line, style["font"]) for line in lines]
    width = max(img.width for img in rendered) + 160
    height = sum(img.height for img in rendered) + 30 * (len(rendered) - 1) + 140
    sheet_size = style.get("sheet", (width, height))
    sheet = paper(sheet_size, style["grid"])
    x0 = 80 if "sheet" not in style else rng.randint(200, sheet_size[0] - width - 200)
    y = 70 if "sheet" not in style else rng.randint(200, sheet_size[1] - height - 200)
    for img in rendered:
        alpha = img.getchannel("A")
        ink = Image.new("RGB", img.size, (style["ink"],) * 3)
        sheet.paste(ink, (x0, y), alpha)
        y += img.height + 30

    if style["shadow"]:  # Schatten von der Hand oder vom Handy
        gradient = np.linspace(0, style["shadow"], sheet.width)[None, :, None]
        sheet = Image.fromarray(np.clip(np.asarray(sheet, dtype=np.float32) - gradient, 0, 255).astype(np.uint8))
    if style["angle"]:
        sheet = sheet.rotate(style["angle"], expand=True, fillcolor=(247, 245, 240), resample=Image.BICUBIC)
    if style["blur"]:
        sheet = sheet.filter(ImageFilter.GaussianBlur(style["blur"]))
    if style["noise"]:
        noise = np.random.default_rng(rng.randint(0, 10**6)).normal(0, style["noise"], (sheet.height, sheet.width, 1))
        pixels = np.asarray(sheet, dtype=np.float32) + noise
        sheet = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
    return sheet


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    count = 0
    for name, lines, expected in FORMULAS:
        for style_name, style in STYLES.items():
            image = compose(lines, style, rng)
            if "sheet" in style:  # Fotos als JPEG, wie von der Kamera
                image.save(OUT / f"{name}-{style_name}.jpg", quality=85)
            else:
                image.save(OUT / f"{name}-{style_name}.png", optimize=True)
            (OUT / f"{name}-{style_name}.expected.txt").write_text(expected + "\n", encoding="utf-8")
            count += 1
    print(f"{count} Bilder in {OUT}")


if __name__ == "__main__":
    main()
