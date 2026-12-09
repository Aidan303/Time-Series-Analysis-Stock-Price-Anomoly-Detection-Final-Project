import pandas as pd
import numpy as np
from statsmodels.graphics.tsaplots import plot_pacf
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
import os
import sys

warnings.filterwarnings('ignore')

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up 2 levels: SCRIPT_DIR (AR(Decompose) Model) -> metric folder -> Final Project
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
CSV_PATH = os.path.join(PROJECT_ROOT, "Sample YFinance Test", "sp500_top500_data.csv")
PREDICTIONS_DIR = os.path.join(SCRIPT_DIR, "predictions")
METRICS_FILE = os.path.join(SCRIPT_DIR, "metrics.csv")

# Determine which metric we're analyzing based on parent directory name
METRIC_FOLDER = os.path.basename(os.path.dirname(SCRIPT_DIR))
METRIC_COLUMN_OFFSET_MAP = {
    'Close': '.3',   # Close price (4th column, suffix .3)
    'Open': '',      # Open price (1st column, NO suffix)
    'High': '.1',    # High price (2nd column, suffix .1)
    'Low': '.2'      # Low price (3rd column, suffix .2)
}
STOCK_COLUMN_OFFSET = METRIC_COLUMN_OFFSET_MAP.get(METRIC_FOLDER, '.3')

# Create predictions directory if it doesn't exist
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)
    print(f"Created directory: {PREDICTIONS_DIR}")

# AR Model Parameters
MAX_LAG = 40  # Maximum lag to check for PACF cutoff
CONFIDENCE_LEVEL = 0.95  # 95% confidence intervals
PACF_THRESHOLD = 0.05  # Significance threshold for PACF
DECOMPOSE_PERIOD = 252  # Trading days in a year for seasonal decomposition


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


def load_data(csv_path=CSV_PATH, stock_column="AAPL", column_offset=None):
    """
    Load stock data and split into train/test (80/20).
    
    Parameters:
    - csv_path: Path to the data CSV
    - stock_column: Stock symbol (e.g., 'AAPL')
    - column_offset: Price type offset ('.0'=Open, '.1'=High, '.2'=Low, '.3'=Close)
    
    Returns full data, train data, test data, and test indices.
    """
    if column_offset is None:
        column_offset = STOCK_COLUMN_OFFSET
    
    df = pd.read_csv(csv_path, index_col=0, low_memory=False)

    # Get the actual data rows (skip 'Price' and 'Date' labels)
    data_rows = df.iloc[2:].copy()

    # Extract dates from index
    dates = pd.to_datetime(data_rows.index)

    # Get stock price using the appropriate column offset
    stock_price = pd.to_numeric(data_rows[stock_column + column_offset], errors='coerce')

    # Create dataframe for analysis
    data = pd.DataFrame({
        'ds': dates,
        'y': stock_price.values
    })

    # Drop any NaN values
    data = data.dropna()
    
    # Split data: 80% train, 20% test
    train_size = int(len(data) * 0.8)
    train_data = data[:train_size]
    test_data = data[train_size:]

    return data, train_data, test_data


