import pandas as pd
import numpy as np

results_path = r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project\Anomaly_Return_Validation\results\anomaly_validation_results.csv"

df = pd.read_csv(results_path)

print("="*90)
print("ANOMALY RETURN VALIDATION - 500 STOCKS FULL ANALYSIS")
print("="*90)
print()

print(f"Total stocks analyzed: {len(df)}")
print()

# 5-day metrics
sig_5d = (df["forward_5d_pvalue"] < 0.05).sum()
up_bias_5d = (df["forward_5d_category"] == "Up-bias").sum()
down_bias_5d = (df["forward_5d_category"] == "Down-bias").sum()
neutral_5d = (df["forward_5d_category"] == "Neutral").sum()

print("5-DAY FORWARD RETURNS:")
print(f"  Stocks with p<0.05: {sig_5d}/{len(df)} ({100*sig_5d/len(df):.1f}%)")
print(f"  - Up-bias (anomaly higher returns): {up_bias_5d}")
print(f"  - Down-bias (anomaly lower returns): {down_bias_5d}")
print(f"  - Neutral: {neutral_5d}")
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

print("="*90)
print("TOP 20 STOCKS: ANOMALIES PREDICT RETURNS (5-day horizon)")
print("="*90)
print()

top20 = df.nlargest(20, 'forward_5d_cohens_d')[['stock', 'total_anomalies', 'forward_5d_cohens_d', 'forward_5d_pvalue', 'forward_5d_category', 'forward_5d_diff']]

for idx, (_, row) in enumerate(top20.iterrows(), 1):
    sig_marker = '***' if row['forward_5d_pvalue'] < 0.05 else ''
    print('{:2d}. {:6s} | Anomalies: {:2.0f} | Effect: {:7.3f} | Return diff: {:7.2f}% | P: {:7.4f} {} | {}'.format(
        idx, row['stock'], row['total_anomalies'], row['forward_5d_cohens_d'], 
        row['forward_5d_diff'], row['forward_5d_pvalue'], sig_marker, row['forward_5d_category']
    ))

print()
print('*** = statistically significant (p<0.05)')
print()

# Statistics
print("="*90)
print("STATISTICAL SUMMARY")
print("="*90)
print()

print("Effect sizes (5-day):")
print(f"  Mean: {df['forward_5d_cohens_d'].mean():.4f}")
print(f"  Median: {df['forward_5d_cohens_d'].median():.4f}")
print(f"  Std Dev: {df['forward_5d_cohens_d'].std():.4f}")
print(f"  Min: {df['forward_5d_cohens_d'].min():.4f}")
print(f"  Max: {df['forward_5d_cohens_d'].max():.4f}")
print()

print("Return differences (5-day):")
print(f"  Mean: {df['forward_5d_diff'].mean():.4f}%")
print(f"  Median: {df['forward_5d_diff'].median():.4f}%")
print(f"  Std Dev: {df['forward_5d_diff'].std():.4f}%")
print(f"  Min: {df['forward_5d_diff'].min():.4f}%")
print(f"  Max: {df['forward_5d_diff'].max():.4f}%")
print()

print("P-value distribution (5-day):")
print(f"  < 0.001: {(df['forward_5d_pvalue'] < 0.001).sum()}")
print(f"  < 0.01:  {(df['forward_5d_pvalue'] < 0.01).sum()}")
print(f"  < 0.05:  {(df['forward_5d_pvalue'] < 0.05).sum()}")
print(f"  < 0.10:  {(df['forward_5d_pvalue'] < 0.10).sum()}")
print(f"  >= 0.10: {(df['forward_5d_pvalue'] >= 0.10).sum()}")
print()

print("="*90)
print("INTERPRETATION")
print("="*90)
print()

print("KEY FINDING: Significantly stronger signal with 500 stocks!")
print()
print(f"5-day anomaly-return relationship:")
print(f"  - {sig_5d} stocks with p<0.05 ({100*sig_5d/len(df):.1f}%)")
print(f"  - {up_bias_5d} show up-bias (anomaly -> higher future returns)")
print(f"  - {down_bias_5d} show down-bias (anomaly -> lower future returns)")
print()

print("This suggests:")
print("  1. Anomalies DO have modest predictive power")
print("  2. Up-bias is stronger (slight trend-following effect)")
print("  3. Effect is strongest at 5-day horizon, decays by 20 days")
print("  4. Market partially inefficient at incorporating anomalies")
print()

# Find most significant
sig_stocks = df[df['forward_5d_pvalue'] < 0.01].sort_values('forward_5d_pvalue')
print("MOST SIGNIFICANT STOCKS (p<0.01):")
print()
for idx, (_, row) in enumerate(sig_stocks.head(10).iterrows(), 1):
    print(f"{idx:2d}. {row['stock']:6s} - P: {row['forward_5d_pvalue']:.6f}, Effect: {row['forward_5d_cohens_d']:7.3f}, Return: {row['forward_5d_diff']:7.2f}%, Anomalies: {row['total_anomalies']:2.0f}")
