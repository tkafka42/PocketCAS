"""Foto oder Zeichnung hochladen, erkennen (Pix2Text) und Bilder ausliefern."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from ocr.pipeline import parse_latex
from ocr.preprocess import ImageError, encode_for_storage, load_image, prepare_for_ocr
from ocr.recognizer import FormulaRecognizer, get_recognizer

from ..auth import require_auth
from ..config import Settings, get_settings
from ..errors import AppError
from ..images import image_file, save_image
from ..schemas import RecognitionResponse

router = APIRouter(prefix="/api", tags=["recognize"], dependencies=[Depends(require_auth)])

AppSettings = Annotated[Settings, Depends(get_settings)]
Recognizer = Annotated[FormulaRecognizer, Depends(get_recognizer)]
_ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
_MODEL_WAIT_SECONDS = 30
_CHUNK = 1024 * 1024


async def _read_limited(file: UploadFile, max_bytes: int) -> bytes:
    data = bytearray()
    while chunk := await file.read(_CHUNK):
        data.extend(chunk)
        if len(data) > max_bytes:
            raise AppError(413, "FILE_TOO_LARGE", f"Das Bild ist zu groß. Erlaubt sind {max_bytes // _CHUNK} MB.")
    return bytes(data)


def _recognize(recognizer: FormulaRecognizer, image):
    return recognizer.recognize(prepare_for_ocr(image))


@router.post("/recognize", response_model=RecognitionResponse, status_code=status.HTTP_201_CREATED)
async def recognize(file: UploadFile, settings: AppSettings, recognizer: Recognizer) -> RecognitionResponse:
    if file.content_type not in _ALLOWED_TYPES:
        raise AppError(415, "UNSUPPORTED_TYPE", "Erlaubt sind nur Fotos als JPEG, PNG oder WebP.")
    data = await _read_limited(file, settings.max_upload_mb * _CHUNK)
    if not data:
        raise AppError(422, "INVALID_IMAGE", "Die Datei ist leer.")
    try:
        image, image_format = await run_in_threadpool(load_image, data)
    except ImageError as error:
        raise AppError(422, "INVALID_IMAGE", str(error)) from error

    recognizer.start()  # falls das Vorladen beim Start abgeschaltet war
    if not await run_in_threadpool(recognizer.wait, _MODEL_WAIT_SECONDS):
        code = "OCR_UNAVAILABLE" if recognizer.status == "error" else "OCR_LOADING"
        message = (
            "Die Handschrift-Erkennung ist am Server nicht verfügbar."
            if code == "OCR_UNAVAILABLE"
            else "Die Erkennung startet noch. Versuche es in einer Minute noch einmal."
        )
        raise AppError(503, code, message)

    stored, extension = await run_in_threadpool(encode_for_storage, image, image_format)
    image_id = save_image(stored, extension, settings)
    recognition = await run_in_threadpool(_recognize, recognizer, image)
    parsed = parse_latex(recognition.latex, recognition.score)
    return RecognitionResponse(
        image_id=image_id,
        raw_latex=recognition.latex,
        lines=parsed.lines,
        expression=parsed.expression,
        command=parsed.command,
        score=recognition.score,
        warnings=parsed.warnings,
    )


@router.get("/images/{image_id}", response_class=FileResponse)
def get_image(image_id: uuid.UUID, settings: AppSettings) -> FileResponse:
    path = image_file(image_id, settings)
    if path is None:
        raise AppError(404, "NOT_FOUND", "Dieses Bild gibt es nicht (mehr).")
    # Bilder ändern sich nie, nur gelöscht werden sie: lange cachen
    return FileResponse(path, headers={"Cache-Control": "private, max-age=31536000, immutable"})
