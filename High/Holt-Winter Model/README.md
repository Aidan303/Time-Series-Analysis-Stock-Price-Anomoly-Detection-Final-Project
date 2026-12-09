# Holt-Winter Exponential Smoothing Model - S&P 500 Analysis

## Overview
This folder contains a comprehensive Holt-Winter Exponential Smoothing analysis of all 500 stocks in the S&P 500 index. The model generates 95% confidence interval predictions for each stock based on an 80/20 train/test split of historical price data.

## Project Structure

```
Holt-Winter Model/
├── Holt_Winter_Multi.py      # Main script for model generation
├── metrics.csv               # Summary metrics for all 500 stocks
├── predictions/              # Individual prediction CSV files
│   ├── A_predictions.csv
│   ├── AAPL_predictions.csv
│   ├── ... (499 total)
│   └── YUM_predictions.csv
└── README.md                 # This file
```

## Files

### Main Script
- **Holt_Winter_Multi.py**: Python script that:
  - Loads S&P 500 stock data from the CSV
  - Extracts and processes 500 unique stock symbols
  - Applies Holt-Winter Exponential Smoothing with auto-selected model type (additive/multiplicative)
  - Generates 95% confidence intervals using residual-based uncertainty estimation
  - Outputs individual prediction files and aggregated metrics

### Output Files

#### metrics.csv
Summary statistics for all 500 stocks with the following columns:
- **Stock**: Stock ticker symbol
- **Coverage**: Percentage of test points within prediction intervals
- **Points_Inside**: Number of actual values within confidence bounds
- **Points_Above**: Number of actual values above upper bound
- **Points_Below**: Number of actual values below lower bound
- **MAE**: Mean Absolute Error
- **RMSE**: Root Mean Squared Error
- **R2**: R-squared coefficient (goodness of fit)
- **Model_Type**: Type used (add=additive, mul=multiplicative)
- **Residual_Std**: Standard deviation of model residuals
- **Predictions_File**: Path to corresponding predictions CSV
- **Success**: Success/Failed status

#### Individual Prediction CSVs (predictions/)
Each stock has a CSV file with the following columns:
- **Date**: Date of the test period
- **Actual**: Actual closing price from the test set
- **Predicted**: Model's predicted price
- **Upper_95**: 95% upper confidence bound
- **Lower_95**: 95% lower confidence bound

## Model Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Seasonal Period | 21 trading days | Approximately one month of trading data |
| Confidence Level | 95% | Standard statistical confidence interval |
| Train/Test Split | 80/20 | 80% training, 20% testing |
| Model Selection | Auto | Additive or multiplicative based on data characteristics |
| Trend | Additive | Linear trend component |

## Results Summary

- **Total Stocks Processed**: 500
- **Successful Models**: 500
- **Failed**: 1 (VYLR - insufficient historical data)
- **Prediction Files Generated**: 499
- **Average Coverage**: Varies by stock (see metrics.csv)

## Usage

### View Stock Predictions
To view the predictions for a specific stock:
```python
import pandas as pd

# Load predictions for a stock
df = pd.read_csv('predictions/AAPL_predictions.csv')
print(df.head())
```

### Analyze Model Performance
```python
# Load metrics
metrics = pd.read_csv('metrics.csv')

# View statistics
print(f"Average Coverage: {metrics['Coverage'].mean():.2%}")
print(f"Average R2: {metrics['R2'].mean():.4f}")
```

### Run the Model
To regenerate all predictions:
```bash
python Holt_Winter_Multi.py
```

## Technical Details

### Confidence Interval Calculation
Prediction intervals are calculated using:
1. Standard deviation of in-sample model residuals
2. Z-score of 1.96 for 95% confidence (two-tailed normal distribution)
3. Uncertainty multiplier that increases with forecast horizon (√h for h steps ahead)
4. Formula: CI = Forecast ± Z × σ_residual × √(forecast_step)

### Model Type Selection
- **Additive**: Used when coefficient of variation (CV = σ/μ) ≤ 0.3
  - Best for stocks with relatively stable price levels
  - Errors are constant in magnitude
  
- **Multiplicative**: Used when CV > 0.3
  - Best for stocks with volatile or trending prices
  - Errors grow proportionally with price level

## Performance Notes

- **High Coverage** (>90%): Model intervals are well-calibrated
- **Low Coverage** (<70%): May indicate high volatility or regime changes
- **Negative R²**: Model performs worse than a naive mean-based prediction
- **MAE vs RMSE**: RMSE > MAE indicates presence of some large errors

## Data Source
Stock price data sourced from: `../Sample YFinance Test/sp500_top500_data.csv`

## Requirements
- Python 3.x
- pandas
- numpy
- scikit-learn
- statsmodels

## Notes
- One stock (VYLR) failed due to insufficient historical data
- Prediction intervals widen further into the future (increasing uncertainty)
- Results are for historical validation; future predictions will vary based on new market data
