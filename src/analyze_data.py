# src/analyze_data.py
import pandas as pd
import matplotlib.pyplot as plt


def analyze_data(df: pd.DataFrame) -> pd.DataFrame | None:
    """
    Analyze and visualize air pollution trends.

    - Ensures numeric typing for the `value` column
    - Computes average values by (city, parameter)
    - Saves a Top-10 bar chart to docs/pollution_chart.png

    Returns
    -------
    pd.DataFrame | None
        Summary table with average values by city and parameter (descending by value),
        or None if input is empty/invalid.
    """
    if df.empty:
        print("[INFO] No data available for analysis.")
        return None

    # -- Ensure numeric typing for 'value' --
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    # -- Validate required columns --
    required = {"city", "parameter", "value"}
    if not required.issubset(df.columns):
        print("[WARN] Missing required columns for analysis.")
        print(f"Columns available: {list(df.columns)}")
        return None

    # -- Compute averages --
    summary = (
        df.groupby(["city", "parameter"], as_index=False)["value"]
        .mean()
        .sort_values(by="value", ascending=False)
    )

    print("\n[INFO] Average pollution levels by city and parameter:")
    print(summary.head(10))

    # -- Plot Top 10 --
    plt.figure(figsize=(8, 5))
    top = summary.head(10).copy()
    top_labels = top["city"] + " (" + top["parameter"] + ")"
    plt.barh(top_labels, top["value"], color="skyblue")
    plt.xlabel("Average Value")
    plt.title("Top 10 Pollution Levels (e.g., PM2.5, NO₂, O₃)")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    # -- Export chart --
    output_path = "docs/pollution_chart.png"
    plt.savefig(output_path, dpi=120)
    plt.close()
    print(f"[INFO] Chart saved to {output_path}")

    return summary
