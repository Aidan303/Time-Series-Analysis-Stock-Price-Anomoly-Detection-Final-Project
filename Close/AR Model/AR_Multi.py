import pandas as pd
import numpy as np
from statsmodels.graphics.tsaplots import plot_pacf
from statsmodels.tsa.ar_model import AutoReg
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
import os
import sys

warnings.filterwarnings('ignore')

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up 2 levels: SCRIPT_DIR (AR Model) -> Price -> Final Project
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Go up one level to Final Project folder
CSV_PATH = os.path.join(PROJECT_ROOT, "Sample YFinance Test", "sp500_top500_data.csv")
PREDICTIONS_DIR = os.path.join(SCRIPT_DIR, "predictions")
METRICS_FILE = os.path.join(SCRIPT_DIR, "metrics.csv")

# Create predictions directory if it doesn't exist
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)
    print(f"Created directory: {PREDICTIONS_DIR}")

# AR Model Parameters
MAX_LAG = 40  # Maximum lag to check for PACF cutoff
CONFIDENCE_LEVEL = 0.95  # 95% confidence intervals
PACF_THRESHOLD = 0.05  # Significance threshold for PACF


def extract_stock_symbols():
    """
    Extract unique stock symbols from the CSV file.
    Returns a sorted list of unique stock symbols.
    """
    df = pd.read_csv(CSV_PATH, index_col=0, low_memory=False)
    all_columns = df.columns.tolist()
    
    seen = set()
    unique_stocks = []
    
    for col in all_columns:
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
    data_rows = df.iloc[2:].copy()

    # Extract dates from index
    dates = pd.to_datetime(data_rows.index)

    # Get stock opening price
    stock_open = pd.to_numeric(data_rows[stock_column + ".3"], errors='coerce')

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

    return data, train_data, test_data


def determine_ar_order_from_pacf(y_train, max_lags=MAX_LAG, threshold=PACF_THRESHOLD):
    """
    Determine AR order by analyzing PACF plot.
    Returns the lag at which PACF cuts off (drops within confidence bounds).
    If PACF never cuts off significantly, returns None (model failure).
    
    Parameters:
    - y_train: Training data (numpy array)
    - max_lags: Maximum lag to check
    - threshold: Significance threshold (not used, CI bounds used instead)
    
    Returns:
    - AR order (p) or None if model unsuitable
    """
    try:
        # Calculate PACF
        from statsmodels.tsa.stattools import pacf
        
        pacf_values = pacf(y_train, nlags=max_lags, method='ols')
        
        # Ignore lag 0 (always 1.0)
        pacf_values = pacf_values[1:]
        
        # 95% CI bound: 1.96 / sqrt(N)
        confidence_bound = 1.96 / np.sqrt(len(y_train))
        
        # Debug output
        # print(f"  DEBUG: len(y_train)={len(y_train)}, confidence_bound={confidence_bound:.6f}")
        # print(f"  DEBUG: First 5 PACF values: {pacf_values[:5]}")
        
        # Find first lag where PACF drops within confidence bounds
        # This indicates the cutoff point for AR order
        cutoff_lag = None
        for lag in range(len(pacf_values)):
            if np.abs(pacf_values[lag]) < confidence_bound:
                cutoff_lag = lag + 1  # +1 because we removed lag 0
                # print(f"  DEBUG: Cutoff found at lag {cutoff_lag}")
                break
        
        # If no cutoff found within reasonable range, model unsuitable
        if cutoff_lag is None or cutoff_lag > max_lags:
            # print(f"  DEBUG: No cutoff found (cutoff_lag={cutoff_lag})")
            return None
        
        # Clamp to reasonable range (1 to 10)
        ar_order = max(1, min(cutoff_lag, 10))
        
        return ar_order
        
    except Exception as e:
        # print(f"  DEBUG: Exception in determine_ar_order_from_pacf: {e}")
        return None


