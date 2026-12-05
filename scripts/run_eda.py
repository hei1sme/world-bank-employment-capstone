from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "employment_population.csv"
ARTIFACTS = ROOT / "artifacts"


def demo_data() -> pd.DataFrame:
    records = []
    for code, base in {"USA": 58.4, "IND": 49.8, "BRA": 55.7}.items():
        for year in range(2018, 2023):
            records.append({"country_code": code, "year": year, "employment_ratio": base + 0.2 * (year - 2018)})
    return pd.DataFrame(records)


def main() -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(DATA_PATH) if DATA_PATH.exists() else demo_data()

    fig, ax = plt.subplots(figsize=(9, 5))
    for code, group in data.groupby("country_code"):
        ax.plot(group["year"], group["employment_ratio"], marker="o", label=code)
    ax.set_title("Employment-to-Population Ratio Trends")
    ax.set_xlabel("Year")
    ax.set_ylabel("Ratio (%)")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / "eda_trends.png", dpi=150)
    plt.close(fig)

    coverage = data.groupby("country_code").size().sort_values(ascending=False).head(20)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(coverage.index, coverage.values, color="#3f6c8e")
    ax.set_title("Observation Coverage by Country")
    ax.set_xlabel("Country")
    ax.set_ylabel("Available years")
    ax.tick_params(axis="x", labelrotation=45)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / "eda_coverage.png", dpi=150)
    plt.close(fig)

    print(f"Saved EDA charts to {ARTIFACTS}")


if __name__ == "__main__":
    main()
