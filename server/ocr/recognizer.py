"""Formelerkennung mit Pix2Text (LatexOCR). Das Modell wird genau einmal geladen.

Das erste Laden dauert lange (Download beim allerersten Start, danach ca. 10–20 s).
Deshalb lädt es in einem eigenen Thread, während die API schon Anfragen beantwortet.
"""

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass

from PIL import Image

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Recognition:
    latex: str
    score: float | None


class FormulaRecognizer:
    def __init__(self, factory: Callable[[], object] | None = None):
        self._factory = factory or _load_pix2text
        self._model = None
        self._error: str | None = None
        self._ready = threading.Event()
        self._started = False
        self._start_lock = threading.Lock()
        # Ein Modell, ein Aufruf zur gleichen Zeit (die Modelle sind nicht threadsicher)
        self._run_lock = threading.Lock()

    @property
    def status(self) -> str:
        if self._error:
            return "error"
        if self._ready.is_set():
            return "ready"
        return "loading" if self._started else "off"

    def start(self) -> None:
        """Lädt das Modell im Hintergrund (mehrfacher Aufruf schadet nicht)."""
        with self._start_lock:
            if self._started:
                return
            self._started = True
        threading.Thread(target=self._load, name="ocr-loader", daemon=True).start()

    def _load(self) -> None:
        try:
            self._model = self._factory()
            logger.info("Pix2Text geladen")
        except Exception as error:  # noqa: BLE001 - Server soll ohne OCR weiterlaufen
            logger.exception("Pix2Text konnte nicht geladen werden")
            self._error = str(error)
        finally:
            self._ready.set()

    def wait(self, timeout: float) -> bool:
        return self._ready.wait(timeout) and self._model is not None

    def recognize(self, image: Image.Image) -> Recognition:
        if self._model is None:
            raise RuntimeError("Modell nicht geladen")
        with self._run_lock:
            output = self._model.recognize(image)
        if isinstance(output, dict):
            return Recognition(str(output.get("text", "")), _score(output.get("score")))
        return Recognition(str(output), None)


def _score(value: object) -> float | None:
    try:
        return round(float(value), 3)
    except (TypeError, ValueError):
        return None


def _load_pix2text() -> object:
    from pix2text import LatexOCR  # schwerer Import erst hier

    return LatexOCR()


_recognizer: FormulaRecognizer | None = None


def get_recognizer() -> FormulaRecognizer:
    global _recognizer
    if _recognizer is None:
        _recognizer = FormulaRecognizer()
    return _recognizer
