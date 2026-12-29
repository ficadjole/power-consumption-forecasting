import io
import json
from datetime import datetime, timedelta
from typing import Any, Optional
import joblib
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from tensorflow.keras.models import load_model

from app.data.models import Forecast, ModelRun
from app.data.repositories import (
    ForecastRepository,
    LoadRepository,
    ModelRunRepository,
    WeatherRepository,
)
from app.services.feature_engineering import build_features, get_scale_cols
from app.services.preprocessing import WEATHER_COLUMNS


class ForecastService:
    def __init__(self, db: Session) -> None:
        self.load_repo = LoadRepository(db)
        self.weather_repo = WeatherRepository(db)
        self.model_run_repo = ModelRunRepository(db)
        self.forecast_repo = ForecastRepository(db)

    def generate_forecast(
        self,
        start: datetime,
        hours: int = 168,
        model_run_id: Optional[int] = None,
        use_best_model: bool = False,
        spike_threshold: Optional[float] = None,
    ) -> dict[str, Any]:

        #Choose model from database
        model_run = self._resolve_model_run(model_run_id, use_best_model)
        hyperparams = json.loads(model_run.hyperparams_json)
        feature_cols: list[str] = json.loads(model_run.feature_cols_json)
        seq_len = int(hyperparams.get("seq_len", 24))

        #Load artifacts from disk for model
        model = load_model(model_run.model_path)
        scaler_x = joblib.load(model_run.scaler_x_path)
        scaler_y = joblib.load(model_run.scaler_y_path)

        #Defining time windows for weather data and historical consumption
        end = start + timedelta(hours=hours - 1)
        weather_fetch_start = start - timedelta(hours=seq_len)
        load_fetch_start = weather_fetch_start - timedelta(hours=168)

        weather_rows = self.weather_repo.get_range(weather_fetch_start, end)
        load_rows = self.load_repo.get_range(load_fetch_start, end)

        if not weather_rows:
            raise ValueError(
                f"Nema meteoroloških podataka u bazi za opseg {weather_fetch_start} - {end}."
            )

        # Making uninterrupted hour tables (weather + load if available)
        merged_df = self._build_forecast_base_df(
            weather_rows=weather_rows,
            load_rows=load_rows,
            full_start=load_fetch_start,
            full_end=end,
        )

        #Feature engineering alignt with colums from training
        feat_df, _, condition_cols = build_features(
            merged_df,
            expected_feature_cols=feature_cols,
        )
        scale_cols = get_scale_cols(feature_cols, condition_cols)

        #Check that all target clocks are present and no NaNs in the input (eg missing lag_168)
        eval_df = feat_df.loc[weather_fetch_start:end].copy()
        if eval_df[feature_cols].isna().any().any():
            missing_cols = eval_df[feature_cols].columns[eval_df[feature_cols].isna().any()].tolist()
            raise ValueError(
                f"Nedostaju vrednosti za formiranje prognoze u kolonama: {missing_cols}. "
                f"Proveri da li u bazi postoje meteo podaci i potrošnja 7 dana unazad."
            )

        #Scailing only with tranform wihout fit!
        eval_df[scale_cols] = scaler_x.transform(eval_df[scale_cols])

        #Making sequence for hours needed
        X_all = eval_df[feature_cols].values
        timestamps = eval_df.index

        X_pred_list: list[np.ndarray] = []
        target_timestamps: list[pd.Timestamp] = []

        for i in range(seq_len, len(eval_df)):
            ts = timestamps[i]
            if ts < pd.Timestamp(start) or ts > pd.Timestamp(end):
                continue
            X_pred_list.append(X_all[i - seq_len : i])
            target_timestamps.append(ts)

        if not X_pred_list:
            raise ValueError("Nije formirana nijedna sekvenca za zadati opseg prognoze.")

        X_pred = np.array(X_pred_list, dtype=np.float32)

        #Prediction
        y_pred_scaled = model.predict(X_pred, verbose=0).ravel()
        y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1)).ravel()

        #Map of actual consumption if there is one
        actual_map = {r.timestamp: r.load_mean for r in load_rows}

        rows_to_save: list[dict[str, Any]] = []
        for ts, pred_val in zip(target_timestamps, y_pred):
            py_ts = ts.to_pydatetime()
            pred_float = float(pred_val)
            is_spike = 1 if (spike_threshold is not None and pred_float > spike_threshold) else 0
            rows_to_save.append({
                "model_run_id": model_run.id,
                "target_timestamp": py_ts,
                "predicted_load": pred_float,
                "actual_load": actual_map.get(py_ts),
                "is_spike": is_spike,
            })

        #Batch writing to the table forecasts
        saved_count = self.forecast_repo.upsert_many(rows_to_save)

        return {
            "model_run_id": model_run.id,
            "model_name": model_run.model_name,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "hours_forecasted": saved_count,
            "spike_count": sum(r["is_spike"] for r in rows_to_save),
        }

    #Read latest forecast for every hour based on range of dates
    def get_latest_forecasts(self, start: datetime, end: datetime) -> list[Forecast]:
        """Vraća poslednju izvršenu prognozu za svaki sat u zadatom opsegu."""
        return self.forecast_repo.get_latest_by_range(start, end)

    #Generate csv based on latest forecast by range
    def export_forecasts_csv(self, start: datetime, end: datetime) -> str:

        rows = self.forecast_repo.get_latest_by_range(start, end)
        df = pd.DataFrame([
            {
                "timestamp": r.target_timestamp.isoformat(),
                "predicted_load": round(r.predicted_load, 2),
                "actual_load": round(r.actual_load, 2) if r.actual_load is not None else "",
                "is_spike": r.is_spike,
                "model_run_id": r.model_run_id,
            }
            for r in rows
        ])
        buf = io.StringIO()
        df.to_csv(buf, index=False)
        return buf.getvalue()

    def _resolve_model_run(
        self,
        model_run_id: Optional[int],
        use_best_model: bool,
    ) -> ModelRun:
        if model_run_id is not None:
            run = self.model_run_repo.get_by_id(model_run_id)
            if run is None:
                raise ValueError(f"ModelRun sa id={model_run_id} ne postoji.")
            return run

        run = self.model_run_repo.get_best_by_mape() if use_best_model else self.model_run_repo.get_latest()
        if run is None:
            raise ValueError("Nema istreniranog modela u bazi. Prvo pokreni trening.")
        return run

    @staticmethod
    def _build_forecast_base_df(
        weather_rows: list,
        load_rows: list,
        full_start: datetime,
        full_end: datetime,
    ) -> pd.DataFrame:
        idx = pd.date_range(start=full_start, end=full_end, freq="1h")
        base = pd.DataFrame(index=idx)
        base.index.name = "timestamp"

        weather_df = pd.DataFrame([
            {
                "timestamp": r.timestamp,
                **{col: getattr(r, col) for col in WEATHER_COLUMNS},
            }
            for r in weather_rows
        ])
        weather_df["timestamp"] = pd.to_datetime(weather_df["timestamp"])
        weather_df = weather_df.drop_duplicates(subset=["timestamp"], keep="last").set_index("timestamp")

        if load_rows:
            load_df = pd.DataFrame([
                {"timestamp": r.timestamp, "Load": r.load_mean}
                for r in load_rows
            ])
            load_df["timestamp"] = pd.to_datetime(load_df["timestamp"])
            load_df = load_df.drop_duplicates(subset=["timestamp"], keep="last").set_index("timestamp")
            merged = base.join(load_df, how="left").join(weather_df, how="left")
        else:
            merged = base.join(weather_df, how="left")
            merged["Load"] = np.nan

        return merged