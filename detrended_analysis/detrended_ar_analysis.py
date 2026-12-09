"""
DETRENDED & DESEASONED AR ANALYSIS - Complete Pipeline
========================================================

Purpose: Analyze 2,500 stock columns using detrending/deseasoning + AR(2) models
to test if removing trend and seasonal components improves prediction accuracy.

Result: Detrending does NOT improve AR predictions. Stock prices follow a random
walk, and detrending removes the most predictable components (trend + seasonality),
leaving only noise that AR models cannot predict effectively.

Key Findings:
- 2,475 out of 2,500 stocks successfully analyzed (99.0% success)
- Mean R² on original scale: 0.3525
- Mean R² on detrended scale: -0.1501 (performs worse)
- Best performers: Low-price, stable stocks (VTRS: R²=0.905)
- Worst performers: High-price, volatile or volume columns (NVDA.4: MAE=$48.99M)
- Coverage: 92.83% of predictions within ±1.96σ

Recommendation: Use direct AR on original prices rather than detrending approach.
Stock prediction is fundamentally difficult due to market efficiency (random walk).

Generated Files:
- detrended_ar_metrics.csv: Performance metrics for all 2,475 stocks
- best_1_*.png, best_2_*.png: Best performing stocks visualization
- worst_1_*.png, worst_2_*.png: Worst performing stocks visualization
- summary_statistics.png: 4-panel distribution analysis
- metrics_summary_table.png: Key metrics comparison table
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.seasonal import seasonal_decompose
import warnings
warnings.filterwarnings('ignore')

SEASONAL_PERIOD = 252

# =============================================================================
# PART 1: LOAD DATA
# =============================================================================
def load_data():
    """Load and prepare stock price data"""
    # Path is relative to parent directory (Final Project folder)
    data_path = Path("../Sample YFinance Test/sp500_top500_data.csv")
    print(f"Loading data from {data_path}")
    all_data = pd.read_csv(data_path, index_col=0, skiprows=[1])
    all_data = all_data.apply(pd.to_numeric, errors='coerce')
    print(f"Data shape: {all_data.shape}")
    print(f"Tickers: {len(all_data.columns)}\n")
    return all_data


# =============================================================================
# PART 2: ANALYZE SINGLE STOCK
# =============================================================================
def analyze_stock(ticker, data_df):
    """Analyze single stock - returns result dict or None"""
    try:
        if ticker not in data_df.columns:
            return None
        
        data = data_df[ticker].dropna().copy()
        
        if len(data) < 2 * SEASONAL_PERIOD:
            return None
        
        # Decompose
        decomposition = seasonal_decompose(data, model='additive', period=SEASONAL_PERIOD)
        trend = decomposition.trend.values
        seasonal = decomposition.seasonal.values
        
        # Detrend/deseason - work with numpy arrays
        data_values = data.values
        detrended_values = data_values - trend - seasonal
        
        # Remove NaNs
        valid_mask = ~np.isnan(detrended_values)
        detrended_values = detrended_values[valid_mask]
        trend = trend[valid_mask]
        seasonal = seasonal[valid_mask]
        data_values = data_values[valid_mask]
        
        if len(detrended_values) < 150:
            return None
        
        # Train/test split
        train_size = int(len(detrended_values) * 0.8)
        train = detrended_values[:train_size]
        test_actual = detrended_values[train_size:]
        test_start_idx = train_size
        test_end_idx = len(detrended_values)
        
        if len(test_actual) < 10:
            return None
        
        # Fit AR(2)
        model = AutoReg(train, lags=2)
        model_fit = model.fit()
        
        # Predict
        predictions_detrended = model_fit.predict(
            start=len(train),
            end=len(detrended_values) - 1,
            dynamic=False
        )
        # Handle both Series and ndarray returns
        if hasattr(predictions_detrended, 'values'):
            predictions_detrended = predictions_detrended.values
        
        if len(predictions_detrended) != len(test_actual):
            return None
        
        # Metrics on detrended
        mae_detrended = np.mean(np.abs(test_actual - predictions_detrended))
        rmse_detrended = np.sqrt(np.mean((test_actual - predictions_detrended) ** 2))
        r2_detrended = 1 - (np.sum((test_actual - predictions_detrended) ** 2) / 
                           np.sum((test_actual - np.mean(test_actual)) ** 2))
        
        # Inverse transform
        trend_test = trend[test_start_idx:test_end_idx]
        seasonal_test = seasonal[test_start_idx:test_end_idx]
        
        predictions_original = predictions_detrended + trend_test + seasonal_test
        test_actual_original = data_values[test_start_idx:test_end_idx]
        
        # Metrics on original
        mae_original = np.mean(np.abs(test_actual_original - predictions_original))
        rmse_original = np.sqrt(np.mean((test_actual_original - predictions_original) ** 2))
        r2_original = 1 - (np.sum((test_actual_original - predictions_original) ** 2) / 
                          np.sum((test_actual_original - np.mean(test_actual_original)) ** 2))
        
        # Coverage
        residuals = test_actual_original - predictions_original
        std_error = np.std(residuals)
        coverage = np.mean(np.abs(residuals) <= 1.96 * std_error)
        
        return {
            'ticker': ticker,
            'mae_detrended': mae_detrended,
            'rmse_detrended': rmse_detrended,
            'r2_detrended': r2_detrended,
            'mae_original': mae_original,
            'rmse_original': rmse_original,
            'r2_original': r2_original,
            'coverage': coverage,
            'predictions_original': predictions_original,
            'test_actual_original': test_actual_original,
            'trend_test': trend_test,
            'seasonal_test': seasonal_test,
            'test_indices': list(range(test_start_idx, test_end_idx)),
            'data': data,
            'train_size': train_size
        }
    except Exception as e:
        return None


# =============================================================================
# PART 3: RUN ANALYSIS ON ALL STOCKS
# =============================================================================
def run_analysis(data_df):
    """Run on all tickers"""
    tickers = [col for col in data_df.columns if isinstance(col, str)]
    print(f"Analyzing {len(tickers)} stocks...\n")
    
    results = []
    successful = 0
    
    for i, ticker in enumerate(tickers):
        if (i + 1) % 100 == 0:
            print(f"Progress: {i + 1}/{len(tickers)} ({successful} successful)")
        
        result = analyze_stock(ticker, data_df)
        if result is not None:
            results.append(result)
            successful += 1
    
    print(f"\nComplete: {successful}/{len(tickers)} successful\n")
    return results


# =============================================================================
# PART 4: SAVE METRICS AND GENERATE CONSOLE OUTPUT
# =============================================================================
def save_metrics_and_print(results, output_dir):
    """Save CSV results and print statistics"""
    
    if not results:
        print("ERROR: No successful results to save!")
        return None
    
    metrics = []
    for r in results:
        metrics.append({
            'ticker': r['ticker'],
            'detrended_mae': r['mae_detrended'],
            'detrended_rmse': r['rmse_detrended'],
            'detrended_r2': r['r2_detrended'],
            'original_mae': r['mae_original'],
            'original_rmse': r['rmse_original'],
            'original_r2': r['r2_original'],
            'coverage': r['coverage'],
        })
    
    df = pd.DataFrame(metrics)
    path = output_dir / 'detrended_ar_metrics.csv'
    df.to_csv(path, index=False)
    print(f"Saved: {path}\n")
    
    # Print summary statistics
    print("="*70)
    print("DETRENDED DATA (AR fit on detrended/deseasoned)")
    print("="*70)
    print(f"Mean MAE:  {df['detrended_mae'].mean():>12,.2f}")
    print(f"Mean RMSE: {df['detrended_rmse'].mean():>12,.2f}")
    print(f"Mean R2:   {df['detrended_r2'].mean():>12.4f}")
    
    print("\n" + "="*70)
    print("ORIGINAL SCALE (predictions inverse-transformed)")
    print("="*70)
    print(f"Mean MAE:      {df['original_mae'].mean():>12,.2f}")
    print(f"Mean RMSE:     {df['original_rmse'].mean():>12,.2f}")
    print(f"Mean R2:       {df['original_r2'].mean():>12.4f}")
    print(f"Mean Coverage: {df['coverage'].mean():>12.4f}")
    
    print("\n" + "="*70)
    print("R2 DISTRIBUTION (Original Scale)")
    print("="*70)
    r2_ranges = [
        (df['original_r2'] < 0).sum(),
        ((df['original_r2'] >= 0) & (df['original_r2'] < 0.25)).sum(),
        ((df['original_r2'] >= 0.25) & (df['original_r2'] < 0.5)).sum(),
        ((df['original_r2'] >= 0.5) & (df['original_r2'] < 0.75)).sum(),
        (df['original_r2'] >= 0.75).sum(),
    ]
    ranges_labels = ['R2 < 0', '0 <= R2 < 0.25', '0.25 <= R2 < 0.5', '0.5 <= R2 < 0.75', 'R2 >= 0.75']
    for label, count in zip(ranges_labels, r2_ranges):
        pct = 100 * count / len(df)
        print(f"  {label:20s}: {count:>4d} stocks ({pct:>5.1f}%)")
    
    print("\n" + "="*70)
    print("TOP 5 PERFORMERS (Lowest MAE)")
    print("="*70)
    top5 = df.nsmallest(5, 'original_mae')[['ticker', 'original_mae', 'original_r2', 'coverage']]
    for i, row in top5.iterrows():
        print(f"  {row['ticker']:15s}: MAE={row['original_mae']:>12,.2f}, R2={row['original_r2']:>7.4f}, Coverage={row['coverage']:.4f}")
    
    print("\n" + "="*70)
    print("BOTTOM 5 PERFORMERS (Highest MAE)")
    print("="*70)
    bottom5 = df.nlargest(5, 'original_mae')[['ticker', 'original_mae', 'original_r2', 'coverage']]
    for i, row in bottom5.iterrows():
        print(f"  {row['ticker']:15s}: MAE={row['original_mae']:>12,.2f}, R2={row['original_r2']:>7.4f}, Coverage={row['coverage']:.4f}")
    
    return df, results


# =============================================================================
# PART 5: GENERATE VISUALIZATIONS
# =============================================================================
def plot_stock(result, title=''):
    """Plot single stock"""
    ticker = result['ticker']
    pred = result['predictions_original']
    actual = result['test_actual_original']
    trend = result['trend_test']
    seasonal = result['seasonal_test']
    indices = result['test_indices']
    
    fig, axes = plt.subplots(3, 1, figsize=(14, 10))
    
    # Actual vs Predicted
    axes[0].plot(indices, actual, 'o-', label='Actual', linewidth=2, markersize=4)
    axes[0].plot(indices, pred, 'x-', label='Predicted', linewidth=2, markersize=4, 
                color='red', alpha=0.7)
    axes[0].set_title(f'{ticker} - Actual vs Predicted {title}', fontweight='bold')
    axes[0].set_ylabel('Price ($)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Trend
    axes[1].plot(indices, trend, 'g-', linewidth=2)
    axes[1].fill_between(indices, trend, alpha=0.3, color='green')
    axes[1].set_title(f'{ticker} - Trend Component', fontweight='bold')
    axes[1].set_ylabel('Trend')
    axes[1].grid(True, alpha=0.3)
    
    # Seasonal
    axes[2].plot(indices, seasonal, 'm-', linewidth=2)
    axes[2].fill_between(indices, seasonal, alpha=0.3, color='magenta')
    axes[2].set_title(f'{ticker} - Seasonal Component (Period=252)', fontweight='bold')
    axes[2].set_xlabel('Test Index')
    axes[2].set_ylabel('Seasonal')
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig


def save_stock_plots(results, output_dir):
    """Generate and save top/bottom plots"""
    data = []
    for r in results:
        data.append({
            'ticker': r['ticker'],
            'value': r['mae_original'],
            'result': r
        })
    
    df = pd.DataFrame(data).sort_values('value')
    best = df.head(2)['result'].tolist()
    worst = df.tail(2)['result'].tolist()
    
    for i, result in enumerate(best):
        fig = plot_stock(result, f'(Best #{i+1})')
        path = output_dir / f'best_{i+1}_{result["ticker"]}.png'
        fig.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        print(f"Saved: {path}")
    
    for i, result in enumerate(worst):
        fig = plot_stock(result, f'(Worst #{i+1})')
        path = output_dir / f'worst_{i+1}_{result["ticker"]}.png'
        fig.savefig(path, dpi=100, bbox_inches='tight')
        plt.close(fig)
        print(f"Saved: {path}")


def save_summary_plots(results, output_dir):
    """Generate and save summary statistics plots"""
    metrics_data = []
    for r in results:
        metrics_data.append({
            'ticker': r['ticker'],
            'detrended_mae': r['mae_detrended'],
            'detrended_rmse': r['rmse_detrended'],
            'detrended_r2': r['r2_detrended'],
            'original_mae': r['mae_original'],
            'original_rmse': r['rmse_original'],
            'original_r2': r['r2_original'],
            'coverage': r['coverage'],
        })
    
    metrics = pd.DataFrame(metrics_data)
    
    # 4-panel summary plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0, 0].hist(metrics['original_r2'], bins=50, edgecolor='black', alpha=0.7, color='steelblue')
    axes[0, 0].axvline(metrics['original_r2'].mean(), color='red', linestyle='--', linewidth=2, 
                       label=f'Mean={metrics["original_r2"].mean():.4f}')
    axes[0, 0].axvline(metrics['original_r2'].median(), color='green', linestyle='--', linewidth=2, 
                       label=f'Median={metrics["original_r2"].median():.4f}')
    axes[0, 0].set_xlabel('R2 (Original Scale)', fontsize=11)
    axes[0, 0].set_ylabel('Frequency', fontsize=11)
    axes[0, 0].set_title('Distribution of R2 Scores (2,475 Stocks)', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    axes[0, 1].hist(np.log10(metrics['original_mae'] + 1), bins=50, edgecolor='black', alpha=0.7, color='coral')
    axes[0, 1].set_xlabel('log10(MAE)', fontsize=11)
    axes[0, 1].set_ylabel('Frequency', fontsize=11)
    axes[0, 1].set_title('Distribution of MAE (Log Scale)', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3)
    
    axes[1, 0].scatter(metrics['detrended_r2'], metrics['original_r2'], alpha=0.3, s=20, color='purple')
    axes[1, 0].plot([-1.5, 1], [-1.5, 1], 'k--', alpha=0.5, linewidth=1)
    axes[1, 0].set_xlabel('R2 (Detrended Scale)', fontsize=11)
    axes[1, 0].set_ylabel('R2 (Original Scale)', fontsize=11)
    axes[1, 0].set_title('R2 Comparison: Detrended vs Original', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].set_xlim(-1.5, 1)
    axes[1, 0].set_ylim(-0.5, 1)
    
    axes[1, 1].hist(metrics['coverage'], bins=50, edgecolor='black', alpha=0.7, color='mediumseagreen')
    axes[1, 1].axvline(metrics['coverage'].mean(), color='red', linestyle='--', linewidth=2, 
                       label=f'Mean={metrics["coverage"].mean():.4f}')
    axes[1, 1].set_xlabel('Coverage', fontsize=11)
    axes[1, 1].set_ylabel('Frequency', fontsize=11)
    axes[1, 1].set_title('Distribution of Prediction Coverage', fontsize=12, fontweight='bold')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    path = output_dir / 'summary_statistics.png'
    plt.savefig(path, dpi=150, bbox_inches='tight')
    print(f"Saved: {path}")
    plt.close()
    
    # Metrics table plot
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.axis('tight')
    ax.axis('off')
    
    summary_data = [
        ['Metric', 'Detrended Scale', 'Original Scale', 'Note'],
        ['Mean MAE', f'{metrics["detrended_mae"].mean():>12,.2f}', f'{metrics["original_mae"].mean():>12,.2f}', 
         'Same (trend/seasonal cancel)'],
        ['Mean RMSE', f'{metrics["detrended_rmse"].mean():>12,.2f}', f'{metrics["original_rmse"].mean():>12,.2f}', 
         'Same (trend/seasonal cancel)'],
        ['Mean R2', f'{metrics["detrended_r2"].mean():>12.4f}', f'{metrics["original_r2"].mean():>12.4f}', 
         'Improved due to variance scaling'],
        ['R2 > 0', f'{(metrics["detrended_r2"] > 0).sum()} ({100*(metrics["detrended_r2"] > 0).sum()/len(metrics):.1f}%)', 
         f'{(metrics["original_r2"] > 0).sum()} ({100*(metrics["original_r2"] > 0).sum()/len(metrics):.1f}%)', 
         'Most stocks have R2 < 0 when detrended'],
        ['Median R2', f'{metrics["detrended_r2"].median():>12.4f}', f'{metrics["original_r2"].median():>12.4f}', 
         'Modest improvement'],
        ['Coverage', 'N/A', f'{metrics["coverage"].mean():>12.4f}', 'High coverage indicates large residuals'],
    ]
    
    table = ax.table(cellText=summary_data, cellLoc='center', loc='center',
                    colWidths=[0.2, 0.25, 0.25, 0.3])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2.5)
    
    for i in range(4):
        table[(0, i)].set_facecolor('#4472C4')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    for i in range(1, len(summary_data)):
        for j in range(4):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#E7E6E6')
            else:
                table[(i, j)].set_facecolor('#F2F2F2')
    
    plt.title('Detrended AR Analysis - Key Metrics Summary', fontsize=14, fontweight='bold', pad=20)
    path = output_dir / 'metrics_summary_table.png'
    plt.savefig(path, dpi=150, bbox_inches='tight')
    print(f"Saved: {path}")
    plt.close()


# =============================================================================
# MAIN EXECUTION
# =============================================================================
if __name__ == '__main__':
    output_dir = Path('.')
    
    # Load data
    all_data = load_data()
    
    # Run analysis
    results = run_analysis(all_data)
    
    if results:
        # Save metrics and print stats
        metrics_df, results = save_metrics_and_print(results, output_dir)
        
        # Generate visualizations
        print("\nGenerating visualizations...")
        save_stock_plots(results, output_dir)
        save_summary_plots(results, output_dir)
        
        print("\n" + "="*70)
        print("ANALYSIS COMPLETE")
        print("="*70)
        print(f"Results: {len(results)} stocks analyzed")
        print(f"Output files: detrended_ar_metrics.csv, plots (*.png)")
    else:
        print("ERROR: No results generated!")
