# Anomaly Detection & Stock Insights Analysis Framework

## Overview

This framework identifies outliers and classifies stock behavior using all available time-series models (SARIMA, AR, HW, Prophet). The analysis produces multiple output formats optimized for machine learning model comparison.

## Workflow & Priorities

### Priority 1: Anomaly Identification
Detects outliers using three complementary methods:

1. **Residual-Based Detection**
   - Calculate residuals: Actual - Predicted
   - Standardize using Z-scores (Z = (residual - mean) / std)
   - Flag anomalies where |Z| > 2 (95% confidence)
   - Applied to all 4 models (SARIMA, AR, HW, Prophet)

2. **Confidence Interval Violations**
   - Track when actual prices exceed 95% CI bounds
   - Distinguish above-CI and below-CI violations
   - Indicates forecast failure severity

3. **Isolation Forest (Multi-Feature)**
   - Input features: Price momentum, residual magnitude, anomaly score
   - Contamination parameter: 10% (expects ~10% anomalies)
   - Captures complex multi-dimensional anomalies

### Priority 2: Stock Classification
Classify all 500 stocks across three dimensions:

1. **Volatility Classification**
   - Low: Price volatility < 15%
   - Medium: 15-30%
   - High: > 30%
   - Metric: Coefficient of variation (std/mean)

2. **Movement Pattern Classification**
   - **Trending_Up**: Strong positive slope (R² > 0.6, positive trend)
   - **Trending_Down**: Strong negative slope (R² > 0.6, negative trend)
   - **Mean_Reverting**: Negative autocorrelation (mean-reversion pattern)
   - **Stationary**: Flat, low variance
   - **Random_Walk**: No clear pattern

3. **Seasonality Strength**
   - No Seasonality: Spectral power ratio < 5%
   - Weak: 5-15%
   - Strong: > 15%
   - Based on FFT analysis at 21-day trading period

### Priority 3: Temporal Pattern Analysis
Extract time-series characteristics:
- Trend slope and strength (R²)
- Autocorrelation (mean-reversion indicator)
- Seasonality ratio (frequency-domain power)
- Residual statistics across all models

## Output Files

### Stock_Features/
**Stock_Classification_Features.csv**
- One row per stock (500 rows)
- Columns: Volatility category, Movement pattern, Seasonality strength
- Model performance metrics: MAE, RMSE, MAPE (from SARIMA)
- Use this for ML feature engineering

### Anomaly_Analysis/
**[Stock]_Anomalies_[Model].csv** (for each stock × 4 models = 2000 files)
- Date-indexed anomalies for each stock
- Columns: Date, Actual, Predicted, Residual, Z-score, Outlier_Flag, CI_Violation
- Isolation Forest scores for multi-feature anomalies

### ML_Comparison_Data/
**Formatted data for machine learning models:**
- Train/Test splits matching time-series analysis
- Anomaly flags and features per sample
- Model predictions from all 4 baselines
- Ready for direct comparison with your partner's ML models

## Key Insights

### Why Multiple Detection Methods?
1. **Residual Z-scores** catch univariate extreme deviations
2. **CI violations** measure forecast collapse
3. **Isolation Forest** finds complex anomaly patterns (price momentum + residuals)
4. **Combining all three** provides robust anomaly detection

### Stock Classifications Enable
- **ML feature engineering**: Use as input features or clustering labels
- **Strategy differentiation**: Different trading rules per stock type
- **Model selection**: ML model choice based on stock characteristics
- **Backtesting**: Compare strategy performance across classifications

## Usage for ML Comparison

### Step 1: Load Stock Features
```python
stock_features = pd.read_csv('Stock_Features/Stock_Classification_Features.csv')
# 500 stocks with volatility, pattern, seasonality, model metrics
```

### Step 2: Load Anomalies (Optional - more granular)
```python
# Load time-indexed anomalies for feature engineering
anomalies = pd.read_csv('Anomaly_Analysis/AAPL_Anomalies_SARIMA.csv')
# Features: Date, Actual, Predicted, Residual, Z-score, Outlier, CI_Violation
```

### Step 3: Train ML Models
- Compare "baseline" (time-series model predictions alone)
- Compare "with anomalies" (time-series predictions + anomaly features)
- Measure if anomaly features improve directional accuracy, MSE, MAE

### Step 4: Evaluate
- Baseline: SARIMA predictions vs actual
- ML: Your model vs actual
- **Question**: Do anomaly features + ML beat time-series alone?

## Model Comparison Strategy

### Baseline Models (Already Trained)
| Model | Type | Coverage | Key Feature |
|-------|------|----------|-------------|
| SARIMA | Time-Series | 93.77% | Data-driven AR/MA/diff |
| AR | Time-Series | 84.73% | Simple, fast AR model |
| HW | Time-Series | 87.10% | Trend + seasonality |
| Prophet | Time-Series | 82.28% | Robust, 100% success |

### Your Partner's ML Models (Coming)
- SVM (Support Vector Machine)
- Random Forest
- Both trained on: price, volume, anomaly flags, stock features

### Comparison Metrics
1. **Directional Accuracy**: % correct buy/sell signals
2. **MSE/MAE**: Raw error magnitude
3. **MAPE**: Percentage error (better for trading)
4. **Sharpe Ratio**: Risk-adjusted returns if used in trading

## Anomaly Types to Watch For

### Type 1: Residual Outliers
- Single-day extreme prediction errors
- Indicate unexpected price movements
- Common at earnings announcements, market shocks

### Type 2: CI Violations
- Points outside 95% confidence bounds
- Suggests model uncertainty
- More frequent in high-volatility periods

### Type 3: Multi-Feature Anomalies (Isolation Forest)
- Unusual combinations of price, momentum, residuals
- May indicate structural market changes
- Less obvious than single-metric outliers

## Extending the Analysis

### Optional: Anomaly Categorization
- **Market Events**: Volume spikes, gap moves
- **Mean-Reversion Opportunities**: Deviation from trend, quick rebounds
- **Regime Changes**: Sudden shift in volatility or correlation
- **Noise**: Minor residuals, within normal variation

### Optional: Time-to-Next-Anomaly
- Track if anomalies cluster or spread over time
- Predictive value for strategy optimization

### Optional: Cross-Model Agreement
- Anomaly detected by multiple models = higher confidence
- Different models detecting different anomalies = model uncertainty

## Files Generated

```
Final Project/
├── Anomaly_Analysis_Framework.ipynb  ← Run this first
├── Stock_Features/
│   └── Stock_Classification_Features.csv
├── Anomaly_Analysis/
│   ├── [Stock]_Anomalies_SARIMA.csv
│   ├── [Stock]_Anomalies_AR.csv
│   ├── [Stock]_Anomalies_HW.csv
│   └── [Stock]_Anomalies_Prophet.csv
└── ML_Comparison_Data/
    ├── Train_Features.csv
    ├── Test_Features.csv
    └── Baseline_Predictions.csv
```

## Next Steps

1. **Run Anomaly_Analysis_Framework.ipynb** to generate all outputs
2. **Review Stock_Classification_Features.csv** for initial patterns
3. **Share outputs with partner** for ML model training
4. **Compare baseline models** to your partner's ML models
5. **Analyze if anomalies improve predictions** (project goal)
6. **Develop trading strategy** using best-performing approach

## Questions for Your Partner

- Which anomaly features are most predictive?
- Do ML models outperform time-series with anomaly features?
- Are certain stock classifications better suited for specific models?
- Can we combine time-series forecasts + ML predictions for better results?

---

**Goal**: Determine if anomaly detection + machine learning beats baseline time-series models for stock price prediction and trading signals.
