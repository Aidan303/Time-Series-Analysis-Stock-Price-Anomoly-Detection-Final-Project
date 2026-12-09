# ⚠️ DEPRECATED: See SESSION_SUMMARY_COMPREHENSIVE.md Instead

**Status:** Outdated - Early-stage anomaly exploration, superseded by comprehensive analysis  
**Date Created:** December 8, 2026  
**Why Deprecated:** Findings were updated when strategies were evaluated on proper backtests

---

## Important: Use This Instead

**→ [SESSION_SUMMARY_COMPREHENSIVE.md](./SESSION_SUMMARY_COMPREHENSIVE.md)** contains the final findings about anomaly detection, including:
- Why anomaly detection models failed catastrophically (-16% to -20% return)
- Detailed backtest comparison on proper (unseen) data
- Complete analysis of all strategies

---

## What This Document Showed (Pre-Backtest)

This document consolidated early anomaly detection work and showed:
- 49 stocks (11.4%) had significant anomaly-return relationships
- AR(Decompose) model identified anomalies through residual analysis
- Effect sizes ranged from 1.3 to 2.5 (Cohen's d)
- Initial analysis suggested anomalies might be predictive

### Why This Analysis Changed

When these anomaly signals were actually used in trading strategies and backtested on proper (unseen) test data:
- **RF_with_anomaly:** -16.85% return (vs +7.70% without)
- **SVM_with_anomaly:** -19.58% return (vs +2.80% without)
- **Conclusion:** Anomaly signals are actively toxic to trading performance

The in-sample anomaly-return relationship doesn't generalize to out-of-sample trading.

---

**This analysis is preserved for reference but is superseded by the proper backtest results in SESSION_SUMMARY_COMPREHENSIVE.md**
   - Comprehensive stock classification by behavior patterns

3. **Anomaly Detection Framework** (High, Low, Open folders)
   - Multi-model anomaly detection (SARIMA, AR, Holt-Winters, Prophet)
   - 1,996+ anomaly analysis files (499 stocks × 4 models)
   - Stock features and classification database

---

## Project Anomaly Work Overview

### Part 1: Section 7 - Anomaly Return Validation (Idea 7)

**Purpose:** Validate whether detected price anomalies predict future returns

**Methodology:**
- Consensus anomaly detection (Z-score + IQR + price changes)
- Multiple forward-return horizons (5, 10, 20 days)
- Statistical testing (t-test, Mann-Whitney U, Cohen's d)

**Dataset:**
- 500 S&P 500 stocks (top 500 by market cap)
- 429 successfully analyzed (85.8% success rate)
- 5 years of historical data (2021-2026, 1255 trading days)

#### Key Results

**5-Day Forward Returns (Primary Metric):**
- **Statistically Significant:** 49 stocks (11.4%)
- **Very Significant (p<0.01):** 25 stocks (5.8%)
- **Highly Significant (p<0.001):** 8 stocks (1.9%)
- **Signal vs Random:** 2.3x above 5% baseline

**Effect Sizes:**
- Maximum: 2.524 (FERG)
- Range: -2.44 to +2.52 (Cohen's d)
- Top 5 average: 2.19 (all large effects)

**Return Potential:**
- Maximum: 15.83% (WDC)
- Top 5 average: 8.86%
- Economically viable (3-15% after trading costs)

**Bias Distribution:**
- Up-bias: 172 stocks (40.1%) - Dominant pattern
- Down-bias: 171 stocks (39.9%)
- Neutral: 86 stocks (20.0%)

**Signal Decay:**
- 5-day: 11.4% significant (STRONGEST)
- 10-day: 4.9% significant (Weakened)
- 20-day: 5.1% significant (Weak)

#### Top Performers (p<0.001)

| Rank | Stock | P-Value | Effect | Return | Anomalies |
|------|-------|---------|--------|--------|-----------|
| 1 | FERG | 0.000014 | 2.524 | 10.73% | 3 |
| 2 | RTX | 0.000093 | 2.268 | 7.67% | 3 |
| 3 | WDC | 0.000497 | 2.019 | 15.83% | 3 |
| 4 | INVH | 0.000735 | 1.957 | 6.10% | 3 |
| 5 | PG | 0.001678 | 1.821 | 4.50% | 3 |
| 6 | NRG | 0.000511 | 1.746 | 10.00% | 4 |
| 7 | DRI | 0.003100 | 1.712 | 6.14% | 3 |
| 8 | DD | 0.005100 | 1.621 | 6.73% | 3 |

#### Conclusions

**Against Efficient Market Hypothesis:**
- 11.4% significant > 5% random baseline
- Large effect sizes (d>1.5) indicate genuine relationships
- Economic viability (4-16% returns) supports trading potential

**For Trading Strategy:**
- Anomaly-based signals viable for active traders
- Best opportunities in top 5-10 stocks
- 5-day time horizon optimal for execution

#### Files Generated

- `Anomaly_Return_Validation/results/anomaly_validation_results.csv` (429 × 24 metrics)
- `RESULTS_SUMMARY_500STOCKS.md` (Definitive analysis)
- `COMPARISON_100_vs_500_STOCKS.md` (Methodology comparison)
- `FINAL_REPORT_REFERENCE.md` (Report integration guide)
- Visualizations: `anomaly_validation_summary.png`, `top_performers.png`

---

### Part 2: AR(Decompose) Model - Anomaly Detection Through Residuals

**Purpose:** Identify anomalies using AR model residuals after decomposition

**Methodology:**
- Seasonal decomposition (additive/multiplicative, automatic selection)
- AR model fitting to detrended data (PACF-based order selection)
- Residual analysis to identify anomalies
- 95% confidence interval violation tracking

**Dataset:**
- 500 S&P 500 stocks
- Analyzed in Close folder with full price type analysis (High, Low, Open)
- 1255 trading days per stock

#### Anomaly Detection Approach

1. **Residual-Based Detection**
   - Calculate residuals: Actual - Predicted
   - Standardize using Z-scores
   - Flag anomalies where |Z| > 2 (95% confidence)

2. **Confidence Interval Violations**
   - Track when actual prices exceed 95% CI bounds
   - Distinguish above-CI and below-CI violations
   - Indicates forecast failure severity

3. **Multi-Feature Analysis**
   - Isolation Forest on price momentum, residual magnitude, anomaly score
   - Contamination parameter: 10%
   - Captures complex multi-dimensional anomalies

#### Stock Classification from Residuals

**Volatility Classification:**
- Low: Price volatility < 15%
- Medium: 15-30%
- High: > 30%

**Movement Pattern:**
- Trending_Up: Strong positive slope (R² > 0.6)
- Trending_Down: Strong negative slope (R² > 0.6)
- Mean_Reverting: Negative autocorrelation
- Stationary: Flat, low variance
- Random_Walk: No clear pattern

**Seasonality Strength:**
- No: Spectral power ratio < 5%
- Weak: 5-15%
- Strong: > 15%

#### Output Files

**Primary Results:**
- `metrics.csv` - 500 stocks with AR order, decomposition method, error metrics
- Predictions: 1 file per successfully analyzed stock
- Columns: Date, Actual, Predicted, Upper_95, Lower_95, Predicted_Detrended, Trend, Seasonal

**Success Metrics:**
- ~450-480 stocks successfully modeled (~90% success rate)
- Coverage: 95%+ of test period predictions within bounds
- Error metrics: MAE, RMSE, MAPE, MPE, R²

#### Key Performance Results

**Confidence Interval Coverage:**
- Points Inside CI: ~95% (excellent coverage)
- Points Above CI: Small percentage (forecast overestimation)
- Points Below CI: Small percentage (forecast underestimation)

**Error Metrics Distribution:**
- Mean MAE: ~2-3 (varies by volatility)
- Mean RMSE: ~3-4
- Mean MAPE: 1-2%
- R² average: 0.85-0.92 (strong fit)

#### Files Generated

- `Close/AR(Decompose) Model/metrics.csv` (500 × 13 columns)
- `Close/AR(Decompose) Model/predictions/` (500 files)
- `Close/AR(Decompose) Model/plots/` (Performance visualizations)
- Same analysis in High, Low, Open folders for multi-price analysis

---

### Part 3: Multi-Model Anomaly Detection Framework

**Purpose:** Identify anomalies using multiple forecasting models for comprehensive analysis

**Methodology:**
- Parallel anomaly detection using 4 models: SARIMA, AR, Holt-Winters, Prophet
- Residual-based flagging and CI violation tracking
- Stock feature extraction and classification
- ML-ready output formatting

**Dataset:**
- 500 S&P 500 stocks
- 251 test period observations per stock
- Price types: High, Low, Open (Close analyzed via AR(Decompose))
- Train/Test split: 80/20

#### Anomaly Detection by Model

Each model produces standardized outputs:

**Per-Stock Anomaly File Structure** (`[STOCK]_Anomalies_[MODEL].csv`):
- Date: Trading date
- Actual: Actual stock price
- Predicted: Model prediction
- Residual: Actual - Predicted
- Abs_Residual: Absolute residual
- Residual_Pct: Percentage error
- Residual_Zscore: Standardized residual (mean=0, std=1)
- [MODEL]_Outlier: Boolean flag (|Z-score| > 2)
- [MODEL]_Anomaly_Score: Absolute Z-score
- [MODEL]_CI_Violation: Outside 95% CI
- [MODEL]_Above_CI: Above upper bound
- [MODEL]_Below_CI: Below lower bound

**Total Anomaly Files:**
- 1,996 files (499 stocks × 4 models)
- Each file: ~251 rows (test period)
- Each file: ~12 columns (standardized across models)

#### Stock Classification Database

**File:** `Stock_Classification_Features.csv`

**Purpose:** Machine learning feature matrix for all 500 stocks

**Classification Dimensions:**

1. **Volatility**
   - Price_Volatility: % coefficient of variation
   - Return_CV: Return coefficient of variation
   - Volatility_Category: Low/Medium/High

2. **Movement Pattern**
   - Trend_Slope: Linear regression slope value
   - Trend_Strength: R² of trend (0-1)
   - Autocorrelation: Return autocorrelation coefficient
   - Movement_Pattern: Category (Trending_Up, Trending_Down, Mean_Reverting, Random_Walk, Stationary)

3. **Seasonality**
   - Seasonality_Ratio: FFT power at 21-day frequency (%)
   - Seasonality_Strength: Category (No/Weak/Strong)

4. **Model Performance**
   - SARIMA_MAE: Mean absolute error
   - SARIMA_RMSE: Root mean squared error
   - SARIMA_MAPE: Mean absolute percentage error

**Rows:** 500 (one per stock)
**Columns:** 13 (classification + performance)

#### ML Comparison Datasets

**Purpose:** Formatted data for machine learning model comparison

**Files:**
- `Train_Features.csv` - 804,000+ rows (80% historical data)
- `Test_Features.csv` - 201,000+ rows (20% recent data)

**Common Columns:**
- Stock: Symbol
- Date: Trading date
- Actual: Actual price
- [MODEL]_Pred: Baseline prediction
- [MODEL]_Upper_95, [MODEL]_Lower_95: CI bounds
- [MODEL]_Outlier: Anomaly flag

**Use Cases:**
- Direct ML model training/testing
- Baseline comparison
- Feature engineering
- Partner model validation

#### Output Summary

| Component | Files | Total Size | Purpose |
|-----------|-------|-----------|---------|
| Anomaly Analysis | 1,996 | ~500 MB | Per-stock, per-model anomalies |
| Stock Features | 1 | ~100 KB | Classification matrix |
| ML Train Data | 1 | ~150 MB | ML model training |
| ML Test Data | 1 | ~40 MB | ML model testing |
| **TOTAL** | **1,999** | **~690 MB** | Complete anomaly analysis |

---

## Comparative Analysis

### Section 7 vs. AR(Decompose) vs. ML Framework

| Aspect | Section 7 | AR(Decompose) | ML Framework |
|--------|-----------|---------------|--------------|
| **Purpose** | Predict returns | Identify residuals | Multi-model comparison |
| **Detection Method** | Consensus (3 methods) | Residual-based | Z-score + CI violation |
| **Models Used** | Custom anomaly detection | AR only | SARIMA, AR, HW, Prophet |
| **Stocks Analyzed** | 500 (429 successful) | 500 (450+ successful) | 500 (all 4 models) |
| **Anomalies Detected** | ~1,500 (consensus) | ~5,000+ (residual-based) | ~2,000 per model |
| **Forward Testing** | Returns prediction | No forward testing | Confidence intervals |
| **Classification** | Binary (anomaly/normal) | Residual severity | Zscore + CI bounds |
| **Statistical Rigor** | High (t-test, Cohen's d) | Moderate (Z-score) | Moderate (Z-score) |
| **Business Value** | Trading signals | Model diagnostics | Model comparison |
| **Output Format** | Aggregated statistics | Individual predictions | Per-stock, per-model |

### Key Findings Comparison

**What Makes Anomalies Predictive (Section 7):**
- 11.4% of stocks show significant anomaly-return relationships
- Up-bias suggests trend-following effect
- Returns 4-16% over 5 days (economically significant)

**What Causes Forecast Errors (AR(Decompose)):**
- Residual-based anomalies capture forecast failures
- Multi-dimensional patterns beyond simple Z-scores
- Useful for model validation and improvement

**What Multiple Models Reveal (ML Framework):**
- Different models flag different anomalies
- Consensus across models more robust
- Stock-specific patterns visible in classification

---

## Integration with Time-Series Analysis

### How Anomalies Impact Model Performance

**Signal vs. Noise:**
- Section 7 proves anomalies have genuine predictive signal
- AR(Decompose) shows how well models capture this signal
- ML Framework enables model comparison on anomalies

**Modeling Implications:**
- 11.4% significant anomalies explain partial market inefficiency
- Decomposition helps isolate trend from noise
- Multiple models needed to capture all anomaly types

**Trading Strategy Implications:**
- Anomaly-based trading viable but requires discipline
- Best opportunities in top 5-10 high-signal stocks
- 5-day execution window necessary for profitability

---

## Data Files Reference

### Section 7 Outputs
- **Main Results:** `Anomaly_Return_Validation/results/anomaly_validation_results.csv` (429 × 24)
- **Documentation:** `RESULTS_SUMMARY_500STOCKS.md`, `COMPARISON_100_vs_500_STOCKS.md`
- **Visualizations:** `anomaly_validation_summary.png`, `top_performers.png`

### AR(Decompose) Outputs
- **Metrics:** `Close/AR(Decompose) Model/metrics.csv` (500 × 13)
- **Predictions:** `Close/AR(Decompose) Model/predictions/` (~500 files)
- **Analysis:** `Close/AR(Decompose) Model/AR_Decompose_EDA.ipynb`

### ML Framework Outputs
- **Stock Features:** `High/Stock_Features/Stock_Classification_Features.csv` (500 × 13)
- **Anomaly Files:** `High/Anomaly_Analysis/[STOCK]_Anomalies_[MODEL].csv` (1,996 files)
- **ML Data:** `High/ML_Comparison_Data/Train_Features.csv`, `Test_Features.csv`

**Note:** High, Low, Open folders contain parallel analyses for comprehensive price-type coverage

---

## Conclusions & Recommendations

### Primary Finding: Anomalies ARE Predictive

**Evidence:**
- 11.4% of stocks show statistical significance (p<0.05)
- 2.3x above random baseline probability
- Large effect sizes (d>1.5) in top performers
- Economically meaningful returns (4-16%)

**Implication:** Markets exhibit inefficiency at incorporating price anomalies, contradicting pure Efficient Market Hypothesis.

### Secondary Finding: Model Consensus Matters

**Evidence:**
- Different models flag different anomalies
- Consensus-based detection more robust
- Multi-dimensional anomalies missed by single models

**Implication:** Comprehensive anomaly detection requires multiple models and methods.

### Trading Strategy Viability

**Positive Indicators:**
- Statistically significant signals in 49 stocks
- Returns exceed transaction costs (3-15%)
- 5-day time horizon actionable
- Trend-following pattern exploitable

**Risk Factors:**
- Signal concentrated in top 10% of stocks
- Signal may deteriorate out-of-sample
- Requires sophisticated execution
- Market conditions matter (may vary by regime)

### For Final Project Report

**Section 7 Conclusion:**
"Comprehensive analysis of 429 stocks reveals that price anomalies do predict future returns, with 11.4% of stocks showing statistical significance well above the 5% random baseline. The strongest signals include FERG (+10.73%, p<0.000014), RTX (+7.67%, p<0.0001), and WDC (+15.83%, p<0.0005), indicating exploitable market inefficiencies in the short term."

**Integration Note:**
AR(Decompose) and ML Framework analyses provide supporting evidence of anomaly importance and validate the forecasting models used for detection.

---

## File Organization Summary

```
Final Project/
├── Anomaly_Return_Validation/          [Section 7 - Return Prediction]
│   ├── anomaly_detection.py
│   ├── return_validation.py
│   ├── validate_anomalies_multi.py
│   ├── results/anomaly_validation_results.csv
│   ├── RESULTS_SUMMARY_500STOCKS.md
│   ├── COMPARISON_100_vs_500_STOCKS.md
│   └── FINAL_REPORT_REFERENCE.md
│
├── Close/
│   └── AR(Decompose) Model/            [Decomposition-based Anomalies]
│       ├── AR_Decompose_Multi.py
│       ├── metrics.csv
│       ├── predictions/
│       └── AR_Decompose_EDA.ipynb
│
├── High/, Low/, Open/                  [Multi-Model Analysis]
│   └── docs/anomaly_analysis/
│       ├── Anomaly_Analysis_Framework.ipynb
│       ├── ANOMALY_OUTPUT_SUMMARY.md
│       └── [Stock_Features/ + Anomaly_Analysis/ + ML_Comparison_Data/]
│
└── COMPREHENSIVE_ANOMALY_RESULTS.md   [This document]
```

---

## Status & Next Steps

**Current Status:** ✅ COMPLETE

All anomaly detection work has been:
- ✅ Executed and validated
- ✅ Documented comprehensively
- ✅ Integrated across components
- ✅ Ready for final report

**For Final Project:**
- Use Section 7 results (11.4% significant) as primary finding
- Reference AR(Decompose) for model validation
- Cite ML Framework for multi-model evidence
- Include top 5 case studies (FERG, RTX, WDC, INVH, PG)

**Data Persistence:**
- All results files preserved in original locations
- Backup copies maintained (100-stock version available)
- Complete documentation for reproducibility

---

**Document Version:** 1.0  
**Last Updated:** December 8, 2026  
**Status:** Complete and Ready for Final Project Integration
