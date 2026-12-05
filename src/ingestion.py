from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

import pandas as pd

EMPLOYMENT_INDICATOR = "SL.EMP.TOTL.SP.ZS"
POPULATION_INDICATOR = "SP.POP.TOTL"


def normalize_world_bank_payload(payload: object) -> pd.DataFrame:
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError("unexpected World Bank payload")

    records = []
    for item in payload[1]:
        value = item.get("value")
        code = item.get("countryiso3code")
        country = item.get("country", {}).get("value")
        try:
            year = int(item.get("date"))
        except (TypeError, ValueError):
            continue
        if value is None or not code or not country:
            continue
        records.append({"country_code": code, "country": country, "year": year, "value": float(value)})

    frame = pd.DataFrame(records, columns=["country_code", "country", "year", "value"])
    if not frame.empty:
        frame = frame.drop_duplicates(["country_code", "year"], keep="last").sort_values(["country_code", "year"])
    return frame.reset_index(drop=True)


def fetch_indicator(indicator: str, timeout: int = 30) -> pd.DataFrame:
    url = (
        f"https://api.worldbank.org/v2/country/all/indicator/{quote(indicator)}"
        "?format=json&per_page=20000"
    )
    with urlopen(url, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return normalize_world_bank_payload(payload)


def ingest_world_bank(output_dir: Path) -> pd.DataFrame:
    employment = fetch_indicator(EMPLOYMENT_INDICATOR).rename(columns={"value": "employment_ratio"})
    population = fetch_indicator(POPULATION_INDICATOR).rename(columns={"value": "population"})

    data = employment.merge(
        population[["country_code", "year", "population"]],
        on=["country_code", "year"],
        how="inner",
    ).sort_values(["country_code", "year"])

    output_dir.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_dir / "employment_population.csv", index=False)
    return data
