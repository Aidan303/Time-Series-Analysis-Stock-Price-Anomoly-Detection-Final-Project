"""
Extract high-signal stocks from anomaly validation results.
These are the 49 stocks with p<0.05 at 5-day horizon.
"""
import pandas as pd
import numpy as np
from pathlib import Path

# Read validation results
root_path = Path(__file__).parent.parent
val_results = pd.read_csv(root_path / 'Anomaly_Return_Validation' / 'results' / 'anomaly_validation_results.csv')

# Filter for 5-day horizon, p < 0.05 (significant stocks)
significant = val_results[(val_results['forward_5d_significant'] == True)]
significant = significant.sort_values('forward_5d_pvalue')

print(f'\nTotal stocks analyzed: {len(val_results)}')
print(f'Significant stocks (p<0.05): {len(significant)}')
print(f'\n{"="*80}')
print(f'HIGH-SIGNAL STOCKS (Anomalies Predict 5-Day Returns)')
print(f'{"="*80}\n')

# Display top stocks
print('Top 20 by effect size:\n')
top_20 = significant.nlargest(20, 'forward_5d_cohens_d')[['stock', 'forward_5d_cohens_d', 'forward_5d_pvalue', 'forward_5d_diff']]
print(top_20.to_string(index=False))

# Save the high-signal stocks list
high_signal_stocks = sorted(significant['stock'].unique().tolist())
print(f'\n\nAll {len(high_signal_stocks)} high-signal stocks:')
print(high_signal_stocks)

# Save to file
output_file = Path(__file__).parent / 'high_signal_stocks.txt'
with open(output_file, 'w') as f:
    f.write('\n'.join(high_signal_stocks))

print(f'\n✓ Saved {len(high_signal_stocks)} high-signal stocks to: {output_file}')

# Also save as CSV for reference
csv_file = Path(__file__).parent / 'high_signal_stocks_detailed.csv'
significant.to_csv(csv_file, index=False)
print(f'✓ Saved detailed validation results to: {csv_file}')
