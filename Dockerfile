FROM node:24-bookworm-slim@sha256:0e0ff40c39bc087845bfb27465a0df4ea419520094bc35842ff83dd8cbe6f9b6 AS frontend
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/src
WORKDIR /app
COPY backend/requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock && groupadd -g 10001 ixtli && useradd -u 10001 -g ixtli -M ixtli && mkdir /data /lab && chown ixtli:ixtli /data /lab
COPY backend/src ./src
COPY --from=frontend /frontend/dist ./static
USER 10001:10001
EXPOSE 8080
CMD ["python","-m","uvicorn","ixtli.api:app","--host","0.0.0.0","--port","8080","--no-access-log"]

FROM runtime AS test
USER root
COPY backend/requirements-test.lock ./
RUN pip install --no-cache-dir -r requirements-test.lock
COPY tests ./tests
USER 10001:10001
CMD ["python","-m","pytest","-q","tests"]
