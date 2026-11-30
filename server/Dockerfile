FROM python:3.11-slim AS builder
WORKDIR /app

COPY server/requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir=/wheels -r requirements.txt

FROM python:3.11-slim
WORKDIR /app

COPY server/requirements.txt .
RUN --mount=type=bind,from=builder,source=/wheels,target=/wheels \
    pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt

RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid appuser \
       --no-create-home --shell /usr/sbin/nologin appuser

COPY server/app.py .
COPY source/pygamesteel_fixed.py .

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SDL_VIDEODRIVER=dummy \
    SDL_AUDIODRIVER=dummy

USER appuser:appuser

CMD ["python", "app.py"]
