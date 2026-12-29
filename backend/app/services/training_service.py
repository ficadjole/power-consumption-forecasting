import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sqlalchemy.orm import Session
from tensorflow.keras import backend as K
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Dense, Dropout, Input, LSTM
from tensorflow.keras.models import Sequential
from tensorflow.keras.optimizers import Adam
from app.data.models import ModelRun
from app.data.repositories import LoadRepository, ModelRunRepository, WeatherRepository
from app.services.feature_engineering import (
    build_features,
    create_sequences,
    get_scale_cols,
    merge_and_reindex_hourly,
)
from app.services.ga_optimizer import GeneticHyperparamOptimizer

DEFAULT_HYPERPARAMS: dict[str, Any] = {
    "seq_len": 24,
    "num_layers": 2,
    "units": 64,
    "dropout": 0.2,
    "learning_rate": 1e-3,
    "batch_size": 64,
    "epochs": 50,
    "patience": 6,
    "max_missing_ratio": 0.30,
}

class TrainingService:
    def __init__(self, db: Session, artifacts_dir: str | Path = "artifacts") -> None:
        self.load_repo = LoadRepository(db)
        self.weather_repo = WeatherRepository(db)
        self.model_run_repo = ModelRunRepository(db)
        self.artifacts_dir = Path(artifacts_dir)
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)

    def train(
        self,
        model_name: str = "lstm_weather_lag168_ga",
        hyperparams: Optional[dict[str, Any]] = None,
        use_ga: Optional[bool] = None,
        val_days: int = 30,
        test_days: int = 30,
        ga_population_size: int = 6,
        ga_generations: int = 4,
    ) -> ModelRun:
        
        params = {**DEFAULT_HYPERPARAMS, **(hyperparams or {})}
        seq_len = int(params["seq_len"])
        max_missing_ratio = float(params["max_missing_ratio"])

        #Gettings data from data base
        load_rows = self.load_repo.get_all()
        weather_rows = self.weather_repo.get_all()
        merged_df = merge_and_reindex_hourly(load_rows, weather_rows)

        #Feature engineering using feature_engineering.py
        feat_df, long_gap_mask, condition_cols = build_features(
            merged_df,
            max_missing_ratio=max_missing_ratio,
        )
        feature_cols = [c for c in feat_df.columns if c != "Load"]
        scale_cols = get_scale_cols(feature_cols, condition_cols)

        valid_start_mask = feat_df["lag_168"].notna() & feat_df["Load"].notna()
        feat_df = feat_df.loc[valid_start_mask]
        long_gap_mask = long_gap_mask.reindex(feat_df.index, fill_value=False)

        #Hronologicaly divide to train, val and test
        #Test last 30 days
        #Validation 30 days before last 30
        #Train rest of the data

        end_ts = feat_df.index.max()
        test_start = end_ts - pd.Timedelta(days=test_days)
        val_start = test_start - pd.Timedelta(days=val_days)

        train_df = feat_df.loc[feat_df.index < val_start].copy()
        val_df = feat_df.loc[(feat_df.index >= val_start) & (feat_df.index < test_start)].copy()
        test_df = feat_df.loc[feat_df.index >= test_start].copy()

        if train_df.empty or val_df.empty or test_df.empty:
            raise ValueError(
                f"Nedovoljno podataka za podelu val_days={val_days}, test_days={test_days}."
            )

        #Data scailing - fit only on train data, transform on val and test
        scaler_x = StandardScaler()
        scaler_y = StandardScaler()

        train_df[scale_cols] = scaler_x.fit_transform(train_df[scale_cols])
        val_df[scale_cols] = scaler_x.transform(val_df[scale_cols])
        test_df[scale_cols] = scaler_x.transform(test_df[scale_cols])

        y_train = scaler_y.fit_transform(train_df[["Load"]]).ravel()
        y_val = scaler_y.transform(val_df[["Load"]]).ravel()
        y_test = scaler_y.transform(test_df[["Load"]]).ravel()

        #Creating a sequences avoiding holes that are > 48h
        tr_valid = (~long_gap_mask.reindex(train_df.index, fill_value=False)).values
        va_valid = (~long_gap_mask.reindex(val_df.index, fill_value=False)).values
        te_valid = (~long_gap_mask.reindex(test_df.index, fill_value=False)).values

        X_tr, y_tr, _ = create_sequences(train_df[feature_cols].values, y_train, seq_len, tr_valid)
        X_va, y_va, _ = create_sequences(val_df[feature_cols].values, y_val, seq_len, va_valid)
        X_te, y_te, _ = create_sequences(test_df[feature_cols].values, y_test, seq_len, te_valid)

        #Hyperparamteres picking using GA or user defined pramas

        should_run_ga = (hyperparams is None or len(hyperparams) == 0) if use_ga is None else use_ga

        best_params = params.copy()
        if should_run_ga:
            optimizer = GeneticHyperparamOptimizer(
                build_model_fn=self._build_model,
                population_size=ga_population_size,
                generations=ga_generations,
            )
            best_params, ga_val_loss = optimizer.optimize(X_tr, y_tr, X_va, y_va, params)
            best_params["ga_used"] = True
            best_params["ga_best_val_loss"] = ga_val_loss
        else:
            best_params["ga_used"] = False

        best_params["val_days"] = val_days
        best_params["test_days"] = test_days

        #Final training with best params
        K.clear_session()
        model = self._build_model(best_params, input_shape=(seq_len, X_tr.shape[2]))
        es = EarlyStopping(
            monitor="val_loss",
            patience=int(best_params["patience"]),
            restore_best_weights=True,
        )
        model.fit(
            X_tr,
            y_tr,
            validation_data=(X_va, y_va),
            epochs=int(best_params["epochs"]),
            batch_size=int(best_params["batch_size"]),
            callbacks=[es],
            verbose=1,
        )

        #Evaluation based on test data
        y_pred_scaled = model.predict(X_te, verbose=0).ravel()
        y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1)).ravel()
        y_true = scaler_y.inverse_transform(y_te.reshape(-1, 1)).ravel()

        mae = float(mean_absolute_error(y_true, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
        mape = float(np.mean(np.abs((y_true - y_pred) / np.maximum(np.abs(y_true), 1e-6))) * 100)

        #Storing artifacts in unanimous folder for this training
        run_tag = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        run_dir = self.artifacts_dir / f"{model_name}_{run_tag}"
        run_dir.mkdir(parents=True, exist_ok=True)

        model_path = run_dir / "model.keras"
        scaler_x_path = run_dir / "scaler_x.pkl"
        scaler_y_path = run_dir / "scaler_y.pkl"
        feature_cols_path = run_dir / "feature_cols.json"

        model.save(model_path)
        joblib.dump(scaler_x, scaler_x_path)
        joblib.dump(scaler_y, scaler_y_path)
        feature_cols_path.write_text(json.dumps(feature_cols, indent=2), encoding="utf-8")

        #Writing data about model to model_run table
        return self.model_run_repo.create(
            model_name=model_name,
            hyperparams=best_params,
            feature_cols=feature_cols,
            model_path=str(model_path),
            scaler_x_path=str(scaler_x_path),
            scaler_y_path=str(scaler_y_path),
            mae=mae,
            rmse=rmse,
            mape=mape,
            train_start=train_df.index.min().to_pydatetime(),
            train_end=train_df.index.max().to_pydatetime(),
        )

    @staticmethod
    def _build_model(params: dict[str, Any], input_shape: tuple[int, int]) -> Sequential:
        units = int(params["units"])
        dropout = float(params["dropout"])
        num_layers = int(params["num_layers"])

        model = Sequential([Input(shape=input_shape)])
        if num_layers <= 1:
            model.add(LSTM(units))
            model.add(Dropout(dropout))
        else:
            model.add(LSTM(units, return_sequences=True))
            model.add(Dropout(dropout))
            model.add(LSTM(max(16, units // 2)))
            model.add(Dropout(dropout))

        model.add(Dense(1))
        model.compile(
            optimizer=Adam(learning_rate=float(params["learning_rate"])),
            loss="mse",
        )
        return model