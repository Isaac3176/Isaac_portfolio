# Built from the repo root (see railway.json): the API imports the engine.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/srv/api:/srv/engine
WORKDIR /srv

COPY api/requirements.txt api/requirements.txt
RUN pip install --no-cache-dir -r api/requirements.txt

COPY engine/handhistory engine/handhistory
COPY engine/hands engine/hands
COPY engine/policies engine/policies
COPY api/app api/app
COPY api/migrations api/migrations
COPY api/alembic.ini api/alembic.ini

WORKDIR /srv/api
RUN useradd --system app
USER app

# Migrate, then serve. Railway sets PORT.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
