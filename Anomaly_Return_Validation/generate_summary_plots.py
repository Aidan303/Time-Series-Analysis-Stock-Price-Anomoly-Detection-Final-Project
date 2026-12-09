"""
Generate visualization summary of anomaly validation results
"""
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

results_path = r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project\Anomaly_Return_Validation\results\anomaly_validation_results.csv"
plots_path = r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project\Anomaly_Return_Validation\plots"

df = pd.read_csv(results_path)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Anomaly Return Validation Results - 89 Stocks', fontsize=16, fontweight='bold')

# 1. P-value distribution (5-day)
ax = axes[0, 0]
pvals = df['forward_5d_pvalue'].dropna()
ax.hist(pvals, bins=20, alpha=0.7, color='steelblue', edgecolor='black')
ax.axvline(0.05, color='red', linestyle='--', linewidth=2, label='p=0.05 (significance threshold)')
ax.set_xlabel('P-Value (5-day forward)')
ax.set_ylabel('Number of Stocks')
ax.set_title('Distribution of P-Values\n(5 stocks with p<0.05)')
ax.legend()
ax.grid(True, alpha=0.3)

# 2. Effect size distribution (5-day)
ax = axes[0, 1]
effects = df['forward_5d_cohens_d'].dropna()
ax.hist(effects, bins=20, alpha=0.7, color='coral', edgecolor='black')
ax.axvline(0, color='black', linestyle='-', linewidth=1)
ax.axvline(0.2, color='green', linestyle='--', linewidth=1.5, alpha=0.5, label='Small effect')
ax.axvline(0.5, color='orange', linestyle='--', linewidth=1.5, alpha=0.5, label='Medium effect')
ax.axvline(0.8, color='red', linestyle='--', linewidth=1.5, alpha=0.5, label='Large effect')
ax.set_xlabel('Cohen\'s d (5-day forward)')
ax.set_ylabel('Number of Stocks')
ax.set_title('Distribution of Effect Sizes\n(Range: -2.4 to 1.4)')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# 3. Return difference distribution (5-day)
ax = axes[1, 0]
diffs = df['forward_5d_diff'].dropna()
ax.hist(diffs, bins=20, alpha=0.7, color='lightgreen', edgecolor='black')
ax.axvline(diffs.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {diffs.mean():.2f}%')
ax.axvline(0, color='black', linestyle='-', linewidth=1)
ax.set_xlabel('Return Difference (Anomaly - Normal), %')
ax.set_ylabel('Number of Stocks')
ax.set_title('Distribution of Anomaly-Normal Return Differences\n(5-day forward)')
ax.legend()
ax.grid(True, alpha=0.3)

# 4. Category distribution
ax = axes[1, 1]
categories = df['forward_5d_category'].value_counts()
colors_map = {'Up-bias': '#2ecc71', 'Down-bias': '#e74c3c', 'Neutral': '#95a5a6'}
colors = [colors_map.get(cat, 'gray') for cat in categories.index]
ax.bar(categories.index, categories.values, color=colors, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Number of Stocks')
ax.set_title('Distribution of Anomaly Bias Categories\n(5-day forward)')
ax.grid(True, alpha=0.3, axis='y')

# Add value labels on bars
for i, (cat, val) in enumerate(zip(categories.index, categories.values)):
    ax.text(i, val + 1, str(val), ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig(f'{plots_path}/anomaly_validation_summary.png', dpi=300, bbox_inches='tight')
print(f"Saved: {plots_path}/anomaly_validation_summary.png")

# Second figure: Top performers
fig, ax = plt.subplots(figsize=(12, 6))

top15 = df.nlargest(15, 'forward_5d_cohens_d')
stocks = top15['stock'].values
effects = top15['forward_5d_cohens_d'].values
pvals = top15['forward_5d_pvalue'].values

colors_sig = ['darkgreen' if p < 0.05 else 'steelblue' for p in pvals]

bars = ax.barh(stocks, effects, color=colors_sig, edgecolor='black', linewidth=1)
ax.axvline(0, color='black', linestyle='-', linewidth=1)
ax.axvline(0.2, color='green', linestyle='--', linewidth=1, alpha=0.3, label='Small effect threshold')
ax.axvline(0.5, color='orange', linestyle='--', linewidth=1, alpha=0.3, label='Medium effect threshold')
ax.set_xlabel('Cohen\'s d Effect Size (5-day forward)', fontsize=11, fontweight='bold')
ax.set_title('Top 15 Stocks by Effect Size\n(Dark green = p<0.05, Blue = p>=0.05)', fontsize=12, fontweight='bold')
ax.grid(True, alpha=0.3, axis='x')
ax.legend()

plt.tight_layout()
plt.savefig(f'{plots_path}/top_performers.png', dpi=300, bbox_inches='tight')
print(f"Saved: {plots_path}/top_performers.png")

print("\nVisualizations created successfully!")
