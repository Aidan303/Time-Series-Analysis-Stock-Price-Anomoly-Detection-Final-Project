# DSCC-475 Final Project

## Project title
Anomaly-Informed Machine Learning for Stock Return Prediction

## Team
- Aidan Hartman
- Grayson Honig

## Purpose of this repository
This repository contains the full code, data inputs, intermediate outputs, plots, and reports for the final DSCC-475 project. It is organized so an instructor can:

1. Read the final report and supporting summaries.
2. Inspect code for each pipeline stage.
3. Validate that reported results map to tracked output files.
4. Re-run the key evaluation pipeline if desired.

---

## Start here (grading quick path)

1. Final LaTeX report and compiled PDF:
   - [final_project_report.tex](./final_project_report.tex)
   - [final_project_report.pdf](./final_project_report.pdf)
2. Formal markdown report:
   - [FINAL_PROJECT_REPORT.md](./FINAL_PROJECT_REPORT.md)
3. End-to-end ML results summary:
   - [Machine_Learning/docs/FINAL_RESULTS_SUMMARY.md](./Machine_Learning/docs/FINAL_RESULTS_SUMMARY.md)
4. Proper backtest documentation:
   - [Machine_Learning/Backtest_Proper_Split/BACKTEST_REPORT.md](./Machine_Learning/Backtest_Proper_Split/BACKTEST_REPORT.md)
   - [Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md](./Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md)
5. Anomaly validation write-up:
   - [Anomaly_Return_Validation/RESULTS_SUMMARY_500STOCKS.md](./Anomaly_Return_Validation/RESULTS_SUMMARY_500STOCKS.md)

---

## Final findings (high level)

- Adding anomaly features did not improve pooled 5-day return prediction.
- Baseline RF and SVM were modestly positive in the held-out backtest.
- Anomaly-enhanced RF and SVM underperformed and were negative net of costs.
- Fixed-origin forecast quality degrades with horizon, limiting stale forecast utility.
- Sparse stock-level anomaly signal did not generalize as a robust pooled trading signal.

---

## Repository structure

```text
Final Project/
|-- README.md
|-- final_project_report.tex
|-- final_project_report.pdf
|-- FINAL_PROJECT_REPORT.md
|-- RESULTS_SUMMARY.md
|-- RESULTS_COMPREHENSIVE.md
|-- Proposal.docx
|-- Proposal.txt
|-- Anomaly-Informed Machine Learning for Stock Return Prediction.pptx
|-- Sample YFinance Test/
|   |-- sp500_top500_data.csv
|   |-- Test_pull.py
|   `-- other data pull notebooks/scripts
|-- Anomaly_Return_Validation/
|   |-- validate_anomalies_multi.py
|   |-- return_validation.py
|   |-- anomaly_detection.py
|   |-- results/
|   |-- plots/
|   `-- RESULTS_SUMMARY_500STOCKS.md
|-- Machine_Learning/
|   |-- requirements.txt
|   |-- Data_Preparation/
|   |-- Feature_Engineering/
|   |-- Random Forest Model/
|   |-- SVM Model/
|   |-- Model_Comparison/
|   |-- Trading_Strategy/
|   |-- Backtest_Proper_Split/
|   `-- docs/
|-- Open/
|-- High/
|-- Low/
|-- Close/
|   `-- time-series model scripts, metrics, predictions, and plots by price type
|-- detrended_analysis/
|-- _Implementation_Archive/
`-- DEPRECATED_ARCHIVE/
```

### Directory intent
- `Machine_Learning/`: final pooled-feature ML pipeline and proper holdout backtest.
- `Anomaly_Return_Validation/`: stock-level anomaly and forward-return statistical validation.
- `Open/`, `High/`, `Low/`, `Close/`: per-price-type forecasting model runs and outputs.
- `detrended_analysis/`: focused decomposition diagnostics and examples used in reporting.
- `_Implementation_Archive/`, `DEPRECATED_ARCHIVE/`: historical iterations kept for traceability.

---

## Data notes and coverage

- Primary raw market data file: [Sample YFinance Test/sp500_top500_data.csv](./Sample%20YFinance%20Test/sp500_top500_data.csv)
- Initial universe: 500 S&P 500 constituents.
- Three stocks had less than 5 years of history and were excluded.
- No missing OHLCV values remained for retained stocks in the final analysis set.
- Final pooled modeling universe after coverage filters: 495 stocks.

---

## How to reproduce the core ML evaluation

The fastest reproducible path is to run the `Machine_Learning` pipeline.

### Prerequisites
- Python 3.12
- Install dependencies from:
  - [Machine_Learning/requirements.txt](./Machine_Learning/requirements.txt)

### Commands (PowerShell example)

```powershell
Set-Location ".\Machine_Learning"
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt

