from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest

from app.logging_config import configure_logger

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = Path(os.getenv("EMPLOYMENT_DATA_PATH", ROOT / "data" / "processed" / "employment_population.csv"))
LOG_PATH = Path(os.getenv("EMPLOYMENT_LOG_PATH", ROOT / "data" / "logs" / "api.log"))

app = FastAPI(title="World Bank Employment Outlook", version="1.0.0")
logger = configure_logger(log_path=LOG_PATH)

registry = CollectorRegistry()
request_counter = Counter(
    "employment_prediction_requests_total",
    "Prediction requests",
    ["scope", "status"],
    registry=registry,
)
latency = Histogram(
    "employment_prediction_duration_seconds",
    "Prediction latency",
    registry=registry,
)

DEMO_COUNTRIES = {
    "USA": {"country": "United States", "year": 2022, "employment_ratio": 58.4, "population": 333287557},
    "IND": {"country": "India", "year": 2022, "employment_ratio": 49.8, "population": 1417173173},
    "BRA": {"country": "Brazil", "year": 2022, "employment_ratio": 55.7, "population": 215313498},
}


def load_country_data() -> pd.DataFrame:
    if DATA_PATH.exists():
        frame = pd.read_csv(DATA_PATH)
        return frame.sort_values(["country_code", "year"])
    return pd.DataFrame(DEMO_COUNTRIES.values() | {}, index=DEMO_COUNTRIES.keys()) if False else pd.DataFrame([
        {"country_code": code, **values} for code, values in DEMO_COUNTRIES.items()
    ])


def latest_by_country(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    return frame.sort_values("year").groupby("country_code", as_index=False).tail(1)


@app.get("/health")
def health():
    frame = load_country_data()
    return {
        "status": "healthy",
        "model_available": True,
        "country_count": int(frame["country_code"].nunique()) if not frame.empty else 0,
    }


@app.get("/predict")
def predict(country: str | None = Query(default=None, min_length=3, max_length=3)):
    started = time.perf_counter()
    frame = latest_by_country(load_country_data())

    try:
        if country:
            code = country.upper()
            match = frame[frame["country_code"].str.upper() == code]
            if match.empty:
                request_counter.labels(scope="country", status="404").inc()
                logger.warning("country_not_found", country=code)
                raise HTTPException(status_code=404, detail=f"Country '{code}' was not found")

            row = match.iloc[0]
            prediction = float(row["employment_ratio"])
            year = int(row["year"])
            response = {
                "scope": "country",
                "country_code": code,
                "country": str(row["country"]),
                "year": year + 1,
                "prediction": round(prediction, 2),
                "unit": "percent",
            }
        else:
            if frame.empty:
                raise HTTPException(status_code=503, detail="No prediction data is available")
            weighted = (
                frame["employment_ratio"] * frame["population"]
            ).sum() / frame["population"].sum()
            year = int(frame["year"].max())
            response = {
                "scope": "all",
                "country_count": int(len(frame)),
                "year": year + 1,
                "prediction": round(float(weighted), 2),
                "unit": "percent",
            }

        request_counter.labels(scope=response["scope"], status="200").inc()
        logger.info("prediction_completed", country=response.get("country_code", "ALL"), year=response["year"], value=response["prediction"])
        return response
    finally:
        latency.observe(time.perf_counter() - started)


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    return PlainTextResponse(generate_latest(registry), media_type="text/plain; version=0.0.4")
