# Anomaly Return Validation Framework

## Overview

This module validates whether detected anomalies in stock price time series are predictive of future returns. It answers the critical question:

**"Do detected anomalies actually predict future price movements?"**

---

## Why This Matters

Your analysis pipeline includes:
- ✅ Time-series models (SARIMA, AR, Holt-Winter, Prophet)
- ✅ Anomaly detection framework

**But what about:** *Are these anomalies useful for trading?*

This module provides that crucial validation.

---

## Project Structure

```
Anomaly_Return_Validation/
├── anomaly_detection.py          # Anomaly detection methods
├── return_validation.py          # Return comparison statistics
├── visualization_reporting.py    # Plots and reports
├── validate_anomalies_multi.py   # Main pipeline (all 500 stocks)
├── results/                      # Output CSV files
│   └── anomaly_validation_results.csv
├── plots/                        # Visualizations
│   ├── summary_statistics.png
│   ├── anomaly_distribution.png
│   └── [stock-specific plots]
├── data/                         # Intermediate data
└── README.md                     # This file
```

---

## Methodology

### Step 1: Anomaly Detection

Detects unusual price movements using multiple methods:

1. **Z-Score Method**
   - Identifies prices >2.5 standard deviations from rolling mean
   - Window: 20 trading days

2. **Interquartile Range (IQR) Method**
   - Identifies prices outside 1.5 × IQR bounds
   - Window: 20 trading days

3. **Price Change Detection**
   - Identifies unusually large daily percentage changes
   - Threshold: >2.5 std dev of changes

4. **Consensus Approach**
   - Combines methods: flags dates flagged by 2+ methods
   - More robust than single method

### Step 2: Return Calculation

