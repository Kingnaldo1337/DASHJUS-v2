FROM node:24-slim AS frontend
WORKDIR /client
COPY web/package*.json ./
RUN --mount=type=secret,id=ca if [ -f /run/secrets/ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/ca; fi; npm ci --no-fund --no-audit
COPY web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DJ_CONTAINER=1
COPY backend/requirements.txt backend/requirements.lock ./
RUN --mount=type=secret,id=ca if [ -f /run/secrets/ca ]; then export PIP_CERT=/run/secrets/ca; fi; pip install --no-cache-dir -r requirements.txt -c requirements.lock
COPY --chown=10001:10001 backend/ .
COPY --from=frontend --chown=10001:10001 /client/dist ./public
USER 10001
CMD ["sh","-ec","alembic upgrade head && python seed.py && exec uvicorn container_app:app --no-access-log --host 0.0.0.0 --port 8080"]
