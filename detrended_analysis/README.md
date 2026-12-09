# Detrended & Deseasoned AR Analysis

## Quick Start

Run the analysis from this folder:

```bash
python detrended_ar_analysis.py
```

This single script performs the complete analysis on 2,500 stock columns.

## Files

### Main Script
- **detrended_ar_analysis.py** - Complete analysis pipeline (data load → decompose → AR fit → evaluate → visualize)

### Results
- **detrended_ar_metrics.csv** - Performance metrics for 2,475 analyzed stocks
  - Columns: ticker, detrended_mae, detrended_rmse, detrended_r2, original_mae, original_rmse, original_r2, coverage

### Visualizations
- **best_1_VTRS.2.png** - Best performing stock (Actual vs Predicted, Trend, Seasonal)
- **best_2_VTRS.png** - Second best performing stock
- **worst_1_INTC.4.png** - Worst performing stock (high volatility)
- **worst_2_NVDA.4.png** - Second worst performing stock
- **summary_statistics.png** - 4-panel distribution analysis (R², MAE, Comparison, Coverage)
- **metrics_summary_table.png** - Key metrics comparison table

## Key Findings

**Result**: Detrending & deseasoning does NOT improve AR predictions.

| Metric | Detrended | Original | Note |
|--------|-----------|----------|------|
| Mean R² | -0.1501 | 0.3525 | Detrended models perform worse |
| Stocks with R² > 0 | 681 (27.5%) | 2,161 (87.3%) | Most fail on detrended data |
| Mean Coverage | N/A | 0.9283 | High uncertainty in predictions |

**Why**: Stock prices follow a random walk. Detrending removes predictable components (trend + seasonality), leaving only noise that AR models cannot predict.

**Best performers**: Low-price, stable stocks (VTRS: R² = 0.905)
**Worst performers**: High-price, volatile or volume columns (NVDA.4: MAE = $48.99M)

## Recommendation

Use direct AR models on original prices instead of detrending. Stock price prediction requires more sophisticated approaches (non-linear models, feature engineering) due to market efficiency.
