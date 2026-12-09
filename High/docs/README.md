# Documentation Index

## Overview

This folder contains all project documentation organized by topic:
- **model_comparison/**: Model performance analysis and ML comparison setup
- **anomaly_analysis/**: Anomaly detection framework and output documentation

---

## Model Comparison Docs

### [MODEL_COMPARISON_QUICK_REFERENCE.md](model_comparison/MODEL_COMPARISON_QUICK_REFERENCE.md)
**Start here for quick overview**
- Quick lookup tables for model performance
- Decision matrix for model selection
- Performance metrics at a glance
- Recommendations by use case

### [MODEL_COMPARISON_COMPREHENSIVE.md](model_comparison/MODEL_COMPARISON_COMPREHENSIVE.md)
**Deep dive into all models**
- Detailed analysis of SARIMA, AR, MA, HW, Prophet
- Parameter distributions across stocks
- Comparative strengths and weaknesses
- Key findings and statistical analysis
- Recommended next steps

### [ML_COMPARISON_SPECIFICATION.md](model_comparison/ML_COMPARISON_SPECIFICATION.md)
**For your partner's ML model training**
- Complete data architecture documentation
- Feature engineering guide (4 categories, multiple variants)
- Evaluation metrics framework
- Expected results and hypotheses
- Timeline and deliverables

---

## Anomaly Analysis Docs

### [ANALYSIS_FRAMEWORK_README.md](anomaly_analysis/ANALYSIS_FRAMEWORK_README.md)
**Complete framework workflow**
- Anomaly detection priorities and methods
- Stock classification system
- Output file structure
- Usage guide for ML comparison
- Extension ideas

### [ANOMALY_OUTPUT_SUMMARY.md](anomaly_analysis/ANOMALY_OUTPUT_SUMMARY.md)
**Output files and results**
- Detailed description of all generated files
- Stock classification summary statistics
- Anomaly detection summary
- Partner handoff instructions
- File locations and sharing guide

### [PROJECT_COMPLETION_SUMMARY.txt](anomaly_analysis/PROJECT_COMPLETION_SUMMARY.txt)
**High-level execution summary**
- Project status and completion metrics
- Output file overview
- Classification results summary
- Next steps for partner
- Questions to explore

### [Anomaly_Analysis_Framework.ipynb](anomaly_analysis/Anomaly_Analysis_Framework.ipynb)
**Executable notebook**
- Complete pipeline implementation
- Data loading and processing
- Anomaly detection logic
- Stock classification algorithms
- Output file generation
- Can be re-run if needed

---

## Quick Start Guide

### For Initial Review
1. Read [MODEL_COMPARISON_QUICK_REFERENCE.md](model_comparison/MODEL_COMPARISON_QUICK_REFERENCE.md) (5 min)
2. Review stock classification summary in [ANOMALY_OUTPUT_SUMMARY.md](anomaly_analysis/ANOMALY_OUTPUT_SUMMARY.md) (10 min)
3. Check [PROJECT_COMPLETION_SUMMARY.txt](anomaly_analysis/PROJECT_COMPLETION_SUMMARY.txt) for next steps (5 min)

### For Partner's ML Work
1. Start with [ML_COMPARISON_SPECIFICATION.md](model_comparison/ML_COMPARISON_SPECIFICATION.md)
2. Reference [ANALYSIS_FRAMEWORK_README.md](anomaly_analysis/ANALYSIS_FRAMEWORK_README.md) for feature details
3. Use files in `Stock_Features/` and `ML_Comparison_Data/` folders

### For Deep Dive
1. Read [MODEL_COMPARISON_COMPREHENSIVE.md](model_comparison/MODEL_COMPARISON_COMPREHENSIVE.md) for model details
2. Review [ANOMALY_OUTPUT_SUMMARY.md](anomaly_analysis/ANOMALY_OUTPUT_SUMMARY.md) for output structure
3. Examine [Anomaly_Analysis_Framework.ipynb](anomaly_analysis/Anomaly_Analysis_Framework.ipynb) for implementation

---

## Key Results Summary

### Best Model for CI Coverage
**SARIMA**: 93.77% average confidence interval coverage
- 99.8% success rate (499/500 stocks)
- Data-driven parameter selection
- Trading days seasonal period (s=21)

### Stock Classifications
- **78.4%** Low Volatility stocks
- **66.2%** Random Walk pattern
- **~95%** No strong seasonality

### Output Files Generated
- **1** Stock features matrix (500 stocks × 13 features)
- **2** ML training/test datasets (1M+ total rows)
- **1,996** Per-stock anomaly files (4 models each)
- **5** Documentation files

### Ready for
- Machine learning model training (SVM, Random Forest)
- Trading strategy development
- Anomaly-based feature engineering
- Baseline comparison analysis

---

## Document Relationships

```
MODEL COMPARISON
├── QUICK_REFERENCE.md (overview)
├── COMPREHENSIVE.md (detailed)
└── ML_SPECIFICATION.md (for partner)

ANOMALY ANALYSIS
├── README.md (workflow)
├── OUTPUT_SUMMARY.md (file descriptions)
├── PROJECT_SUMMARY.txt (execution status)
└── Framework.ipynb (implementation)
```

---

## For Questions or References

- **Model performance questions**: See MODEL_COMPARISON_COMPREHENSIVE.md
- **Feature engineering**: See ML_COMPARISON_SPECIFICATION.md
- **Anomaly detection details**: See ANALYSIS_FRAMEWORK_README.md
- **Output file format**: See ANOMALY_OUTPUT_SUMMARY.md
- **Implementation details**: See Anomaly_Analysis_Framework.ipynb

---

**Last Updated**: 2026-12-07
**Status**: Complete and organized
