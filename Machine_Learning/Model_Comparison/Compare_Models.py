import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error, mean_absolute_error
import os

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ML_DIR = os.path.dirname(SCRIPT_DIR)                          # Machine_Learning
FEATURE_FILE = os.path.join(ML_DIR, "Feature_Engineering", "Feature_Matrix.parquet")
FORECAST_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "Data_Preparation", "Consolidated_Predictions.parquet")
SVM_FILE = os.path.join(ML_DIR, "SVM Model", "SVM_Predictions.csv")
RF_FILE = os.path.join(ML_DIR, "Random Forest Model", "RF_Predictions.csv")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "Model_Comparison_Results.csv")
EVAL_SET_FILE = os.path.join(SCRIPT_DIR, "Evaluation_Set.csv")
PLOT_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "docs", "model_performance.png")

PRICE_TYPE = "Close"
TS_MODELS = ["SARIMA", "AR", "Holt-Winters", "Prophet"]
FWD_HORIZON = 5
TARGET_COLUMN = "fwd_ret_5d"
TARGET_SCALE = 100  # Predictions are in percent; targets converted to match
ALWAYS_POSITIVE_PRED = 0.01  # Constant positive prediction for directional benchmark


def load_ml_predictions():
    """
    Load SVM and RF prediction files, rename prediction columns
    per model, and combine on Stock/Date/Split.
    """
    svm = pd.read_csv(SVM_FILE)
    svm["Date"] = pd.to_datetime(svm["Date"])
    svm = svm.rename(columns={
        "y_pred_baseline": "SVM_no_anomaly",
        "y_pred_anomaly": "SVM_with_anomaly",
    })[["Stock", "Date", "Split", "y_true", "SVM_no_anomaly", "SVM_with_anomaly"]]

    rf = pd.read_csv(RF_FILE)
    rf["Date"] = pd.to_datetime(rf["Date"])
    rf = rf.rename(columns={
        "y_pred_baseline": "RF_no_anomaly",
        "y_pred_anomaly": "RF_with_anomaly",
    })[["Stock", "Date", "Split", "y_true", "RF_no_anomaly", "RF_with_anomaly"]]

    return svm.merge(rf, on=["Stock", "Date", "Split"], how="inner",
                     suffixes=("_svm", "_rf"))


def verify_alignment(ml_pred, test):
    """
    Verify that all predictive models are evaluated on identical
    stock-date keys and identical targets.
    """
    # Unique keys, no duplicates
    assert not ml_pred.duplicated(["Stock", "Date", "Split"]).any(), \
        "Duplicate Stock/Date/Split keys in ML predictions"

    # Identical targets across model files
    assert np.allclose(ml_pred["y_true_svm"], ml_pred["y_true_rf"]), \
        "Target mismatch between SVM and RF prediction files"

    # Evaluation keys identical to test-set keys
    eval_keys = ml_pred[ml_pred["Split"] == "test"][["Stock", "Date"]]
    test_keys = test[["Stock", "Date"]]
    merged = eval_keys.merge(test_keys, on=["Stock", "Date"], how="outer",
                             indicator=True)
    counts = merged["_merge"].value_counts().to_dict()
    print(f"[OK] Key alignment: {counts}")
    assert counts.get("left_only", 0) == 0 and counts.get("right_only", 0) == 0, \
        "Evaluation keys do not match test set"

    # All prediction values finite
    pred_cols = [c for c in ml_pred.columns if "anomaly" in c]
    vals = ml_pred[pred_cols].to_numpy(dtype=float)
    n_bad = int((~np.isfinite(vals)).sum())
    print(f"[OK] Non-finite prediction cells: {n_bad}")
    assert n_bad == 0, "Non-finite values found in predictions"


