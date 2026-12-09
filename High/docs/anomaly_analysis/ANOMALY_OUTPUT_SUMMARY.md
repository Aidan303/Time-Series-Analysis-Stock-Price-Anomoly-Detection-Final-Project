# Anomaly Detection & ML Comparison Outputs - Ready for Partner

## Execution Summary

**Status**: ✓ COMPLETE

The Anomaly_Analysis_Framework.ipynb has successfully generated all outputs for machine learning model comparison.

**Execution Date**: 2026-12-07
**Total Stocks Processed**: 500
**Models Analyzed**: SARIMA, AR, Holt-Winters, Prophet

---

## Output Files Generated

### 1. Stock Classification Features
**File**: `Stock_Features/Stock_Classification_Features.csv`

**Purpose**: Master feature matrix for all 500 stocks

**Columns**:
- `Price_Volatility`: Price coefficient of variation (%)
- `Return_CV`: Return coefficient of variation (%)
- `Volatility_Category`: Low (<15%) | Medium (15-30%) | High (>30%)
- `Trend_Slope`: Linear regression slope
- `Trend_Strength`: R-squared of trend fit [0-1]
- `Autocorrelation`: Price return autocorrelation
- `Movement_Pattern`: Trending_Up | Trending_Down | Mean_Reverting | Random_Walk | Stationary
- `Seasonality_Ratio`: FFT power ratio at 21-day frequency (%)
- `Seasonality_Strength`: No | Weak | Strong
- `SARIMA_MAE`: Mean Absolute Error from SARIMA baseline
- `SARIMA_RMSE`: Root Mean Squared Error from SARIMA baseline
- `SARIMA_MAPE`: Mean Absolute Percentage Error from SARIMA baseline

**Shape**: 500 rows (one per stock) × 13 columns

**Use Case**: Input features for ML model training, stock segmentation, strategy differentiation

---

### 2. Individual Stock Anomaly Files
**Directory**: `Anomaly_Analysis/`

**File Pattern**: `{STOCK}_Anomalies_{MODEL}.csv`

**Example Files**:
- AAPL_Anomalies_SARIMA.csv
- AAPL_Anomalies_AR.csv
- AAPL_Anomalies_HW.csv
- AAPL_Anomalies_Prophet.csv

**Total Files**: 1,996 (499 stocks × 4 models; excludes stocks missing in some models)

**Columns per File**:
- `Date`: Trading date
- `Actual`: Actual stock price
- `Predicted`: Model prediction
- `Residual`: Actual - Predicted
- `Abs_Residual`: Absolute residual value
- `Residual_Pct`: Percentage error
- `Residual_Zscore`: Standardized residual (mean=0, std=1)
- `{MODEL}_Outlier`: Boolean flag (|Z-score| > 2 = 95% confidence)
- `{MODEL}_Anomaly_Score`: Absolute Z-score
- `{MODEL}_CI_Violation`: True if outside 95% confidence interval
- `{MODEL}_Above_CI`: True if above upper bound
- `{MODEL}_Below_CI`: True if below lower bound

**Rows per Stock**: 1,255 (251 test period observations)

**Use Case**: Detailed anomaly inspection, model comparison per stock, residual analysis, outlier detection

---

### 3. ML Comparison Datasets
**Directory**: `ML_Comparison_Data/`

#### File 1: `Train_Features.csv`
- **Purpose**: Training data for ML models
- **Rows**: 804,000+ (80% of all data)
- **Date Range**: Historical (up to ~2026-02-21)

#### File 2: `Test_Features.csv`
- **Purpose**: Test/validation data for performance comparison
- **Rows**: 201,000+ (20% most recent data)
- **Date Range**: Recent (from ~2026-02-22 to 2026-11-14)

**Common Columns in Both Files**:
- `Stock`: Stock symbol (AAPL, MSFT, etc.)
- `Date`: Trading date
- `Actual`: Actual closing price
- `SARIMA_Pred`, `AR_Pred`, `HW_Pred`, `Prophet_Pred`: Baseline model predictions
- `SARIMA_Upper_95`, `SARIMA_Lower_95`: 95% confidence interval bounds (and same for other models)
- `SARIMA_Outlier`, `AR_Outlier`, `HW_Outlier`, `Prophet_Outlier`: Anomaly flags from each model

**Use Case**: Direct ML model training/testing, baseline comparison, feature engineering

---

## Stock Classification Summary

### Volatility Distribution
- **Low**: 392 stocks (78.4%) - Stable, predictable pricing
- **Medium**: 82 stocks (16.4%) - Moderate volatility
- **High**: 25 stocks (5.0%) - Volatile, noisy prices

### Movement Pattern Distribution
- **Random_Walk**: 331 stocks (66.2%) - No clear trend or mean-reversion
- **Trending_Up**: 103 stocks (20.6%) - Strong upward momentum
- **Trending_Down**: 33 stocks (6.6%) - Downward trend
- **Stationary**: 32 stocks (6.4%) - Flat, stable prices
- **Mean_Reverting**: < 1% - Very few pure mean-reverting stocks

### Seasonality Distribution
- **No Seasonality**: ~95% of stocks - Minimal periodic patterns
- **Weak Seasonality**: ~4-5% of stocks - Some 21-day trading period patterns
- **Strong Seasonality**: < 1% of stocks - Pronounced seasonal components

---

## Anomaly Detection Summary

