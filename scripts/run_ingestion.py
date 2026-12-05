import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ingestion import ingest_world_bank


if __name__ == "__main__":
    output_dir = Path("data/processed")
    frame = ingest_world_bank(output_dir)
    print(f"Ingested {len(frame)} country-year records to {output_dir / 'employment_population.csv'}")
