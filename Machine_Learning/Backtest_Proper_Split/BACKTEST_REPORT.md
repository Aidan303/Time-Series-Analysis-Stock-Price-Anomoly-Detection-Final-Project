# Proper Backtest Evaluation Report

## Executive Summary

A comprehensive backtest was conducted using a **proper temporal train/validation/test split** to evaluate the predictive models on completely held-out data. This addresses the data leakage issue in previous backtests.

**Key Finding**: Models show **negative predictive power** on out-of-sample data. The buy-and-hold benchmark significantly outperforms both ML strategies.

---

## Data Split Strategy

### Temporal Structure
- **Full Dataset Period**: 2025-11-18 to 2026-11-10 (357 days)
- **Training Set**: 2025-11-18 to 2026-06-20 (61.3% = 71,266 samples)
- **Validation Set**: 2026-06-20 to 2026-08-30 (19.2% = 22,275 samples)
- **Test/Backtest Set**: 2026-08-30 to 2026-11-10 (19.6% = 22,770 samples)

### Stocks and Coverage
- 495 stocks tracked across all periods
- Equal temporal coverage for all stocks

### Critical Improvement
✓ **Models were trained only on training data**
✓ **Backtest uses completely unseen test period**
✓ **No data leakage or look-ahead bias**

---

## Model Performance on Test Set

### Target Variable Statistics (Out-of-Sample)
| Metric | Value |
|--------|-------|
| Mean Return | 0.3320% |
| Std Deviation | 5.5184% |
| Min Return | -44.5695% |
| Max Return | 79.1566% |
| % Positive Days | 54.3% |

### Model Accuracy Metrics (Regression)

#### Random Forest Model
| Metric | Baseline | Anomaly Detection |
|--------|----------|------------------|
| RMSE | 5.6025 | 6.1323 |
| MAE | 3.8615 | 4.1911 |
| R² | -0.0308 | -0.2349 |

**Interpretation**: 
- Negative R² means the models perform **worse than a simple mean prediction**
- Baseline model is better than anomaly detection model
- Models are not capturing predictable patterns in test data

#### SVM Model
| Metric | Baseline | Anomaly Detection |
|--------|----------|------------------|
| RMSE | 5.5927 | 5.5695 |
| MAE | 3.8722 | 3.8755 |
| R² | -0.0272 | -0.0187 |

**Interpretation**: 
- Slightly better than RF but still negative R²
- SVM anomaly model marginally better than SVM baseline
- Minimal predictive power overall

---

## Backtest Trading Results

### Strategy: RF Anomaly Model
Trading Logic: Long when prediction > 0, Short when prediction < 0

| Metric | Value |
|--------|-------|
| **Total Return** | **-16.85%** |
| Annualized Return | Cannot calculate (negative) |
| Daily Volatility | 1.0875% |
| Sharpe Ratio | -5.7583 |
| Max Drawdown | -25.91% |
| Win Rate | 44.68% |

### Strategy: SVM Anomaly Model
Trading Logic: Long when prediction > 0, Short when prediction < 0

| Metric | Value |
|--------|-------|
| **Total Return** | **-19.58%** |
| Annualized Return | Cannot calculate (negative) |
| Daily Volatility | 0.7576% |
| Sharpe Ratio | -9.8469 |
| Max Drawdown | -20.39% |
| Win Rate | 43.93% |

### Benchmark: Buy & Hold Strategy
No timing decisions - hold all stocks equally weighted

| Metric | Value |
|--------|-------|
| **Total Return** | **+16.08%** |
| Annualized Return | Positive return |
| Daily Volatility | 1.2308% |
| Sharpe Ratio | 4.2824 |
| Max Drawdown | -9.81% |
| Win Rate | ~50% |

---

## Key Findings

### 1. Models Underperform Market
- RF model: -16.85% vs Benchmark +16.08% = **32.93% underperformance**
- SVM model: -19.58% vs Benchmark +16.08% = **35.66% underperformance**

### 2. Negative Predictive Power
- R² scores are negative (worse than mean prediction)
- Win rates below 50% (44-45% vs expected 50%)
- Both models predicted wrong direction more often than right

### 3. High Drawdowns
- RF Max Drawdown: -25.91% (vs benchmark -9.81%)
- SVM Max Drawdown: -20.39% (vs benchmark -9.81%)

### 4. Strategy Signal Quality
- Models take positions (long/short) but positions move against market
- Suggests models learned training-specific patterns that don't generalize

---

## Root Causes

### Model Training Issues
1. **Training data may not represent test period characteristics**
   - Market regimes can change
   - Volatility patterns differ
   - Stock correlations shift

2. **Insufficient feature engineering**
   - Current features may not capture predictive signals
   - Anomaly detection approach may be misaligned with return prediction

3. **Potential overfitting during training phase**
   - Even though test data is held-out, training process may have learned noise
   - Validation set performance not checked in this report

4. **Target variable complexity**
   - 5.5% daily std dev with only 54% positive days
   - Market is relatively random in this period
   - Difficulty of the prediction task

---

## Recommendations

### 1. Immediate Actions
- [ ] Check validation set performance (between train and test)
- [ ] Plot prediction vs actual scatter to understand error patterns
- [ ] Analyze which stocks/periods models perform worst on

### 2. Model Improvements
- [ ] Add regime detection (trending vs ranging markets)
- [ ] Increase feature engineering (volatility, momentum, mean reversion)
- [ ] Try ensemble approaches combining multiple models
- [ ] Consider simpler baseline models first (linear regression)

### 3. Strategy Refinements
- [ ] Add position sizing based on prediction confidence
- [ ] Implement stop losses to limit max drawdown
- [ ] Consider market-neutral strategies instead of directional
- [ ] Test on longer historical periods

### 4. Validation Approach
- [ ] Use walk-forward validation instead of static split
- [ ] Cross-validate on multiple non-overlapping test periods
- [ ] Check model performance across different market conditions

---

## Files Generated

| File | Purpose |
|------|---------|
| `Train_Proper.csv` | Training data (61.3%) - models trained on this only |
| `Validation_Proper.csv` | Validation data (19.2%) - for tuning/selection |
| `Test_Proper.csv` | Test data (19.6%) - held-out for final evaluation |
| `Model_Evaluation_Results.csv` | Regression metrics (RMSE, MAE, R²) |
| `Backtest_Equity_Curves.csv` | Daily equity values for all strategies |
| `Backtest_Summary.csv` | Performance summary table |
| `BACKTEST_REPORT.md` | This report |

---

## Conclusion

The backtest reveals that **the current models do not have predictive power for future stock returns** in the test period. This is a realistic finding using proper out-of-sample methodology.

The negative R² scores and performance relative to buy-and-hold strongly suggest:
1. Models are not capturing generalizable patterns
2. Current feature set is insufficient
3. The prediction task requires significant model redesign

**Next Step**: Focus on feature engineering and model selection before attempting to deploy any trading strategy.

---

*Report Generated: 2026-12-09*
*Test Period: 2026-08-30 to 2026-11-10 (72 days)*
*Note: Backtest assumes 0.1% transaction costs and no slippage*
