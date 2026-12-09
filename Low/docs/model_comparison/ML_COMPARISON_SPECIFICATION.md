# ML Model Comparison: Data Specification & Evaluation Framework

## Executive Summary

This document defines how to compare your partner's machine learning models against our baseline time-series models for stock price prediction.

**Core Question**: Can anomaly-based features from time-series models improve ML model accuracy?

**Hypothesis**: Anomaly features (residuals, outlier flags, CI violations) provide predictive signals that enhance ML models beyond raw price/volume data.

---

## Data Architecture

### Input Data (Common Across All Models)

#### 1. Time-Series Data
```
Date, Open, High, Low, Close, Volume
```
- 1004 training observations per stock (80%)
- 251 test observations per stock (20%)
- Daily frequency, trading days only
- 500 unique stocks from S&P 500

#### 2. Train/Test Split
- **Temporal split** (not random)
- Training: 2021-11-17 to 2026-02-21
- Testing: 2026-02-22 to 2026-11-14
- Ensures no data leakage from future into past

### Baseline Model Outputs (Already Generated)

For each stock and model, we provide:

#### SARIMA Predictions (93.77% CI Coverage)
```
Date, Actual, Predicted, Upper_95, Lower_95
```
- **Residual**: Actual - Predicted
- **Outlier_Flag**: |Z-score| > 2
- **CI_Violation**: Actual outside bounds

#### AR Predictions (84.73% CI Coverage)
```
Date, Actual, Predicted, Upper_95, Lower_95
```

#### Holt-Winters Predictions (87.10% CI Coverage)
```
Date, Actual, Predicted, Upper_95, Lower_95
```

#### Prophet Predictions (82.28% CI Coverage)
```
Date, Actual, Predicted, Upper_95, Lower_95
```

---

## Feature Engineering for ML Models

### Category 1: Time-Series Baseline Features

#### Raw Price Features
```python
features = {
    'Price_Today': Actual[t],
    'Price_1DayAgo': Actual[t-1],
    'Price_5DayMA': Moving average last 5 days,
    'Price_20DayMA': Moving average last 20 days,
    'Price_60DayMA': Moving average last 60 days,
}
```

#### Volatility Features
```python
volatility_features = {
    'Returns_1Day': (Price[t] - Price[t-1]) / Price[t-1],
    'Volatility_5Day': std(returns last 5 days),
    'Volatility_20Day': std(returns last 20 days),
    'High_Low_Range': (High - Low) / Close,
}
```

#### Volume Features
```python
volume_features = {
    'Volume_Today': Volume[t],
    'Volume_Ratio': Volume[t] / Mean(Volume last 20 days),
    'Price_Volume_Corr': Correlation(returns, volume),
}
```

### Category 2: Anomaly Detection Features (from Time-Series Models)

#### SARIMA-Based Anomalies
```python
sarima_anomalies = {
    'SARIMA_Residual': Actual[t] - Predicted_SARIMA[t],
    'SARIMA_Zscore': |Residual| / std(Residuals),
    'SARIMA_Outlier': Z-score > 2 ? 1 : 0,
    'SARIMA_CI_Violation': Outside 95% CI ? 1 : 0,
    'SARIMA_Forecast_Error': |Residual| / Actual[t],
}
```

#### AR-Based Anomalies
```python
ar_anomalies = {
    'AR_Residual': Actual[t] - Predicted_AR[t],
    'AR_Zscore': |Residual| / std(Residuals),
    'AR_Outlier': Z-score > 2 ? 1 : 0,
    'AR_CI_Violation': Outside 95% CI ? 1 : 0,
}
```

#### Holt-Winters Anomalies
```python
hw_anomalies = {
    'HW_Residual': Actual[t] - Predicted_HW[t],
    'HW_Zscore': |Residual| / std(Residuals),
    'HW_Outlier': Z-score > 2 ? 1 : 0,
    'HW_CI_Violation': Outside 95% CI ? 1 : 0,
}
```

#### Isolation Forest Anomalies
```python
isolation_forest_anomalies = {
    'IF_Anomaly_Score': Multi-feature anomaly score [0-1],
    'IF_Anomaly': Score > threshold ? 1 : 0,
    'IF_Confidence': How confident is this anomaly,
}
```

#### Multi-Model Consensus
```python
consensus_features = {
    'Model_Agreement': # of models detecting anomaly (0-4),
    'Prediction_Variance': Variance across 4 model predictions,
    'Prediction_Consensus': All 4 models agree? Yes/No,
}
```

### Category 3: Stock Classification Features

#### Volatility Profile
```python
volatility_classification = {
    'Vol_Category': 'Low' | 'Medium' | 'High',
    'Vol_Score': 0.05 to 1.0 (normalized),
}
```

#### Movement Pattern Profile
```python
movement_classification = {
    'Pattern': 'Trending_Up' | 'Trending_Down' | 'Mean_Reverting' | 'Random_Walk' | 'Stationary',
    'Trend_Strength': 0.0 to 1.0 (R-squared),
    'Autocorrelation': -1.0 to 1.0,
}
```

#### Seasonality Profile
```python
seasonality_classification = {
    'Seasonality': 'No' | 'Weak' | 'Strong',
    'Seasonality_Strength': 0.0 to 1.0 (spectral ratio),
}
```

### Category 4: Baseline Predictions as Features

For ML models, use all 4 baseline predictions as features:

```python
baseline_predictions = {
    'SARIMA_Pred': Predicted value from SARIMA,
    'AR_Pred': Predicted value from AR,
    'HW_Pred': Predicted value from HW,
    'Prophet_Pred': Predicted value from Prophet,
    'Avg_Prediction': Mean of 4 models,
    'Pred_Variance': Variance across 4 predictions,
}
```

