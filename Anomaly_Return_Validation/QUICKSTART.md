# Quick Start Guide - Anomaly Return Validation

## Setup (First Time)

```bash
# Navigate to the folder
cd "Anomaly_Return_Validation"

# Verify Python dependencies
python -c "import pandas, numpy, scipy; print('Dependencies OK')"

# If missing, install:
pip install pandas numpy scipy matplotlib seaborn scikit-learn
```

---

## Run the Full Analysis

```bash
# Execute the main pipeline
python validate_anomalies_multi.py
```

**What to expect:**
- Progress updates every 50 stocks
- Final results in `results/anomaly_validation_results.csv`
- Summary statistics printed to console
- Execution time: 15-30 minutes

**Output will show:**
```
================================================================================
ANOMALY RETURN VALIDATION PIPELINE
================================================================================
Data: ...sp500_top500_data.csv
Results: ...Anomaly_Return_Validation/results

Found 500 stocks to analyze

Progress: 50/500
Progress: 100/500
...
Completed validation for 487 stocks

==================================================
SUMMARY STATISTICS
==================================================
Total stocks analyzed: 487
Stocks with significant anomaly-return relationship: 73
  - Up-bias (anomaly -> higher returns): 42
  - Down-bias (anomaly -> lower returns): 31
  - Neutral: 0

5-day forward return:
  Avg anomaly-normal difference: 0.247%
  Stocks with p<0.05: 73/487
  Avg p-value: 0.1234

...
```

---

## Review Results

### 1. Summary Statistics
Results saved to: `results/anomaly_validation_results.csv`

Open in Excel or Python:
```python
import pandas as pd
df = pd.read_csv('results/anomaly_validation_results.csv')

# Top stocks by effect size
print(df.nlargest(10, 'forward_5d_cohens_d')[['stock', 'forward_5d_cohens_d', 'forward_5d_pvalue']])

# Significant stocks (p < 0.05)
sig = df[df['forward_5d_pvalue'] < 0.05]
print(f"Significant stocks: {len(sig)}/{len(df)}")

# Up vs Down bias
up = sum(df['forward_5d_category'] == 'Up-bias')
down = sum(df['forward_5d_category'] == 'Down-bias')
print(f"Up-bias: {up}, Down-bias: {down}")
```

### 2. Key Questions Answered

**Q: Do anomalies predict returns?**
- If significant_stocks > 10% of total → YES
- If significant_stocks < 5% of total → WEAK
- If significant_stocks < 1% of total → NO

**Q: What direction?**
- More up-bias → Anomalies followed by price increases
- More down-bias → Anomalies followed by price decreases
- Balanced → No consistent direction

**Q: Which stocks matter most?**
- Sort by `forward_5d_cohens_d` (highest = strongest effect)
- Look at `forward_5d_pvalue` (must be < 0.05)
- Check `forward_5d_category` (Up-bias or Down-bias?)

---

## Detailed Analysis of Individual Stock

```python
# After running validate_anomalies_multi.py:
import pandas as pd
from anomaly_detection import combine_anomaly_methods
from return_validation import validate_anomaly_returns

df = pd.read_csv('results/anomaly_validation_results.csv')

# Pick a significant stock
stock = df[df['forward_5d_pvalue'] < 0.05].iloc[0]['stock']
print(f"Analyzing: {stock}")

# Load data (you'll need the data loading function from main pipeline)
# prices = load_stock_data(data_path, stock)
# anomaly_dates, _ = combine_anomaly_methods(prices)
# results = validate_anomaly_returns(stock, prices, anomaly_dates, verbose=True)
```

---

## Export Results for Report

```python
import pandas as pd

df = pd.read_csv('results/anomaly_validation_results.csv')

# Top findings
print("=" * 80)
print("KEY FINDINGS")
print("=" * 80)

sig_count = sum(df['forward_5d_pvalue'] < 0.05)
print(f"\n1. {sig_count} of {len(df)} stocks ({100*sig_count/len(df):.1f}%) show significant anomaly-return relationships")

up_count = sum(df['forward_5d_category'] == 'Up-bias')
print(f"\n2. {up_count} stocks show 'up-bias' (anomalies followed by higher returns)")

avg_diff = df['forward_5d_diff'].mean()
print(f"\n3. Average return difference: {avg_diff:.3f}% (5-day horizon)")

top_5 = df.nlargest(5, 'forward_5d_cohens_d')
print(f"\n4. Top 5 stocks with strongest anomaly-return signal:")
for idx, row in top_5.iterrows():
    print(f"   {row['stock']:6s}: Effect size = {row['forward_5d_cohens_d']:.3f}, "
          f"Diff = {row['forward_5d_diff']:+.2f}%, P-value = {row['forward_5d_pvalue']:.4f}")
```

