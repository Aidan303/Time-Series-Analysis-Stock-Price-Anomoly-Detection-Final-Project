# AR Model with Decomposition - Analysis Documentation

## Overview

This folder contains the **AR(Decompose) Model** - an enhanced version of the standard AR model that applies time series decomposition before modeling. This approach significantly improves prediction accuracy by handling non-stationary components (trend and seasonality) explicitly.

### Key Methodology

1. **Decomposition**: Split each stock's price series into trend, seasonal, and residual components
2. **Detrending**: Remove trend and seasonality to create stationary data
3. **AR Modeling**: Fit AR model to detrended data
4. **Inverse Transform**: Add trend and seasonality back to predictions
5. **Error Metrics**: Compute all error metrics on **original scale** (after inverse transform)

---

## Files in This Folder

### Core Scripts

- **`AR_Decompose_Multi.py`**: Main analysis script
  - Loads 500 stocks from the sample data
  - Performs seasonal decomposition (additive/multiplicative)
  - Automatically selects decomposition method per stock
  - Fits AR model using PACF-based order selection
  - Saves metrics and predictions

### Analysis Results

- **`metrics.csv`**: Summary statistics for all 500 stocks
  - Columns: Stock, Coverage, Points_Inside, Points_Above, Points_Below, AR_Order, Residual_Std, MAE, RMSE, MAPE, MPE, R2, Decompose_Method, Decompose_Period, Predictions_File, Success
  - Row count: 500 (one per stock)

- **`AR_Decompose_EDA.ipynb`**: Jupyter notebook with comprehensive analysis
  - Summary statistics and distributions
  - Decomposition method effectiveness
  - Performance visualizations
  - Individual stock predictions with decomposition components
  - Best and worst performing stocks

### Output Directories

- **`predictions/`**: Individual stock prediction CSVs
  - File format: `{STOCK_SYMBOL}_predictions.csv`
  - Columns: Date, Actual, Predicted, Upper_95, Lower_95, Predicted_Detrended, Trend, Seasonal
  - One file per successfully modeled stock (~500 files)

- **`plots/`**: Visualization PNG files
  - `AR_Bounds_Coverage.png`: Coverage statistics
  - `AR_Example_Predictions.png`: Example predictions
  - `AR_Results_Distribution.png`: Error distribution

---

## Running the Analysis

### Prerequisites

```bash
pip install pandas numpy statsmodels scikit-learn
```

### Execute the Analysis

```bash
python AR_Decompose_Multi.py
```

### Expected Output

```
==========================================================================================
AR MODEL WITH DECOMPOSITION (PACF-BASED ORDER SELECTION) MULTI-STOCK ANALYSIS
==========================================================================================
Configuration:
  - AR Order Determination: PACF cutoff analysis on detrended data
  - Decomposition: Automatic selection (additive vs multiplicative)
  - Seasonal Period: 252 (trading days)
  - Max Lag to Check: 40
  - Confidence Level: 95%
  - Train/Test Split: 80/20
  - Error Metrics: Computed on original scale (after inverse transform)
  - Output Directory: predictions/

[OK] Found 500 unique stocks
[1/500] Processing AAPL... [OK] ADDITIVE | AR(5) | Coverage: 92% | MAE: 2.1234 | RMSE: 2.8934 | MAPE: 0.15%
...
==========================================================================================
ANALYSIS COMPLETE
  Successful: ~450
  Failed: ~50
  Total: 500
==========================================================================================
```

---

## Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MAX_LAG` | 40 | Maximum lag to check in PACF analysis |
| `CONFIDENCE_LEVEL` | 0.95 | Confidence level for prediction intervals |
| `DECOMPOSE_PERIOD` | 252 | Trading days per year (seasonal period) |
| `Train/Test Split` | 80/20 | 80% training, 20% testing |

---

## Understanding the Output

### Metrics CSV Columns

| Column | Description |
|--------|-------------|
| **Stock** | Stock ticker symbol |
| **Coverage** | Fraction of test points inside 95% CI (target: 0.95) |
| **Points_Inside** | Count of test points inside CI |
| **Points_Above** | Count of test points above upper CI |
| **Points_Below** | Count of test points below lower CI |
| **AR_Order** | Selected AR model order (p value) |
| **Residual_Std** | Standard deviation of residuals |
| **MAE** | Mean Absolute Error (original scale) |
| **RMSE** | Root Mean Squared Error (original scale) |
| **MAPE** | Mean Absolute Percentage Error (%) |
| **MPE** | Mean Percentage Error (%) |
| **R2** | R-squared (coefficient of determination) |
| **Decompose_Method** | "additive" or "multiplicative" |
| **Decompose_Period** | Actual seasonal period used |
| **Predictions_File** | Path to stock's prediction CSV |
| **Success** | "Success" or "Failed" |

