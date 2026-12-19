# AgriTwin-Irrigation

Système d'irrigation intelligente et jumeau numérique sahélien (FastAPI, PostGIS, ONNX Runtime, Mosquitto, React / TypeScript / Leaflet).

## Structure principale
- `backend/` : API FastAPI (`X-API-Key`), validation Pydantic v2, logique PostGIS/décision, tests Pytest (`T01`–`T07`).
- `ml_training/` : entraînement et export du modèle `modele_humidite.onnx`.
- `adapters/` : adaptateurs capteurs tiers (`generic_webhook.py`).
- `frontend/` : interface React + TypeScript + Vite + Leaflet, tests Vitest (`T08`–`T10`), `Dockerfile`.
- `data/exemple_parcelle_sindia.geojson` : parcelle de démonstration compatible QGIS/GeoJSON.
- `docker-compose.yml` : orchestration des services.

## Démarrage rapide
1. Copier `.env.example` vers `.env` et renseigner les secrets / clés.
2. Lancer la stack : `docker compose up --build`

## Tests
- Backend : `pytest` (depuis l'environnement virtuel backend).
- Frontend : `cd frontend && npm ci && npx vitest run`