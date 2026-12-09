# Multi-Price Time-Series Analysis Pipeline

## Quick Start

Run the complete analysis for Close, High, and Low prices:

```bash
python run_all_models.py
```

Expected duration: **4-6 hours**

---

## Status

**Setup**: Complete ✓
**Models**: Running (will process all 12 models sequentially)
**Data**: Loaded from Sample YFinance Test/sp500_top500_data.csv
**Output**: Saved to Close/, High/, Low/ folders

---

## What This Does

Analyzes S&P 500 stock data across 4 price columns using 4 time-series models:

**Price Types**: Open (reference), Close, High, Low
**Models**: SARIMA, AR, Holt-Winters, Prophet
**Stocks**: 500
**Output**: Predictions, confidence intervals, error metrics, visualizations, ML datasets

---

## Project Structure

```
Final Project/
├── Open/              (Original analysis - reference)
├── Close/             (Analysis in progress)
├── High/              (Analysis in progress)
├── Low/               (Analysis in progress)
├── run_all_models.py  (Master executor)
└── README.md          (This file)
```

Each price folder contains:
- Model results (SARIMA, AR, Holt-Winters, Prophet)
- metrics.csv (error metrics for 500 stocks)
- predictions.csv (full predictions)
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

