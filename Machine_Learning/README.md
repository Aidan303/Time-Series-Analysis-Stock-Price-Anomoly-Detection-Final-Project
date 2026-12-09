# Machine Learning Pipeline - Results Summary

**Status:** Complete  
**Last Updated:** December 9, 2026

---

## 📌 Important: See This First

**→ [../SESSION_SUMMARY_COMPREHENSIVE.md](../SESSION_SUMMARY_COMPREHENSIVE.md)** contains all findings and rankings for this component

---

## Component Overview

This folder contains the machine learning component of the final project:
- Builds on time-series forecasts and anomaly analysis
- Develops predictive features and supervised models
- Tests trading signals via backtesting

**Research Question:** Do time-series anomaly features improve prediction of future stock returns and trading performance?

**Answer:** No. Anomaly features destroy trading performance on out-of-sample data.

---

## Key Findings

### Best Performing Strategy (on proper backtest)
- **RF_no_anomaly (Random Forest without anomalies):** +7.70% return
- Sharpe ratio: 2.44
- Win rate: 52.2%
- Still underperforms buy & hold benchmark (+16.08%)

### Worst Performing Strategies
- **RF_with_anomaly:** -16.85% return (toxic)
- **SVM_with_anomaly:** -19.58% return (catastrophic)
- Both destroyed value from baseline models

### Lesson: Data Leakage Changes Everything
- Old strategies showed +1-3.5% returns (looks good)
- Proper backtest: Most negative or barely positive (reality)
- Difference caused by testing on seen vs unseen data

---

## Directory Structure

```
Machine_Learning/
├── Backtest_Proper_Split/
│   ├── OLD_STRATEGIES_PROPER_RESULTS.md  (All strategy results)
│   └── [backtest data and analysis]
├── Random Forest Model/
├── SVM Model/
├── Trading_Strategy/
├── Feature_Engineering/
├── Data_Preparation/
├── Model_Comparison/
└── docs/
```

**Most documentation has been consolidated into the parent directory.**

---

## What to Read

### For Strategy Rankings
→ See: `Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md`

### For Complete Analysis
→ See: `../SESSION_SUMMARY_COMPREHENSIVE.md` (parent directory)

### For Implementation Code
→ See individual folders (Random Forest Model/, SVM Model/, etc.)

---

## Critical Finding Summary

| Component | Finding |
|-----------|---------|
| **Anomaly Detection** | Destroys trading performance (-20 to -25 pp) |
| **Best ML Strategy** | RF_no_anomaly (+7.70%, 48% of benchmark) |
| **Time-Series Models** | Weak or negative on unseen data |
| **Data Leakage** | Inflated returns 2-6x in early tests |
| **Bottom Line** | No strategy beats buy & hold consistently |

---

**All consolidated results in parent directory SESSION_SUMMARY_COMPREHENSIVE.md**
│   ├── IMPLEMENTATION_PLAN.md       (plan + progress log)
│   ├── FINAL_RESULTS_SUMMARY.md     (results write-up)
│   ├── model_performance.png        (test-set metric comparison)
│   ├── trading_equity.png           (strategy equity curves)
│   └── eda/                         (EDA summaries + plots)
└── README.md               (This file)
```

## Methodology

- **Sample:** one row per (Stock, Date) over the forecast window
  (2025-11-18 → 2026-11-17); 495 eligible stocks after eligibility filters.
- **Target:** 5-trading-day forward close return (matches Aidan's primary
  anomaly-validation horizon). Direction derived from the sign.
- **Features:** 7 market features (returns, volatility, volume z-score,
  range, trend) as baseline; +22 anomaly features (per-model normalized
  residuals, CI violations, interval widths, disagreement, train-period
  coverage, Isolation Forest score) for the enhanced experiments.
- **Splits:** chronological 60/20/20 with purged target windows; hyperparameter
  tuning on validation only; final evaluation on the untouched test set.
- **Leakage controls:** all features are trailing/causal; static reliability
  features and Isolation Forest are fit on training rows only; scalers fit on
  training data only.
- **Baselines:** naive zero/persistence predictors and the four traditional
  forecasts converted to implied 5-day return forecasts (fixed-origin, stale
  but honest — no lookahead).
- **Trading:** single rule — signal at close → enter next open; equal-weight
  long portfolio of stocks with predicted 5-day return > 0, 5-day hold,
  10 bps per unit weight change; test period starts in cash using only
  test-period signals. Benchmark = equal-weight daily-rebalanced portfolio
  of the eligible universe (SPY unavailable in local data).

## Execution

Requires Python 3.12 with the project virtual environment:

```bash
cd Machine_Learning
python -m venv .venv && .venv/bin/pip install -r requirements.txt  # if needed

.venv/bin/python Data_Preparation/Consolidate_Predictions.py
.venv/bin/python Feature_Engineering/Exploratory_Analysis.py
.venv/bin/python Feature_Engineering/Build_Features.py
.venv/bin/python "SVM Model/SVM_Experiments.py"          # slow (~45 min, RBF SVR)
.venv/bin/python "Random Forest Model/RF_Experiments.py"
.venv/bin/python Model_Comparison/Compare_Models.py
.venv/bin/python Trading_Strategy/Trading_Strategy.py
```

**Reproducing the final evaluation without retraining:** the large parquet
inputs (`Consolidated_Predictions.parquet`, `Feature_Matrix.parquet`) and the
saved model are not tracked in git. `Compare_Models.py` and
`Trading_Strategy.py` automatically detect their absence and run in
"reproduction mode" using only tracked files — the SVM/RF prediction CSVs,
`Model_Comparison/Evaluation_Set.csv` (test keys, targets, closes, and the
four time-series baseline predictions), and Aidan's raw OHLCV CSV
(`Sample YFinance Test/sp500_top500_data.csv`, tracked in the repo). Verified
to produce byte-identical results. Reproducing the *full pipeline* instead
requires regenerating Aidan's per-stock forecast CSVs (see his forecasting
scripts) before running the stages above in order.

Approximate runtimes: SVM experiments are the bottleneck (~45 min, RBF SVR
on ~71k training rows); RF experiments, feature build, and consolidation each
take a few minutes; model comparison and the backtest run in ~1-2 min.

## Key Results

See `docs/FINAL_RESULTS_SUMMARY.md` for the full write-up. In brief:

- Anomaly features did **not** help: SVM MSE improved marginally but MAE
  and directional accuracy worsened; RF worsened all three metrics.
- Neither ML model beats the zero-return predictor on MSE/MAE, nor the
  always-positive (54.3%) / persistence (54.4%) directional benchmarks.
- Baseline ML strategies modestly beat the daily-rebalanced benchmark;
  anomaly-enhanced strategies were clearly worse. Predictive accuracy and
  trading profitability are distinct — see the summary for details.
- Report figures: `docs/model_performance.png`, `docs/trading_equity.png`.

## Current Status

All stages complete and executed successfully. Results documented in
`docs/FINAL_RESULTS_SUMMARY.md`; progress log in `docs/IMPLEMENTATION_PLAN.md`.