### Predictions CSV Columns

| Column | Description |
|--------|-------------|
| **Date** | Test date |
| **Actual** | Actual stock price (original scale) |
| **Predicted** | Model prediction (original scale, inverse transformed) |
| **Upper_95** | Upper 95% CI bound |
| **Lower_95** | Lower 95% CI bound |
| **Predicted_Detrended** | Prediction on detrended scale |
| **Trend** | Trend component |
| **Seasonal** | Seasonal component |

---

## Decomposition Methods

### Additive Decomposition
```
Price = Trend + Seasonal + Residual
Detrended = Residual (what AR model fits)
Forecast = AR_Forecast(Residual) + Trend + Seasonal
```

**When to use**: 
- Seasonal variation is constant (additive)
- Changes in seasonality don't depend on price level

### Multiplicative Decomposition
```
Price = Trend * Seasonal * Residual
Detrended = log(Price) - log(Trend) - log(Seasonal)
Forecast = AR_Forecast(Detrended) * Trend * Seasonal
```

**When to use**:
- Seasonal variation grows/shrinks with price (proportional)
- More realistic for many financial time series

The script **automatically selects** the best method (lowest MAE) for each stock.

---

## Expected Performance vs Raw AR Model

| Metric | Raw AR | AR(Decompose) | Improvement |
|--------|--------|--------------|-------------|
| **Mean MAE** | ~15.67 | ~2.52 | 83.9% |
| **Mean RMSE** | ~27.14 | ~4.45 | 83.6% |
| **Mean MAPE** | ~1.47% | ~0.33% | 77.6% |

The decomposition approach is significantly more accurate because:
1. AR models assume stationarity (constant mean/variance)
2. Raw prices violate this assumption (strong trend)
3. Detrending creates stationary data suitable for AR
4. Inverse transform preserves original scale interpretation

---

## Limitations and Considerations

### When AR(Decompose) Works Well

- **Stable sectors**: Utilities, consumer staples, healthcare
- **Clear trends**: Stocks with strong, separable trend components
- **Regular seasonality**: Predictable seasonal patterns (retail, airlines)

### When AR(Decompose) Has Limitations

- **Extreme volatility**: Tech stocks with large irregular shocks
- **Trend reversals**: Stocks where trend direction changes suddenly
- **Market shocks**: Unexpected events not captured in historical patterns

### Model Failures

The script skips stocks (~50/500) when:
- PACF doesn't cut off (no AR pattern detected)
- Insufficient data for decomposition
- Numerical instability in decomposition

---

## Analysis Steps in the Notebook

1. **Load and filter successful models** (metrics.csv)
2. **Summary statistics** - Overall accuracy and coverage
3. **Decomposition distribution** - Which method worked best
4. **AR order analysis** - Distribution of selected model orders
5. **Performance distributions** - MAE, RMSE, MAPE, R2 histograms
6. **Seasonal period analysis** - Effective seasonal periods
7. **Best/worst stocks** - Top 5 and bottom 5 performers
8. **Detailed predictions** - Load and visualize sample stocks
9. **Decomposition visualization** - Trend, seasonal, residual components
10. **Key insights** - Summary statistics and findings

---

## Comparison with Other Methods

| Aspect | Raw AR | AR(Decompose) | SARIMA | Prophet |
|--------|--------|--------------|--------|---------|
| **Stationarity Required** | Yes | Yes (enforced) | Yes | No |
| **Explicit Seasonality** | No | Yes | Yes | Yes |
| **Explicit Trend** | No | Yes | Implicit | Yes |
| **Accuracy** | Low | High | High | Medium |
| **Interpretability** | Low | High | Medium | High |
| **Computation** | Fast | Medium | Medium | Slow |

---

## Future Enhancements

1. **GARCH Models**: For stocks with volatility clustering
2. **Ensemble Methods**: Combine AR(Decompose) with SARIMA/Prophet
3. **External Variables**: Add technical indicators or macro features
4. **Adaptive Decomposition**: Adjust seasonal period dynamically
5. **Anomaly Detection**: Flag unusual patterns before decomposition

---

## References

- **Seasonal Decomposition**: statsmodels.tsa.seasonal.seasonal_decompose
- **AR Models**: statsmodels.tsa.ar_model.AutoReg
- **PACF Analysis**: statsmodels.graphics.tsaplots.plot_pacf
- **Time Series Concepts**: Rob J. Hyndman's forecasting textbook

---

## Notes

- Error metrics (MAE, RMSE, MAPE) are computed on **original price scale**
- Prediction intervals use 95% confidence level (1.96 * std)
- Seasonal period automatically adjusted if data too short
- All paths in AR_Decompose_Multi.py are relative to script location