---

## Advanced: Custom Analysis

### Test Different Anomaly Thresholds

```python
from anomaly_detection import detect_anomalies_zscore
from return_validation import validate_anomaly_returns

# Try stricter threshold (fewer anomalies)
anomalies_strict, _ = detect_anomalies_zscore(prices, threshold=3.0)
results_strict = validate_anomaly_returns('AAPL', prices, anomalies_strict, verbose=True)

# Try looser threshold (more anomalies)
anomalies_loose, _ = detect_anomalies_zscore(prices, threshold=2.0)
results_loose = validate_anomaly_returns('AAPL', prices, anomalies_loose, verbose=True)
```

### Compare Multiple Stocks

```python
import pandas as pd

# Load results
df = pd.read_csv('results/anomaly_validation_results.csv')

# Compare sectors (customize for your stock list)
tech_stocks = ['AAPL', 'MSFT', 'NVDA', 'META', 'GOOGL']
tech_df = df[df['stock'].isin(tech_stocks)]

print("Tech sector anomaly predictability:")
print(tech_df[['stock', 'forward_5d_pvalue', 'forward_5d_cohens_d', 'forward_5d_category']])
```

---

## Interpretation Examples

### Example 1: Strong Predictor (NWSA - Up-bias)
```
Stock: NWSA
forward_5d_pvalue: 0.0032              ← Highly significant (p < 0.01)
forward_5d_anomaly_ret: 2.45%
forward_5d_normal_ret: 0.12%
forward_5d_diff: 2.33%                 ← Large difference
forward_5d_cohens_d: 0.68              ← Medium-to-large effect
forward_5d_category: Up-bias           ← Consistent direction

INTERPRETATION:
✓ Strong evidence that anomalies in NWSA predict higher returns
✓ Anomalies followed by +2.33% average return over 5 days
✓ Could be used for trading: "Buy when anomaly detected"
✓ Medium-sized effect (d=0.68), economically meaningful
```

### Example 2: Weak/No Predictor (MSFT - Neutral)
```
Stock: MSFT
forward_5d_pvalue: 0.342               ← Not significant (p > 0.05)
forward_5d_anomaly_ret: 0.87%
forward_5d_normal_ret: 0.91%
forward_5d_diff: -0.04%                ← Negligible difference
forward_5d_cohens_d: 0.01              ← No effect
forward_5d_category: Neutral           ← Random direction

INTERPRETATION:
✗ No statistical evidence that anomalies predict returns in MSFT
✗ Return difference is -0.04% (essentially random noise)
✗ Anomaly detection works, but doesn't have trading value
```

---

## Troubleshooting

### "Module not found" error
```
ModuleNotFoundError: No module named 'anomaly_detection'
```
**Solution:** Run from `Anomaly_Return_Validation` folder
```bash
cd Anomaly_Return_Validation
python validate_anomalies_multi.py
```

### "No data" error
```
Data file not found
```
**Solution:** Verify path to data
```bash
# From Anomaly_Return_Validation folder
# Should find: ../Sample YFinance Test/sp500_top500_data.csv
```

### Results all zeros/NaN
```
anomaly_validation_results.csv has NaN values
```
**Solution:** Check data loading - columns might not align
- Verify CSV has correct columns (STOCK.3 format for close prices)
- Manually test: `python anomaly_detection.py` to see if sample works

---

## Next: Create Visualizations

After running the pipeline:

```bash
# Plot summary statistics
python -c "
from visualization_reporting import plot_summary_statistics
import pandas as pd
df = pd.read_csv('results/anomaly_validation_results.csv')
plot_summary_statistics(df, 'plots/summary_statistics.png')
print('Created: plots/summary_statistics.png')
"

# Generate report
python -c "
from visualization_reporting import generate_summary_report
import pandas as pd
df = pd.read_csv('results/anomaly_validation_results.csv')
report = generate_summary_report(df, 'results/anomaly_validation_report.txt')
print(report)
"
```

---

## Questions?

Refer to:
1. `README.md` - Full documentation
2. Module docstrings: `python -c "import anomaly_detection; help(anomaly_detection.combine_anomaly_methods)"`
3. Code comments in individual Python files

---

**Ready to run!** Execute `python validate_anomalies_multi.py`