---

## Target Variable

### Primary Target: Next-Day Return Direction
```python
Target = {
    'Up': 1 if Price[t+1] > Price[t],
    'Down': 0 if Price[t+1] <= Price[t],
}
```

### Secondary Target: Magnitude of Return
```python
Target_Magnitude = (Price[t+1] - Price[t]) / Price[t]
```

### Tertiary Target: Next-Day Price
```python
Target_Price = Price[t+1]
```

---

## Comparison Strategy

### Model Variants to Train

#### Variant A: Baseline Features Only
```
Features: Price MAs, Volatility, Volume
Target: Next-day return direction
Represents: Traditional ML on market data
```

#### Variant B: Baseline + Time-Series Predictions
```
Features: Price MAs, Volatility, Volume + 4 baseline predictions
Target: Next-day return direction
Represents: Ensemble of time-series models
```

#### Variant C: Baseline + Anomaly Features
```
Features: Price MAs, Volatility, Volume + Anomaly scores/flags from all 4 models
Target: Next-day return direction
Represents: Time-series models + anomaly detection
```

#### Variant D: Baseline + Predictions + Anomalies (Full)
```
Features: ALL features from A + B + C
Target: Next-day return direction
Represents: Complete information integration
```

### Evaluation Metrics

#### Classification Metrics (for Direction Prediction)
```
Accuracy = (TP + TN) / Total
Precision = TP / (TP + FP)
Recall = TP / (TP + FN)
F1-Score = 2 * (Precision * Recall) / (Precision + Recall)
AUC-ROC = Area under ROC curve
```

#### Regression Metrics (for Price Prediction)
```
MAE = Mean Absolute Error
RMSE = Root Mean Squared Error
MAPE = Mean Absolute Percentage Error
R² = Coefficient of determination
```

#### Trading Metrics (for Strategy Evaluation)
```
Directional_Accuracy = % correct up/down predictions
Win_Rate = % profitable trades
Avg_Win = Average profit when right
Avg_Loss = Average loss when wrong
Sharpe_Ratio = Risk-adjusted returns
Max_Drawdown = Largest peak-to-trough decline
Cumulative_Return = Total return over period
```

---

## Expected Results & Hypotheses

### Hypothesis 1: Anomaly Features Improve Accuracy
**Expected**: Variant C & D should outperform Variant A & B
- Anomalies capture market regime changes
- Outlier flags highlight periods of high uncertainty
- CI violations indicate forecast reliability

### Hypothesis 2: Different Models Predict Different Anomalies
**Expected**: Multi-model consensus features (Category 4) are valuable
- SARIMA good at catching AR-pattern violations
- Prophet good at capturing seasonality anomalies
- Disagreement = model uncertainty = tradeable signal

### Hypothesis 3: Stock Classification Matters
**Expected**: ML models perform differently by stock type
- High-volatility stocks: anomalies less predictive (more noise)
- Mean-reverting stocks: anomalies highly predictive
- Trending stocks: simple trend features sufficient

### Hypothesis 4: Time-Series Predictions Beat Anomalies
**Expected**: Variant B might outperform Variant C
- Direct SARIMA/HW/Prophet outputs are strong predictors
- Anomaly features add incremental value only in combination

---

## Data Handoff Files

### For Your Partner's ML Models

#### 1. Train Features (80% of data)
```
ml_train_features.csv
Columns:
- Stock (stock symbol)
- Date
- [All Category 1-4 features listed above]
- Target_Up (next-day direction: 0/1)
- Target_Return (next-day % change)
- Target_Price (next-day price)

Rows: 500 stocks × 1004 dates = 502,000 samples
```

#### 2. Test Features (20% of data)
```
ml_test_features.csv
Same structure as train, 251 dates per stock
Rows: 500 stocks × 251 dates = 125,500 samples
```

#### 3. Baseline Predictions (Test Set Only)
```
baseline_test_predictions.csv
Columns:
- Stock
- Date
- Actual_Price
- SARIMA_Pred, AR_Pred, HW_Pred, Prophet_Pred
- SARIMA_Upper_95, SARIMA_Lower_95
- AR_Upper_95, AR_Lower_95
- HW_Upper_95, HW_Lower_95
- Prophet_Upper_95, Prophet_Lower_95
- Target_Up, Target_Return, Target_Price

Purpose: Compare your models directly against time-series baselines
```

#### 4. Stock Classifications
```
stock_classifications.csv
Columns:
- Stock
- Vol_Category, Vol_Score
- Movement_Pattern, Trend_Strength, Autocorrelation
- Seasonality_Strength, Seasonality_Category
- Model_MAE, Model_RMSE, Model_MAPE (from SARIMA)

Purpose: Analyze if ML performance varies by stock type
```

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

## Timeline & Deliverables

### Phase 1: Data Generation (Complete)
✓ SARIMA, AR, HW, Prophet predictions
✓ Anomaly detection from all 4 models
✓ Stock classification features

### Phase 2: ML Model Training (Your Partner)
- Train SVM and Random Forest on Variants A-D
- Evaluate all metrics on test set
- Analyze which features matter most

### Phase 3: Comparison & Analysis
- Compare ML vs time-series baseline
- Determine if anomalies add value
- Develop trading strategy
- Final report + presentation

---

## Contact & Questions

For clarification on features, data formats, or methodology:
- Refer to Anomaly_Analysis_Framework.ipynb
- Check ANALYSIS_FRAMEWORK_README.md
- Review model-specific EDA notebooks (SARIMA_EDA.ipynb, etc.)
