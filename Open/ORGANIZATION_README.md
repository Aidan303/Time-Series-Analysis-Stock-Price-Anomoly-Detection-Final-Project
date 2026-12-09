# Final Project Organization - Open Stock Analysis

## Summary

All analysis of the **Opening Price Column** for S&P 500 stocks has been organized into a single `Open/` folder.

This folder contains all models, predictions, anomaly analysis, and documentation related to opening price forecasting and analysis.

---

## Directory Structure

```
Final Project/
│
├── Open/                                    (All opening price analysis)
│   ├── docs/                                (All documentation)
│   │   ├── README.md                        (Navigation guide)
│   │   ├── model_comparison/
│   │   │   ├── MODEL_COMPARISON_QUICK_REFERENCE.md
│   │   │   ├── MODEL_COMPARISON_COMPREHENSIVE.md
│   │   │   └── ML_COMPARISON_SPECIFICATION.md
│   │   └── anomaly_analysis/
│   │       ├── ANALYSIS_FRAMEWORK_README.md
│   │       ├── ANOMALY_OUTPUT_SUMMARY.md
│   │       ├── PROJECT_COMPLETION_SUMMARY.txt
│   │       └── Anomaly_Analysis_Framework.ipynb
│   │
│   ├── Stock_Features/                      (Classification matrix)
│   │   └── Stock_Classification_Features.csv
│   │
│   ├── ML_Comparison_Data/                  (Training/test data for ML)
│   │   ├── Train_Features.csv
│   │   └── Test_Features.csv
│   │
│   ├── Anomaly_Analysis/                    (Per-stock anomaly details)
│   │   └── [1,996 CSV files]                (4 models × ~500 stocks)
│   │
│   ├── SARIMA Model/
│   │   ├── metrics.csv
│   │   ├── predictions/
│   │   └── plots/
│   │
│   ├── AR Model/
│   │   ├── metrics.csv
│   │   ├── predictions/
│   │   └── plots/
│   │
│   ├── Holt-Winter Model/
│   │   ├── metrics.csv
│   │   ├── predictions/
│   │   ├── plots/
│   │   └── README.md
│   │
│   ├── Prophet Model/
│   │   ├── metrics.csv
│   │   ├── predictions/
│   │   └── plots/
│   │
│   └── MA Model (No Useable Models)/
│       └── [Reference only - MA not applicable to opening prices]
│
├── Sample Alpha Vantage API Test/           (Sample test data - ignored)
│
└── Sample YFinance Test/                    (Sample test data - ignored)
```

---

## What's Inside the Open/ Folder

### Documentation (docs/)
- Complete analysis and methodology
- Model performance comparisons
- ML comparison specification for partner
- Anomaly detection framework details
- Quick reference guides

### Models (SARIMA Model/, AR Model/, HW Model/, Prophet Model/)
- Trained models on opening price data
- Predictions for all 500 stocks
- Performance metrics (MAE, RMSE, MAPE)
- Confidence interval bounds
- Visualization plots

### Analysis Results
- **Stock_Features/**: Classification of all 500 stocks by volatility, movement pattern, seasonality
- **ML_Comparison_Data/**: Training/test datasets for machine learning models
- **Anomaly_Analysis/**: 1,996 CSV files containing per-stock anomalies from all 4 models

### Key Metrics
- SARIMA: 93.77% average CI coverage (best performer)
- Holt-Winters: 87.10% coverage
- AR: 84.73% coverage
- Prophet: 82.28% coverage (but 100% success rate)

---

## Understanding the Organization

### Why "Open"?
- This folder contains **all analysis performed on the opening price column** for each stock
- It's completely separate from any other price columns (High, Low, Close, etc.)
- Clear identifier that this is the **Opening Price** analysis suite

### Sample Folders (Root Level)
- `Sample Alpha Vantage API Test/` - Ignored/example data
- `Sample YFinance Test/` - Ignored/example data
- These were preserved for reference but are not part of the main analysis

### Everything Else
- All models, predictions, and analysis are consolidated in the `Open/` folder
- Easy to identify: all opening price work is in one place
- Scalable: if closing price analysis is added later, it would go in a `Close/` folder

---

## Quick Navigation

**Start here**: `Open/docs/README.md`

**For model performance**: `Open/docs/model_comparison/MODEL_COMPARISON_QUICK_REFERENCE.md`

**For anomaly details**: `Open/docs/anomaly_analysis/ANALYSIS_FRAMEWORK_README.md`

**For ML training**: `Open/ML_Comparison_Data/` with specification in `Open/docs/model_comparison/ML_COMPARISON_SPECIFICATION.md`

**For stock features**: `Open/Stock_Features/Stock_Classification_Features.csv`

---

## Total Analysis Contents

| Item | Count/Size |
|------|-----------|
| Stocks analyzed | 500 |
| Time-series models | 4 (SARIMA, AR, HW, Prophet) |
| Predictions per model | ~1,255 per stock (test period) |
| Total predictions | ~2.5M across all models |
| Anomaly analysis files | 1,996 |
| Documentation files | 8 |
| Feature classifications | 500 × 13 features |

---

## Status

✅ All opening price analysis consolidated in `Open/` folder
✅ Documentation organized by topic
✅ Data ready for machine learning model training
✅ Anomaly detection framework complete
✅ Stock classification results available

**Next step**: Review `Open/docs/README.md` for navigation and next steps

---

**Organization Date**: 2026-12-07
**Analysis Type**: Opening Price (Open Column)
