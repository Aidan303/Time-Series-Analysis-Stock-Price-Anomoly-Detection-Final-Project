import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ML_DIR = os.path.dirname(SCRIPT_DIR)                          # Machine_Learning
PROJECT_ROOT = os.path.dirname(ML_DIR)                        # Final Project
DATA_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "Data_Preparation", "Consolidated_Predictions.parquet")
OUTPUT_DIR = os.path.join(ML_DIR, "docs", "eda")
SUMMARY_FILE = os.path.join(OUTPUT_DIR, "eda_summary.csv")

# Create output directory if it doesn't exist
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)
    print(f"Created directory: {OUTPUT_DIR}")

# Focus on Close forecasts - canonical price for return prediction
PRICE_TYPE = "Close"
FORECAST_ORIGIN = pd.Timestamp("2025-11-17")  # End of Aidan's training data


def load_close_forecasts():
    """
    Load consolidated predictions for the Close price type and
    derive normalized residuals, CI violations, and forecast horizon.
    """
    df = pd.read_parquet(DATA_FILE)
    df = df[df["Price_Type"] == PRICE_TYPE].copy()

    # Forecast error normalized by the model's own 95% interval half-width
    df["CI_Half_Width"] = (df["Upper_95"] - df["Lower_95"]) / 2
    df["Resid_Z"] = (df["Actual"] - df["Predicted"]) / df["CI_Half_Width"]

    # Actual price outside the 95% confidence interval
    df["CI_Violation"] = ((df["Actual"] > df["Upper_95"]) | (df["Actual"] < df["Lower_95"])).astype(int)

    # Trading days elapsed since the fixed forecast origin (multi-step horizon)
    df["Horizon"] = (df["Date"] - FORECAST_ORIGIN).dt.days

    return df


def compute_disagreement(df):
    """
    Cross-model disagreement: coefficient of variation of the four
    models' point predictions for each Stock-Date.
    """
    pivot = df.pivot_table(index=["Stock", "Date"], columns="Model",
                           values="Predicted", aggfunc="first")
    pivot = pivot.dropna()
    disagreement = pivot.std(axis=1) / pivot.mean(axis=1).abs()
    disagreement = disagreement.rename("Disagreement").reset_index()
    return disagreement


def summarize_by_model(df):
    """Per-model summary statistics for the report."""
    summary = df.groupby("Model").agg(
        Observations=("Date", "size"),
        Mean_Abs_Resid_Z=("Resid_Z", lambda x: x.abs().mean()),
        Median_Abs_Resid_Z=("Resid_Z", lambda x: x.abs().median()),
        CI_Violation_Rate=("CI_Violation", "mean"),
        Mean_CI_Half_Width=("CI_Half_Width", "mean"),
    ).reset_index()
    return summary


def summarize_by_horizon(df):
    """Violation rates and residual magnitude by forecast-horizon bucket."""
    df = df.copy()
    df["Horizon_Bucket"] = pd.cut(df["Horizon"], bins=[0, 84, 168, 260],
                                  labels=["Early (0-3mo)", "Mid (3-6mo)", "Late (6-12mo)"])
    summary = df.groupby(["Model", "Horizon_Bucket"], observed=True).agg(
        Mean_Abs_Resid_Z=("Resid_Z", lambda x: x.abs().mean()),
        CI_Violation_Rate=("CI_Violation", "mean"),
    ).reset_index()
    return summary


def plot_residual_deterioration(df, path):
    """Mean |normalized residual| and CI violation rate vs. horizon."""
    df = df.copy()
    df["Horizon_Month"] = (df["Horizon"] // 30).astype(int)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    sns.lineplot(data=df, x="Horizon_Month", y="Resid_Z",
                 estimator=lambda x: x.abs().mean(), errorbar=None,
                 hue="Model", ax=axes[0])
    axes[0].set_title("Mean |Normalized Residual| vs. Forecast Horizon")
    axes[0].set_xlabel("Months since forecast origin")
    axes[0].set_ylabel("Mean |Actual - Predicted| / CI half-width")

    sns.lineplot(data=df, x="Horizon_Month", y="CI_Violation",
                 estimator="mean", errorbar=None,
                 hue="Model", ax=axes[1])
    axes[1].set_title("CI Violation Rate vs. Forecast Horizon")
    axes[1].set_xlabel("Months since forecast origin")
    axes[1].set_ylabel("Share of actuals outside 95% CI")

    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[OK] Saved {path}")


def plot_residual_distributions(df, path):
    """Distribution of normalized residuals per model."""
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(data=df, x="Resid_Z", hue="Model", bins=100,
                 stat="density", common_norm=False, alpha=0.5, ax=ax)
    ax.axvline(0, color="black", linestyle="--", linewidth=1)
    ax.set_title("Distribution of Normalized Residuals (Close, all models)")
    ax.set_xlabel("(Actual - Predicted) / CI half-width")
    ax.set_ylabel("Density")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[OK] Saved {path}")


def plot_disagreement(df, disagreement, path):
    """Cross-model disagreement over the forecast window."""
    merged = disagreement.merge(
        df[["Stock", "Date", "Horizon"]].drop_duplicates(),
        on=["Stock", "Date"], how="left")
    merged["Horizon_Month"] = (merged["Horizon"] // 30).astype(int)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.lineplot(data=merged, x="Horizon_Month", y="Disagreement",
                 estimator="mean", errorbar=None, ax=ax, color="steelblue")
    ax.set_title("Cross-Model Prediction Disagreement vs. Forecast Horizon")
    ax.set_xlabel("Months since forecast origin")
    ax.set_ylabel("Std(Predicted) / |Mean(Predicted)| across 4 models")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[OK] Saved {path}")


def main():
    """
    Main function: explore forecast residuals, CI violations,
    model disagreement, and horizon deterioration for Close forecasts.
    """
    print("=" * 80)
    print("FOCUSED EDA: CLOSE-PRICE FORECAST QUALITY")
    print("=" * 80)

    df = load_close_forecasts()
    print(f"[OK] Loaded {len(df):,} Close forecast rows "
          f"({df['Stock'].nunique()} stocks, {df['Date'].nunique()} dates)")

    disagreement = compute_disagreement(df)
    print(f"[OK] Computed disagreement for {len(disagreement):,} stock-date pairs")

    # Summary tables
    by_model = summarize_by_model(df)
    by_horizon = summarize_by_horizon(df)

    # Save sections separately for readability
    by_model.to_csv(os.path.join(OUTPUT_DIR, "summary_by_model.csv"), index=False)
    by_horizon.to_csv(os.path.join(OUTPUT_DIR, "summary_by_horizon.csv"), index=False)
    print(f"[OK] Saved summaries to {OUTPUT_DIR}")

    # Plots
    plot_residual_deterioration(df, os.path.join(OUTPUT_DIR, "residual_deterioration.png"))
    plot_residual_distributions(df, os.path.join(OUTPUT_DIR, "residual_distributions.png"))
    plot_disagreement(df, disagreement, os.path.join(OUTPUT_DIR, "model_disagreement.png"))

    # Console summary
    print("\n" + "=" * 80)
    print("SUMMARY BY MODEL")
    print(by_model.to_string(index=False))
    print("\nSUMMARY BY HORIZON BUCKET")
    print(by_horizon.to_string(index=False))
    print("=" * 80)


if __name__ == "__main__":
    main()