.\.venv\Scripts\python Data_Preparation\Consolidate_Predictions.py
.\.venv\Scripts\python Feature_Engineering\Exploratory_Analysis.py
.\.venv\Scripts\python Feature_Engineering\Build_Features.py
.\.venv\Scripts\python "SVM Model\SVM_Experiments.py"
.\.venv\Scripts\python "Random Forest Model\RF_Experiments.py"
.\.venv\Scripts\python Model_Comparison\Compare_Models.py
.\.venv\Scripts\python Trading_Strategy\Trading_Strategy.py
```

### Main generated outputs to inspect
- [Machine_Learning/Model_Comparison/Model_Comparison_Results.csv](./Machine_Learning/Model_Comparison/Model_Comparison_Results.csv)
- [Machine_Learning/docs/model_performance.png](./Machine_Learning/docs/model_performance.png)
- [Machine_Learning/docs/trading_equity.png](./Machine_Learning/docs/trading_equity.png)
- [Machine_Learning/Backtest_Proper_Split/](./Machine_Learning/Backtest_Proper_Split/)

For detailed ML pipeline notes, see:
- [Machine_Learning/README.md](./Machine_Learning/README.md)

---

## How to reproduce anomaly validation

Use the scripts under [Anomaly_Return_Validation/](./Anomaly_Return_Validation/):

- [validate_anomalies_multi.py](./Anomaly_Return_Validation/validate_anomalies_multi.py)
- [analyze_500_results.py](./Anomaly_Return_Validation/analyze_500_results.py)
- [generate_summary_plots.py](./Anomaly_Return_Validation/generate_summary_plots.py)

Primary outputs:
- [Anomaly_Return_Validation/results/anomaly_validation_results.csv](./Anomaly_Return_Validation/results/anomaly_validation_results.csv)
- [Anomaly_Return_Validation/plots/anomaly_validation_summary.png](./Anomaly_Return_Validation/plots/anomaly_validation_summary.png)
- [Anomaly_Return_Validation/RESULTS_SUMMARY_500STOCKS.md](./Anomaly_Return_Validation/RESULTS_SUMMARY_500STOCKS.md)

---

## Time-series forecasting artifacts

Per-price model runs and outputs are in:
- [Open/](./Open/)
- [High/](./High/)
- [Low/](./Low/)
- [Close/](./Close/)

Each contains model scripts (AR, SARIMA, Holt-Winters, Prophet), metrics, prediction outputs, and plots.

---

## Computational expectations

- Full pipeline reruns can be time-intensive and storage-heavy.
- SVM experiments are typically the longest ML stage.
- Time-series model folders include large prediction and plot artifacts for many symbols.

If grading is time-constrained, review tracked outputs and reports first, then execute only targeted scripts.

---

## Submission checklist (for zip handoff)

- [x] Final report source and PDF included.
- [x] Proposal and presentation materials included.
- [x] Code for data prep, modeling, comparison, and trading included.
- [x] Output artifacts and figures used in the report included.
- [x] Archive folders retained for provenance (not required for core grading).

---

## Notes

- This repository intentionally preserves both final and historical iterations for transparency.
- For the final narrative and rubric-aligned interpretation, use [final_project_report.pdf](./final_project_report.pdf).
