import pandas as pd
import matplotlib.pyplot as plt
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_squared_log_error
import numpy as np
import warnings
import os
warnings.filterwarnings('ignore')

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up 2 levels: SCRIPT_DIR (Prophet Model) -> Price -> Final Project
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Go up one level to Final Project folder
CSV_PATH = os.path.join(PROJECT_ROOT, "Sample YFinance Test", "sp500_top500_data.csv")
PREDICTIONS_DIR = os.path.join(SCRIPT_DIR, "predictions")
METRICS_FILE = os.path.join(SCRIPT_DIR, "metrics.csv")

# Create predictions directory if it doesn't exist
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)
    print(f"Created directory: {PREDICTIONS_DIR}")

# AR Model: Number of lags (from PACF analysis: p=2)
AR_LAGS = 2

# SARIMA: (p,d,q) x (P,D,Q,s)
# For 5 years of daily stock data with annual seasonality (252 trading days):
# Try: (1,1,1)x(1,1,1,252), (1,0,1)x(0,0,1,252), or (2,1,1)x(1,0,1,252)
SARIMA_ORDER = (2, 0, 1)
SARIMA_SEASONAL_ORDER = (1, 1, 1, 21)

def extract_stock_symbols():
    """
    Extract unique stock symbols from the CSV file.
    The CSV has each stock with 5 columns (Open, High, Low, Close, Volume).
    Returns a sorted list of unique stock symbols.
    """
    df = pd.read_csv(CSV_PATH, index_col=0, low_memory=False)
    all_columns = df.columns.tolist()
    
    # Extract unique stock symbols
    # Columns are like: 'AAPL', 'AAPL.1', 'AAPL.2', 'AAPL.3', 'AAPL.4'
    # We only want the base symbol (before the dot or first occurrence)
    seen = set()
    unique_stocks = []
    
    for col in all_columns:
        # Remove the numeric suffix (.1, .2, etc.)
        base_symbol = col.split('.')[0]
        if base_symbol not in seen:
            unique_stocks.append(base_symbol)
            seen.add(base_symbol)
    
    return sorted(unique_stocks)

def load_data(csv_path=CSV_PATH, stock_column="AAPL"):
    df = pd.read_csv(csv_path, index_col=0, low_memory=False)

    # The dataframe has 'Price' and 'Date' as the first 2 rows in the index
    # Skip those and use rows 2+ which contain actual dates as strings
    # Extract opening price for the specified stock

    # Get the actual data rows (skip 'Price' and 'Date' labels)
    data_rows = df.iloc[2:].copy()  # Rows 2 onwards

    # Extract dates from index
    dates = pd.to_datetime(data_rows.index)

    # Get stock opening price (first column for that stock)
    stock_open = pd.to_numeric(data_rows[stock_column + ".2"], errors='coerce')

    # Create dataframe for Prophet
    data = pd.DataFrame({
        'ds': dates,
        'y': stock_open.values
    })

    # Drop any NaN values
    data = data.dropna()
    
    
    train_size = int(len(data) * 0.8)
    train_data = data[:train_size]
    test_data = data[train_size:]
    test_idx = range(len(train_data), len(data))

    return data, train_data, test_data, test_idx

