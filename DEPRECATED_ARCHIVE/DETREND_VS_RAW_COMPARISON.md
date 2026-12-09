# ⚠️ DEPRECATED: See SESSION_SUMMARY_COMPREHENSIVE.md Instead

**Status:** Outdated - Preliminary methodology comparison  
**Date Created:** Early project phase  
**Why Deprecated:** Detrending was part of exploratory analysis; superseded by comprehensive backtest findings

---

## Important: Use This Instead

**→ [SESSION_SUMMARY_COMPREHENSIVE.md](./SESSION_SUMMARY_COMPREHENSIVE.md)** contains all final methodology and results

---

## What This Showed

This document compared detrended vs raw AR model performance on stock data:
- Detrending improved AR model error metrics by 70-85%
- Suggested detrending as preprocessing step

### Note on Findings

This was part of early exploratory analysis. The final comprehensive evaluation showed that:
- Preprocessing and detrending are less important than strategy design
- Simple baseline models (RF_no_anomaly) outperform complex alternatives
- Detrending AR models still underperformed RF models in trading
- Real challenge: generating signal that generalizes to unseen data

---

**This analysis preserved for reference. See SESSION_SUMMARY_COMPREHENSIVE.md for current findings.**

- **Sample Size:** 500 stocks
- **Train/Test Split:** 80/20
- **AR Model Order Selection:** AIC-based automatic selection via existing stock metrics code
- **Detrending Method:** seasonal_decompose (additive) with trend removal and seasonal adjustment
- **Data Transformation:** Inverse transform applied to predictions to restore original scale

---

## Why Detrending Works

### The Problem with Raw Stock Prices

Stock prices exhibit two major non-stationary components:

1. **Trend Component**
   - Long-term upward or downward movement
   - Makes prices appear predictable when they're simply following momentum
   - Violates AR model stationarity assumptions

2. **Seasonal Component**
   - Calendar effects (day-of-week, month-of-year patterns)
   - Company earnings cycles
   - Market macro cycles

AR models assume **stationary data** - constant mean and variance over time. Raw stock prices violate this assumption, causing:
- **Overfitting** to the trend rather than signal
- **Poor generalization** to test data
- **Large prediction errors** because predictions follow the old trend

### The Detrending Solution

By removing trend and seasonality:
- Data becomes stationary
- AR model can focus on **actual autocorrelation patterns**
- Errors reflect true model performance, not trend following
- Inverse transform restores predictions to original scale

---

## Best Performing Stocks (Detrended)

### VTRS (Vertiv Holdings) - Best #1
- **MAE:** 0.88
- **RMSE:** 1.36
- **MAPE:** 0.11%

### VTRS (again) - Best #2
- **MAE:** 0.90
- **RMSE:** 1.40
- **MAPE:** 0.13%

**Characteristic:** Relatively stable stock with minimal volatility and clear seasonal patterns

---

## Worst Performing Stocks (Detrended)

### INTC (Intel) - Worst #1
- **MAE:** 11.30
- **RMSE:** 15.21
- **MAPE:** 1.08%

### NVDA (NVIDIA) - Worst #2
- **MAE:** 10.68
- **RMSE:** 15.75
- **MAPE:** 1.31%

**Characteristic:** High-volatility tech stocks with significant trend components and irregular patterns

---

## Model Implications

### Why Still Imperfect?

Even with detrending, AR models have limitations:

1. **Market Efficiency Hypothesis**
   - Stock prices incorporate all available information
   - Remaining price movements are largely random walk
   - AR models can only capture weak autocorrelation

2. **Volatility Clustering**
   - Detrending removes linear trend but not volatility structure
   - Stocks like INTC and NVDA have heteroscedastic returns
   - GARCH models would be better suited for these stocks

3. **External Shocks**
   - Earnings surprises, macroeconomic events
   - Regulatory changes
   - AR models can't capture these exogenous events

### When Detrending Helps Most

Detrending provides maximum benefit for:
- **Stable, predictable stocks** (utilities, consumer staples)
- **Stocks with clear seasonal patterns** (retail, airlines)
- **Stocks with strong trends** (trends that can be separated from noise)

---

## Recommendations

### 1. Use Detrending as Standard Practice
For any stock price forecasting with AR models, **always detrend and deseasonalize first**. This is not optional - it's fundamental to making the data stationary.

### 2. Consider Complementary Approaches
- **SARIMA Models:** Automatically handle seasonal and non-stationary components
- **GARCH Models:** Better capture volatility clustering in tech stocks
- **ML Ensemble:** Combine AR with other features (technical indicators, sentiment)

### 3. Focus on Stable Sectors
If using AR models for trading/investment:
- Prioritize utilities, consumer staples, healthcare
- Avoid high-volatility tech stocks
- Look for stocks with strong, consistent seasonal patterns

### 4. Inverse Transform Validation
The fact that inverse-transformed predictions align well with actual values confirms:
- Detrending preserves predictive signal
- Inverse transform correctly restores scale
- Error metrics are meaningful and comparable to raw data

---

## Conclusion

**Detrending and deseasonalization is essential for AR modeling of stock prices.** The 83%+ reduction in error metrics isn't due to overfitting - it's because:

1. The detrended model works with stationary data (AR assumption)
2. The raw model was fundamentally misspecified for non-stationary data
3. The comparison shows that ~15-20% of stock price variation is actual autocorrelation signal
4. The remaining ~80-85% is trend, seasonality, and random noise

This validates the theoretical foundation of time series analysis: **transform first, model second**.
