import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
import os
import sys

warnings.filterwarnings('ignore')

# File paths - all relative to Holt-Winter Model folder
CSV_PATH = "../../Sample YFinance Test/sp500_top500_data.csv"
PREDICTIONS_DIR = "predictions"
METRICS_FILE = "metrics.csv"

# Create predictions directory if it doesn't exist
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)
    print(f"Created directory: {PREDICTIONS_DIR}")

# Holt-Winter Parameters
SEASONAL_PERIOD = 21  # Trading days per month
CONFIDENCE_LEVEL = 0.95  # 95% confidence intervals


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
    """
    Load stock data and split into train/test (80/20).
    Returns full data, train data, test data, and test indices.
    """
    df = pd.read_csv(csv_path, index_col=0, low_memory=False)

    # Get the actual data rows (skip 'Price' and 'Date' labels)
    data_rows = df.iloc[2:].copy()  # Rows 2 onwards

    # Extract dates from index
    dates = pd.to_datetime(data_rows.index)

    # Get stock opening price (first column for that stock)
    stock_open = pd.to_numeric(data_rows[stock_column + ".2"], errors='coerce')

    # Create dataframe for analysis
    data = pd.DataFrame({
        'ds': dates,
        'y': stock_open.values
    })

    # Drop any NaN values
    data = data.dropna()
    
    # Split data: 80% train, 20% test
    train_size = int(len(data) * 0.8)
    train_data = data[:train_size]
    test_data = data[train_size:]
    test_idx = range(len(train_data), len(data))

    return data, train_data, test_data, test_idx


def calculate_prediction_intervals(residuals, num_predictions, confidence=0.95):
    """
    Calculate prediction intervals using residuals.
    Uses the standard deviation of residuals and normal distribution quantiles.
    
    Parameters:
    - residuals: Array of model residuals
    - num_predictions: Number of steps ahead
    - confidence: Confidence level (default 0.95)
    
    Returns:
    - Tuple of (lower_margin, upper_margin) to add/subtract from predictions
    """
    if len(residuals) < 2:
        return 0, 0
    
    # Standard deviation of residuals
    residual_std = np.std(residuals)
    
    # For multi-step ahead forecast, increase interval uncertainty
    # This is a simplified approach; could be more sophisticated
    uncertainty_multiplier = np.sqrt(np.arange(1, num_predictions + 1))
    
    # Z-score for 95% confidence (1.96 for two-tailed normal distribution)
    alpha = 1 - confidence
    z_score = 1.96  # approximately for 95% confidence
    
    # Calculate margins - increase with forecast horizon
    margins = z_score * residual_std * uncertainty_multiplier
    
    return margins


def run_holt_winter(train_data, test_data, stock_symbol):
    """
    Run Holt-Winter (ExponentialSmoothing) model and save detailed predictions.
    
    Parameters:
    - train_data: Training dataframe with 'ds' and 'y' columns
    - test_data: Test dataframe with 'ds' and 'y' columns
    - stock_symbol: Stock ticker symbol (used for filename)
    
    Returns:
    - Dictionary with coverage metrics
    """
    try:
        # Prepare training data
        y_train = train_data['y'].values
        y_test = test_data['y'].values
        
        # Auto-select model type based on data characteristics
        # Check if trend is multiplicative by looking at coefficient of variation
        mean_val = np.mean(y_train)
        std_val = np.std(y_train)
        cv = std_val / mean_val if mean_val > 0 else 0
        
        # Use multiplicative if coefficient of variation is high
        seasonal_model = 'mul' if cv > 0.3 else 'add'
        
        # Fit Holt-Winter model with auto-selected seasonality
        # Using additive by default for most financial data
        try:
            model = ExponentialSmoothing(
                y_train,
                seasonal_periods=SEASONAL_PERIOD,
                trend='add',
                seasonal=seasonal_model,
                initialization_method='estimated'
            )
            fitted_model = model.fit(optimized=True)
        except:
            # Fallback to simpler model if the above fails
            model = ExponentialSmoothing(
                y_train,
                seasonal_periods=SEASONAL_PERIOD,
                trend='add',
                seasonal='add',
                initialization_method='estimated'
            )
            fitted_model = model.fit(optimized=True)
        
        # Get in-sample fitted values to calculate residuals
        fitted_values = fitted_model.fittedvalues
        residuals = y_train - fitted_values
        residuals = residuals[~np.isnan(residuals)]
        
        # Forecast for test period
        forecast_steps = len(y_test)
        forecast = fitted_model.forecast(steps=forecast_steps)
        
        # Calculate prediction intervals using residuals
        margins = calculate_prediction_intervals(residuals, forecast_steps, CONFIDENCE_LEVEL)
        
        # Ensure margins has correct length
        if isinstance(margins, np.ndarray):
            upper_bound = forecast + margins
            lower_bound = forecast - margins
        else:
            upper_bound = forecast + margins
            lower_bound = forecast - margins
        
        # Create results dataframe with all predictions and bounds
        results_df = pd.DataFrame({
            'Date': test_data['ds'].values,
            'Actual': y_test,
            'Predicted': forecast,
            'Upper_95': upper_bound,
            'Lower_95': lower_bound
        })
        
        # Save predictions to individual stock file
        predictions_file = os.path.join(PREDICTIONS_DIR, f'{stock_symbol}_predictions.csv')
        results_df.to_csv(predictions_file, index=False)
        
        # Calculate coverage and metrics
        in_interval = (y_test > lower_bound) & (y_test < upper_bound)
        coverage = np.mean(in_interval)
        
        above_interval = y_test > upper_bound
        below_interval = y_test < lower_bound
        
        # Calculate error metrics
        mse = mean_squared_error(y_test, forecast)
        mae = mean_absolute_error(y_test, forecast)
        rmse = np.sqrt(mse)
        
        # R-squared
        ss_res = np.sum((y_test - forecast) ** 2)
        ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # Return metrics
        metrics = {
            'Coverage': coverage,
            'Points_Inside': int(in_interval.sum()),
            'Points_Above': int(above_interval.sum()),
            'Points_Below': int(below_interval.sum()),
            'MAE': mae,
            'RMSE': rmse,
            'R2': r2,
            'Predictions_File': predictions_file,
            'Model_Type': seasonal_model,
            'Residual_Std': np.std(residuals)
        }
        return metrics
        
    except Exception as e:
        raise Exception(f"Model fitting failed: {str(e)}")


