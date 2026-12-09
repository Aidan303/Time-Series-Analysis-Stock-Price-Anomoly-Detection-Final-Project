# ⚠️ DEPRECATED: See SESSION_SUMMARY_COMPREHENSIVE.md Instead

**Status:** Outdated - Pre-backtest model evaluation  
**Date Created:** December 7, 2026  
**Why Deprecated:** These results used leaky evaluation methodology (testing on seen data)

---

## Important: Use This Instead

**→ [SESSION_SUMMARY_COMPREHENSIVE.md](./SESSION_SUMMARY_COMPREHENSIVE.md)** contains proper backtest results on unseen data

---

## What Changed

This document showed model performance results, but they were generated using problematic backtesting methodology:
- Early tests evaluated strategies on data the models had seen during training
- Results were inflated 2-6x compared to honest evaluation
- Proper backtest re-evaluation revealed the true performance

### Real Performance (Proper Backtest)

| Model | Old Result | Proper Result | Difference |
|-------|-----------|---------------|-----------|
| RF_no_anomaly | 1.32% | 7.70% | +6.38 pp |
| SARIMA | 3.44% | -0.42% | -3.85 pp |
| Holt-Winters | 3.54% | 1.27% | -2.27 pp |
| RF_with_anomaly | -5.19% | -16.85% | -11.66 pp |

The old models looked better than they actually were.

---

**All valid findings have been consolidated into SESSION_SUMMARY_COMPREHENSIVE.md**
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8339
- **Avg MAE:** 42.2845
- **Avg RMSE:** 50.6213
- **Avg R2:** -2.7810
- **Avg Points** - Inside: 207 | Above: 32 | Below: 9

#### Holt-Winter
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8581
- **Avg MAE:** 41.1536
- **Avg RMSE:** 48.6132
- **Avg R2:** -2.9703
- **Avg Points** - Inside: 213 | Above: 28 | Below: 8

#### Prophet
- **Success Rate:** 100.0% (500/500)
- **Avg Coverage:** 0.8219
- **Avg MAE:** nan
- **Avg Points** - Inside: 205 | Above: 22 | Below: 20

---

### HIGH PRICE

#### SARIMA
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.9309
- **Avg MAE:** 41.6141
- **Avg RMSE:** 49.1000
- **Avg R2:** -1.9214
- **Avg Points** - Inside: 231 | Above: 16 | Below: 1

#### AR
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8091
- **Avg MAE:** 42.4784
- **Avg RMSE:** 51.1934
- **Avg R2:** -2.7696
- **Avg Points** - Inside: 201 | Above: 36 | Below: 12

#### Holt-Winter
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8295
- **Avg MAE:** 41.5775
- **Avg RMSE:** 49.2552
- **Avg R2:** -3.4231
- **Avg Points** - Inside: 206 | Above: 31 | Below: 11

#### Prophet
- **Success Rate:** 100.0% (500/500)
- **Avg Coverage:** 0.8241
- **Avg MAE:** nan
- **Avg Points** - Inside: 206 | Above: 22 | Below: 20

---

### LOW PRICE

#### SARIMA
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.9338
- **Avg MAE:** 40.6243
- **Avg RMSE:** 47.8604
- **Avg R2:** -1.9784
- **Avg Points** - Inside: 232 | Above: 16 | Below: 1

#### AR
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8195
- **Avg MAE:** 41.4868
- **Avg RMSE:** 49.5558
- **Avg R2:** -2.8079
- **Avg Points** - Inside: 203 | Above: 35 | Below: 10

#### Holt-Winter
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8471
- **Avg MAE:** 40.0660
- **Avg RMSE:** 47.2817
- **Avg R2:** -2.7934
- **Avg Points** - Inside: 210 | Above: 28 | Below: 10

#### Prophet
- **Success Rate:** 100.0% (500/500)
- **Avg Coverage:** 0.8245
- **Avg MAE:** nan
- **Avg Points** - Inside: 206 | Above: 21 | Below: 20

---

### OPEN PRICE

#### SARIMA
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.9377
- **Avg MAE:** 41.1700
- **Avg RMSE:** 48.4000
- **Avg R2:** -1.8900
- **Avg Points** - Inside: 232.5 | Above: 15.1 | Below: 1.0

#### AR
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8473
- **Avg MAE:** 41.9000
- **Avg RMSE:** 50.1000
- **Avg R2:** -2.5100
- **Avg Points** - Inside: 210.2 | Above: 31.5 | Below: 8.1

#### Holt-Winter
- **Success Rate:** 99.8% (499/500)
- **Avg Coverage:** 0.8710
- **Avg MAE:** 41.4500
- **Avg RMSE:** 48.9000
- **Avg R2:** -2.6200
- **Avg Points** - Inside: 216.3 | Above: 26.8 | Below: 8.6

