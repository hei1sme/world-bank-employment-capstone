# World Bank Employment Outlook

A Docker-ready AI workflow capstone that predicts the next annual employment-to-population ratio for a country or a population-weighted all-country estimate.

## Project Title

**World Bank Employment Prediction API**

## Quick Start

```powershell
uv venv .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
python scripts/run_ingestion.py
python scripts/train_models.py
python scripts/run_eda.py
python scripts/run_tests.py
.venv/Scripts/python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs` for interactive API documentation.

## API Examples

- Country: `GET /predict?country=USA`
- All countries: `GET /predict`
- Health: `GET /health`
- Metrics: `GET /metrics`

## Docker

```powershell
docker build -t world-bank-employment-outlook .
docker run --rm -p 8000:8000 world-bank-employment-outlook
```

## Evidence and Testing

- `tests/test_api.py`: API behavior and validation
- `tests/test_model.py`: model and time-ordered split behavior
- `tests/test_logging.py`: structured log output
- `tests/test_ingestion.py`: external payload validation
- `artifacts/eda_trends.png`: EDA trend visualization
- `artifacts/eda_coverage.png`: EDA coverage visualization
- `artifacts/model_vs_baseline.png`: model comparison visualization
- `artifacts/model_comparison.csv`: MAE comparison table

Tests use temporary files and never read or write production models/log paths.

## Data

The ingestion script retrieves the World Bank indicators:

- `SL.EMP.TOTL.SP.ZS`: employment-to-population ratio, ages 15+, total
- `SP.POP.TOTL`: population, total

Live responses are normalized and merged by country code and year. The API also has a deterministic demo fallback so the Docker image is runnable before a live ingest.

## Monitoring

`/metrics` exposes Prometheus-format prediction counts and latency histograms. Structured API logs are JSON objects containing event, country, year, and predicted value fields.

## Public Submission

Create a public GitHub repository and push this workspace before submitting:

```powershell
git init
git add .
git commit -m "feat: add World Bank employment prediction capstone"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/world-bank-employment-capstone.git
git push -u origin main
```

Submit the public repository URL in the Coursera **URL** field.
