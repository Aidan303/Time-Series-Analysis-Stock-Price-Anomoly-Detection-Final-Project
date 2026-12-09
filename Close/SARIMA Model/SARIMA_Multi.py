import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings
import os
import sys

warnings.filterwarnings('ignore')

# File paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up 2 levels: SCRIPT_DIR (SARIMA Model) -> Close -> Final Project
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
CSV_PATH = os.path.join(PROJECT_ROOT, "Sample YFinance Test", "sp500_top500_data.csv")
PREDICTIONS_DIR = os.path.join(SCRIPT_DIR, "predictions")
METRICS_FILE = os.path.join(SCRIPT_DIR, "metrics.csv")

# AR and MA metrics paths for order detection
# These are in the same price folder, one level up
PRICE_FOLDER = os.path.dirname(SCRIPT_DIR)
AR_METRICS_PATH = os.path.join(PRICE_FOLDER, "AR Model", "metrics.csv")
MA_METRICS_PATH = os.path.join(PRICE_FOLDER, "MA Model (No Useable Models)", "metrics.csv")

# Create predictions directory if it doesn't exist
if not os.path.exists(PREDICTIONS_DIR):
    os.makedirs(PREDICTIONS_DIR)
    print(f"Created directory: {PREDICTIONS_DIR}")

# SARIMA Model Parameters
CONFIDENCE_LEVEL = 0.95
DEFAULT_SEASONAL_PERIOD = 21  # Trading days per month (stock market seasonality)


