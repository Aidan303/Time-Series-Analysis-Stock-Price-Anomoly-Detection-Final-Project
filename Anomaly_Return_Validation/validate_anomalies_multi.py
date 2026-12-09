"""
Main Validation Pipeline - Analyze all 500 stocks
Tests if anomalies predict future returns
"""

import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from anomaly_detection import (
    detect_anomalies_zscore,
    detect_anomalies_on_changes,
    combine_anomaly_methods
)
from return_validation import validate_anomaly_returns, compare_return_distributions


def load_stock_data(data_path, stock_symbol):
    """
    Load single stock data from CSV
    
    Returns:
    --------
    prices : pd.Series
        Close prices for stock
    """
    try:
        df = pd.read_csv(data_path)
        # Find column for this stock (format: "STOCK.3" = Close price)
        close_col = f"{stock_symbol}.3"
        
        if close_col not in df.columns:
            return None
        
        # Skip first two rows which are headers
        dates = pd.to_datetime(df.iloc[2:, 0], errors='coerce')
        price_values = pd.to_numeric(df[close_col].iloc[2:], errors='coerce')
        
        # Reset indices to align them
        dates_reset = dates.reset_index(drop=True)
        price_values_reset = price_values.reset_index(drop=True)
        
        prices = pd.Series(price_values_reset.values, index=dates_reset.values)
        prices = prices.dropna()
        
        return prices
    except Exception as e:
        print(f"Error loading {stock_symbol}: {e}")
        return None


