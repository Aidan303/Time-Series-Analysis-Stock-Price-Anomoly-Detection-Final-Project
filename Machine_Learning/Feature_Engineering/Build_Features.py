import pandas as pd
import numpy as np
import os
import joblib

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ML_DIR = os.path.dirname(SCRIPT_DIR)                          # Machine_Learning
PROJECT_ROOT = os.path.dirname(ML_DIR)                        # Final Project
RAW_DATA_FILE = os.path.join(PROJECT_ROOT, "Sample YFinance Test", "sp500_top500_data.csv")
FORECAST_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "Data_Preparation", "Consolidated_Predictions.parquet")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "Feature_Matrix.parquet")
ELIGIBILITY_FILE = os.path.join(SCRIPT_DIR, "Eligible_Stocks.csv")
IF_MODEL_FILE = os.path.join(SCRIPT_DIR, "isolation_forest.joblib")

# Raw data column suffixes per price field (verified against 'Price' header row)
PRICE_SUFFIXES = {"Open": "", "High": ".1", "Low": ".2", "Close": ".3", "Volume": ".4"}

# Forecast configuration
PRICE_TYPE = "Close"
MODELS = ["SARIMA", "AR", "Holt-Winters", "Prophet"]
FORECAST_ORIGIN = pd.Timestamp("2025-11-17")  # End of Aidan's 80% training split

# Target configuration
FWD_HORIZONS = [5, 10, 20]          # Trading days; 5 is primary (matches Aidan's validation)
PRIMARY_HORIZON = 5

# Split configuration: chronological 60/20/20 over forecast-window dates
SPLIT_RATIOS = {"train": 0.60, "validation": 0.20, "test": 0.20}

# Eligibility criteria (evaluated on training-period information only)
MIN_MEDIAN_CLOSE = 1.0              # Avoid penny stocks (matches Aidan's config)
MIN_ROWS_PER_SPLIT = 20             # Stock must have this many usable rows in EACH split

# Isolation Forest parameters (fit on training rows only)
IF_CONTAMINATION = 0.05
IF_RANDOM_STATE = 42

# Feature groups
MARKET_FEATURES = ["ret_1d", "ret_5d", "ret_20d", "vol_20d",
                   "volume_z_20d", "range_20d", "sma50_dev"]
IF_FEATURES = ["ret_1d", "ret_5d", "ret_20d", "vol_20d", "volume_z_20d", "range_20d"]


def load_raw_panel():
    """
    Load the raw price CSV and return a long panel with one row per
    (Stock, Date) containing OHLCV. Dates become a DatetimeIndex per stock.
    """
    df = pd.read_csv(RAW_DATA_FILE, index_col=0, low_memory=False)
    data_rows = df.iloc[2:]  # Skip 'Price' and 'Date' label rows
    dates = pd.to_datetime(data_rows.index)

    # Extract unique stock symbols from column names (STOCK, STOCK.1, ...)
    stocks = sorted({c.split(".")[0] for c in df.columns})

    records = []
    for stock in stocks:
        try:
            stock_df = pd.DataFrame({
                "Date": dates,
                "Open": pd.to_numeric(data_rows[stock + PRICE_SUFFIXES["Open"]], errors="coerce"),
                "High": pd.to_numeric(data_rows[stock + PRICE_SUFFIXES["High"]], errors="coerce"),
                "Low": pd.to_numeric(data_rows[stock + PRICE_SUFFIXES["Low"]], errors="coerce"),
                "Close": pd.to_numeric(data_rows[stock + PRICE_SUFFIXES["Close"]], errors="coerce"),
                "Volume": pd.to_numeric(data_rows[stock + PRICE_SUFFIXES["Volume"]], errors="coerce"),
            }).dropna(subset=["Close"])
            stock_df["Stock"] = stock
            records.append(stock_df)
        except KeyError:
            continue

    panel = pd.concat(records, ignore_index=True)
    return panel


def build_market_features(stock_df):
    """
    Build trailing (causal) market features for one stock.
    All features at date t use only information available up to and
    including the close of day t.
    """
    df = stock_df.sort_values("Date").copy()
    close = df["Close"]

    df["ret_1d"] = close.pct_change()
    df["ret_5d"] = close.pct_change(5)
    df["ret_20d"] = close.pct_change(20)
    df["vol_20d"] = df["ret_1d"].rolling(20).std()
    df["volume_z_20d"] = ((df["Volume"] - df["Volume"].rolling(20).mean())
                          / df["Volume"].rolling(20).std())
    df["range_20d"] = ((df["High"] - df["Low"]) / close).rolling(20).mean()
    df["sma50_dev"] = close / close.rolling(50).mean() - 1

    return df