def run_ar_model(train_data, test_data, stock_symbol):
    """
    Run AutoReg (AR) model with order determined from PACF.
    
    Parameters:
    - train_data: Training dataframe with 'ds' and 'y' columns
    - test_data: Test dataframe with 'ds' and 'y' columns
    - stock_symbol: Stock ticker symbol (used for filename)
    
    Returns:
    - Dictionary with coverage metrics or None if model fails
    """
    try:
        y_train = train_data['y'].values
        y_test = test_data['y'].values
        
        # Determine AR order from PACF
        ar_order = determine_ar_order_from_pacf(y_train)
        
        if ar_order is None:
            return None  # Model unsuitable
        
        # Fit AR model
        model = AutoReg(y_train, lags=ar_order)
        fitted_model = model.fit()
        
        # Get in-sample fitted values to calculate residuals
        fitted_values = fitted_model.fittedvalues
        residuals = y_train[ar_order:] - fitted_values  # Align residuals
        residuals = residuals[~np.isnan(residuals)]
        
        # Forecast for test period
        forecast_steps = len(y_test)
        forecast = fitted_model.get_prediction(start=len(y_train), end=len(y_train) + forecast_steps - 1)
        
        # Handle forecast object properly
        if hasattr(forecast, 'predicted_mean'):
            forecast_values = forecast.predicted_mean
        else:
            forecast_values = forecast
        
        # Convert to numpy array if needed
        if hasattr(forecast_values, 'values'):
            forecast_values = forecast_values.values
        elif not isinstance(forecast_values, np.ndarray):
            forecast_values = np.array(forecast_values)
        
        # Calculate prediction intervals using residuals
        residual_std = np.std(residuals)
        
        # Increase uncertainty for multi-step ahead forecast
        uncertainty_multiplier = np.sqrt(np.arange(1, forecast_steps + 1))
        z_score = 1.96  # 95% CI
        margins = z_score * residual_std * uncertainty_multiplier
        
        upper_bound = forecast_values + margins
        lower_bound = forecast_values - margins
        
        # Create results dataframe
        results_df = pd.DataFrame({
            'Date': test_data['ds'].values,
            'Actual': y_test,
            'Predicted': forecast_values,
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
        mse = mean_squared_error(y_test, forecast_values)
        mae = mean_absolute_error(y_test, forecast_values)
        rmse = np.sqrt(mse)
        
        # R-squared
        ss_res = np.sum((y_test - forecast_values) ** 2)
        ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # Return metrics
        metrics = {
            'Coverage': coverage,
            'Points_Inside': int(in_interval.sum()),
            'Points_Above': int(above_interval.sum()),
            'Points_Below': int(below_interval.sum()),
            'AR_Order': ar_order,
            'Residual_Std': residual_std,
            'MAE': mae,
            'RMSE': rmse,
            'R2': r2,
            'Predictions_File': predictions_file
        }
        return metrics
        
    except Exception as e:
        return None


def main():
    """
    Main function: Extract all stocks from CSV and run AR model on each.
    Results are saved to metrics.csv with coverage statistics.
    """
    print("=" * 80)
    print("AR MODEL (PACF-BASED ORDER SELECTION) MULTI-STOCK ANALYSIS")
    print("=" * 80)
    print(f"Configuration:")
    print(f"  - AR Order Determination: PACF cutoff analysis")
    print(f"  - Max Lag to Check: {MAX_LAG}")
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
    
    # Open results file
    with open(METRICS_FILE, "w") as f:
        f.write("Stock,Coverage,Points_Inside,Points_Above,Points_Below,AR_Order,Residual_Std,MAE,RMSE,R2,Predictions_File,Success\n")
        
        # Process each stock
        successful = 0
        failed = 0
        
        for idx, stock in enumerate(stocks):
            print(f"\n[{idx+1}/{len(stocks)}] Processing {stock}...", end=" ", flush=True)
            
            try:
                # Load data for this stock
                data, train_data, test_data = load_data(stock_column=stock, csv_path=CSV_PATH)
                
                # Skip if insufficient data
                if len(train_data) < MAX_LAG + 10 or len(test_data) < 5:
                    print(f"[SKIP] Insufficient data (train: {len(train_data)}, test: {len(test_data)})")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Run AR model
                metrics = run_ar_model(train_data, test_data, stock)
                
                if metrics is None:
                    print(f"[SKIP] PACF does not cut off (non-stationary or no AR pattern)")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Write results to metrics file
                f.write(f"{stock},{metrics['Coverage']:.4f},{metrics['Points_Inside']},{metrics['Points_Above']},{metrics['Points_Below']},"
                        f"{metrics['AR_Order']},{metrics['Residual_Std']:.4f},{metrics['MAE']:.4f},{metrics['RMSE']:.4f},"
                        f"{metrics['R2']:.4f},{metrics['Predictions_File']},Success\n")
                f.flush()
                
                print(f"[OK] AR({metrics['AR_Order']}) | Coverage: {metrics['Coverage']:.2%} | MAE: {metrics['MAE']:.4f} | R2: {metrics['R2']:.4f}")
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