def ts_predictions(matrix):
    """
    Build each time-series model's implied 5-day-ahead return forecast:
    Pred_M(Date + 5 trading days) / Actual_Close(Date) - 1.

    These are fixed-origin forecasts (made at the end of Aidan's
    training data), so they are stale but contain no lookahead
    information. Returns a dataframe keyed by (Stock, Date).
    """
    fc = pd.read_parquet(FORECAST_FILE)
    fc = fc[fc["Price_Type"] == PRICE_TYPE]

    # Forecast price at each date per model
    pred_pivot = fc.pivot_table(index=["Stock", "Date"], columns="Model",
                                values="Predicted", aggfunc="first")[TS_MODELS]
    pred_pivot = pred_pivot.sort_index()

    out_frames = []
    for stock in pred_pivot.index.get_level_values("Stock").unique():
        g = pred_pivot.loc[stock].sort_index()
        # Predicted price 5 trading days ahead on this stock's calendar
        future = g.shift(-FWD_HORIZON)
        # Actual close at the signal date from the feature matrix
        close_map = (matrix[matrix["Stock"] == stock]
                     .set_index("Date")["close_price"])
        actual = close_map.reindex(g.index)

        stock_out = pd.DataFrame({"Stock": stock, "Date": g.index})
        for m in TS_MODELS:
            stock_out[f"TS_{m}"] = ((future[m] / actual - 1)
                                    * TARGET_SCALE).values
        out_frames.append(stock_out)

    return pd.concat(out_frames, ignore_index=True)


def evaluate(y_true, y_pred, allow_directional=True):
    """
    Compute MSE, MAE, and directional accuracy for one prediction set.
    Directional accuracy is N/A when the predictor has no directional
    content (e.g., an all-zero prediction).
    """
    metrics = {
        "MSE": mean_squared_error(y_true, y_pred),
        "MAE": mean_absolute_error(y_true, y_pred),
    }
    if allow_directional and np.any(y_pred != 0):
        metrics["Directional_Accuracy"] = np.mean(
            np.sign(y_pred) == np.sign(y_true))
    else:
        metrics["Directional_Accuracy"] = np.nan
    return metrics


def plot_performance(results_df, path):
    """Bar chart of test-set MAE and directional accuracy per predictor."""
    df = results_df.copy()
    df["Directional_Accuracy"] = df["Directional_Accuracy"] * 100
    df = df.sort_values("MAE")

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    axes[0].barh(df["Predictor"], df["MAE"], color="steelblue")
    axes[0].set_title("Test MAE (lower is better)")
    axes[0].set_xlabel("MAE (percent)")

    axes[1].barh(df["Predictor"], df["Directional_Accuracy"], color="darkorange")
    axes[1].axvline(50, color="black", linestyle="--", linewidth=1,
                    label="50% (chance)")
    axes[1].set_title("Test Directional Accuracy")
    axes[1].set_xlabel("Accuracy (%)")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[OK] Saved {path}")