def load_ar_ma_orders():
    """
    Load detected AR and MA orders from previous model runs.
    Returns dictionaries: {stock: order}
    """
    ar_orders = {}
    ma_orders = {}
    
    # Load AR orders
    if os.path.exists(AR_METRICS_PATH):
        ar_df = pd.read_csv(AR_METRICS_PATH)
        ar_successful = ar_df[ar_df['Success'] == 'Success']
        for _, row in ar_successful.iterrows():
            ar_orders[row['Stock']] = int(row['AR_Order'])
    
    # Load MA orders
    if os.path.exists(MA_METRICS_PATH):
        ma_df = pd.read_csv(MA_METRICS_PATH)
        ma_successful = ma_df[ma_df['Success'] == 'Success']
        for _, row in ma_successful.iterrows():
            ma_orders[row['Stock']] = int(row['MA_Order'])
    
    return ar_orders, ma_orders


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
    Returns full data, train data, test data.
    """
    df = pd.read_csv(csv_path, index_col=0, low_memory=False)
    data_rows = df.iloc[2:].copy()
    dates = pd.to_datetime(data_rows.index)
    stock_open = pd.to_numeric(data_rows[stock_column + ".3"], errors='coerce')
    
    data = pd.DataFrame({
        'ds': dates,
        'y': stock_open.values
    })
    
    data = data.dropna()
    
    train_size = int(len(data) * 0.8)
    train_data = data[:train_size]
    test_data = data[train_size:]
    
    return data, train_data, test_data


def determine_sarima_params(stock, ar_orders, ma_orders, y_train):
    """
    Determine SARIMA parameters based on detected AR/MA orders and stationarity.
    
    Parameters:
    - stock: Stock symbol
    - ar_orders: Dict of detected AR orders {stock: order}
    - ma_orders: Dict of detected MA orders {stock: order}
    - y_train: Training data for stationarity testing
    
    Returns:
    - Tuple (p, d, q, s, P, D, Q) for SARIMA(p,d,q)(P,D,Q,s)
    """
    from statsmodels.tsa.stattools import adfuller
    
    # Get AR order (default to 1 if not found)
    p = ar_orders.get(stock, 1)
    
    # Get MA order (default to 0 if not found, since most stocks have no MA)
    q = ma_orders.get(stock, 0)
    
    # Test for stationarity using Augmented Dickey-Fuller test
    # Null hypothesis: unit root exists (non-stationary)
    try:
        adf_result = adfuller(y_train, autolag='AIC')
        adf_pvalue = adf_result[1]  # p-value
        
        # If p-value > 0.05, fail to reject null hypothesis -> non-stationary
        # Need differencing (d=1)
        d = 1 if adf_pvalue > 0.05 else 0
    except:
        # If test fails, default to no differencing (assume AR handled stationarity)
        d = 0
    
    # Seasonal parameters (conservative)
    s = DEFAULT_SEASONAL_PERIOD
    P = 1  # Seasonal AR
    D = 0  # No seasonal differencing
    Q = 0  # No seasonal MA (consistent with MA findings)
    
    return (p, d, q, s, P, D, Q)


def run_sarima_model(train_data, test_data, stock_symbol, sarima_params):
    """
    Run SARIMA model with specified parameters.
    
    Parameters:
    - train_data: Training dataframe with 'ds' and 'y' columns
    - test_data: Test dataframe with 'ds' and 'y' columns
    - stock_symbol: Stock ticker symbol
    - sarima_params: Tuple (p, d, q, s, P, D, Q)
    
    Returns:
    - Dictionary with coverage metrics or None if model fails
    """
    try:
        y_train = train_data['y'].values
        y_test = test_data['y'].values
        
        p, d, q, s, P, D, Q = sarima_params
        
        # Fit SARIMA model
        model = ARIMA(y_train, order=(p, d, q), seasonal_order=(P, D, Q, s))
        fitted_model = model.fit()
        
        # Get in-sample fitted values to calculate residuals
        fitted_values = fitted_model.fittedvalues
        residuals = y_train - fitted_values
        residuals = residuals[~np.isnan(residuals)]
        
        # Forecast for test period
        forecast_steps = len(y_test)
        forecast = fitted_model.get_forecast(steps=forecast_steps)
        
        # Handle forecast object properly
        if hasattr(forecast, 'predicted_mean'):
            forecast_values = forecast.predicted_mean
        else:
            forecast_values = forecast
        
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
        
        # Save predictions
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
            'SARIMA_Order': f"({p},{d},{q})({P},{D},{Q},{s})",
            'P': p,
            'D': d,
            'Q': q,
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
    """Main execution function."""
    
    # Load detected orders from previous models
    ar_orders, ma_orders = load_ar_ma_orders()
    print(f"Loaded AR orders for {len(ar_orders)} stocks")
    print(f"Loaded MA orders for {len(ma_orders)} stocks")
    print()
    
    # Get stock symbols
    stocks = extract_stock_symbols()
    print(f"Processing {len(stocks)} stocks...\n")
    
    # Create metrics file header
    with open(METRICS_FILE, "w") as f:
        f.write("Stock,Coverage,Points_Inside,Points_Above,Points_Below,SARIMA_Order,P,D,Q,Residual_Std,MAE,RMSE,R2,Predictions_File,Success\n")
        
        successful = 0
        failed = 0
        
        for idx, stock in enumerate(stocks):
            print(f"[{idx+1}/{len(stocks)}] Processing {stock}...", end=" ", flush=True)
            
            try:
                # Load data for this stock
                data, train_data, test_data = load_data(stock_column=stock, csv_path=CSV_PATH)
                
                # Skip if insufficient data
                if len(train_data) < 50 or len(test_data) < 5:
                    print(f"[SKIP] Insufficient data")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Determine SARIMA parameters based on detected orders
                sarima_params = determine_sarima_params(stock, ar_orders, ma_orders, train_data['y'].values)
                
                # Run SARIMA model
                metrics = run_sarima_model(train_data, test_data, stock, sarima_params)
                
                if metrics is None:
                    print(f"[FAILED] Model fitting error")
                    f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                    failed += 1
                    continue
                
                # Write results
                f.write(f"{stock},{metrics['Coverage']:.4f},{int(metrics['Points_Inside'])},{int(metrics['Points_Above'])},{int(metrics['Points_Below'])},"
                        f"\"{metrics['SARIMA_Order']}\",{metrics['P']},{metrics['D']},{metrics['Q']},"
                        f"{metrics['Residual_Std']:.4f},{metrics['MAE']:.4f},{metrics['RMSE']:.4f},"
                        f"{metrics['R2']:.4f},{metrics['Predictions_File']},Success\n")
                f.flush()
                
                print(f"[OK] {metrics['SARIMA_Order']} | Coverage: {metrics['Coverage']:.2%} | MAE: {metrics['MAE']:.4f} | R2: {metrics['R2']:.4f}")
                successful += 1
                
            except Exception as e:
                error_msg = str(e)[:60]
                print(f"[ERROR] {error_msg}")
                f.write(f"{stock},N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,N/A,Failed\n")
                f.flush()
                failed += 1
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Total: {successful + failed}")
    print(f"  Results saved to: {METRICS_FILE}")
    print(f"  Predictions saved to: {PREDICTIONS_DIR}/")
    print("=" * 80)


if __name__ == "__main__":
    main()
