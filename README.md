# DSCC-475 Final Project: Stock Price Anomaly Detection & ML Trading Strategies

**Status:** ✅ Project Complete  
**Last Updated:** December 9, 2026

---

## ⭐ START HERE

Pick what you need:

### **[SESSION_SUMMARY_COMPREHENSIVE.md](./SESSION_SUMMARY_COMPREHENSIVE.md)** - READ THIS FIRST
**Complete analysis of all strategies and findings (15-20 min)**
- All 10+ strategies evaluated and ranked
- Key findings: anomaly detection is toxic, RF_no_anomaly works best
- Data leakage discovery and proper backtest results
- Recommendations for next steps

### **[FINAL_PROJECT_REPORT.md](./FINAL_PROJECT_REPORT.md)** - FOR ACADEMIC SUBMISSION
**Formal thesis-ready report (Academic format)**
- Methodology, results, analysis, conclusions
- Professional format for submission

### **[Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md](./Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md)** - DETAILED BACKTEST RESULTS
**Strategy-by-strategy performance on unseen data**
- Comprehensive performance tables
- Detailed metrics (Sharpe, win rate, drawdown)
- Performance rankings

---

## 🏆 Key Results (TL;DR)

| Strategy | Return | Win Rate | Status |
|----------|--------|----------|--------|
| Buy & Hold | +16.08% | 50.0% | 🏆 Benchmark |
| RF_no_anomaly | +7.70% | 52.2% | ✓ Best ML |
| SVM_no_anomaly | +2.80% | 51.0% | ⚠️ Weak |
| RF_with_anomaly | -16.85% | 44.7% | ☠️ Toxic |
| SVM_with_anomaly | -19.58% | 43.9% | ☠️ Toxic |

**Critical Finding:** Anomaly detection destroys trading performance (-20 to -25 percentage points)

---

## 📂 Project Structure

```
Final Project/
├── README.md                        (This file - Quick nav)
├── SESSION_SUMMARY_COMPREHENSIVE.md (⭐ MAIN DOC - All findings)
├── FINAL_PROJECT_REPORT.md          (Formal report)
├── Machine_Learning/
│   ├── Backtest_Proper_Split/
│   │   └── OLD_STRATEGIES_PROPER_RESULTS.md (Backtest details)
│   ├── Random Forest Model/
│   ├── SVM Model/
│   └── [Implementation folders]
├── DEPRECATED_ARCHIVE/              (Old docs - for reference)
└── [Data folders: Open/, Close/, High/, Low/]
```

---

## 🎯 Quick Navigation

**What do you need?**

| Question | Read |
|----------|------|
| What happened in this project? | SESSION_SUMMARY_COMPREHENSIVE.md |
| Give me a formal report | FINAL_PROJECT_REPORT.md |
| Show me the backtest results | Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md |
| What's the methodology? | SESSION_SUMMARY_COMPREHENSIVE.md → Technical Specifications |
| I want all the details | SESSION_SUMMARY_COMPREHENSIVE.md |
| Confused about docs? | See DEPRECATED_ARCHIVE/ folder for other reference docs |

---

## 🔍 What You Need to Know

### The Core Finding
When strategies were evaluated on **proper backtest data (unseen)** instead of leaky data:
- Anomaly detection models became catastrophic (-16% to -20%)
- Simple RF_no_anomaly (+7.70%) outperformed complex ensembles
- Time-series forecasting proved too weak
- Market efficiency is real: hard to beat buy & hold (+16%)

### Why This Matters
- **Data leakage**: Early results inflated 2-6x compared to honest evaluation
- **Anomaly signals**: Looked good in-sample but destroyed out-of-sample performance
- **Complexity trap**: Fancier models often perform worse than simple baselines
- **Methodology**: Proper train/val/test separation is non-negotiable

### Bottom Line
✓ Feature engineering can extract trading signal (RF_no_anomaly proves this)  
✗ Current anomaly approach specifically destroys value  
✗ Beating buy & hold (+16%) is extremely hard  
? Needs redesign focused on improving baseline, not adding anomaly signals

---

## 📖 Document Reference

**Active Documents:**
- **README.md** (this file) - Navigation
- **SESSION_SUMMARY_COMPREHENSIVE.md** - All findings and analysis
- **FINAL_PROJECT_REPORT.md** - Formal report
- **Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md** - Backtest details