### Detection Methods Implemented

1. **Residual-Based Outliers**
   - Z-score threshold: |Z| > 2 (95% confidence)
   - Identifies single-day extreme prediction errors
   - Applied to all 4 models

2. **Confidence Interval Violations**
   - Flags actual prices outside 95% CI bounds
   - Tracks above/below violations separately
   - Indicates forecast failure severity

3. **Model Disagreement**
   - Multiple models detecting same anomaly = higher confidence
   - Different models detecting different anomalies = model uncertainty
   - Feature: Track which models agree on anomalies

### Expected Anomaly Rates (Test Period)
- **SARIMA Outliers**: ~5-7% of observations (varies by stock)
- **AR Outliers**: Similar rate but different stocks
- **HW Outliers**: Comparable to AR
- **Prophet Outliers**: Generally lower rates (more conservative)

---

## Ready for ML Model Training

### Your Partner's Next Steps

1. **Load Features**
   ```python
   train = pd.read_csv('ML_Comparison_Data/Train_Features.csv')
   test = pd.read_csv('ML_Comparison_Data/Test_Features.csv')
   stock_features = pd.read_csv('Stock_Features/Stock_Classification_Features.csv')
   ```

2. **Choose Feature Set**
   - **Option A**: Use only baseline predictions (SARIMA_Pred, AR_Pred, HW_Pred, Prophet_Pred)
   - **Option B**: Add stock classification features (Volatility_Category, Movement_Pattern, etc.)
   - **Option C**: Include anomaly flags (SARIMA_Outlier, AR_Outlier, etc.)
   - **Option D**: Full feature set (combinations of A+B+C)

3. **Define Target Variable**
   - **Classification**: Next-day return direction (Up/Down)
   - **Regression**: Next-day price or percentage change
   - **Recommendation**: Classification is cleaner for trading signals

4. **Train ML Models**
   - SVM with RBF kernel (handles non-linear relationships)
   - Random Forest (feature importance analysis)
   - Optional: Gradient Boosting for comparison

5. **Evaluate Against Baseline**
   ```
   Baseline SARIMA Performance: 93.77% average CI coverage
   Your ML Performance: Expected to beat baseline if anomaly features are predictive
   Success Metric: 1-5% improvement on directional accuracy or MSE
   ```

---

## Hypothesis Testing Framework

### Primary Hypothesis
**"Anomaly features from time-series models improve ML prediction accuracy"**

**Test**: Compare ML models trained with vs without anomaly flags
- Variant A: Only baseline predictions → Baseline accuracy
- Variant C: Add anomaly flags → Improved accuracy expected if hypothesis true
- Improvement threshold: >1% on directional accuracy = success

### Secondary Questions
1. Which anomaly detection method is most predictive?
2. Do different stocks require different models?
3. Can anomalies predict magnitude of moves (not just direction)?
4. What's the optimal anomaly threshold (currently |Z| > 2)?

---

## File Locations for Sharing

**To share with partner:**

```
Final Project/
├── Stock_Features/
│   └── Stock_Classification_Features.csv (105 KB)
├── ML_Comparison_Data/
│   ├── Train_Features.csv (~500 MB)
│   ├── Test_Features.csv (~125 MB)
│   └── Baseline_Predictions.csv (optional, can be derived)
└── Anomaly_Analysis/ (optional, for detailed inspection)
    └── [2000 CSV files, 1 per stock/model]
```

**Recommended Share Package**: 
- Definitely share: Stock_Features/ + ML_Comparison_Data/
- Optional: Anomaly_Analysis/ (use if partner wants detailed anomaly inspection)
- Skip: Anomaly_Analysis_Framework.ipynb (notebook for reference only)

---

## Documentation References

- **ANALYSIS_FRAMEWORK_README.md**: Complete workflow and feature descriptions
- **ML_COMPARISON_SPECIFICATION.md**: Data schema, evaluation metrics, expected results
- **MODEL_COMPARISON_COMPREHENSIVE.md**: Baseline model performance (SARIMA: 93.77% coverage)
- **MODEL_COMPARISON_QUICK_REFERENCE.md**: Quick performance lookup table

---

## Success Criteria

### Minimum Success
- ML models beat time-series baseline on accuracy
- Anomaly features improve ML accuracy by 1-2%

### Strong Success
- Anomaly features improve accuracy by 5%+
- Specific stock types show anomalies highly predictive
- Trading strategy using ML + anomalies outperforms time-series alone

### Exceptional Success
- Identify clear patterns in anomalies predictive of large moves
- Different ML models excel on different stock types
- Ensemble combining time-series + ML beats both alone

---

## Questions for Analysis

1. **Which anomaly features are most important?** (Feature importance ranking)
2. **Do different stocks require different models?** (Performance by volatility/pattern)
3. **Can anomalies predict extreme moves?** (Tail risk analysis)
4. **Is model disagreement predictive?** (Multi-model consensus value)
5. **What's the optimal feature set?** (Variant A/B/C/D comparison)

---

## Timeline

- **Phase 1**: Data Generation ✓ COMPLETE
- **Phase 2**: ML Model Training (Partner's work)
- **Phase 3**: Comparison & Analysis (Joint)
- **Phase 4**: Strategy Development & Report (Joint)

---

**Generated**: 2026-12-07
**Framework Version**: Complete
**Status**: Ready for Partner Handoff
