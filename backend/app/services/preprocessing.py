from typing import Any

import numpy as np
import pandas as pd

WEATHER_COLUMNS = [
    "temp",
    "feelslike",
    "dew",
    "humidity",
    "precip",
    "precipprob",
    "preciptype",
    "snow",
    "snowdepth",
    "windgust",
    "windspeed",
    "winddir",
    "sealevelpressure",
    "cloudcover",
    "visibility",
    "solarradiation",
    "solarenergy",
    "uvindex",
    "severerisk",
    "conditions",
]

WEATHER_STRING_COLS = {"preciptype", "conditions"}


def clean_and_aggregate_load(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.copy()
    col_map = {c.strip().lower(): c for c in df.columns}

    ts_col = col_map.get("time stamp") or col_map.get("timestamp") or col_map.get("datetime")
    load_col = col_map.get("load") or col_map.get("consumption") or col_map.get("value")

    if ts_col is None or load_col is None:
        raise ValueError(
            f"CSV potrošnje mora sadržati kolone za vreme i potrošnju. Pronađeno: {list(df.columns)}"
        )

    out = pd.DataFrame({
        "timestamp": pd.to_datetime(df[ts_col], errors="coerce"),
        "load": pd.to_numeric(df[load_col], errors="coerce"),
    })

    out = out.dropna(subset=["timestamp"])
    out = out.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="last")

    out.loc[out["load"] < 0, "load"] = np.nan

    out = out.set_index("timestamp").resample("5min").mean()

    out["load"] = out["load"].interpolate(method="time", limit=6, limit_area="inside")

    hourly = out["load"].resample("1h").agg(
        load_mean="mean",
        load_max="max",
        load_std="std",
        valid_count="count",
    )

    invalid_mask = hourly["valid_count"] < 9
    hourly.loc[invalid_mask, ["load_mean", "load_max", "load_std"]] = np.nan
    hourly = hourly.drop(columns=["valid_count"])

    hourly["load_mean"] = hourly["load_mean"].interpolate(
        method="time", limit=3, limit_area="inside"
    )

    hourly = hourly.dropna(subset=["load_mean"]).reset_index()
    return hourly


def clean_weather(df_raw: pd.DataFrame) -> pd.DataFrame:

    df = df_raw.copy()
    col_map = {c.strip().lower(): c for c in df.columns}

    ts_col = col_map.get("datetime") or col_map.get("timestamp") or col_map.get("time stamp")
    if ts_col is None:
        raise ValueError(
            f"CSV vremenskih podataka mora sadržati kolonu 'datetime'. Pronađeno: {list(df.columns)}"
        )

    out = pd.DataFrame()
    out["timestamp"] = pd.to_datetime(df[ts_col], errors="coerce")

    for col in WEATHER_COLUMNS:
        src_col = col_map.get(col)
        if src_col is None:
            out[col] = None
        elif col in WEATHER_STRING_COLS:
            out[col] = df[src_col].astype("string").str.strip()
        else:
            out[col] = pd.to_numeric(df[src_col], errors="coerce")

    out = out.dropna(subset=["timestamp"])
    out = out.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="last")
    return out.reset_index(drop=True)


def df_to_records(df: pd.DataFrame, source_file: str) -> list[dict[str, Any]]:
    records = df.to_dict(orient="records")
    cleaned: list[dict[str, Any]] = []

    for row in records:
        new_row: dict[str, Any] = {}
        for k, v in row.items():
            if pd.isna(v):
                new_row[k] = None
            elif isinstance(v, pd.Timestamp):
                new_row[k] = v.to_pydatetime()
            else:
                new_row[k] = v
        new_row["source_file"] = source_file
        cleaned.append(new_row)

    return cleaned