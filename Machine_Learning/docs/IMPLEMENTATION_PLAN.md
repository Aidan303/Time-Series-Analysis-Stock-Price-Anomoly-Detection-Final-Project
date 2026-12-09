# Machine Learning Component — Implementation Notes

**Project:** DSCC-475 Final Project — anomaly-informed ML for stock return prediction
**Owners:** Grayson (ML/trading), Aidan (time-series forecasts & anomaly validation)

---

## Research Question

Does incorporating time-series anomaly information (forecast residuals, confidence
interval violations, model disagreement, Isolation Forest anomaly scores) into
machine learning models provide meaningful predictive value for future stock
returns and improve trading strategy performance — beyond market features alone
and beyond the original time-series forecasts?

## Data Inventory

- **Raw prices:** `Sample YFinance Test/sp500_top500_data.csv` — 500 stocks,
  1255 trading days, 2021-11-17 → 2026-11-17. Columns per ticker:
  `STOCK`=Open, `.1`=High, `.2`=Low, `.3`=Close, `.4`=Volume.
- **Forecasts:** `Data_Preparation/Consolidated_Predictions.parquet` —
  1,982,844 rows; 4 price types × 4 models (SARIMA, AR, Holt-Winters,
  Prophet) × 500 stocks, built from 7,988 per-stock prediction CSVs by
  `Consolidate_Predictions.py`. Forecast window = last ~251 trading days
  (2025-11-18 → 2026-11-17), which is the held-out test period of Aidan's
  80/20 splits. Forecasts are **fixed-origin, multi-step**: every row is a
  forecast made at the end of the training period, so forecast error grows
  with horizon.
- **Anomaly validation:** `Anomaly_Return_Validation/results/anomaly_validation_results.csv`
  — per-stock anomaly→return statistics at 5/10/20-day horizons (used as
  context, not as ML features).

## Pipeline

| Stage | Script | Outputs |
|-------|--------|---------|
| 1. Consolidation | `Data_Preparation/Consolidate_Predictions.py` | `Consolidated_Predictions.parquet`, `Data_Quality_Report.csv` |
| 2. EDA | `Feature_Engineering/Exploratory_Analysis.py` | `docs/eda/` summaries + plots |
| 3. Features | `Feature_Engineering/Build_Features.py` | `Feature_Matrix.parquet`, `Eligible_Stocks.csv`, `isolation_forest.joblib` |
| 4. ML experiments | `SVM Model/SVM_Experiments.py`, `Random Forest Model/RF_Experiments.py` | `SVM_Predictions.csv`, `RF_Predictions.csv` |
| 5. Evaluation | `Model_Comparison/Compare_Models.py` | `Model_Comparison_Results.csv`, `Evaluation_Set.csv`, `docs/model_performance.png` |
| 6. Trading | `Trading_Strategy/Trading_Strategy.py` | `Trading_Results.csv`, `Equity_Curves.csv`, `docs/trading_equity.png` |

## Methodology and Key Design Decisions

1. **ML sample = one row per (Stock, Date) in the forecast window**, using the
   **Close** price type for forecast-derived features (canonical price for
   return targets). Open/High/Low forecasts remain in the consolidated dataset
   but are not used as ML features — documented limitation.
2. **Target:** 5-trading-day forward close return (`Close[t+5]/Close[t] - 1`),
   consistent with Aidan's primary 5-day horizon (the strongest anomaly→return
   signal in his validation: 11.4% of stocks significant). Direction = sign of
   return. 10/20-day horizons were not pursued — the ~50-day test window
   cannot support them defensibly.
3. **Splits:** chronological 60/20/20 over the forecast window dates. Samples
   whose 5-day target window crosses a split boundary are dropped (purged).
   The final ~5 test dates have no target (data ends 2026-11-17); the backtest
   still includes them since positions opened earlier remain held.
4. **Stock eligibility:** a stock must have valid features+target observations
   in all three splits, median close ≥ $1, and nonzero volume — decided on
   training information only. Result: 495 eligible stocks; FDXF, HONA, Q, SNDK
   (short histories) and VYLR (Prophet-only, degenerate forecasts) excluded.
5. **No lookahead:** all market features use trailing windows ending at date
   t; forecast features use only that date's forecast row (the residual uses
   `Actual_t`, known at close of day t); static reliability features
   (per-stock coverage, residual scale) are computed on the **training split
   only**; Isolation Forest is fit on training rows only; all scalers fit on
   train only.
6. **Normalized residuals:** `(Actual - Predicted) / CI_half_width` per model —
   expresses forecast error in units of the model's own uncertainty and
   partially corrects for multi-step horizon growth. `Horizon` (trading days
   since forecast origin) is included as a feature and analyzed in EDA.
7. **Feature groups:** 7 market features (returns, volatility, volume
   z-score, range, trend) as the baseline group; +22 anomaly features
   (per-model residual z-scores, CI-violation flags, interval widths,
   cross-model disagreement, per-stock train-period coverage, Isolation
   Forest score/flag) for the enhanced group. The four experiments share
   identical eligible observations, targets, splits, and metrics.
