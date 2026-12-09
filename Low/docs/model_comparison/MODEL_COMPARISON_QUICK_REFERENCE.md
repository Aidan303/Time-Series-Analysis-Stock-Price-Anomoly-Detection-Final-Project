# Model Comparison Quick Reference

## Performance Metrics Summary

### Success Rate & Coverage
| Metric | AR | MA | HW | SARIMA | Prophet |
|--------|----|----|----|----|---------|
| **Success Rate** | 99.8% | 0.4% | 99.8% | 99.8% | 100% |
| **Avg Coverage** | 84.73% | 100%* | 87.10% | **93.77%** | 82.28% |
| **Median Coverage** | 98.80% | 100%* | 98.80% | **100%** | 88.45% |

*MA based on only 2 successful stocks

### Error Metrics
| Metric | AR | MA | HW | SARIMA | Prophet |
|--------|----|----|----|----|---------|
| **Avg MAE** | 41.90 | 18.96* | 41.45 | 41.17 | N/A |
| **Avg RMSE** | 50.06 | 20.68* | 49.05 | 48.60 | N/A |
| **Avg R²** | -2.70 | -12.06* | -2.82 | -1.88 | Uses CV |

*MA based on only 2 successful stocks

### Points Distribution (per 251 test points)
| Distribution | AR | MA | HW | SARIMA | Prophet |
|--------------|----|----|----|----|---------|
| **Inside CI** | 210 | 24* | 216 | **232.82** | 206 |
| **Above CI** | 28.6 | 0* | 23.9 | **14.39** | 21.3 |
| **Below CI** | 9.3 | 0* | 8.1 | **1.14** | 20.6 |

*MA based on only 2 successful stocks

---

## Model Characteristics

### AR Model
- **Stocks Classified:** 499/500 (99.8%)
- **Average Order:** 2.4 (range 1-10)
- **Seasonality:** None
- **Speed:** Fastest
- **Best For:** Quick, efficient forecasting

### MA Model  
- **Stocks Classified:** 2/500 (0.4%)
- **Average Order:** 10.0 (heavily constrained)
- **Seasonality:** None
- **Speed:** Fast
- **Status:** NOT RECOMMENDED

### Holt-Winters Model
- **Stocks Classified:** 499/500 (99.8%)
- **Additive:** 387 stocks (77.6%)
- **Multiplicative:** 112 stocks (22.4%)
- **Speed:** Moderate
- **Best For:** Stocks with clear trend + seasonality

### SARIMA Model
- **Stocks Classified:** 499/500 (99.8%)
- **Avg AR Order (p):** 2.36 (from PACF analysis)
- **Avg Differencing (d):** 0.91 (from ADF test)
- **Avg MA Order (q):** 0.04 (mostly 0, reflects data characteristics)
- **Seasonal:** P=1, D=0, Q=0, s=21 (trading days)
- **Speed:** Moderate
- **Best For:** Maximum CI coverage with high reliability

### Prophet Model
- **Stocks Classified:** 500/500 (100%)
- **Additive:** 388 stocks (77.6%)
- **Multiplicative:** 112 stocks (22.4%)
- **Speed:** Slower
- **Best For:** Production reliability with balanced metrics

---

## Recommendation by Use Case

### Maximum CI Coverage (95% Confidence)
**Choose: SARIMA Model** ⭐
- **93.77% average coverage (BEST)**
- **100% median coverage (most reliable)**
- 99.8% success rate on 500 stocks
- Data-driven parameter selection
- Competitive error metrics with AR/HW

### Production System (100% Stock Coverage Required)
**Choose: Prophet Model**
- 100% success rate on all 500 stocks
- 82% average coverage
- More balanced error distribution
- Slight computational overhead acceptable

### Computational Efficiency
**Choose: AR Model**
- Fastest training and prediction
- 99.8% success rate
- 84.73% average coverage
- Simplest implementation

### Balanced Risk Metrics
**Choose: Prophet Model**
- Symmetric error distribution
- More realistic confidence intervals
- Better for risk management
- Handles all stock types

---

## Key Insights

1. **SARIMA Outperforms Significantly:**
   - 93.77% coverage beats AR (84.73%) and HW (87.10%)
   - 232.82 points inside CI vs 210-216 for AR/HW
   - Only 1.14 points below CI (best lower bound stability)
   - Data-driven approach proves superior

2. **MA Model Failure:** Only 2 stocks detected as pure MA processes
   - Confirms most stocks follow AR patterns, not MA
   - Consider removing from analysis

3. **AR vs SARIMA Trade-off:**
   - AR: Simpler, faster, 84.73% coverage
   - SARIMA: Better coverage (93.77%), includes seasonality + differencing
   - SARIMA adds ~23 points inside CI on average

4. **Prophet vs SARIMA:**
   - Prophet: 100% success, 82% coverage, balanced errors
   - SARIMA: 99.8% success, 93.77% coverage, better CI bounds
   - Choose SARIMA for coverage, Prophet for reliability

---

## Decision Matrix

```
                        AR      MA      HW     SARIMA  Prophet
Success Rate            ★★★★☆  ★☆☆☆☆  ★★★★☆  ★★★★☆  ★★★★★
Coverage                ★★★★☆  ★★★★★* ★★★★☆  ★★★★★  ★★★☆☆
Reliability             ★★★★☆  ★☆☆☆☆  ★★★★☆  ★★★★☆  ★★★★★
Speed                   ★★★★★  ★★★★★  ★★★☆☆  ★★★☆☆  ★★☆☆☆
Complexity              ★★☆☆☆  ★★☆☆☆  ★★★☆☆  ★★★☆☆  ★★★★☆
Data-Driven             ★★☆☆☆  ★★☆☆☆  ★★☆☆☆  ★★★★★  ★☆☆☆☆
```
*MA coverage based on only 2 stocks

---

## Files Location

| Model | Metrics | Predictions | EDA |
|-------|---------|-------------|-----|
| AR | `AR Model/metrics.csv` | `AR Model/predictions/` | `AR Model/AR_EDA.ipynb` |
| MA | `MA Model/metrics.csv` | `MA Model/predictions/` | `MA Model/MA_EDA.ipynb` |
| HW | `HW Model/metrics.csv` | `HW Model/predictions/` | `HW Model/HW_EDA.ipynb` |
| SARIMA | `SARIMA Model/metrics.csv` | `SARIMA Model/predictions/` | `SARIMA Model/SARIMA_EDA.ipynb` |
| Prophet | `Prophet Model/metrics.csv` | `Prophet Model/predictions/` | `Prophet Model/Prophet_EDA.ipynb` |

---

## Next Steps

1. **Primary:** Use SARIMA for maximum CI coverage (93.77%)
2. **Fallback:** Use Prophet for 100% reliability if SARIMA has issues
3. **Efficiency:** Use AR if speed is critical (99.8% success, fastest)
4. **Remove:** Discontinue MA model (0.4% success rate)
5. **Analyze:** Investigate the 1 failed SARIMA/AR/HW stock for pattern analysis