def run_model(train_data, test_data, stock_symbol):
    """
    Run Prophet model and save detailed predictions to CSV file.
    
    Parameters:
    - train_data: Training dataframe with 'ds' and 'y' columns
    - test_data: Test dataframe with 'ds' and 'y' columns
    - stock_symbol: Stock ticker symbol (used for filename)
    
    Returns:
    - Dictionary with coverage metrics only
    """
    # Auto-select seasonality mode based on coefficient of variation
    y_train = train_data['y'].values
    mean_val = np.mean(y_train)
    std_val = np.std(y_train)
    cv = std_val / mean_val if mean_val > 0 else 0
    
    # Use multiplicative if coefficient of variation is high (high volatility)
    seasonality_mode = 'multiplicative' if cv > 0.3 else 'additive'
    
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.20,      # Increased from 0.05: More flexible trend detection
        seasonality_mode=seasonality_mode,  # Auto-selected: multiplicative if CV > 0.3, else additive
        seasonality_prior_scale=15,         # Increased: Stronger seasonal patterns
        changepoint_range=0.9,              # Increased: Allow changepoints throughout data
        interval_width=0.95                 # Fixed: Keep at 95% CI as per testing requirements
    )

    model.fit(train_data)

    future = pd.DataFrame({'ds': test_data['ds'].values})
    forecast = model.predict(future)
    
    # Create detailed results dataframe with all predictions and bounds
    results_df = pd.DataFrame({
        'Date': test_data['ds'].values,
        'Actual': test_data['y'].values,
        'Predicted': forecast['yhat'].values,
        'Upper_95': forecast['yhat_upper'].values,
        'Lower_95': forecast['yhat_lower'].values
    })
    
    # Save predictions to individual stock file
    predictions_file = os.path.join(PREDICTIONS_DIR, f'{stock_symbol}_predictions.csv')
    results_df.to_csv(predictions_file, index=False)
    
    # Calculate interval coverage
    in_interval = (test_data['y'].values > forecast['yhat_lower'].values) & \
                (test_data['y'].values < forecast['yhat_upper'].values)
    coverage = np.mean(in_interval)

    above_interval = test_data['y'].values > forecast['yhat_upper'].values
    below_interval = test_data['y'].values < forecast['yhat_lower'].values

    # Return only metrics (arrays stored in separate files)
    metrics = {
        'Coverage': coverage,
        'Points Inside': in_interval.sum(),
        'Points Above': above_interval.sum(),
        'Points Below': below_interval.sum(),
        'Seasonality_Mode': seasonality_mode,
        'Coefficient_Variation': cv,
        'Predictions_File': predictions_file
    }
    return metrics


def main():
    """
    Main function: Extract all stocks from CSV and run Prophet model on each.
    Results are saved to metrics.csv with coverage statistics.
    """
    print("=" * 70)
    print("PROPHET MULTI-STOCK ANALYSIS")
    print("=" * 70)
    
    # Extract all stocks from CSV
    print("\nExtracting stock symbols from CSV...")
    stocks = extract_stock_symbols()
    print(f"[OK] Found {len(stocks)} unique stocks")
    print(f"  First 10: {stocks[:10]}")
    print(f"  Last 10: {stocks[-10:]}")
    
    # Open results file
    with open(METRICS_FILE, "w") as f:
        f.write("Stock,Coverage,Points_Inside,Points_Above,Points_Below,Seasonality_Mode,Coefficient_Variation,Predictions_File,Success\n")
        
        # Process each stock
        successful = 0
        failed = 0
        
        for idx, stock in enumerate(stocks):
            print(f"\n[{idx+1}/{len(stocks)}] Processing {stock}...", end=" ")
            
            try:
                # Load data for this stock
                data, train_data, test_data, test_idx = load_data(stock_column=stock, csv_path=CSV_PATH)
                
                # Skip if insufficient data
                if len(train_data) < 10 or len(test_data) < 5:
                    print(f"[SKIP] Insufficient data (train: {len(train_data)}, test: {len(test_data)})")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Run Prophet model (passes stock symbol for filename)
                metrics = run_model(train_data, test_data, stock)
                
                # Write results (array data now stored in separate files)
                f.write(f"{stock},{metrics['Coverage']:.4f},{metrics['Points Inside']},{metrics['Points Above']},{metrics['Points Below']},{metrics['Seasonality_Mode']},{metrics['Coefficient_Variation']:.4f},{metrics['Predictions_File']},Success\n")
                f.flush()
                
                print(f"[OK] {metrics['Seasonality_Mode'].upper()} | Coverage: {metrics['Coverage']:.2%} | Inside: {metrics['Points Inside']} | Above: {metrics['Points Above']} | Below: {metrics['Points Below']} | CV: {metrics['Coefficient_Variation']:.4f}")
                successful += 1
                
            except Exception as e:
                print(f"[ERROR] Error: {str(e)[:50]}")
                f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                f.flush()
                failed += 1
    
    print("\n" + "=" * 70)
    print(f"ANALYSIS COMPLETE")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Total: {successful + failed}")
    print(f"  Results summary saved to: {METRICS_FILE}")
    print(f"  Detailed predictions saved to: {PREDICTIONS_DIR}/ (individual CSV files)")
    print("=" * 70)
    print(f"\nTo view predictions for a stock, load: {PREDICTIONS_DIR}/[STOCK]_predictions.csv")
    print(f"Example: {os.path.join(PREDICTIONS_DIR, 'AAPL_predictions.csv')}")

if __name__ == "__main__":
    main()