**Reference (Deprecated):**
- See **DEPRECATED_ARCHIVE/** folder for older analysis and intermediate docs
- Each file has notes explaining why it's superseded

---

## ✅ Project Status

| Component | Status | Key Finding |
|-----------|--------|-------------|
| **Time-Series Analysis** | Complete | SARIMA, AR, Holt-Winters, Prophet all evaluated |
| **Anomaly Detection** | Complete | Signals don't generalize to trading (toxic) |
| **ML Models** | Complete | RF_no_anomaly best non-benchmark option |
| **Backtesting** | Complete | Proper methodology implemented (zero leakage) |
| **Documentation** | Complete | Consolidated to core essentials |

---

## 🚀 For Different Audiences

**Students/Researchers:**
1. Start: This README
2. Read: SESSION_SUMMARY_COMPREHENSIVE.md
3. Deep dive: Machine_Learning/Backtest_Proper_Split/OLD_STRATEGIES_PROPER_RESULTS.md

**Academic Submission:**
→ Use: FINAL_PROJECT_REPORT.md

**Code Review/Implementation:**
→ Check: Machine_Learning/ folder (models, backtests, data prep)

**Looking for Specific Info:**
→ Check: SESSION_SUMMARY_COMPREHENSIVE.md (has sections for everything)

---

## 📊 Data & Code

- **Data sources:** Machine_Learning/Data_Preparation/
- **Models:** Machine_Learning/Random Forest Model/, Machine_Learning/SVM Model/
- **Backtests:** Machine_Learning/Backtest_Proper_Split/
- **Features:** Machine_Learning/Feature_Engineering/
- **Raw time-series results:** Open/, Close/, High/, Low/ folders

---

**All essential information is in SESSION_SUMMARY_COMPREHENSIVE.md. That's where to start for detailed findings.**
- plots/ (visualizations)
- Stock_Features/ (classification matrix)
- ML_Comparison_Data/ (train/test datasets)
- docs/ (detailed documentation)

---

## Data Column Mapping

```
sp500_top500_data.csv structure:
  AAPL      = Open price
  AAPL.1    = High price
  AAPL.2    = Low price
  AAPL.3    = Close price
  AAPL.4    = Volume (not analyzed)
```

All models automatically load the correct column.

---

## Model Performance (from Open baseline)

| Model | Coverage | Success | Speed |
|-------|----------|---------|-------|
| SARIMA | 93.77% | 99.8% | Slowest |
| Holt-Winters | 87.10% | 99.8% | Medium |
| AR | 84.73% | 99.8% | Fastest |
| Prophet | 82.28% | 100% | Medium |

**Coverage** = % of predictions within 95% confidence interval

---

## Execution Timeline

Sequential execution by model (recommended):
- SARIMA: 90-120 min per price type (3 × price types)
- Holt-Winters: 45-60 min per price type
- AR: 30-45 min per price type (fastest)
- Prophet: 45-60 min per price type

**Total**: ~4-6 hours for all 12 runs (4 models × 3 price types)

---

## Running Individual Models (Optional)

```bash
# Close price SARIMA
cd Close\SARIMA Model
python SARIMA_Multi.py

# High price AR
cd High\AR Model
python AR_Multi.py

# Low price Prophet
cd Low\Prophet Model
python Prophet_Multi_Test.py
```

---

## Output Files

After execution, each price folder contains:

**Per Model**:
- `{Model}/metrics.csv` - Error metrics for all 500 stocks
- `{Model}/predictions.csv` - Full predictions with CI bounds
- `{Model}/plots/` - 500 visualizations

**Aggregated**:
- `Stock_Features/Stock_Classification_Features.csv` - 500 stocks × 13 features
- `ML_Comparison_Data/Train_Features.csv` - 400 stocks (80% split)
- `ML_Comparison_Data/Test_Features.csv` - 100 stocks (20% split)

**Total per price**: ~200MB, includes 2,000+ visualizations

---

## Key Outputs Explained

### metrics.csv
Per-stock error metrics:
- Stock symbol
- SARIMA/AR order detected
- Success (whether model converged)
- Points_Inside (actual values within 95% CI)
- Coverage percentage
- MSE, RMSE, MAE, MAPE (error metrics)
- R² (prediction quality)
- Directions_Match (% of correct trend predictions)

### predictions.csv
Complete prediction results:
- Stock name
- Date
- Actual price
- Predicted price
- Lower/Upper 95% confidence interval bounds
- Residual (error)

### plots/
Visualizations for each of 500 stocks:
- Time series plot with actual vs predicted
- Confidence interval shaded region
- Residual plot
- Quality metrics on plot

---

## Setup Verification

✓ Folder structures created (27 folders)
✓ Model scripts parameterized (12 scripts)
✓ Price column mapping verified
✓ Path construction fixed (goes up 2 levels from model folder)
✓ Dependencies available
✓ Ready to execute

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "FileNotFoundError" | Verify Close/, High/, Low/ folders exist and paths are correct |
| Some stocks fail | Normal - check metrics.csv Success column (99.8%+ expected) |
| Out of memory | Run models individually instead of all at once |
| Very slow | SARIMA takes 2 hours/price - expected. Use run_all_models.py for monitoring |
| Wrong price column | Verify generate_price_models.py ran correctly |

---

## Documentation by Folder

Each price folder contains detailed documentation:
- `ORGANIZATION_README.md` - Price-specific overview
- `docs/model_comparison/` - Model comparison details
- `docs/anomaly_analysis/` - Anomaly detection framework
- `price_config.txt` - Price column configuration

---

## Next Steps

1. **Monitor**: Watch console output from run_all_models.py for real-time progress
2. **Wait**: 4-6 hours for completion
3. **Verify**: Check metrics.csv in each folder for results
4. **Review**: Look at plots/ directories for visualizations
5. **Share**: Provide Close/, High/, Low/ folders to ML team

---

## Technical Notes

**Path Construction**: Each model script uses a two-level up path to find the project root:
- Script location: `{PriceType}/{Model}/script.py`
- Goes up 2 levels to reach: `Final Project/`
- Finds data at: `Final Project/Sample YFinance Test/sp500_top500_data.csv`

**Model Order Selection**: 
- AR order (p): From AR_Multi.py analysis
- Differencing (d): From ADF stationarity test
- MA order (q): From MA_Multi.py analysis (mostly 0 as MA rarely viable)
- Seasonal period (s): 21 trading days per month

---

**Status**: Analysis running
**Command**: `python run_all_models.py`
**Data location**: Sample YFinance Test/sp500_top500_data.csv

