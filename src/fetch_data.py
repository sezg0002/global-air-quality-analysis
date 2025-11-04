"""
Data fetching module for the Global Air Quality Analysis pipeline.
Retrieves station, sensor, and measurement data from the OpenAQ API.
"""

import os
import time
import requests
import pandas as pd
from src.config import OPENAQ_API_KEY, OPENAQ_BASE_URL

MAX_RETRIES = 3
RETRY_DELAY = 3


def safe_request(url: str, headers: dict) -> requests.Response | None:
    """Perform a safe HTTP GET request with retry handling."""
    for attempt in range(MAX_RETRIES):
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response
        if response.status_code == 429:
            print("[WARN] Rate limit exceeded. Retrying...")
            time.sleep(RETRY_DELAY)
        elif response.status_code in (404, 422):
            print(f"[WARN] Invalid endpoint or parameters: {url}")
            break
        else:
            print(f"[WARN] HTTP {response.status_code} for {url}")
            break
    return None


def find_active_location(lat: float, lon: float, radius_m: int = 25000):
    """Find the nearest active monitoring station for given coordinates."""
    headers = {"X-API-Key": OPENAQ_API_KEY}
    url = (
        f"{OPENAQ_BASE_URL}/locations?"
        f"coordinates={lat},{lon}&radius={radius_m}&limit=5&has_geo=true&sort=desc"
    )

    resp = safe_request(url, headers)
    if not resp:
        return None

    results = resp.json().get("results", [])
    if not results:
        return None

    for loc in results:
        if loc.get("datetimeLast"):
            return loc.get("id"), loc.get("name")
    return None


def get_sensors_for_location(location_id: int):
    """Retrieve all sensors linked to a specific station."""
    headers = {"X-API-Key": OPENAQ_API_KEY}
    url = f"{OPENAQ_BASE_URL}/locations/{location_id}"
    resp = safe_request(url, headers)
    if not resp:
        return []
    results = resp.json().get("results", [])
    if not results:
        return []
    return results[0].get("sensors", [])


def get_measurements_for_sensor(sensor_id: int, limit: int = 1000) -> pd.DataFrame:
    """Fetch historical measurements for a given sensor."""
    headers = {"X-API-Key": OPENAQ_API_KEY}
    url = f"{OPENAQ_BASE_URL}/sensors/{sensor_id}/measurements?limit={limit}&sort=desc"
    resp = safe_request(url, headers)
    if not resp:
        return pd.DataFrame()
    data = resp.json().get("results", [])
    if not data:
        return pd.DataFrame()
    df = pd.json_normalize(data)
    df["sensorsId"] = sensor_id
    return df


def fetch_openaq_data(limit: int = 1000) -> pd.DataFrame:
    """Main entry point to collect air quality data from multiple global cities."""
    print("[START] Global Air Quality Data Pipeline...\n")

    cities = {
        "Los Angeles": (34.05, -118.25),
        "Delhi": (28.61, 77.23),
        "Beijing": (39.90, 116.40),
        "London": (51.50, -0.12),
        "Tokyo": (35.68, 139.69),
    }

    all_data = []

    for city, (lat, lon) in cities.items():
        print(f"[INFO] Searching active station near {city} ...")
        loc = find_active_location(lat, lon)
        if not loc:
            print(f"[WARN] No station found for {city}")
            continue

        location_id, location_name = loc
        print(f"[INFO] Station found: {location_name} (id={location_id})")

        sensors = get_sensors_for_location(location_id)
        if not sensors:
            print(f"[WARN] No sensors found for {city}")
            continue

        for sensor in sensors:
            sensor_id = sensor.get("id")
            param = sensor.get("parameter", {}).get("displayName") or sensor.get("parameter", {}).get("name")
            print(f"   └── [INFO] Sensor {param or 'Unknown'} (id={sensor_id})")

            df = get_measurements_for_sensor(sensor_id, limit)
            if not df.empty:
                df["city"] = city
                df["parameter"] = param
                all_data.append(df)
                print(f"       → {len(df)} records retrieved")
            else:
                print("       → No data for this sensor")

    if not all_data:
        print("[WARN] No data retrieved.")
        return pd.DataFrame()

    merged = pd.concat(all_data, ignore_index=True)
    os.makedirs("data/raw", exist_ok=True)
    merged.to_csv("data/raw/air_quality_raw.csv", index=False, sep=",", encoding="utf-8-sig")
    print(f"[INFO] Raw data saved to data/raw/air_quality_raw.csv ({len(merged)} rows).")
    return merged