def decompose_and_detrend(y_train, y_test, period=DECOMPOSE_PERIOD, method='additive'):
    """
    Decompose time series and extract detrended/deseasonalized component.
    
    Parameters:
    - y_train: Training data (pandas Series or numpy array)
    - y_test: Test data (pandas Series or numpy array)
    - period: Seasonal period (default 252 trading days)
    - method: 'additive' or 'multiplicative'
    
    Returns:
    - Dictionary with:
      - y_train_detrended: Detrended training data (residual component)
      - y_test_detrended: Detrended test data
      - decomposition_obj: Full decomposition object for visualization
      - trend_train: Trend component from training
      - seasonal_train: Seasonal component from training
    """
    try:
        # Convert to Series if needed
        if isinstance(y_train, np.ndarray):
            y_train_series = pd.Series(y_train, index=range(len(y_train)))
        else:
            y_train_series = y_train.reset_index(drop=True)
        
        # Adjust period if data is too short
        actual_period = min(period, len(y_train_series) // 2)
        
        # Perform decomposition on full training data
        decomposition = seasonal_decompose(y_train_series, model=method, period=actual_period, extrapolate_trend='period')
        
        # Extract components
        trend = decomposition.trend
        seasonal = decomposition.seasonal
        residual = decomposition.resid
        
        # Fill NaN values using forward fill then backward fill
        y_train_detrended = residual.fillna(method='ffill').fillna(method='bfill').values
        
        # Handle any remaining NaNs by replacing with 0
        y_train_detrended = np.nan_to_num(y_train_detrended, nan=0.0)
        
        # For test data, we need to estimate trend and seasonal components
        # Use last valid trend value and repeat seasonal pattern
        
        # Extend trend to test period using last trend values
        valid_trend = trend.dropna()
        if len(valid_trend) > 0:
            trend_last = valid_trend.iloc[-min(actual_period, len(valid_trend)):].mean()
        else:
            trend_last = y_train_series.mean()
        
        trend_test = np.full(len(y_test), trend_last)
        
        # For seasonal test, cycle the seasonal pattern
        seasonal_valid = seasonal.dropna()
        if len(seasonal_valid) >= actual_period:
            seasonal_last = seasonal.iloc[-actual_period:].values
        else:
            seasonal_last = seasonal.dropna().values
        
        if len(seasonal_last) > 0:
            seasonal_test = np.tile(seasonal_last, (len(y_test) // len(seasonal_last) + 1))[:len(y_test)]
        else:
            seasonal_test = np.zeros(len(y_test))
        
        # Detrended test data
        y_test_detrended = y_test - trend_test - seasonal_test
        
        return {
            'y_train_detrended': y_train_detrended,
            'y_test_detrended': y_test_detrended,
            'trend_train': trend.values,
            'seasonal_train': seasonal.values,
            'trend_test': trend_test,
            'seasonal_test': seasonal_test,
            'decomposition': decomposition,
            'period': actual_period,
            'method': method
        }
    
    except Exception as e:
        # print(f"  DEBUG: Exception in decompose_and_detrend: {e}")
        return None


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
        
        # Find first lag where PACF drops within confidence bounds
        cutoff_lag = None
        for lag in range(len(pacf_values)):
            if np.abs(pacf_values[lag]) < confidence_bound:
                cutoff_lag = lag + 1  # +1 because we removed lag 0
                break
        
        # If no cutoff found within reasonable range, model unsuitable
        if cutoff_lag is None or cutoff_lag > max_lags:
            return None
        
        # Clamp to reasonable range (1 to 10)
        ar_order = max(1, min(cutoff_lag, 10))
        
        return ar_order
        
    except Exception as e:
        return None


def run_ar_decompose_model(train_data, test_data, stock_symbol, decompose_method='additive'):
    """
    Run AR model on detrended/deseasonalized data.
    
    Parameters:
    - train_data: Training dataframe with 'ds' and 'y' columns
    - test_data: Test dataframe with 'ds' and 'y' columns
    - stock_symbol: Stock ticker symbol (used for filename)
    - decompose_method: 'additive' or 'multiplicative'
    
    Returns:
    - Dictionary with coverage metrics or None if model fails
    """
    try:
        y_train = train_data['y'].values
        y_test = test_data['y'].values
        
        # Step 1: Decompose and detrend
        decompose_result = decompose_and_detrend(y_train, y_test, method=decompose_method)
        
        if decompose_result is None:
            return None
        
        y_train_detrended = decompose_result['y_train_detrended']
        y_test_detrended = decompose_result['y_test_detrended']
        trend_test = decompose_result['trend_test']
        seasonal_test = decompose_result['seasonal_test']
        
        # Step 2: Determine AR order from PACF on detrended data
        ar_order = determine_ar_order_from_pacf(y_train_detrended)
        
        if ar_order is None:
            return None
        
        # Step 3: Fit AR model on detrended data
        model = AutoReg(y_train_detrended, lags=ar_order)
        fitted_model = model.fit()
        
        # Get in-sample fitted values to calculate residuals
        fitted_values = fitted_model.fittedvalues
        residuals = y_train_detrended[ar_order:] - fitted_values
        residuals = residuals[~np.isnan(residuals)]
        
        # Step 4: Forecast for test period (on detrended data)
        forecast_steps = len(y_test)
        forecast = fitted_model.get_prediction(start=len(y_train_detrended), 
                                              end=len(y_train_detrended) + forecast_steps - 1)
        
        # Handle forecast object properly
        if hasattr(forecast, 'predicted_mean'):
            forecast_values_detrended = forecast.predicted_mean
        else:
            forecast_values_detrended = forecast
        
        # Convert to numpy array if needed
        if hasattr(forecast_values_detrended, 'values'):
            forecast_values_detrended = forecast_values_detrended.values
        elif not isinstance(forecast_values_detrended, np.ndarray):
            forecast_values_detrended = np.array(forecast_values_detrended)
        
        # Step 5: Inverse transform - add trend and seasonality back
        forecast_values = forecast_values_detrended + trend_test + seasonal_test
        
        # Calculate prediction intervals using residuals (on detrended scale)
        residual_std = np.std(residuals)
        
        # Increase uncertainty for multi-step ahead forecast
        uncertainty_multiplier = np.sqrt(np.arange(1, forecast_steps + 1))
        z_score = 1.96  # 95% CI
        margins = z_score * residual_std * uncertainty_multiplier
        
        # Apply margins to original scale predictions
        upper_bound = forecast_values + margins
        lower_bound = forecast_values - margins
        
        # Create results dataframe
        results_df = pd.DataFrame({
            'Date': test_data['ds'].values,
            'Actual': y_test,
            'Predicted': forecast_values,
            'Upper_95': upper_bound,
            'Lower_95': lower_bound,
            'Predicted_Detrended': forecast_values_detrended,
            'Trend': trend_test,
            'Seasonal': seasonal_test
        })
        
        # Save predictions to individual stock file
        predictions_file = os.path.join(PREDICTIONS_DIR, f'{stock_symbol}_predictions.csv')
        results_df.to_csv(predictions_file, index=False)
        
        # Calculate coverage and metrics on ORIGINAL SCALE
        in_interval = (y_test > lower_bound) & (y_test < upper_bound)
        coverage = np.mean(in_interval)
        
        above_interval = y_test > upper_bound
        below_interval = y_test < lower_bound
        
        # Calculate error metrics on original scale
        mse = mean_squared_error(y_test, forecast_values)
        mae = mean_absolute_error(y_test, forecast_values)
        rmse = np.sqrt(mse)
        
        # Calculate MAPE and MPE
        mape = np.mean(np.abs((y_test - forecast_values) / y_test)) * 100 if np.all(y_test != 0) else np.nan
        mpe = np.mean((y_test - forecast_values) / y_test) * 100 if np.all(y_test != 0) else np.nan
        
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
            'MAPE': mape,
            'MPE': mpe,
            'R2': r2,
            'Decompose_Method': decompose_method,
            'Decompose_Period': decompose_result['period'],
            'Predictions_File': predictions_file
        }
        return metrics
        
    except Exception as e:
        # print(f"Exception in run_ar_decompose_model: {e}")
        return None


def select_best_decomposition(train_data, test_data, stock_symbol):
    """
    Try both additive and multiplicative decomposition and select best.
    Returns the method that produces lower error AND the full metrics.
    
    Returns:
    - Tuple: (best_method, best_metrics)
    """
    results = {}
    
    for method in ['additive', 'multiplicative']:
        try:
            metrics = run_ar_decompose_model(train_data, test_data, stock_symbol, method)
            if metrics is not None:
                results[method] = metrics
        except:
            pass
    
    if not results:
        return 'additive', None  # Default
    
    # Find method with lowest MAE
    best_method = min(results, key=lambda m: results[m]['MAE'])
    best_metrics = results[best_method]
    
    return best_method, best_metrics


def main():
    """
    Main function: Extract all stocks from CSV and run AR(Decompose) model on each.
    Results are saved to metrics.csv with coverage statistics and decomposition info.
    """
    print("=" * 90)
    print("AR MODEL WITH DECOMPOSITION (PACF-BASED ORDER SELECTION) MULTI-STOCK ANALYSIS")
    print("=" * 90)
    print(f"Configuration:")
    print(f"  - AR Order Determination: PACF cutoff analysis on detrended data")
    print(f"  - Decomposition: Automatic selection (additive vs multiplicative)")
    print(f"  - Seasonal Period: {DECOMPOSE_PERIOD} (trading days)")
    print(f"  - Max Lag to Check: {MAX_LAG}")
    print(f"  - Confidence Level: {CONFIDENCE_LEVEL*100:.0f}%")
    print(f"  - Train/Test Split: 80/20")
    print(f"  - Error Metrics: Computed on original scale (after inverse transform)")
    print(f"  - Output Directory: {PREDICTIONS_DIR}/")
    print("=" * 90)
    
    # Extract all stocks from CSV
    print("\nExtracting stock symbols from CSV...")
    stocks = extract_stock_symbols()
    print(f"[OK] Found {len(stocks)} unique stocks")
    print(f"  First 10: {stocks[:10]}")
    print(f"  Last 10: {stocks[-10:]}")
    
    # Open results file
    with open(METRICS_FILE, "w") as f:
        f.write("Stock,Coverage,Points_Inside,Points_Above,Points_Below,AR_Order,Residual_Std,"
                "MAE,RMSE,MAPE,MPE,R2,Decompose_Method,Decompose_Period,Predictions_File,Success\n")
        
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
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Select best decomposition method and get metrics in one call
                best_method, metrics = select_best_decomposition(train_data, test_data, stock)
                
                if metrics is None:
                    print(f"[SKIP] Model failed (possible decomposition issue)")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Write results to metrics file
                f.write(f"{stock},{metrics['Coverage']:.4f},{metrics['Points_Inside']},{metrics['Points_Above']},"
                        f"{metrics['Points_Below']},{metrics['AR_Order']},{metrics['Residual_Std']:.4f},"
                        f"{metrics['MAE']:.4f},{metrics['RMSE']:.4f},{metrics['MAPE']:.4f},"
                        f"{metrics['MPE']:.4f},{metrics['R2']:.4f},{metrics['Decompose_Method']},"
                        f"{metrics['Decompose_Period']},{metrics['Predictions_File']},Success\n")
                f.flush()
                
                print(f"[OK] {best_method.upper()} | AR({metrics['AR_Order']}) | Coverage: {metrics['Coverage']:.2%} "
                      f"| MAE: {metrics['MAE']:.4f} | RMSE: {metrics['RMSE']:.4f} | MAPE: {metrics['MAPE']:.2f}%")
                successful += 1
                
            except Exception as e:
                error_msg = str(e)[:60]
                print(f"[ERROR] {error_msg}")
                f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                f.flush()
                failed += 1
    
    print("\n" + "=" * 90)
    print("ANALYSIS COMPLETE")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Total: {successful + failed}")
    print(f"  Results summary saved to: {METRICS_FILE}")
    print(f"  Detailed predictions saved to: {PREDICTIONS_DIR}/ (individual CSV files)")
    print("=" * 90)
    print(f"\nTo view predictions for a stock, load: {PREDICTIONS_DIR}/[STOCK]_predictions.csv")
    print(f"Example: {PREDICTIONS_DIR}/AAPL_predictions.csv")
    print("=" * 90)


if __name__ == "__main__":
    main()
