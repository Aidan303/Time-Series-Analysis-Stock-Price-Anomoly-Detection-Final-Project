# Final Results Summary — Machine Learning Component

**Date:** December 2026
**Question:** Do time-series anomaly features improve ML prediction of 5-day
stock returns and trading performance versus market features alone and versus
the original forecasting models?

## Headline Answer

**No — anomaly-based features did not add predictive value.** On the held-out
test set, adding forecast-derived anomaly features slightly improved SVM's MSE
but worsened its MAE and directional accuracy, and worsened all three metrics
for Random Forest. No ML model beats the simplest benchmarks on any predictive
metric. Trading results are consistent with this: anomaly-enhanced strategies
were the worst performers.

## Data & Methodology (brief)

- **Sample:** 495 eligible S&P 500 stocks × ~241 forecast-window dates
  (2025-11-18 → 2026-11-17). One row per stock-date.
- **Market features (7, baseline):** computed from the raw OHLCV data —
  1/5/20-day close returns, 20-day return volatility, 20-day volume z-score,
  20-day average high-low range, and 50-day trend deviation.
- **Anomaly features (22, enhanced only):** computed from the **Close-price**
  outputs of Aidan's four forecasting models (SARIMA, AR, Holt-Winters,
  Prophet) — per-model residuals normalized by each model's own 95%
  confidence-interval half-width, CI-violation flags, relative interval
  widths, cross-model prediction disagreement, forecast horizon, per-stock
  train-period coverage reliability, and a multivariate Isolation Forest
  score/flag fit on training data only.
- **Target:** 5-trading-day forward close return (matches Aidan's primary
  anomaly-validation horizon). Direction = sign of return.
- **Splits:** chronological 60/20/20 with purged target windows
  (train: Nov 2025–Jun 2026, val: Jun–Sep 2026, test: Sep–Nov 2026).
  Hyperparameters tuned on validation; final models retrained on
  train+validation; test used once.
- **Leakage controls:** all features are trailing/causal; coverage
  reliability and Isolation Forest fit on training rows only; scalers fit on
  training data only. Key/target alignment across all predictors verified
  programmatically; all feature and prediction values confirmed finite
  (no imputation was required).

## Predictive Performance (test set, n = 22,770)

| Predictor | MSE | MAE | Directional Acc. |
|-----------|-----|-----|------------------|
| Always positive (benchmark) | 30.55 | 3.83 | **54.26%** |
| Naive zero | 30.56 | 3.83 | N/A |
| RF, no anomaly | 31.39 | 3.86 | 53.22% |
| SVM, no anomaly | 31.28 | 3.87 | 52.07% |
| SVM, with anomaly | **31.02** | 3.88 | 44.85% |
| RF, with anomaly | 37.60 | 4.19 | 45.56% |
| Naive persistence | 62.94 | 5.37 | **54.39%** |
| TS SARIMA | 920.08 | 22.32 | 48.82% |
| TS Holt-Winters | 1286.02 | 24.02 | 49.81% |
| TS AR | 1473.02 | 25.25 | 48.15% |
| TS Prophet | 5519.80 | 42.19 | 49.95% |

**Interpretation:**

- **Neither ML model beats the zero-return predictor on MSE or MAE** —
  expected for 5-day stock returns, which are close to unpredictable.
- **Neither baseline ML model beats the directional benchmarks:** always-
  positive achieves 54.26% and persistence 54.39%, versus 53.2% (RF) and
  52.1% (SVM) for the best ML models.
- **Anomaly features:** SVM MSE improves slightly (31.28 → 31.02) but MAE
  and directional accuracy worsen; RF anomaly features worsen all three
  metrics. The same direction held at the tuning stage (validation MAE:
  SVM 3.73 → 3.98, RF 3.76 → 4.14), so the test result is consistent rather
  than a single-split fluke.
- **Validation caveat:** the "validation" rows in the saved prediction files
  were produced by models retrained on train+validation and are therefore
  *not* independent validation results. The honest pre-refit validation
  evidence is the tuning-stage MAE above. No SVR retraining was performed
  to recover additional validation metrics.
- **TS forecasts as return predictors** are very poor (MAE 22–42%), but
  these are fixed-origin forecasts made up to a year before the signal
  date — staleness, not necessarily model quality, drives this.

