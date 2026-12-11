"""Bilder für die Erkennung aufbereiten und sicher speichern (Pillow + NumPy)."""

import io

import numpy as np
from PIL import Image, ImageFilter, ImageOps

MAX_SIDE_STORED = 2000  # gespeichertes Foto
MAX_SIDE_OCR = 1600  # Eingabe für die Erkennung
ALLOWED_FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


class ImageError(ValueError):
    """Datei ist kein gültiges Bild."""


def load_image(data: bytes) -> tuple[Image.Image, str]:
    """Öffnet ein hochgeladenes Bild, prüft das Format und dreht es laut EXIF richtig."""
    try:
        image = Image.open(io.BytesIO(data))
        image_format = image.format
        image.load()
    except (OSError, Image.DecompressionBombError, ValueError) as error:
        raise ImageError("Die Datei ist kein lesbares Bild.") from error
    if image_format not in ALLOWED_FORMATS:
        raise ImageError("Erlaubt sind nur JPEG, PNG und WebP.")
    return ImageOps.exif_transpose(image), image_format


def encode_for_storage(image: Image.Image, image_format: str) -> tuple[bytes, str]:
    """Verkleinert und speichert ohne EXIF-Daten (kein GPS-Ort im Foto). PNG bleibt PNG."""
    stored = image.copy()
    stored.thumbnail((MAX_SIDE_STORED, MAX_SIDE_STORED))
    buffer = io.BytesIO()
    if image_format == "PNG":
        stored.save(buffer, "PNG", optimize=True)
        return buffer.getvalue(), "png"
    stored.convert("RGB").save(buffer, "JPEG", quality=88)
    return buffer.getvalue(), "jpg"


def _flatten(image: Image.Image) -> Image.Image:
    """Transparente Zeichnungen auf Weiß legen."""
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        background = Image.new("RGBA", image.size, (255, 255, 255, 255))
        background.alpha_composite(image.convert("RGBA"))
        return background.convert("RGB")
    return image.convert("RGB")


def prepare_for_ocr(image: Image.Image) -> Image.Image:
    """Graustufen, Hintergrund ausgleichen (Schatten, Karolinien), auf die Schrift zuschneiden.

    Hintergrund ausgleichen: Bild durch eine stark weichgezeichnete Kopie teilen. Übrig bleiben
    dunkle, schmale Striche (Schrift), während Schatten und Papierfarbe verschwinden.
    """
    gray = ImageOps.grayscale(_flatten(image))
    gray.thumbnail((MAX_SIDE_OCR, MAX_SIDE_OCR))
    pixels = np.asarray(gray, dtype=np.float32)

    radius = max(8, min(gray.size) // 25)
    background = np.asarray(gray.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32)
    normalized = np.clip(pixels / np.maximum(background, 1) * 255, 0, 255)

    # Kontrast strecken: alles nahe am Papier wird weiß, Schrift bleibt dunkel
    ink = normalized < 170
    if ink.sum() < 20:
        return ImageOps.autocontrast(gray).convert("RGB")
    low = float(np.percentile(normalized[ink], 5))
    # Obergrenze nahe Weiß, damit dünne, helle Striche (z. B. das Grad-Zeichen) erhalten bleiben
    stretched = np.clip((normalized - low) / max(250 - low, 1) * 255, 0, 255)

    # Auf die Schrift zuschneiden: Zeilen/Spalten mit nennenswert Tinte, mit Rand
    rows = np.where(ink.mean(axis=1) > 0.002)[0]
    cols = np.where(ink.mean(axis=0) > 0.002)[0]
    result = Image.fromarray(stretched.astype(np.uint8))
    if rows.size and cols.size:
        top, bottom, left, right = rows[0], rows[-1], cols[0], cols[-1]
        margin = max(12, int(0.06 * max(bottom - top, right - left)))
        result = result.crop((
            max(0, left - margin), max(0, top - margin),
            min(result.width, right + margin + 1), min(result.height, bottom + margin + 1),
        ))
    return result.convert("RGB")