def build_forecast_features():
    """
    Pivot the consolidated Close forecasts into per-stock-date features:
    normalized residuals, CI violations, relative interval widths,
    cross-model disagreement, and forecast horizon.
    """
    fc = pd.read_parquet(FORECAST_FILE)
    fc = fc[fc["Price_Type"] == PRICE_TYPE].copy()

    # Normalized residual: forecast error in units of CI half-width
    fc["CI_Half_Width"] = (fc["Upper_95"] - fc["Lower_95"]) / 2
    fc["Resid_Z"] = (fc["Actual"] - fc["Predicted"]) / fc["CI_Half_Width"]
    fc["CI_Violation"] = ((fc["Actual"] > fc["Upper_95"]) |
                          (fc["Actual"] < fc["Lower_95"])).astype(int)
    fc["Rel_Width"] = (fc["Upper_95"] - fc["Lower_95"]) / fc["Predicted"].abs()

    # Per-model features, one column set per model
    frames = []
    for model in MODELS:
        m = fc[fc["Model"] == model]
        pivot = m.pivot_table(index=["Stock", "Date"],
                              values=["Resid_Z", "CI_Violation", "Rel_Width"],
                              aggfunc="first")
        pivot.columns = [f"{model}_{c}" for c in pivot.columns]
        frames.append(pivot.reset_index())

    # Start from first model's frame, merge the rest
    feat = frames[0]
    for f in frames[1:]:
        feat = feat.merge(f, on=["Stock", "Date"], how="outer")

    # Cross-model aggregates (wide -> per stock-date)
    resid_cols = [f"{m}_Resid_Z" for m in MODELS]
    viol_cols = [f"{m}_CI_Violation" for m in MODELS]

    pred_pivot = fc.pivot_table(index=["Stock", "Date"], columns="Model",
                                values="Predicted", aggfunc="first")
    pred_pivot = pred_pivot[MODELS].dropna()
    disagreement = (pred_pivot.std(axis=1) / pred_pivot.mean(axis=1).abs()
                    ).rename("disagreement").reset_index()

    feat = feat.merge(disagreement, on=["Stock", "Date"], how="left")
    feat["mean_abs_resid_z"] = feat[resid_cols].abs().mean(axis=1)
    feat["n_models_violating"] = feat[viol_cols].sum(axis=1)

    # Forecast horizon: trading days since forecast origin on the global calendar
    all_dates = pd.to_datetime(np.sort(fc["Date"].unique()))
    origin_pos = int(np.searchsorted(all_dates.values, FORECAST_ORIGIN))
    date_pos = {d: i for i, d in enumerate(all_dates)}
    feat["horizon"] = feat["Date"].map(lambda d: date_pos[d] - origin_pos)

    # Standardize column names: Model_Field -> field_model style is fine as-is;
    # keep explicit names for readability downstream
    rename = {}
    for model in MODELS:
        safe = model.replace("-", "_")
        rename[f"{model}_Resid_Z"] = f"resid_z_{safe}"
        rename[f"{model}_CI_Violation"] = f"ci_violation_{safe}"
        rename[f"{model}_Rel_Width"] = f"rel_width_{safe}"
    feat = feat.rename(columns=rename)

    feature_cols = [c for c in feat.columns if c not in ["Stock", "Date"]]
    return feat[["Stock", "Date"] + feature_cols]


def assign_splits(dates):
    """
    Assign chronological splits by date position.
    Returns a dict mapping date -> split name.
    """
    dates = np.sort(np.array(dates))
    n = len(dates)
    boundaries = {
        "train": dates[:int(n * SPLIT_RATIOS["train"])],
        "validation": dates[int(n * SPLIT_RATIOS["train"]):int(n * (SPLIT_RATIOS["train"] + SPLIT_RATIOS["validation"]))],
        "test": dates[int(n * (SPLIT_RATIOS["train"] + SPLIT_RATIOS["validation"])):],
    }
    split_map = {}
    for split, ds in boundaries.items():
        for d in ds:
            split_map[pd.Timestamp(d)] = split
    return split_map, boundaries