def main():
    """
    Main function: compare all predictors on the held-out test set -
    SVM/RF with and without anomaly features, the four traditional
    time-series forecasts, and naive/directional benchmarks.
    """
    print("=" * 80)
    print("MODEL COMPARISON: 5-DAY FORWARD RETURN PREDICTION")
    print("=" * 80)

    ml_pred = load_ml_predictions()

    if os.path.exists(FEATURE_FILE):
        # Full mode: feature matrix + forecast parquet available
        matrix = pd.read_parquet(FEATURE_FILE)
        matrix["y"] = matrix[TARGET_COLUMN] * TARGET_SCALE
        test = matrix[matrix["Split"] == "test"].dropna(subset=["y"])
        print(f"[OK] Test set: {len(test):,} rows, {test['Stock'].nunique()} stocks")

        verify_alignment(ml_pred, test)

        eval_df = test[["Stock", "Date", "Split", "y"]].merge(
            ml_pred, on=["Stock", "Date", "Split"], how="inner")
        print(f"[OK] ML predictions aligned: {len(eval_df):,} rows")

        # Time-series baseline predictions
        print("Building time-series baseline predictions...")
        eval_df = eval_df.merge(ts_predictions(matrix), on=["Stock", "Date"], how="left")

        # Naive benchmarks: predict zero return; predict the stock's own
        # trailing 5-day return (available at signal date); always-positive
        # directional benchmark
        eval_df["Naive_Zero"] = 0.0
        eval_df["Always_Positive"] = ALWAYS_POSITIVE_PRED
        ret5 = matrix[["Stock", "Date", "ret_5d", "close_price"]].copy()
        ret5["Naive_Persistence"] = ret5["ret_5d"] * TARGET_SCALE
        eval_df = eval_df.merge(ret5[["Stock", "Date", "close_price", "Naive_Persistence"]],
                                on=["Stock", "Date"], how="left")
    else:
        # Reproduction mode: only tracked files required
        # (SVM/RF prediction CSVs + Evaluation_Set.csv)
        print("[OK] Feature matrix not found - reproduction mode using "
              "Evaluation_Set.csv")
        eval_set = pd.read_csv(EVAL_SET_FILE, parse_dates=["Date"])
        eval_set = eval_set.rename(columns={"y_true_pct": "y"})

        test_pred = ml_pred[ml_pred["Split"] == "test"]
        merged = test_pred.merge(eval_set, on=["Stock", "Date"], how="outer",
                                 indicator=True)
        counts = merged["_merge"].value_counts().to_dict()
        print(f"[OK] Key alignment vs Evaluation_Set: {counts}")
        assert counts.get("left_only", 0) == 0 and counts.get("right_only", 0) == 0

        eval_df = merged[merged["_merge"] == "both"].copy()
        # Targets must agree across prediction files and the eval set
        assert np.allclose(eval_df["y"], eval_df["y_true_svm"]) and \
            np.allclose(eval_df["y"], eval_df["y_true_rf"]), \
            "Target mismatch between sources"
        eval_df["Naive_Zero"] = 0.0
        eval_df["Always_Positive"] = ALWAYS_POSITIVE_PRED
        print(f"[OK] Evaluation rows: {len(eval_df):,}, "
              f"{eval_df['Stock'].nunique()} stocks")

    # Evaluate every predictor
    pred_cols = ["SVM_no_anomaly", "SVM_with_anomaly",
                 "RF_no_anomaly", "RF_with_anomaly",
                 "TS_SARIMA", "TS_AR", "TS_Holt-Winters", "TS_Prophet",
                 "Naive_Zero", "Naive_Persistence", "Always_Positive"]

    results = []
    for col in pred_cols:
        valid = eval_df[["y", col]].dropna()
        metrics = evaluate(valid["y"].values, valid[col].values)
        metrics["Predictor"] = col
        metrics["N"] = len(valid)
        results.append(metrics)
        dir_acc = (f"{metrics['Directional_Accuracy']:.4f}"
                   if not np.isnan(metrics["Directional_Accuracy"]) else "N/A")
        print(f"  {col}: MSE={metrics['MSE']:.4f}, MAE={metrics['MAE']:.4f}, "
              f"DirAcc={dir_acc} (n={len(valid):,})")

    # Save a self-contained evaluation set so the comparison can be
    # reproduced from tracked files (predictions + this CSV) without
    # the large parquet inputs
    eval_cols = ["Stock", "Date", "y", "close_price", "Naive_Persistence",
                 "TS_SARIMA", "TS_AR", "TS_Holt-Winters", "TS_Prophet"]
    eval_df[eval_cols].rename(columns={"y": "y_true_pct"}).to_csv(
        EVAL_SET_FILE, index=False)
    print(f"[OK] Saved evaluation set: {EVAL_SET_FILE}")

    results_df = pd.DataFrame(results)[["Predictor", "MSE", "MAE",
                                        "Directional_Accuracy", "N"]]
    results_df.to_csv(OUTPUT_FILE, index=False)
    plot_performance(results_df, PLOT_FILE)
    print(f"\n[OK] Saved results: {OUTPUT_FILE}")
    print("\n" + results_df.sort_values("MAE").to_string(index=False))


if __name__ == "__main__":
    main()