def run_full_validation_pipeline():
    """
    Main pipeline: Validate anomalies -> returns for all 500 stocks
    """
    # Paths
    root_path = Path(__file__).parent.parent
    data_path = root_path / "Sample YFinance Test" / "sp500_top500_data.csv"
    results_path = Path(__file__).parent / "results"
    
    if not data_path.exists():
        print(f"Data file not found: {data_path}")
        return
    
    print("=" * 80)
    print("ANOMALY RETURN VALIDATION PIPELINE")
    print("=" * 80)
    print(f"Data: {data_path}")
    print(f"Results: {results_path}")
    print()
    
    # Load all stock symbols
    df_sample = pd.read_csv(data_path, nrows=1)
    all_columns = df_sample.columns.tolist()
    
    # Extract unique stock symbols (every 5th column, skip first date column)
    stocks = []
    for col in all_columns[1:]:  # Skip first column (Ticker)
        # Base ticker is everything before the dot (or the whole column if no dot)
        ticker = col.split('.')[0]
        if ticker and ticker not in stocks:
            stocks.append(ticker)
    
    stocks = sorted(stocks)
    print(f"Found {len(stocks)} stocks to analyze\n")
    
    # Storage for results
    all_results = []
    summary_stats = {
        'significant_stocks': 0,
        'up_bias': 0,
        'down_bias': 0,
        'neutral': 0,
        'forward_5d': [],
        'forward_10d': [],
        'forward_20d': []
    }
    
    # Process each stock
    for idx, stock in enumerate(stocks, 1):
        if idx % 50 == 0:
            print(f"Progress: {idx}/{len(stocks)}")
        
        # Load prices
        prices = load_stock_data(str(data_path), stock)
        if prices is None or len(prices) < 100:
            continue
        
        # Detect anomalies (use combined method)
        try:
            anomaly_dates, anomaly_methods = combine_anomaly_methods(prices)
            if len(anomaly_dates) == 0:
                continue
        except Exception as e:
            continue
        
        # Validate returns
        try:
            results = validate_anomaly_returns(
                stock, prices, anomaly_dates,
                forward_days_list=[5, 10, 20],
                verbose=False
            )
            
            # Extract key metrics
            results_summary = {
                'stock': stock,
                'total_anomalies': results['total_anomalies'],
                'anomaly_pct': results['anomaly_pct'],
            }
            
            # For each horizon
            for forward_days in [5, 10, 20]:
                if forward_days in results['by_horizon']:
                    horizon_data = results['by_horizon'][forward_days]
                    comp = horizon_data['comparison']
                    impact = horizon_data['impact']
                    
                    key = f'forward_{forward_days}d'
                    results_summary[f'{key}_anomaly_ret'] = comp['anomaly_mean']
                    results_summary[f'{key}_normal_ret'] = comp['normal_mean']
                    results_summary[f'{key}_diff'] = comp['difference']
                    results_summary[f'{key}_pvalue'] = comp['p_value']
                    results_summary[f'{key}_significant'] = comp['significant']
                    results_summary[f'{key}_cohens_d'] = comp['effect_size']
                    results_summary[f'{key}_category'] = impact['category']
                    
                    # Track for summary
                    if comp['significant']:
                        summary_stats['significant_stocks'] += 1
                        if impact['category'] == 'Up-bias':
                            summary_stats['up_bias'] += 1
                        elif impact['category'] == 'Down-bias':
                            summary_stats['down_bias'] += 1
                        else:
                            summary_stats['neutral'] += 1
                    
                    summary_stats[f'forward_{forward_days}d'].append({
                        'stock': stock,
                        'diff': comp['difference'],
                        'pvalue': comp['p_value'],
                        'effect': comp['effect_size']
                    })
            
            all_results.append(results_summary)
            
        except Exception as e:
            continue
    
    print(f"\nCompleted validation for {len(all_results)} stocks")
    
    # Save results
    if all_results:
        results_df = pd.DataFrame(all_results)
        results_csv = results_path / "anomaly_validation_results.csv"
        results_df.to_csv(results_csv, index=False)
        print(f"Results saved to: {results_csv}")
        
        # Print summary
        print("\n" + "=" * 80)
        print("SUMMARY STATISTICS")
        print("=" * 80)
        print(f"Total stocks analyzed: {len(all_results)}")
        print(f"Stocks with significant anomaly-return relationship: {summary_stats['significant_stocks']}")
        print(f"  - Up-bias (anomaly -> higher returns): {summary_stats['up_bias']}")
        print(f"  - Down-bias (anomaly -> lower returns): {summary_stats['down_bias']}")
        print(f"  - Neutral: {summary_stats['neutral']}")
        print()
        
        # By horizon
        for forward_days in [5, 10, 20]:
            key = f'forward_{forward_days}d'
            horizon_results = summary_stats[key]
            if horizon_results:
                diffs = [r['diff'] for r in horizon_results]
                pvalues = [r['pvalue'] for r in horizon_results]
                sig_count = sum(1 for p in pvalues if p < 0.05)
                
                print(f"{forward_days}-day forward return:")
                print(f"  Avg anomaly-normal difference: {np.mean(diffs):.3f}%")
                print(f"  Stocks with p<0.05: {sig_count}/{len(horizon_results)}")
                print(f"  Avg p-value: {np.mean(pvalues):.4f}")
        
        # Top stocks by effect size
        print("\n" + "=" * 80)
        print("TOP 10 STOCKS: ANOMALIES PREDICT RETURNS (5-day horizon)")
        print("=" * 80)
        
        forward_5d_sorted = sorted(
            summary_stats['forward_5d'],
            key=lambda x: abs(x['effect']),
            reverse=True
        )[:10]
        
        for idx, stock_result in enumerate(forward_5d_sorted, 1):
            print(f"{idx}. {stock_result['stock']:6s} - "
                  f"Effect size: {stock_result['effect']:6.3f}, "
                  f"Diff: {stock_result['diff']:6.2f}%, "
                  f"P-value: {stock_result['pvalue']:.4f}")
    
    return results_df if all_results else None


if __name__ == "__main__":
    start_time = datetime.now()
    print(f"Start time: {start_time}")
    
    results_df = run_full_validation_pipeline()
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    print(f"\nEnd time: {end_time}")
    print(f"Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
