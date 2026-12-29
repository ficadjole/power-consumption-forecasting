from typing import Optional

import numpy as np
import pandas as pd

from app.services.preprocessing import WEATHER_COLUMNS

try:
    import holidays
    US_HOLIDAYS = holidays.US()
except ImportError:
    US_HOLIDAYS = set()

BASE_NO_SCALE_COLS = [
    "hour_sin", "hour_cos",
    "dow_sin", "dow_cos",
    "doy_sin", "doy_cos",
    "winddir_sin", "winddir_cos",
    "is_weekend",
    "is_holiday",
]


def merge_and_reindex_hourly(
    load_rows: list,
    weather_rows: list,
) -> pd.DataFrame:
    load_df = pd.DataFrame([
        {
            "timestamp": r.timestamp,
            "Load": r.load_mean,
        }
        for r in load_rows
    ])

    weather_df = pd.DataFrame([
        {
            "timestamp": r.timestamp,
            **{col: getattr(r, col) for col in WEATHER_COLUMNS},
        }
        for r in weather_rows
    ])

    if load_df.empty or weather_df.empty:
        raise ValueError("Nema dovoljno podataka u hourly_load ili hourly_weather za trening.")

    load_df["timestamp"] = pd.to_datetime(load_df["timestamp"])
    weather_df["timestamp"] = pd.to_datetime(weather_df["timestamp"])

    merged = (
        pd.merge(load_df, weather_df, on="timestamp", how="inner")
        .sort_values("timestamp")
        .drop_duplicates(subset=["timestamp"], keep="last")
        .set_index("timestamp")
        .asfreq("1h")  # Vraća prazne sate kao NaN da se ne izgubi vremenski kontekst
    )
    return merged


def _compute_long_gap_mask(series: pd.Series, max_gap_hours: int = 48) -> pd.Series:
    is_na = series.isna()
    groups = (~is_na).cumsum()
    gap_sizes = is_na.groupby(groups).transform("sum")
    return is_na & (gap_sizes > max_gap_hours)


def drop_sparse_columns(
    df: pd.DataFrame,
    max_missing_ratio: float = 0.30,
    protected_cols: tuple[str, ...] = ("Load",),
) -> tuple[pd.DataFrame, list[str]]:
    
    missing_ratio = df.isna().mean()
    cols_to_drop = [
        col
        for col, ratio in missing_ratio.items()
        if col not in protected_cols and ratio > max_missing_ratio
    ]
    return df.drop(columns=cols_to_drop), cols_to_drop


def build_features(
    df: pd.DataFrame,
    expected_feature_cols: Optional[list[str]] = None,
    max_missing_ratio: float = 0.30,
) -> tuple[pd.DataFrame, pd.Series, list[str]]:

    feat = df.copy()

    long_gap_mask = _compute_long_gap_mask(feat["Load"], max_gap_hours=48)

    feat["Load"] = feat["Load"].fillna(feat["Load"].shift(168))
    feat["Load"] = feat["Load"].fillna(feat["Load"].shift(24))

    #Dynamically drop columns with small amount of data only for training
    if expected_feature_cols is None:
        feat, dropped_cols = drop_sparse_columns(
            feat,
            max_missing_ratio=max_missing_ratio,
            protected_cols=("Load",),
        )
        if dropped_cols:
            print(f"Dinamički izbačene kolone (>{int(max_missing_ratio * 100)}% NaN): {dropped_cols}")

    #Fill in small gaps in data
    if "windgust" in feat.columns and "windspeed" in feat.columns:
        feat["windgust"] = feat["windgust"].fillna(feat["windspeed"])

    numeric_weather = feat.select_dtypes(include=[np.number]).columns.drop("Load", errors="ignore")
    feat[numeric_weather] = feat[numeric_weather].fillna(0.0)

    #Nonlinear effect of temperature (U)
    if "temp" in feat.columns:
        feat["heating_deg"] = np.maximum(0.0, 18.0 - feat["temp"])
        feat["cooling_deg"] = np.maximum(0.0, feat["temp"] - 22.0)

    #Transforms cyclic values ​​into sin and cos
    idx = feat.index
    feat["hour_sin"] = np.sin(2 * np.pi * idx.hour / 24.0)
    feat["hour_cos"] = np.cos(2 * np.pi * idx.hour / 24.0)
    feat["dow_sin"] = np.sin(2 * np.pi * idx.dayofweek / 7.0)
    feat["dow_cos"] = np.cos(2 * np.pi * idx.dayofweek / 7.0)
    feat["doy_sin"] = np.sin(2 * np.pi * idx.dayofyear / 365.25)
    feat["doy_cos"] = np.cos(2 * np.pi * idx.dayofyear / 365.25)

    if "winddir" in feat.columns:
        rad = np.deg2rad(feat["winddir"])
        feat["winddir_sin"] = np.sin(rad)
        feat["winddir_cos"] = np.cos(rad)
        feat = feat.drop(columns=["winddir"])

    feat["is_weekend"] = (idx.dayofweek >= 5).astype(float)
    feat["is_holiday"] = idx.normalize().isin(US_HOLIDAYS).astype(float) if US_HOLIDAYS else 0.0

    #dynamically does one-hot encoding for string columns
    categorical_cols = list(feat.select_dtypes(include=["object", "string", "category"]).columns)
    condition_cols: list[str] = []
    if categorical_cols:
        feat[categorical_cols] = feat[categorical_cols].fillna("Unknown").astype(str)
        for col in categorical_cols:
            feat[col] = feat[col].str.strip()
        dummies = pd.get_dummies(feat[categorical_cols], prefix=categorical_cols, dtype=float)
        condition_cols = list(dummies.columns)
        feat = pd.concat([feat.drop(columns=categorical_cols), dummies], axis=1)

    feat["lag_168"] = feat["Load"].shift(168)

    #For forecast use only colums from training
    if expected_feature_cols is not None:
        keep_target = ["Load"] if "Load" in feat.columns else []
        feat = feat.reindex(columns=keep_target + expected_feature_cols, fill_value=0.0)
        condition_cols = [
            c for c in expected_feature_cols
            if c.startswith(("conditions_", "preciptype_"))
        ]

    return feat, long_gap_mask, condition_cols


def get_scale_cols(feature_cols: list[str], condition_cols: list[str]) -> list[str]:
    no_scale = set(BASE_NO_SCALE_COLS + condition_cols)
    return [c for c in feature_cols if c not in no_scale]


def create_sequences(
    X: np.ndarray,
    y: np.ndarray,
    seq_len: int = 24,
    valid_mask: Optional[np.ndarray] = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    Xs, ys, pos = [], [], []
    for i in range(seq_len, len(X)):
        if valid_mask is not None and not valid_mask[i - seq_len : i + 1].all():
            continue
        window = X[i - seq_len : i]
        target = y[i]
        if np.isnan(window).any() or np.isnan(target):
            continue
        Xs.append(window)
        ys.append(target)
        pos.append(i)

    return (
        np.array(Xs, dtype=np.float32),
        np.array(ys, dtype=np.float32),
        np.array(pos, dtype=np.int64),
    )