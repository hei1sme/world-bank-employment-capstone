from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.models import (
    LastValueBaseline,
    LinearTrendModel,
    RidgeTrendModel,
    mean_absolute_error,
    time_ordered_split,
)

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
DATA_PATH = ROOT / "data" / "processed" / "employment_population.csv"


def demo_data() -> pd.DataFrame:
    records = []
    values = {
        "USA": (58.4, 0.25),
        "IND": (49.8, 0.18),
        "BRA": (55.7, 0.20),
    }
    populations = {"USA": 333287557, "IND": 1417173173, "BRA": 215313498}
    names = {"USA": "United States", "IND": "India", "BRA": "Brazil"}
    for code, (base, slope) in values.items():
        for year in range(2018, 2023):
            records.append({
                "country_code": code,
                "country": names[code],
                "year": year,
                "employment_ratio": round(base + slope * (year - 2018), 2),
                "population": populations[code],
            })
    return pd.DataFrame(records)


def main() -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(DATA_PATH) if DATA_PATH.exists() else demo_data()

    model_classes = {
        "last_value_baseline": LastValueBaseline,
        "linear_trend": LinearTrendModel,
        "ridge_trend": RidgeTrendModel,
    }
    rows = []

    for country_code, country_data in data.groupby("country_code"):
        country_data = country_data.sort_values("year")
        years = country_data["year"].to_numpy(dtype=float)
        values = country_data["employment_ratio"].to_numpy(dtype=float)
        if len(years) < 4:
            continue
        train_x, test_x, train_y, test_y = time_ordered_split(years, values, test_size=0.2)

        for model_name, model_class in model_classes.items():
            model = model_class() if model_name != "ridge_trend" else model_class(alpha=1.0)
            model.fit(train_x, train_y)
            prediction = model.predict(test_x)
            if np.isscalar(prediction):
                prediction = np.repeat(prediction, len(test_x))
            rows.append({
                "country_code": country_code,
                "model": model_name,
                "mae": mean_absolute_error(test_y, np.asarray(prediction)),
            })

    comparison = pd.DataFrame(rows)
    if comparison.empty:
        raise RuntimeError("No country had enough observations for comparison")

    summary = comparison.groupby("model", as_index=False)["mae"].mean().sort_values("mae")
    summary.to_csv(ARTIFACTS / "model_comparison.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(summary["model"], summary["mae"], color=["#7a9e7e", "#3f6c8e", "#d49a3a"][:len(summary)])
    ax.set_title("Model Mean Absolute Error by Family")
    ax.set_ylabel("MAE (percentage points)")
    ax.set_xlabel("Model")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / "model_vs_baseline.png", dpi=150)
    plt.close(fig)

    print(summary.to_string(index=False))
    print(f"Saved comparison to {ARTIFACTS / 'model_comparison.csv'}")


if __name__ == "__main__":
    main()
