import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error
import os

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ML_DIR = os.path.dirname(SCRIPT_DIR)                          # Machine_Learning
FEATURE_FILE = os.path.join(ML_DIR, "Feature_Engineering", "Feature_Matrix.parquet")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "RF_Predictions.csv")

# Feature groups: baseline = market features only;
# anomaly = market + forecast-derived + Isolation Forest features
MARKET_FEATURES = ["ret_1d", "ret_5d", "ret_20d", "vol_20d",
                   "volume_z_20d", "range_20d", "sma50_dev"]
TARGET_COLUMN = "fwd_ret_5d"
TARGET_SCALE = 100  # Predict returns in percent (matches Aidan's convention)

# Limited hyperparameter grid - selected on validation, evaluated once on test
RF_GRID = [
    {"max_depth": None, "min_samples_leaf": 1},
    {"max_depth": None, "min_samples_leaf": 5},
    {"max_depth": 15, "min_samples_leaf": 1},
    {"max_depth": 15, "min_samples_leaf": 5},
]
N_ESTIMATORS = 300
RANDOM_STATE = 42


def load_data():
    """Load feature matrix and split into train/validation/test."""
    df = pd.read_parquet(FEATURE_FILE)
    feature_cols = [c for c in df.columns
                    if c not in ["Stock", "Date", "Split", "close_price", "Volume",
                                 "fwd_ret_5d", "fwd_ret_10d", "fwd_ret_20d"]]
    anomaly_cols = [c for c in feature_cols if c not in MARKET_FEATURES]

    df = df.dropna(subset=[TARGET_COLUMN]).copy()
    df["y"] = df[TARGET_COLUMN] * TARGET_SCALE

    splits = {s: df[df["Split"] == s] for s in ["train", "validation", "test"]}
    return splits, MARKET_FEATURES, anomaly_cols


def tune_rf(X_train, y_train, X_val, y_val):
    """
    Grid search over a small Random Forest parameter set using
    validation MAE. Returns the best parameter dictionary.
    """
    best_params, best_mae = None, np.inf
    for params in RF_GRID:
        model = RandomForestRegressor(n_estimators=N_ESTIMATORS,
                                      random_state=RANDOM_STATE, n_jobs=-1, **params)
        model.fit(X_train, y_train)
        pred = model.predict(X_val)
        mae = mean_absolute_error(y_val, pred)
        print(f"    max_depth={params['max_depth']}, "
              f"min_samples_leaf={params['min_samples_leaf']}: val MAE={mae:.4f}")
        if mae < best_mae:
            best_mae, best_params = mae, params
    return best_params, best_mae


def run_experiment(name, feature_cols, splits):
    """
    Run one experiment: tune on validation, retrain on
    train+validation, predict all splits.
    Returns a results dataframe with predictions per split.
    """
    print(f"\n{'=' * 60}\nEXPERIMENT: Random Forest ({name}) - {len(feature_cols)} features\n{'=' * 60}")

    X_train = splits["train"][feature_cols].values
    y_train = splits["train"]["y"].values
    X_val = splits["validation"][feature_cols].values
    y_val = splits["validation"]["y"].values

    # Hyperparameter tuning on validation
    print("Tuning on validation set:")
    best_params, best_mae = tune_rf(X_train, y_train, X_val, y_val)
    print(f"  -> Best: {best_params} (val MAE={best_mae:.4f})")

    # Retrain on train + validation for final test evaluation
    X_full = np.vstack([X_train, X_val])
    y_full = np.concatenate([y_train, y_val])
    final_model = RandomForestRegressor(n_estimators=N_ESTIMATORS,
                                        random_state=RANDOM_STATE, n_jobs=-1, **best_params)
    final_model.fit(X_full, y_full)

    # Predict every split with the final model
    results = []
    for split_name, split_df in splits.items():
        pred = final_model.predict(split_df[feature_cols].values)
        out = split_df[["Stock", "Date", "Split"]].copy()
        out["y_true"] = split_df["y"].values
        out["y_pred"] = pred
        results.append(out)
        mae = mean_absolute_error(out["y_true"], out["y_pred"])
        mse = mean_squared_error(out["y_true"], out["y_pred"])
        print(f"  {split_name}: MAE={mae:.4f}, MSE={mse:.4f}, n={len(out):,}")

    return pd.concat(results, ignore_index=True)


def main():
    """
    Main function: train Random Forest regressors with and without
    anomaly-based features under identical data, splits, and
    evaluation protocol.
    """
    print("=" * 80)
    print("RANDOM FOREST EXPERIMENTS: 5-DAY FORWARD RETURN PREDICTION")
    print("=" * 80)
    print(f"Feature file: {FEATURE_FILE}")
    print(f"Output: {OUTPUT_FILE}")

    splits, market_cols, anomaly_cols = load_data()
    baseline_cols = market_cols
    enhanced_cols = market_cols + anomaly_cols

    print(f"[OK] Train: {len(splits['train']):,} | "
          f"Validation: {len(splits['validation']):,} | "
          f"Test: {len(splits['test']):,} usable rows")
    print(f"[OK] Baseline features ({len(baseline_cols)}): {baseline_cols}")
    print(f"[OK] Anomaly features ({len(anomaly_cols)}): {anomaly_cols}")

    # Experiment 1: RF without anomaly features
    pred_base = run_experiment("WITHOUT anomaly features", baseline_cols, splits)
    pred_base = pred_base.rename(columns={"y_pred": "y_pred_baseline"})

    # Experiment 2: RF with anomaly features
    pred_enh = run_experiment("WITH anomaly features", enhanced_cols, splits)
    pred_enh = pred_enh[["Stock", "Date", "Split", "y_pred"]].rename(
        columns={"y_pred": "y_pred_anomaly"})

    # Combine predictions side by side
    merged = pred_base.merge(pred_enh, on=["Stock", "Date", "Split"], how="inner")
    merged.to_csv(OUTPUT_FILE, index=False)
    print(f"\n[OK] Saved predictions: {OUTPUT_FILE} ({len(merged):,} rows)")


if __name__ == "__main__":
    main()