def main():
    """
    Main function: Extract all stocks from CSV and run Holt-Winter model on each.
    Results are saved to metrics.csv with coverage statistics.
    """
    print("=" * 80)
    print("HOLT-WINTER EXPONENTIAL SMOOTHING MULTI-STOCK ANALYSIS")
    print("=" * 80)
    print(f"Configuration:")
    print(f"  - Seasonal Period: {SEASONAL_PERIOD} trading days")
    print(f"  - Confidence Level: {CONFIDENCE_LEVEL*100:.0f}%")
    print(f"  - Train/Test Split: 80/20")
    print(f"  - Output Directory: {PREDICTIONS_DIR}/")
    print("=" * 80)
    
    # Extract all stocks from CSV
    print("\nExtracting stock symbols from CSV...")
    stocks = extract_stock_symbols()
    print(f"[OK] Found {len(stocks)} unique stocks")
    print(f"  First 10: {stocks[:10]}")
    print(f"  Last 10: {stocks[-10:]}")
    
    # Open results file in Holt-Winter Model folder
    with open(METRICS_FILE, "w") as f:
        f.write("Stock,Coverage,Points_Inside,Points_Above,Points_Below,MAE,RMSE,R2,Model_Type,Residual_Std,Predictions_File,Success\n")
        
        # Process each stock
        successful = 0
        failed = 0
        
        for idx, stock in enumerate(stocks):
            print(f"\n[{idx+1}/{len(stocks)}] Processing {stock}...", end=" ", flush=True)
            
            try:
                # Load data for this stock
                data, train_data, test_data, test_idx = load_data(stock_column=stock, csv_path=CSV_PATH)
                
                # Skip if insufficient data
                if len(train_data) < SEASONAL_PERIOD + 10 or len(test_data) < 5:
                    print(f"[SKIP] Insufficient data (train: {len(train_data)}, test: {len(test_data)})")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Run Holt-Winter model
                metrics = run_holt_winter(train_data, test_data, stock)
                
                # Write results to metrics file
                f.write(f"{stock},{metrics['Coverage']:.4f},{metrics['Points_Inside']},{metrics['Points_Above']},{metrics['Points_Below']},"
                        f"{metrics['MAE']:.4f},{metrics['RMSE']:.4f},{metrics['R2']:.4f},{metrics['Model_Type']},"
                        f"{metrics['Residual_Std']:.4f},{metrics['Predictions_File']},Success\n")
                f.flush()
                
                print(f"[OK] {metrics['Model_Type'].upper()} | Coverage: {metrics['Coverage']:.2%} | MAE: {metrics['MAE']:.4f} | RMSE: {metrics['RMSE']:.4f} | R2: {metrics['R2']:.4f}")
                successful += 1
                
            except Exception as e:
                error_msg = str(e)[:60]
                print(f"[ERROR] {error_msg}")
                f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                f.flush()
                failed += 1
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Total: {successful + failed}")
    print(f"  Results summary saved to: {METRICS_FILE}")
    print(f"  Detailed predictions saved to: {PREDICTIONS_DIR}/ (individual CSV files)")
    print("=" * 80)
    print(f"\nTo view predictions for a stock, load: {PREDICTIONS_DIR}/[STOCK]_predictions.csv")
    print(f"Example: {PREDICTIONS_DIR}/AAPL_predictions.csv")
    print("=" * 80)


if __name__ == "__main__":
    main()
