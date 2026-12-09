import pandas as pd
import numpy as np
import os
import glob

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MACHINE_LEARNING_DIR = os.path.dirname(SCRIPT_DIR)   # Machine_Learning
PROJECT_ROOT = os.path.dirname(MACHINE_LEARNING_DIR) # Final Project
OUTPUT_DIR = SCRIPT_DIR

# Price types and forecasting models included in consolidation
PRICE_TYPES = ["Open", "High", "Low", "Close"]
MODEL_DIRS = {
    "SARIMA": "SARIMA Model",
    "AR": "AR Model",
    "Holt-Winters": "Holt-Winter Model",
    "Prophet": "Prophet Model",
}
# Note: AR(Decompose) and MA excluded per repository audit findings

REQUIRED_COLUMNS = ["Date", "Actual", "Predicted", "Upper_95", "Lower_95"]
KEY_COLUMNS = ["Stock", "Price_Type", "Model", "Date"]
VALUE_COLUMNS = ["Actual", "Predicted", "Upper_95", "Lower_95"]

CONSOLIDATED_FILE = os.path.join(OUTPUT_DIR, "Consolidated_Predictions.parquet")
REPORT_FILE = os.path.join(OUTPUT_DIR, "Data_Quality_Report.csv")


def load_prediction_file(file_path, stock, price_type, model):
    """
    Load a single prediction CSV and standardize its columns.
    Returns the standardized dataframe, or None if the file cannot be read.
    """
    try:
        df = pd.read_csv(file_path)

        # Verify required columns are present
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            print(f"  [WARN] {os.path.basename(file_path)} missing columns: {missing_cols}")
            return None

        # Standardize data types
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        for col in ["Actual", "Predicted", "Upper_95", "Lower_95"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # Add identifier columns
        df["Stock"] = stock
        df["Price_Type"] = price_type
        df["Model"] = model

        return df[KEY_COLUMNS + VALUE_COLUMNS]

    except Exception as e:
        print(f"  [ERROR] Failed to read {file_path}: {e}")
        return None


def collect_predictions():
    """
    Discover all prediction CSVs across price types and models,
    load each one, and return the combined dataframe plus a record
    of any files that failed to load.
    """
    frames = []
    failed_files = []
    files_found = 0
    files_per_combo = {}

    for price_type in PRICE_TYPES:
        for model, model_dir in MODEL_DIRS.items():
            predictions_dir = os.path.join(PROJECT_ROOT, price_type, model_dir, "predictions")
            csv_files = sorted(glob.glob(os.path.join(predictions_dir, "*_predictions.csv")))
            files_found += len(csv_files)
            files_per_combo[(price_type, model)] = len(csv_files)

            print(f"\n{price_type} / {model}: {len(csv_files)} files in {predictions_dir}")

            for file_path in csv_files:
                # Extract stock ticker from filename: TICKER_predictions.csv
                filename = os.path.basename(file_path)
                stock = filename.replace("_predictions.csv", "")

                df = load_prediction_file(file_path, stock, price_type, model)
                if df is not None:
                    frames.append(df)
                else:
                    failed_files.append(f"{price_type}/{model_dir}/{filename}")

    if frames:
        combined = pd.concat(frames, ignore_index=True)
    else:
        combined = pd.DataFrame(columns=KEY_COLUMNS + VALUE_COLUMNS)

    return combined, failed_files, files_found, files_per_combo


def check_actual_consistency(df):
    """
    Flag observations where the Actual price for a given
    (Stock, Price_Type, Date) differs across models.
    Returns a boolean Series aligned to df.
    """
    group_cols = ["Stock", "Price_Type", "Date"]
    actual_nunique = df.groupby(group_cols)["Actual"].transform("nunique")
    return actual_nunique > 1


def build_quality_report(df, failed_files, files_per_combo, actual_mismatch):
    """
    Build one report row per Model x Price_Type combination with
    file counts, observation counts, date ranges, and identified issues.
    Problematic observations are documented, not removed or corrected.
    """
    report_rows = []

    for price_type in PRICE_TYPES:
        for model in MODEL_DIRS.keys():
            combo = df[(df["Price_Type"] == price_type) & (df["Model"] == model)]
            files_in_combo = files_per_combo.get((price_type, model), 0)

            # Missing values in required columns
            missing_mask = combo[REQUIRED_COLUMNS].isna().any(axis=1)
            n_missing = int(missing_mask.sum())

            # Duplicate keys within this combination
            dup_mask = combo.duplicated(subset=KEY_COLUMNS, keep=False)
            n_dups = int(dup_mask.sum())

            # Invalid confidence intervals:
            # - Upper_95 below Lower_95
            # - Predicted outside [Lower_95, Upper_95]
            # - NaN bounds (already counted in missing values)
            invalid_mask = (
                (combo["Upper_95"] < combo["Lower_95"]) |
                (combo["Predicted"] < combo["Lower_95"]) |
                (combo["Predicted"] > combo["Upper_95"])
            )
            n_invalid = int(invalid_mask.sum())

            # Inconsistent Actual prices across models for same key
            mismatch_idx = actual_mismatch & (df["Price_Type"] == price_type) & (df["Model"] == model)
            n_mismatch = int(mismatch_idx.sum())

            # Stocks with unusually short series (< 50% of median rows per stock)
            rows_per_stock = combo.groupby("Stock").size()
            short_stocks = rows_per_stock[rows_per_stock < rows_per_stock.median() * 0.5]
            n_short = int(short_stocks.sum())

            # Infinite values in numerical columns
            nonfinite_mask = np.isinf(combo[VALUE_COLUMNS].to_numpy(dtype=float)).any(axis=1)
            n_nonfinite = int(nonfinite_mask.sum())

            # Collect issue descriptions
            issues = []
            combo_failed = [f for f in failed_files if f.startswith(f"{price_type}/{MODEL_DIRS[model]}/")]
            if combo_failed:
                issues.append(f"FAILED_FILES({len(combo_failed)}): {', '.join(combo_failed[:5])}")
            if n_missing > 0:
                issues.append(f"MISSING_VALUES: {n_missing} rows")
            if n_dups > 0:
                issues.append(f"DUPLICATE_KEYS: {n_dups} rows")
            if n_invalid > 0:
                issues.append(f"INVALID_INTERVALS: {n_invalid} rows")
            if n_mismatch > 0:
                issues.append(f"ACTUAL_MISMATCH_VS_OTHER_MODELS: {n_mismatch} rows")
            if n_short > 0:
                short_list = ", ".join(f"{s}({r} rows)" for s, r in short_stocks.items())
                issues.append(f"SHORT_SERIES: {short_list}")
            if n_nonfinite > 0:
                issues.append(f"NONFINITE_VALUES: {n_nonfinite} rows")
            if not issues:
                issues.append("NONE")

            report_rows.append({
                "Price_Type": price_type,
                "Model": model,
                "Files_Found": files_in_combo,
                "Observations": len(combo),
                "Unique_Stocks": combo["Stock"].nunique(),
                "Min_Date": combo["Date"].min(),
                "Max_Date": combo["Date"].max(),
                "Missing_Value_Rows": n_missing,
                "Duplicate_Key_Rows": n_dups,
                "Invalid_Interval_Rows": n_invalid,
                "Actual_Mismatch_Rows": n_mismatch,
                "Short_Series_Rows": n_short,
                "Nonfinite_Value_Rows": n_nonfinite,
                "Issues": "; ".join(issues)
            })

    return pd.DataFrame(report_rows)


def main():
    """
    Main function: consolidate all prediction CSVs into a single
    parquet dataset and generate a per-combination quality report.
    """
    print("=" * 80)
    print("PREDICTION CONSOLIDATION FOR MACHINE LEARNING")
    print("=" * 80)
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Price Types: {PRICE_TYPES}")
    print(f"Models: {list(MODEL_DIRS.keys())}")
    print(f"Output: {CONSOLIDATED_FILE}")
    print(f"Report: {REPORT_FILE}")
    print("=" * 80)

    # Collect all prediction files
    print("\nDiscovering and loading prediction files...")
    df, failed_files, files_found, files_per_combo = collect_predictions()

    print(f"\n[OK] Files found: {files_found}")
    print(f"[OK] Files loaded: {files_found - len(failed_files)}")
    print(f"[WARN] Files failed: {len(failed_files)}")
    for f in failed_files:
        print(f"       - {f}")
    print(f"[OK] Total observations: {len(df):,}")

    # Standardize column order, types, and sorting
    df["Stock"] = df["Stock"].astype("category")
    df["Price_Type"] = df["Price_Type"].astype("category")
    df["Model"] = df["Model"].astype("category")
    df = df.sort_values(KEY_COLUMNS).reset_index(drop=True)

    # Data quality checks (documented, not corrected)
    print("\nRunning data quality checks...")
    actual_mismatch = check_actual_consistency(df)
    n_mismatch_total = int(actual_mismatch.sum())
    print(f"  - Actual price inconsistencies across models: {n_mismatch_total:,} rows")

    # Save consolidated dataset
    df.to_parquet(CONSOLIDATED_FILE, index=False)
    file_size_mb = os.path.getsize(CONSOLIDATED_FILE) / (1024 * 1024)
    print(f"\n[OK] Saved consolidated dataset: {CONSOLIDATED_FILE} ({file_size_mb:.1f} MB)")

    # Build and save quality report
    report = build_quality_report(df, failed_files, files_per_combo, actual_mismatch)
    report.to_csv(REPORT_FILE, index=False)
    print(f"[OK] Saved quality report: {REPORT_FILE}")

    # Console summary
    print("\n" + "=" * 80)
    print("CONSOLIDATION COMPLETE")
    print(f"  Dataset shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"  Unique stocks: {df['Stock'].nunique()}")
    print(f"  Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
    print(f"  Memory usage: {df.memory_usage(deep=True).sum() / (1024**2):.1f} MB")
    print("=" * 80)

    print("\nQuality Report Summary:")
    print(report[["Price_Type", "Model", "Files_Found", "Observations",
                  "Missing_Value_Rows", "Duplicate_Key_Rows",
                  "Invalid_Interval_Rows", "Actual_Mismatch_Rows",
                  "Short_Series_Rows", "Nonfinite_Value_Rows"]].to_string(index=False))

    print("\n" + "=" * 80)
    print("Representative rows:")
    print(df.head(10).to_string(index=False))
    print("=" * 80)


if __name__ == "__main__":
    main()
