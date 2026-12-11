"""Fotos und Zeichnungen unter uploads/. In der Datenbank steht nur der Dateiname."""

import time
import uuid
from pathlib import Path

from .config import Settings

EXTENSIONS = ("jpg", "png", "webp")
ORPHAN_HOURS = 24


def image_file(image_id: uuid.UUID, settings: Settings) -> Path | None:
    """Datei zu einer Bild-ID. Der Name entsteht nur aus der UUID, nie aus Nutzereingaben."""
    for extension in EXTENSIONS:
        path = settings.upload_dir / f"{image_id}.{extension}"
        if path.is_file():
            return path
    return None


def save_image(data: bytes, extension: str, settings: Settings) -> uuid.UUID:
    image_id = uuid.uuid4()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir / f"{image_id}.{extension}").write_bytes(data)
    return image_id


def image_id_of(image_path: str | None) -> uuid.UUID | None:
    if not image_path:
        return None
    try:
        return uuid.UUID(Path(image_path).stem)
    except ValueError:
        return None


def remove_orphans(referenced: set[str], settings: Settings) -> int:
    """Löscht Bilder, die nach einem Tag noch zu keiner Aufgabe gehören (Scan abgebrochen)."""
    if not settings.upload_dir.is_dir():
        return 0
    limit = time.time() - ORPHAN_HOURS * 3600
    removed = 0
    for path in settings.upload_dir.iterdir():
        if path.is_file() and path.name not in referenced and path.stat().st_mtime < limit:
            path.unlink(missing_ok=True)
            removed += 1
    return removed
