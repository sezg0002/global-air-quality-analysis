"""
Data cleaning and normalization module for the Global Air Quality Analysis pipeline.

This module handles raw OpenAQ API responses, cleans them, extracts pollutant names,
and exports the results into both CSV and Excel formats (UTF-8 with formatting).
"""

import pandas as pd
import math
import requests
from openpyxl import Workbook
from src.config import OPENAQ_API_KEY, OPENAQ_BASE_URL


def get_parameter_from_sensor(sensor_id: int) -> tuple[str, str | None]:
    """
    Retrieve the parameter name and unit associated with a given sensor ID.
    If unavailable, returns ("UNKNOWN", None).
    """
    try:
        headers = {"X-API-Key": OPENAQ_API_KEY}
        url = f"{OPENAQ_BASE_URL}/sensors/{sensor_id}"
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return "UNKNOWN", None

        result = response.json().get("results", [{}])[0]
        param = result.get("parameter", {})
        name = param.get("displayName") or param.get("name") or "UNKNOWN"
        unit = param.get("units")
        return name.upper(), unit
    except Exception:
        return "UNKNOWN", None


def export_to_excel(df: pd.DataFrame, path: str = "data/processed/air_quality_processed.xlsx") -> None:
    """
    Export a DataFrame to a well-formatted Excel file (UTF-8).
    Columns are auto-sized and headers are bolded.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "AirQuality"

    # Write headers
    ws.append(list(df.columns))

    # Write rows
    for row in df.itertuples(index=False):
        ws.append(row)

    # Auto column width
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

    # Bold header
    for cell in ws[1]:
        cell.font = cell.font.copy(bold=True)

    wb.save(path)
    print(f"[INFO] Excel file saved to: {path}")


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalize raw data retrieved from the OpenAQ v3 API.

    - Handles both legacy `/latest` and newer `/sensors/{id}/measurements` formats.
    - Fills missing pollutant information using sensor metadata.
    - Adds city names, coordinates, and timestamp normalization.
    - Exports results to both CSV and Excel files.
    """
    if df.empty:
        print("[INFO] No data to clean.")
        return df

    # --- Step 1: Legacy format with 'measurements' list ---
    if "measurements" in df.columns:
        df = df.explode("measurements").reset_index(drop=True)

        def extract_field(m, key):
            if isinstance(m, dict):
                return m.get(key)
            return None

        def extract_param_name(m):
            if not isinstance(m, dict):
                return "UNKNOWN"
            param = m.get("parameter")
            if isinstance(param, dict):
                return param.get("displayName") or param.get("name") or "UNKNOWN"
            return str(param)

        df["parameter"] = df["measurements"].apply(extract_param_name)
        df["value"] = df["measurements"].apply(lambda m: extract_field(m, "value"))
        df["timestamp"] = df["measurements"].apply(lambda m: extract_field(m, "lastUpdated"))
        df["unit"] = df["measurements"].apply(lambda m: extract_field(m, "unit") or None)

    # --- Step 2: Modern format with /sensors/{id}/measurements ---
    elif "value" in df.columns and "sensorsId" in df.columns:
        params_cache = {}
        parameters, units = [], []
        print("[INFO] Fetching sensor metadata from OpenAQ ...")

        for sid in df["sensorsId"]:
            if sid in params_cache:
                pname, unit = params_cache[sid]
            else:
                pname, unit = get_parameter_from_sensor(sid)
                params_cache[sid] = (pname, unit)
            parameters.append(pname)
            units.append(unit)

        df["parameter"] = parameters
        df["unit"] = units

        if "datetime" in df.columns:
            df["timestamp"] = pd.to_datetime(df["datetime"], errors="coerce")
        elif "datetimeLast" in df.columns:
            df["timestamp"] = pd.to_datetime(df["datetimeLast"], errors="coerce")

    # --- Step 3: Basic cleanup ---
    if "value" in df.columns:
        df = df.dropna(subset=["value"])
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        df = df[df["value"] > 0]

    # Ensure parameter column exists
    if "parameter" not in df.columns:
        df["parameter"] = "UNKNOWN"

    # --- Handle coordinates ---
    if {"latitude", "longitude"}.issubset(df.columns):
        pass
    elif {"coordinates.latitude", "coordinates.longitude"}.issubset(df.columns):
        df["latitude"] = df["coordinates.latitude"]
        df["longitude"] = df["coordinates.longitude"]
    else:
        df["latitude"], df["longitude"] = math.nan, math.nan

    # --- Infer missing city ---
    if "city" not in df.columns:
        df["city"] = "Unknown"

    city_map = {
        (34, -118): "Los Angeles",
        (28, 77): "Delhi",
        (39, 116): "Beijing",
        (51, -0): "London",
        (35, 139): "Tokyo",
    }

    def infer_city(row):
        if row["city"] != "Unknown":
            return row["city"]
        for (lat, lon), name in city_map.items():
            if pd.notna(row["latitude"]) and pd.notna(row["longitude"]):
                if abs(row["latitude"] - lat) < 1 and abs(row["longitude"] - lon) < 1:
                    return name
        return "Unknown"

    df["city"] = df.apply(infer_city, axis=1)

    # --- Sort chronologically ---
    if "timestamp" in df.columns:
        df = df.sort_values("timestamp")

    # --- Export cleaned data ---
    csv_path = "data/processed/air_quality_processed.csv"
    excel_path = "data/processed/air_quality_processed.xlsx"

    # Universal CSV (comma separator, UTF-8 BOM)
    df.to_csv(csv_path, index=False, sep=",", encoding="utf-8-sig")
    print(f"[INFO] CSV file saved to: {csv_path}")

    # Excel export (auto formatting)
    export_to_excel(df, excel_path)

    print(f"[INFO] Dataset cleaned: {len(df)} rows, {df['parameter'].nunique()} parameters.")
    return df
