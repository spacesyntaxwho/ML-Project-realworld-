FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pitwall/ pitwall/
COPY data/ data/
COPY reports/ reports/
RUN mkdir -p models && python -m pitwall.train
COPY --from=web /web/dist frontend/dist
USER 10001
EXPOSE 8000
CMD ["python","-m","uvicorn","pitwall.api:app","--host","0.0.0.0","--port","8000"]