## Trading Results (test period, ~50 trading days)

Rule: signal at close of day t → enter at next trading day's **open**;
long equal-weight portfolio of stocks with predicted 5-day return > 0;
hold 5 trading days; 10 bps charged on every unit of weight change
(entries and exits). Test period starts in cash; only test-period signals
used; holdings follow each stock's actual trading calendar.
Benchmark = equal-weight **daily-rebalanced** portfolio of the eligible
universe (gross returns). SPY was not available in the local data and was
not used.

| Strategy | Cum. Return | Sharpe | Max Drawdown |
|----------|-------------|--------|--------------|
| Equal-weight daily rebalanced | +0.56% | 0.28 | -4.10% |
| SVM no anomaly | +1.16% | 0.50 | -3.93% |
| SVM with anomaly | -0.76% | -0.20 | -3.81% |
| RF no anomaly | +1.32% | 0.56 | -3.94% |
| RF with anomaly | **-5.19%** | **-1.37** | **-7.15%** |
| TS SARIMA | +3.44% | 1.06 | -5.63% |
| TS AR | +1.35% | 0.51 | -4.74% |
| TS Holt-Winters | +3.54% | 1.23 | -4.32% |
| TS Prophet | +1.34% | 0.54 | -3.68% |

**Predictive accuracy ≠ trading profitability.** The baseline ML
strategies beat the benchmark modestly (+1.2–1.3% vs +0.56%), but the
margin is small, the evaluation window is short, and the signals are
nearly always-on (≈490 of 495 stocks held on a typical day), so the
strategies closely track the market. The anomaly-enhanced strategies are
clearly worse — RF with anomaly loses 5.2% while the benchmark gains
0.6%. TS-model strategies look better on this window but carry higher
turnover and drawdowns; a ~7-week test period is far too short to draw
trading conclusions from them.

## What We Learned

1. The pipeline works end-to-end and is fully reproducible via the scripts
   in `Machine_Learning/`.
2. Market features carry essentially all usable signal; the engineered
   forecast-anomaly features added noise rather than insight for pooled
   5-day return prediction.
3. **Pooled-stock signal dilution is a plausible explanation, not a proven
   cause:** Aidan's anomaly-return validation found significant
   anomaly→return relationships in only ~11% of stocks, suggesting the
   signal is sparse and stock-specific. Pooling 495 stocks may average
   those effects away — but we did not test stock-conditioned models, so
   this remains a hypothesis.
4. Fixed-origin forecasts degrade badly as return predictors at long
   horizons; any future work should use rolling-origin forecasts.

## Limitations

- **Short evaluation period:** ~50 usable test days in a mildly positive
  market regime; all conclusions are provisional.
- **Overlapping forward returns:** 5-day targets overlap heavily across
  consecutive signal dates, so effective sample size is much smaller than
  n = 22,770 and daily returns are autocorrelated.
- **Fixed-origin forecast staleness:** residual/anomaly features partly
  reflect forecast deterioration with horizon rather than pure anomaly
  signal; horizon and CI-normalization mitigate but do not eliminate this.
- **Stock-universe selection:** eligibility required sufficient coverage in
  every split, excluding recent listings and short-history names (495 of
  500 stocks retained).
- **Prior exploration:** the forecast window was already analyzed in
  Aidan's earlier work, so it is not a pristine holdout.
- **Single horizon:** only the 5-day target was modeled; 10/20-day targets
  were computed but not pursued given weak 5-day results.
- **Simple strategy:** one trading rule, no optimization; results should
  not be read as a tradable system.

## Reproduce

```bash
cd Machine_Learning
.venv/bin/python Data_Preparation/Consolidate_Predictions.py
.venv/bin/python Feature_Engineering/Exploratory_Analysis.py
.venv/bin/python Feature_Engineering/Build_Features.py
.venv/bin/python "SVM Model/SVM_Experiments.py"          # slow (~45 min, RBF SVR)
.venv/bin/python "Random Forest Model/RF_Experiments.py"
.venv/bin/python Model_Comparison/Compare_Models.py
.venv/bin/python Trading_Strategy/Trading_Strategy.py
```

Plots for report/presentation: `docs/model_performance.png`,
`docs/trading_equity.png`, plus EDA figures in `docs/eda/`.