8. **Models:** SVR (RBF) and RandomForestRegressor predicting the 5-day
   return in percent. Light grid search on validation only; the winner is
   retrained on train+validation for the single test evaluation. Consequently,
   saved validation predictions are post-refit and are **not** independent
   validation results — the honest pre-refit evidence is the tuning-stage
   validation MAE (SVM 3.73→3.98, RF 3.76→4.14 with anomaly features).
9. **Baselines:** naive zero-return predictor; naive persistence (the stock's
   own trailing 5-day return); always-positive directional benchmark
   (54.26% of test returns are positive, so a constant positive prediction is
   a real directional benchmark; zero-return directional accuracy is N/A);
   and each TS model's implied 5-day-ahead return forecast
   `Pred[t+5]/Actual[t] - 1` (fixed-origin, so stale but honest — no
   lookahead). All evaluated on identical keys and targets — verified
   programmatically (unique Stock/Date/Split keys, identical `y_true`,
   finite predictions; no imputation required).
10. **Trading strategy:** one interpretable rule applied identically to every
    predictor — a signal at the close of day t enters at the **next trading
    day's open** (open-to-open returns from raw OHLCV); long equal-weight
    portfolio of stocks with predicted 5-day return > 0, held 5 trading days
    with overlapping positions. Only test-period signals are used and the
    test period starts in cash (pre-test predictions cannot initialize
    positions); holdings follow each stock's actual trading calendar rather
    than feature-matrix rows. Turnover is charged at 10 bps per unit absolute
    weight change, including initial entry; max drawdown is computed from
    initial equity = 1.0. Benchmark = **EqualWeight_DailyRebalanced**
    (daily-rebalanced equal-weight portfolio of the eligible universe; SPY
    is not available in the local data). Metrics: cumulative return,
    annualized Sharpe, max drawdown, average turnover/positions.

## Data Quality

Consolidation loaded 7,988 prediction files with zero failures. Missing
values, duplicate keys, invalid confidence intervals, actual-price
inconsistencies across models, and non-finite values were all zero across the
16 model×price combinations. Documented issues retained (not corrected):
short forecast series for FDXF (25 rows), HONA (22), Q (54), SNDK (89), and
Prophet-only VYLR (7 rows, degenerate forecasts) — see
`Data_Preparation/Data_Quality_Report.csv`.

## Results

Full write-up in `FINAL_RESULTS_SUMMARY.md`; figures in
`docs/model_performance.png` and `docs/trading_equity.png`. In brief: anomaly
features did not improve 5-day return prediction — SVM anomaly MSE improved
marginally but MAE and directional accuracy worsened; RF anomaly features
worsened all three metrics. Neither ML model beats the zero-return predictor
on MSE/MAE or the always-positive/persistence directional benchmarks.
Predictive accuracy and trading profitability are distinct: baseline ML
strategies modestly beat the daily-rebalanced benchmark while anomaly
strategies were clearly worse, but the ~50-day test window supports no
strong conclusions.

## Limitations

- The ML evaluation period is short (~50 test days) and the 5-day forward
  returns overlap heavily, so effective sample size is much smaller than the
  row count.
- Aidan's forecasts are fixed-origin, multi-step forecasts — stale by
  construction over the evaluation window — and the forecast period was
  already explored in his earlier analysis.
- Pooled-stock training dilutes stock-specific anomaly signals; whether this
  is the cause of the negative result is a plausible explanation, not a
  proven one.
- The stock universe is the S&P 500 top-500 sample after eligibility
  filters, which may not generalize.
- Only Close-price forecast features are used; Open/High/Low forecasts are
  consolidated but unused.
- Validation predictions saved by the experiment scripts are post-refit and
  not independent; tuning-stage validation metrics are the honest pre-refit
  evidence.

## Reproducibility

Environment: Python 3.12.6 virtualenv with pinned dependencies
(`requirements.txt`, full pip freeze). Execute stages in pipeline order using
`.venv/bin/python` — see `README.md` for commands and runtimes (SVM
experiments are the bottleneck at ~45 min).

For git, the large intermediate files are excluded (`.venv`, both parquets,
`isolation_forest.joblib`, caches, `.DS_Store`); all scripts, docs, result
CSVs, prediction CSVs, and figures are tracked. `Compare_Models.py` and
`Trading_Strategy.py` detect missing parquet inputs and run in reproduction
mode from tracked files only — the SVM/RF prediction CSVs,
`Model_Comparison/Evaluation_Set.csv` (test keys, targets, closes, and the
four TS baseline predictions), and Aidan's raw OHLCV CSV — producing
byte-identical results (verified). Reproducing the full pipeline additionally
requires Aidan's per-stock prediction CSVs, which are not tracked in the
repository and must be regenerated with his forecasting scripts.
