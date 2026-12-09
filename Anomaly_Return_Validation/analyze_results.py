import pandas as pd
import numpy as np

results_path = r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project\Anomaly_Return_Validation\results\anomaly_validation_results.csv"

df = pd.read_csv(results_path)

print("="*80)
print("ANOMALY RETURN VALIDATION - RESULTS ANALYSIS")
print("="*80)
print()

print(f"Total stocks analyzed: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print()

# 5-day metrics
sig_5d = (df["forward_5d_pvalue"] < 0.05).sum()
up_bias_5d = (df["forward_5d_category"] == "Up-bias").sum()
down_bias_5d = (df["forward_5d_category"] == "Down-bias").sum()

print("5-DAY FORWARD RETURNS:")
print(f"  Stocks with p<0.05: {sig_5d}/{len(df)} ({100*sig_5d/len(df):.1f}%)")
print(f"  - Up-bias (anomaly -> higher returns): {up_bias_5d}")
print(f"  - Down-bias (anomaly -> lower returns): {down_bias_5d}")
print()

# 10-day metrics
sig_10d = (df["forward_10d_pvalue"] < 0.05).sum()
up_bias_10d = (df["forward_10d_category"] == "Up-bias").sum()
down_bias_10d = (df["forward_10d_category"] == "Down-bias").sum()

print("10-DAY FORWARD RETURNS:")
print(f"  Stocks with p<0.05: {sig_10d}/{len(df)} ({100*sig_10d/len(df):.1f}%)")
print(f"  - Up-bias: {up_bias_10d}")
print(f"  - Down-bias: {down_bias_10d}")
print()

# 20-day metrics
sig_20d = (df["forward_20d_pvalue"] < 0.05).sum()
up_bias_20d = (df["forward_20d_category"] == "Up-bias").sum()
down_bias_20d = (df["forward_20d_category"] == "Down-bias").sum()

print("20-DAY FORWARD RETURNS:")
print(f"  Stocks with p<0.05: {sig_20d}/{len(df)} ({100*sig_20d/len(df):.1f}%)")
print(f"  - Up-bias: {up_bias_20d}")
print(f"  - Down-bias: {down_bias_20d}")
print()

print("="*80)
print("TOP 10 STOCKS: ANOMALIES PREDICT RETURNS (5-day horizon)")
print("="*80)
print()

top10 = df.nlargest(10, 'forward_5d_cohens_d')[['stock', 'total_anomalies', 'forward_5d_cohens_d', 'forward_5d_pvalue', 'forward_5d_category', 'forward_5d_diff']]

for idx, row in top10.iterrows():
    print(f"{row['stock']:6s} | Anomalies: {row['total_anomalies']:3.0f} | "
          f"Effect: {row['forward_5d_cohens_d']:6.3f} | "
          f"Return diff: {row['forward_5d_diff']:6.2f}% | "
          f"P-value: {row['forward_5d_pvalue']:7.4f} | "
          f"Category: {row['forward_5d_category']}")

print()
print("="*80)
print("INTERPRETATION")
print("="*80)
print()

if sig_5d > 0:
    print("FOUND: {} stocks with statistically significant anomaly-return relationships".format(sig_5d))
    print("PATTERN: Anomalies show {}-bias pattern".format("DOWN" if down_bias_5d > up_bias_5d else "UP"))
    print("EFFECT: Effect sizes range from small ({:.3f}) to medium ({:.3f})".format(df['forward_5d_cohens_d'].min(), df['forward_5d_cohens_d'].max()))
else:
    print("NOT FOUND: No stocks with p<0.05 anomaly-return relationships")
    print("NOTE: This suggests anomalies do not have strong predictive power for returns")
    print("NOTE: Consistent with Efficient Market Hypothesis")

print()
print("RECOMMENDATION:")
print("Review case studies of top stocks to understand:")
print("  1. Which anomaly detection method is most predictive")
print("  2. Whether anomalies capture genuine market inefficiencies")
print("  3. Whether results are actionable for trading strategies")