For each detected anomaly date:
- Calculate future returns at multiple horizons (5, 10, 20 trading days)
- Compare anomaly returns to normal (non-anomaly) returns
- Statistical tests: t-test, Mann-Whitney U, effect size (Cohen's d)

### Step 3: Statistical Analysis

For each stock and horizon:

| Test | Metric | Interpretation |
|------|--------|-----------------|
| **T-test** | p-value | Probability that returns are different |
| **Cohen's d** | Effect size | Magnitude of difference (0.2=small, 0.5=medium, 0.8=large) |
| **Category** | Up/Down/Neutral-bias | Direction of return predictability |
| **Return difference** | Anomaly ret - Normal ret | Actual return magnitude difference |

---

## Running the Analysis

### Quick Start

```bash
# Run full validation on all 500 stocks
cd Anomaly_Return_Validation
python validate_anomalies_multi.py
```

Expected runtime: **15-30 minutes** (depends on data size)

Output:
- `results/anomaly_validation_results.csv` - Detailed results for all stocks
- Summary statistics printed to console
- Top stocks by effect size

### Individual Stock Analysis

```python
from anomaly_detection import detect_anomalies_zscore, combine_anomaly_methods
from return_validation import validate_anomaly_returns
import pandas as pd

# Load price data
prices = pd.Series(...)  # Your price data

# Detect anomalies
anomaly_dates, all_methods = combine_anomaly_methods(prices)

# Validate returns
results = validate_anomaly_returns(
    stock_symbol='AAPL',
    prices=prices,
    anomaly_dates=anomaly_dates,
    forward_days_list=[5, 10, 20],
    verbose=True
)
```

---

## Output Files

### anomaly_validation_results.csv

Main results file with one row per stock:

| Column | Description |
|--------|-------------|
| `stock` | Stock ticker |
| `total_anomalies` | Number of anomalies detected |
| `anomaly_pct` | % of trading days flagged as anomalies |
| `forward_5d_anomaly_ret` | Avg return after anomaly (5 days) |
| `forward_5d_normal_ret` | Avg return after normal day (5 days) |
| `forward_5d_diff` | Difference (anomaly - normal) |
| `forward_5d_pvalue` | Statistical significance (t-test) |
| `forward_5d_significant` | Is p-value < 0.05? |
| `forward_5d_cohens_d` | Effect size |
| `forward_5d_category` | Up-bias / Down-bias / Neutral |
| `forward_10d_*` | Same metrics for 10-day horizon |
| `forward_20d_*` | Same metrics for 20-day horizon |

### Interpretation Guide

**Is the anomaly predictive?**
- Look at `forward_Xd_pvalue`: < 0.05 = YES, > 0.05 = NO

**How strong is the effect?**
- `forward_Xd_cohens_d`:
  - 0.2 = Small effect
  - 0.5 = Medium effect
  - 0.8+ = Large effect

**What direction?**
- `forward_Xd_category`:
  - Up-bias: Anomalies followed by higher returns
  - Down-bias: Anomalies followed by lower returns
  - Neutral: Random or no consistent direction

**How much return difference?**
- `forward_Xd_diff`: Average return difference in percentage points
  - +2.3% = Anomalies followed by 2.3% higher returns
  - -1.5% = Anomalies followed by 1.5% lower returns

---

## Interpretation: What You're Looking For

### Scenario A: Anomalies DO Predict Returns
```
Example results:
AAPL: forward_5d_pvalue=0.032, diff=+2.3%, cohens_d=0.52, category=Up-bias

Interpretation:
✓ Strong evidence (p<0.05) that anomalies in AAPL predict higher returns
✓ Medium effect size (d=0.52)
✓ Anomalies followed by +2.3% average return over next 5 days
✓ Economically actionable: "Buy when anomaly detected"
```

### Scenario B: Anomalies Don't Predict Returns
```
Example results:
MSFT: forward_5d_pvalue=0.567, diff=-0.1%, cohens_d=0.04, category=Neutral

Interpretation:
✗ No statistical evidence (p>0.05) that anomalies predict returns
✗ Negligible effect size (d=0.04)
✗ Anomaly-normal return difference is -0.1% (essentially zero)
✗ Not useful for trading: anomalies are just noise
```

### Scenario C: Sector-Dependent Effects
```
Example results:
Tech stocks: Mostly neutral (p>0.05)
Utilities: Up-bias (p<0.05, diff=+1.8%)
Healthcare: Down-bias (p<0.05, diff=-1.2%)

Interpretation:
✓ Anomalies have predictive power in some sectors but not others
✓ Consider sector-specific trading rules
```

---

## Key Metrics Explained

### P-value (Statistical Significance)
- **p < 0.05**: Statistically significant (95% confidence)
- **p < 0.01**: Highly significant (99% confidence)
- **p > 0.05**: Not significant (could be random chance)

### Cohen's d (Effect Size)
- **0 < d < 0.2**: Negligible/trivial effect
- **0.2 ≤ d < 0.5**: Small effect
- **0.5 ≤ d < 0.8**: Medium effect
- **d ≥ 0.8**: Large effect

### Return Difference
- In percentage points
- Example: 2.3% means anomaly returns average 2.3 percentage points higher than normal

---

## Expected Findings

### Realistic Scenario
- **5-15% of stocks** show statistically significant anomaly-return relationships
- **Most stocks** have small effect sizes (d < 0.3)
- **Sector clustering**: Utilities and staples more predictable than tech
- **Short horizons stronger**: 5-day predictions better than 20-day

### Why Most Stocks May Show Weak Signals
Stock prices follow approximately random walk (Efficient Market Hypothesis):
- Market quickly incorporates information
- Anomalies are price movements, not new information
- Remaining anomalies might be noise, not predictive

### When Strong Signals Expected
1. **Low-liquidity stocks**: Less efficient pricing
2. **High-volatility stocks**: Trend-following behavior
3. **Stocks with earnings anomalies**: Fundamental surprises
4. **Sector-wide events**: Sector anomalies matter more

---

## Advanced Usage

### Custom Anomaly Detection

```python
from anomaly_detection import detect_anomalies_zscore, detect_anomalies_isolation_forest

# Method 1: Z-score (simple, fast)
anomalies_z, scores = detect_anomalies_zscore(prices, threshold=2.0)

# Method 2: Isolation Forest (more sophisticated)
anomalies_if, scores = detect_anomalies_isolation_forest(prices, contamination=0.03)

# Method 3: Custom threshold
anomalies_custom, scores = detect_anomalies_zscore(prices, threshold=3.0)
```

### Custom Return Horizons

```python
from return_validation import validate_anomaly_returns

# Test multiple horizons
results = validate_anomaly_returns(
    'AAPL', prices, anomaly_dates,
    forward_days_list=[2, 5, 10, 20, 60],  # Intra-week to 3 months
    verbose=True
)
```

### Detailed Statistical Analysis

```python
from return_validation import compare_return_distributions

# Get raw returns
anom_ret = [2.3, 1.5, -0.5, 3.1, ...]
norm_ret = [0.1, -0.2, 0.3, 0.5, ...]

# Compare
stats = compare_return_distributions(anom_ret, norm_ret)
print(f"P-value: {stats['p_value']}")
print(f"Effect size: {stats['effect_size']}")
```

---

## Troubleshooting

### "No anomalies detected"
- Increase anomaly detection threshold (more permissive)
- Try different detection method (IQR vs Z-score vs changes)
- Stock might be too stable

### "Insufficient data"
- Need at least 100 trading days of data
- Need at least 3 anomalies detected
- Forward horizon (20 days) must leave room in dataset

### "All results are NaN"
- Check data loading: prices might be strings or contain NaN
- Verify date index is correct
- Try test dataset first

---

## Project Integration

### In Your Final Report
- Section 7: Validation Results
- Demonstrate that anomalies have predictive power
- Use significant stocks as case studies
- Discuss limitations (market efficiency, sector differences)

### In Your Trading Strategy
- Use anomalies as signals only for significant stocks
- Different rules for different sectors
- Consider ensemble with SARIMA predictions
- Backtest before trading

---

## Files Reference

| File | Purpose | Key Functions |
|------|---------|----------------|
| `anomaly_detection.py` | Detects anomalies | `combine_anomaly_methods()`, `detect_anomalies_zscore()` |
| `return_validation.py` | Validates returns | `validate_anomaly_returns()`, `compare_return_distributions()` |
| `visualization_reporting.py` | Creates plots | `plot_anomaly_returns_distribution()`, `generate_summary_report()` |
| `validate_anomalies_multi.py` | Main pipeline | `run_full_validation_pipeline()` |

---

## Next Steps

1. **Run pipeline**: Execute `validate_anomalies_multi.py`
2. **Review results**: Check `anomaly_validation_results.csv`
3. **Analyze top stocks**: Deep dive into significant findings
4. **Document findings**: Create final report section
5. **Integration**: Incorporate into trading strategy

---

## Questions?

Refer to the main project documentation or review specific module docstrings:

```python
from anomaly_detection import combine_anomaly_methods
help(combine_anomaly_methods)
```

---

**Status**: Ready for execution  
**Last Updated**: 2026-12-08  
**Version**: 1.0