#### Prophet
- **Success Rate:** 100.0% (500/500)
- **Avg Coverage:** 0.8228
- **Avg MAE:** nan
- **Avg Points** - Inside: 205.8 | Above: 22.1 | Below: 20.1

---

## 2. Model Performance Ranking (Across All Price Types)

### SARIMA
- **Success Rate:** 99.8%
- **Avg Coverage:** 0.9342 (across 2000 analyses: Close, High, Low, Open)
- **Avg MAE:** 41.1884

### Holt-Winter
- **Success Rate:** 99.8%
- **Avg Coverage:** 0.8514
- **Avg MAE:** 41.0106

### AR
- **Success Rate:** 99.8%
- **Avg Coverage:** 0.8275
- **Avg MAE:** 41.9150

### Prophet
- **Success Rate:** 100.0%
- **Avg Coverage:** 0.8233
- **Avg MAE:** nan

---

## 3. Stock-Level Insights

### Top 10 Most Predictable Stocks (Success Rate)
1. A: 100.0%
2. NFLX: 100.0%
3. NWSA: 100.0%
4. NWS: 100.0%
5. NVR: 100.0%
6. NVDA: 100.0%
7. NUE: 100.0%
8. NTRS: 100.0%
9. NTAP: 100.0%
10. NSC: 100.0%

### Top 10 Least Predictable Stocks (Success Rate)
1. ESS: 100.0%
2. ES: 100.0%
3. ERIE: 100.0%
4. EQT: 100.0%
5. EQIX: 100.0%
6. EOG: 100.0%
7. EMR: 100.0%
8. EME: 100.0%
9. YUM: 100.0%
10. VYLR: 25.0%

---

## 4. Price Type Comparison

### Close
- **Overall Success Rate:** 99.9%
- **Average Coverage:** 0.8620
- **Average MAE:** 41.6291

### High
- **Overall Success Rate:** 99.9%
- **Average Coverage:** 0.8484
- **Average MAE:** 41.8900

### Low
- **Overall Success Rate:** 99.9%
- **Average Coverage:** 0.8562
- **Average MAE:** 40.7257

### Open
- **Overall Success Rate:** 99.9%
- **Average Coverage:** 0.8622
- **Average MAE:** 41.3850

### Summary Across All Price Types
- **Total Analyses:** 2000 (500 stocks × 4 price types)
- **Overall Success Rate:** 99.9%
- **Best Coverage:** Open (0.8622)
- **Best MAE:** Low (40.7257)

---

## 5. Detailed Metrics by Model and Price Type

### CLOSE PRICE - DETAILED BREAKDOWN

#### SARIMA
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0120 | Max: 1.0000 | Mean: 0.9344 | Median: 1.0000 | Std: 0.1875

**MAE Statistics:**
- Min: 1.0107 | Max: 741.2652 | Mean: 41.4494 | Median: 20.3524 | Std: 74.2353

**RMSE Statistics:**
- Min: 1.1818 | Max: 837.1072 | Mean: 48.7923 | Median: 24.8002 | Std: 85.5706

**R2 Statistics:**
- Min: -11.3791 | Max: 0.3377 | Mean: -2.0162 | Median: -1.4896 | Std: 1.8704

#### AR
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0159 | Max: 1.0000 | Mean: 0.8339 | Median: 0.9721 | Std: 0.2519

**MAE Statistics:**
- Min: 0.4198 | Max: 840.3621 | Mean: 42.2845 | Median: 20.1492 | Std: 76.3169

**RMSE Statistics:**
- Min: 0.6423 | Max: 966.3302 | Mean: 50.6213 | Median: 24.8458 | Std: 90.4235

**R2 Statistics:**
- Min: -31.6634 | Max: 0.5732 | Mean: -2.7810 | Median: -1.6134 | Std: 3.6290

#### HOLT-WINTER
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0319 | Max: 1.0000 | Mean: 0.8581 | Median: 0.9761 | Std: 0.2233

**MAE Statistics:**
- Min: 1.1207 | Max: 829.6401 | Mean: 41.1536 | Median: 21.0350 | Std: 79.0191

**RMSE Statistics:**
- Min: 1.4300 | Max: 939.4925 | Mean: 48.6132 | Median: 24.4871 | Std: 91.1412

**R2 Statistics:**
- Min: -225.3204 | Max: 0.7695 | Mean: -2.9703 | Median: -1.5220 | Std: 10.7791

#### PROPHET
**Stocks Analyzed:** 500 | **Successful:** 500 | **Failed:** 0

**Coverage Statistics:**
- Min: 0.0000 | Max: 1.0000 | Mean: 0.8219 | Median: 0.8884 | Std: 0.2062