def main():
    """
    Main function: build the unified stock-date feature matrix with
    market features, forecast-derived anomaly features, Isolation Forest
    scores, forward-return targets, chronological splits, and stock
    eligibility criteria.
    """
    print("=" * 80)
    print("FEATURE MATRIX CONSTRUCTION")
    print("=" * 80)

    # 1. Load raw panel and build market features per stock
    print("\nLoading raw price data...")
    panel = load_raw_panel()
    print(f"[OK] Panel: {len(panel):,} rows, {panel['Stock'].nunique()} stocks, "
          f"{panel['Date'].nunique()} dates")

    print("Building market features per stock...")
    market_frames = []
    for stock, g in panel.groupby("Stock"):
        feat = build_market_features(g)
        # Forward returns on the stock's own trading calendar (full history)
        for h in FWD_HORIZONS:
            feat[f"fwd_ret_{h}d"] = feat["Close"].shift(-h) / feat["Close"] - 1
            feat[f"target_end_{h}d"] = feat["Date"].shift(-h)
        market_frames.append(feat)
    market = pd.concat(market_frames, ignore_index=True)
    print(f"[OK] Market features built: {len(market):,} rows")

    # 2. Forecast-derived features (Close price type, all 4 models)
    print("\nBuilding forecast-derived features...")
    forecast_feat = build_forecast_features()
    print(f"[OK] Forecast features: {len(forecast_feat):,} stock-date rows, "
          f"{forecast_feat['Stock'].nunique()} stocks")

    # 3. Assemble matrix: market + forecast features on forecast-window dates
    print("\nAssembling feature matrix...")
    matrix = forecast_feat.merge(
        market[["Stock", "Date", "Close", "Volume"] + MARKET_FEATURES +
               [f"fwd_ret_{h}d" for h in FWD_HORIZONS] +
               [f"target_end_{h}d" for h in FWD_HORIZONS]],
        on=["Stock", "Date"], how="left")
    matrix = matrix.rename(columns={"Close": "close_price"})
    print(f"[OK] Matrix: {len(matrix):,} rows, {matrix['Stock'].nunique()} stocks")

    # Sanity check: consolidated Actual (Close) should match raw Close
    # (verified during consolidation; skip per-row check here for speed)

    # 4. Chronological splits on forecast-window dates
    split_map, boundaries = assign_splits(matrix["Date"].unique())
    matrix["Split"] = matrix["Date"].map(split_map)
    for split in ["train", "validation", "test"]:
        print(f"  {split}: {len(boundaries[split])} dates "
              f"({pd.Timestamp(boundaries[split][0]).date()} -> "
              f"{pd.Timestamp(boundaries[split][-1]).date()})")

    # 5. Purge: drop samples whose primary-horizon target window crosses
    #    the split boundary (target realized after split ends)
    primary_end = f"target_end_{PRIMARY_HORIZON}d"
    split_end_dates = {s: boundaries[s][-1] for s in ["train", "validation"]}
    before = len(matrix)
    for split, end_date in split_end_dates.items():
        mask = (matrix["Split"] == split) & (matrix[primary_end] > end_date)
        matrix.loc[mask, "Split"] = np.nan  # mark for removal
    matrix = matrix.dropna(subset=["Split"]).copy()
    matrix["Split"] = matrix["Split"].astype(str)
    print(f"[OK] Purged {before - len(matrix):,} boundary-crossing samples "
          f"({len(matrix):,} remain)")

    # 6. Stock eligibility: enough usable rows in EVERY split + price/volume filters
    #    Counts use target availability (non-NaN fwd return), not labels.
    target_col = f"fwd_ret_{PRIMARY_HORIZON}d"
    usable = matrix.dropna(subset=[target_col])
    counts = usable.groupby(["Stock", "Split"]).size().unstack(fill_value=0)
    median_close = usable[usable["Split"] == "train"].groupby("Stock")["close_price"].median()
    median_vol = usable[usable["Split"] == "train"].groupby("Stock")["Volume"].median()

    eligible = counts[(counts >= MIN_ROWS_PER_SPLIT).all(axis=1)].index
    price_ok = ((median_close.reindex(eligible) >= MIN_MEDIAN_CLOSE)
                .fillna(False).to_numpy())
    vol_ok = ((median_vol.reindex(eligible) > 0).fillna(False).to_numpy())
    eligible = sorted(eligible.to_numpy()[price_ok & vol_ok])

    matrix = matrix[matrix["Stock"].isin(eligible)].copy()
    print(f"[OK] Eligible stocks: {len(eligible)} "
          f"(min {MIN_ROWS_PER_SPLIT} usable rows/split, median close >= ${MIN_MEDIAN_CLOSE}, volume > 0)")

    # 7. Train-period reliability features: per-stock per-model CI coverage
    #    computed on TRAINING rows only (no test/validation information).
    print("\nComputing train-period coverage reliability features...")
    train_rows = matrix[matrix["Split"] == "train"]
    viol_cols = [f"ci_violation_{m.replace('-', '_')}" for m in MODELS]
    coverage = train_rows.groupby("Stock")[viol_cols].mean()
    coverage.columns = [f"train_coverage_{m.replace('-', '_')}" for m in MODELS]
    coverage = (1 - coverage).rename(columns=lambda c: c.replace("train_coverage", "train_cov"))
    matrix = matrix.merge(coverage.reset_index(), on="Stock", how="left")

    # 8. Isolation Forest on market features - fit on TRAIN rows only
    print("Fitting Isolation Forest on training rows...")
    from sklearn.ensemble import IsolationForest
    X_train = train_rows[IF_FEATURES].replace([np.inf, -np.inf], np.nan).fillna(0)
    iso = IsolationForest(n_estimators=200, contamination=IF_CONTAMINATION,
                          random_state=IF_RANDOM_STATE, n_jobs=-1)
    iso.fit(X_train)
    joblib.dump(iso, IF_MODEL_FILE)

    X_all = matrix[IF_FEATURES].replace([np.inf, -np.inf], np.nan).fillna(0)
    # decision_function: higher = more normal; negate so higher = more anomalous
    matrix["if_score"] = -iso.decision_function(X_all)
    matrix["if_anomaly"] = (iso.predict(X_all) == -1).astype(int)
    print(f"[OK] IF anomaly rate (all rows): {matrix['if_anomaly'].mean():.3f}; "
          f"model saved to {IF_MODEL_FILE}")

    # 9. Clean up: report and fill remaining NaNs in modeling features.
    #    Remaining NaNs are edge cases (e.g., zero-volume std, missing model
    #    file for a stock); 0 is a neutral value for z-scores/flags/returns.
    model_feature_cols = [c for c in matrix.columns
                          if c not in ["Stock", "Date", "Split", "close_price", "Volume",
                                       "fwd_ret_5d", "fwd_ret_10d", "fwd_ret_20d"] +
                         [f"target_end_{h}d" for h in FWD_HORIZONS]]
    nan_counts = matrix[model_feature_cols].isna().sum()
    nan_counts = nan_counts[nan_counts > 0]
    if len(nan_counts) > 0:
        print("\n[WARN] NaNs found in feature columns (filling with 0):")
        print(nan_counts.to_string())
    matrix[model_feature_cols] = matrix[model_feature_cols].fillna(0)
    matrix = matrix.drop(columns=[f"target_end_{h}d" for h in FWD_HORIZONS])

    # 10. Save outputs
    matrix.to_parquet(OUTPUT_FILE, index=False)
    size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
    pd.DataFrame({"Stock": eligible}).to_csv(ELIGIBILITY_FILE, index=False)

    feature_cols = [c for c in matrix.columns
                    if c not in ["Stock", "Date", "Split", "close_price", "Volume",
                                 "fwd_ret_5d", "fwd_ret_10d", "fwd_ret_20d"]]
    print("\n" + "=" * 80)
    print("FEATURE MATRIX COMPLETE")
    print(f"  Shape: {matrix.shape[0]:,} rows x {matrix.shape[1]} columns")
    print(f"  Stocks: {matrix['Stock'].nunique()} | Dates: {matrix['Date'].nunique()}")
    print(f"  Split counts: {matrix['Split'].value_counts().to_dict()}")
    print(f"  Features: {len(feature_cols)}")
    print(f"  Output: {OUTPUT_FILE} ({size_mb:.1f} MB)")
    print("=" * 80)


if __name__ == "__main__":
    main()
