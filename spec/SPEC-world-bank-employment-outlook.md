# Spec: World Bank Employment Outlook

## Objective

Build a Docker-ready API that predicts the next annual World Bank employment-to-population ratio (ages 15+, total) for a selected country or a population-weighted all-country estimate.

## Tech Stack

- Python 3.13
- FastAPI and Uvicorn
- scikit-learn, pandas, and NumPy
- pytest and FastAPI TestClient
- matplotlib for EDA and model comparison
- Docker
- Prometheus-format metrics

## Commands

- Setup: `python -m pip install -r requirements.txt`
- Ingest: `python scripts/run_ingestion.py`
- Train: `python scripts/train_models.py`
- Test: `python scripts/run_tests.py`
- Development API: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- Docker: `docker build -t world-bank-employment-outlook . && docker run --rm -p 8000:8000 world-bank-employment-outlook`

## API Contract

- `GET /health`: service status and model availability.
- `GET /predict?country=USA`: next-year prediction for one country.
- `GET /predict`: population-weighted all-country prediction.
- `GET /metrics`: Prometheus-format metrics.
- Unknown countries: `404`; invalid country input: `422`.

## Testing Strategy

- Unit tests for ingestion, model behavior, structured logging, and API behavior.
- Tests use temporary directories and fixtures, never production models or logs.
- `python scripts/run_tests.py` executes every test and exits nonzero on failure.

## Boundaries

- Always: validate external payloads, use time-ordered evaluation, isolate tests, keep secrets out of source control.
- Ask first: cloud provider, authentication, database migration, production-host architecture.
- Never: commit credentials or expose stack traces.

## Success Criteria

- API supports country-specific and all-country predictions.
- Multiple model configurations are compared with a baseline.
- EDA and model-comparison visualizations are saved.
- Logging, API, and model unit tests pass in isolated paths.
- Docker build starts successfully.
