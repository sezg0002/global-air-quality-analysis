# src/main.py
import os
import sys
import pandas as pd
from src.utils import ensure_directories
from src.fetch_data import fetch_openaq_data
from src.transform_data import clean_dataset
from src.analyze_data import analyze_data


# Ensure UTF-8 stdout on Windows terminals
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main() -> None:
    """
    Orchestrate the end-to-end Global Air Quality pipeline:
    - Ensure folders exist
    - Fetch raw data from OpenAQ
    - Clean & normalize the dataset
    - Persist processed outputs
    - Run a quick analysis and generate a chart
    """
    print("[START] Global Air Quality Data Pipeline...\n")
    ensure_directories()

    try:
        # Live retrieval from the OpenAQ API
        raw_df = fetch_openaq_data(limit=1000)
    except RuntimeError as e:
        print(f"[WARN] {e}")
        print("[INFO] Loading sample data (demo mode)...")

        demo_path = "data/sample_air_quality.csv"
        if os.path.exists(demo_path):
            raw_df = pd.read_csv(demo_path)
        else:
            raise RuntimeError("No data available and no demo file found.")

    if raw_df is None or raw_df.empty:
        raise RuntimeError("No data retrieved, pipeline aborted.")

    # Cleaning & normalization
    clean_df = clean_dataset(raw_df)
    clean_df.to_csv("data/processed/air_quality_processed.csv", index=False)
    print("[INFO] Processed data saved to data/processed/air_quality_processed.csv")

    # Analysis & visualization
    analyze_data(clean_df)

    print("\n✅ Pipeline complete!")


if __name__ == "__main__":
    main()
