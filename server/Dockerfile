FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_PROJECT_ENVIRONMENT=/opt/venv TQDM_DISABLE=1

# OpenCV (von Pix2Text) braucht libGL und GLib, auch ohne Bildschirm
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv

WORKDIR /srv/server
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Der Server läuft ohne Root-Rechte.
RUN useradd --system --create-home --uid 10001 pocketcas && mkdir -p uploads && chown pocketcas uploads
USER pocketcas

# Pix2Text-Modell schon beim Bauen laden, damit der erste Scan nicht minutenlang wartet
RUN /opt/venv/bin/python -c "from pix2text import LatexOCR; LatexOCR()"

COPY --chown=pocketcas alembic.ini ./
COPY --chown=pocketcas app ./app
COPY --chown=pocketcas cas ./cas
COPY --chown=pocketcas ocr ./ocr
COPY --chown=pocketcas migrations ./migrations

EXPOSE 8000
CMD ["sh", "-c", "/opt/venv/bin/alembic upgrade head && exec /opt/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers"]