**MAE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**RMSE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**R2 Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

---

### HIGH PRICE - DETAILED BREAKDOWN

#### SARIMA
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0080 | Max: 1.0000 | Mean: 0.9309 | Median: 1.0000 | Std: 0.1921

**MAE Statistics:**
- Min: 0.8355 | Max: 743.2475 | Mean: 41.6141 | Median: 20.3188 | Std: 74.8704

**RMSE Statistics:**
- Min: 1.0180 | Max: 840.8721 | Mean: 49.1000 | Median: 25.1650 | Std: 86.4572

**R2 Statistics:**
- Min: -10.0275 | Max: 0.2091 | Mean: -1.9214 | Median: -1.4357 | Std: 1.7492

#### AR
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0199 | Max: 1.0000 | Mean: 0.8091 | Median: 0.9522 | Std: 0.2637

**MAE Statistics:**
- Min: 0.3273 | Max: 801.2276 | Mean: 42.4784 | Median: 20.0148 | Std: 76.8647

**RMSE Statistics:**
- Min: 0.5749 | Max: 926.9228 | Mean: 51.1934 | Median: 25.0317 | Std: 92.2082

**R2 Statistics:**
- Min: -54.8325 | Max: 0.7367 | Mean: -2.7696 | Median: -1.5444 | Std: 4.1451

#### HOLT-WINTER
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0199 | Max: 1.0000 | Mean: 0.8295 | Median: 0.9562 | Std: 0.2405

**MAE Statistics:**
- Min: 1.0572 | Max: 784.6191 | Mean: 41.5775 | Median: 20.7812 | Std: 78.8149

**RMSE Statistics:**
- Min: 1.3820 | Max: 891.2252 | Mean: 49.2552 | Median: 24.3638 | Std: 90.7652

**R2 Statistics:**
- Min: -362.3205 | Max: 0.7599 | Mean: -3.4231 | Median: -1.5113 | Std: 17.1128

#### PROPHET
**Stocks Analyzed:** 500 | **Successful:** 500 | **Failed:** 0

**Coverage Statistics:**
- Min: 0.0000 | Max: 1.0000 | Mean: 0.8241 | Median: 0.8845 | Std: 0.2038

**MAE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**RMSE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**R2 Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

---

### LOW PRICE - DETAILED BREAKDOWN

#### SARIMA
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0120 | Max: 1.0000 | Mean: 0.9338 | Median: 1.0000 | Std: 0.1879

**MAE Statistics:**
- Min: 1.0142 | Max: 749.4461 | Mean: 40.6243 | Median: 19.5897 | Std: 73.7048

**RMSE Statistics:**
- Min: 1.1744 | Max: 850.7803 | Mean: 47.8604 | Median: 23.9810 | Std: 84.8858

**R2 Statistics:**
- Min: -10.9649 | Max: 0.2183 | Mean: -1.9784 | Median: -1.3805 | Std: 1.8334

#### AR
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0159 | Max: 1.0000 | Mean: 0.8195 | Median: 0.9602 | Std: 0.2593

**MAE Statistics:**
- Min: 0.3759 | Max: 793.5477 | Mean: 41.4868 | Median: 20.0568 | Std: 74.9984

**RMSE Statistics:**
- Min: 0.5678 | Max: 913.1680 | Mean: 49.5558 | Median: 24.2642 | Std: 88.0227

**R2 Statistics:**
- Min: -32.0006 | Max: 0.5649 | Mean: -2.8079 | Median: -1.6488 | Std: 3.6935

#### HOLT-WINTER
**Stocks Analyzed:** 500 | **Successful:** 499 | **Failed:** 1

**Coverage Statistics:**
- Min: 0.0239 | Max: 1.0000 | Mean: 0.8471 | Median: 0.9721 | Std: 0.2312

**MAE Statistics:**
- Min: 1.0322 | Max: 824.5994 | Mean: 40.0660 | Median: 19.8503 | Std: 77.8043

**RMSE Statistics:**
- Min: 1.3111 | Max: 925.9757 | Mean: 47.2817 | Median: 23.6210 | Std: 88.9391

**R2 Statistics:**
- Min: -179.0865 | Max: 0.7593 | Mean: -2.7934 | Median: -1.5074 | Std: 8.6157

#### PROPHET
**Stocks Analyzed:** 500 | **Successful:** 500 | **Failed:** 0

**Coverage Statistics:**
- Min: 0.0000 | Max: 1.0000 | Mean: 0.8245 | Median: 0.8884 | Std: 0.2041

**MAE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**RMSE Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

**R2 Statistics:**
- Min: nan | Max: nan | Mean: nan | Median: nan | Std: nan

---

*End of Report*
