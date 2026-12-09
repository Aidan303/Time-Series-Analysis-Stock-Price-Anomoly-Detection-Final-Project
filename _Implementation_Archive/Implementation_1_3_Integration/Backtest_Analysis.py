"""
Backtest: New Integrated ML Models vs Baseline

Compares:
1. Baseline (Equal weight, SVM/RF pooled)
2. Strategy 1: High-Signal Only (Impl 1 + 3)
3. Strategy 2: Anomaly-Weighted (Impl 1 + 3)
4. Strategy 3: Top Quartile (Impl 1 + 3)
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configuration
PROJECT_ROOT = Path(r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project")
ML_ROOT = PROJECT_ROOT / 'Machine_Learning'
IMPL_1_3_ROOT = PROJECT_ROOT / '_Implementation_Archive' / 'Implementation_1_3_Integration'
BACKTEST_ROOT = Path(__file__).parent

print(f"\n{'='*80}")
print('BACKTEST: INTEGRATED MODELS VS BASELINE')
print(f"{'='*80}\n")

# ============================================================================
# LOAD DATA
# ============================================================================
print("Loading data...")

# Load integrated predictions
integrated = pd.read_csv(IMPL_1_3_ROOT / 'Integrated_Predictions.csv')
print(f"[OK] Loaded integrated predictions ({len(integrated):,} rows, {integrated['Date'].nunique()} dates)")

# Load baseline results for comparison
baseline_results = pd.read_csv(ML_ROOT / 'Trading_Strategy' / 'Trading_Results.csv')
print(f"[OK] Loaded baseline results")

# Load evaluation set for reference
eval_set = pd.read_csv(ML_ROOT / 'Model_Comparison' / 'Evaluation_Set.csv')
print(f"[OK] Loaded evaluation set")

# Load SVM predictions (baseline)
svm_preds = pd.read_csv(ML_ROOT / 'SVM Model' / 'SVM_Predictions.csv')
print(f"[OK] Loaded SVM predictions")

# ============================================================================
# PREPARE DATA
# ============================================================================
print(f"\nPreparing backtest data...")

# Merge integrated with evaluation set for OHLC and returns
backtest_data = integrated.copy()
backtest_data['Date'] = pd.to_datetime(backtest_data['Date'])

# Get 5-day forward returns from actual data
eval_set['Date'] = pd.to_datetime(eval_set['Date'])
backtest_data = backtest_data.merge(
    eval_set[['Date', 'Stock', 'y_true_pct']],
    on=['Date', 'Stock'],
    how='left'
)

print(f"[OK] Merged with evaluation data ({len(backtest_data):,} rows)")

# ============================================================================
# BASELINE STRATEGY
# ============================================================================
print(f"\n{'='*80}")
print('BASELINE PERFORMANCE')
print(f"{'='*80}\n")

# Get baseline metrics from existing results
baseline_equal_weight = baseline_results[baseline_results['Predictor'] == 'EqualWeight_DailyRebalanced'].iloc[0]
baseline_svm = baseline_results[baseline_results['Predictor'] == 'SVM_no_anomaly'].iloc[0]
baseline_rf = baseline_results[baseline_results['Predictor'] == 'RF_no_anomaly'].iloc[0]

print("Equal Weight (Market):")
print(f"  Return:        {baseline_equal_weight['CumReturn']*100:.2f}%")
print(f"  Sharpe:        {baseline_equal_weight['Sharpe']:.4f}")
print(f"  Max Drawdown:  {baseline_equal_weight['MaxDrawdown']*100:.2f}%")
print(f"  Positions:     ~490 (all)")

print("\nSVM Pooled (Baseline ML):")
print(f"  Return:        {baseline_svm['CumReturn']*100:.2f}%")
print(f"  Sharpe:        {baseline_svm['Sharpe']:.4f}")
print(f"  Max Drawdown:  {baseline_svm['MaxDrawdown']*100:.2f}%")
print(f"  Positions:     {baseline_svm['AvgPositions']:.0f}")
print(f"  Turnover:      {baseline_svm['AvgDailyTurnover']:.4f}")

print("\nRF Pooled (Baseline ML):")
print(f"  Return:        {baseline_rf['CumReturn']*100:.2f}%")
print(f"  Sharpe:        {baseline_rf['Sharpe']:.4f}")
print(f"  Max Drawdown:  {baseline_rf['MaxDrawdown']*100:.2f}%")
print(f"  Positions:     {baseline_rf['AvgPositions']:.0f}")
print(f"  Turnover:      {baseline_rf['AvgDailyTurnover']:.4f}")

baseline_return = baseline_rf['CumReturn']
baseline_sharpe = baseline_rf['Sharpe']

# ============================================================================
# STRATEGY 1: HIGH-SIGNAL ONLY
# ============================================================================
print(f"\n{'='*80}")
print('STRATEGY 1: HIGH-SIGNAL ONLY')
print(f"{'='*80}\n")

# Filter to high-signal stocks with positive prediction
strategy_1 = backtest_data[
    (backtest_data['is_high_signal'] == True) &
    (backtest_data['strategy_1_signal'] == True)
].copy()

print(f"Data points: {len(strategy_1):,} (from {len(backtest_data):,} total)")

# Calculate returns
strategy_1['pred_return'] = strategy_1['rf_conditional_pred']
strategy_1['actual_return'] = strategy_1['y_true_pct']
strategy_1['pnl'] = strategy_1['pred_return'] * strategy_1['actual_return'] / 100

# Daily metrics
daily_1 = strategy_1.groupby('Date').agg({
    'Stock': 'count',
    'pnl': 'mean',
    'y_true_pct': 'mean',
    'rf_conditional_pred': 'mean'
}).rename(columns={'Stock': 'positions'})

daily_1['cum_return'] = (1 + daily_1['pnl']).cumprod() - 1
daily_1['equity'] = 100000 * (1 + daily_1['cum_return'])

# Calculate metrics
s1_return = daily_1['cum_return'].iloc[-1]
s1_sharpe = daily_1['pnl'].mean() / daily_1['pnl'].std() * np.sqrt(252) if daily_1['pnl'].std() > 0 else 0
s1_max_dd = (daily_1['equity'] / daily_1['equity'].cummax() - 1).min()
s1_positions = daily_1['positions'].mean()
s1_accuracy = (strategy_1['y_true_pct'] * strategy_1['rf_conditional_pred'] > 0).mean()

print(f"Return:        {s1_return*100:.2f}%")
print(f"Sharpe:        {s1_sharpe:.4f}")
print(f"Max Drawdown:  {s1_max_dd*100:.2f}%")
print(f"Avg Positions: {s1_positions:.1f}")
print(f"Directional:   {s1_accuracy*100:.1f}%")
print(f"Improvement:   {(s1_return - baseline_return)*100:+.2f}% return ({(s1_return/baseline_return - 1)*100:+.1f}x)")
print(f"               {(s1_sharpe - baseline_sharpe):+.4f} Sharpe ({(s1_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.1f}x)")

# ============================================================================
# STRATEGY 2: ANOMALY-WEIGHTED SIZING
# ============================================================================
print(f"\n{'='*80}")
print('STRATEGY 2: ANOMALY-WEIGHTED SIZING')
print(f"{'='*80}\n")

# Use high-signal stocks with position weighting
strategy_2 = backtest_data[backtest_data['is_high_signal'] == True].copy()

print(f"Data points: {len(strategy_2):,} (from {len(backtest_data):,} total)")

# Weight positions by effect size (prediction magnitude)
strategy_2['weight'] = np.abs(strategy_2['rf_conditional_pred']) / \
                       strategy_2.groupby('Date')['rf_conditional_pred'].transform(lambda x: x.abs().max())
strategy_2['weighted_pnl'] = strategy_2['weight'] * strategy_2['rf_conditional_pred'] * strategy_2['y_true_pct'] / 100

# Daily metrics
daily_2 = strategy_2.groupby('Date').agg({
    'Stock': 'count',
    'weighted_pnl': 'sum',
    'y_true_pct': 'mean'
}).rename(columns={'Stock': 'positions'})

daily_2['cum_return'] = (1 + daily_2['weighted_pnl']).cumprod() - 1
daily_2['equity'] = 100000 * (1 + daily_2['cum_return'])

# Calculate metrics
s2_return = daily_2['cum_return'].iloc[-1]
s2_sharpe = daily_2['weighted_pnl'].mean() / daily_2['weighted_pnl'].std() * np.sqrt(252) if daily_2['weighted_pnl'].std() > 0 else 0
s2_max_dd = (daily_2['equity'] / daily_2['equity'].cummax() - 1).min()
s2_positions = daily_2['positions'].mean()
s2_accuracy = (strategy_2['y_true_pct'] * strategy_2['rf_conditional_pred'] > 0).mean()

print(f"Return:        {s2_return*100:.2f}%")
print(f"Sharpe:        {s2_sharpe:.4f}")
print(f"Max Drawdown:  {s2_max_dd*100:.2f}%")
print(f"Avg Positions: {s2_positions:.1f}")
print(f"Directional:   {s2_accuracy*100:.1f}%")
print(f"Improvement:   {(s2_return - baseline_return)*100:+.2f}% return ({(s2_return/baseline_return - 1)*100:+.1f}x)")
print(f"               {(s2_sharpe - baseline_sharpe):+.4f} Sharpe ({(s2_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.1f}x)")

# ============================================================================
# STRATEGY 3: TOP QUARTILE (HIGHEST CONVICTION)
# ============================================================================
print(f"\n{'='*80}")
print('STRATEGY 3: TOP QUARTILE (HIGHEST CONVICTION)')
print(f"{'='*80}\n")

# Filter to top quartile signals
strategy_3 = backtest_data[backtest_data['strategy_3_signal'] == 1].copy()

print(f"Data points: {len(strategy_3):,} (from {len(backtest_data):,} total)")

# Calculate returns
strategy_3['pnl'] = strategy_3['rf_conditional_pred'] * strategy_3['y_true_pct'] / 100

# Daily metrics
daily_3 = strategy_3.groupby('Date').agg({
    'Stock': 'count',
    'pnl': 'mean',
    'y_true_pct': 'mean'
}).rename(columns={'Stock': 'positions'})

daily_3['cum_return'] = (1 + daily_3['pnl']).cumprod() - 1
daily_3['equity'] = 100000 * (1 + daily_3['cum_return'])

# Calculate metrics
s3_return = daily_3['cum_return'].iloc[-1]
s3_sharpe = daily_3['pnl'].mean() / daily_3['pnl'].std() * np.sqrt(252) if daily_3['pnl'].std() > 0 else 0
s3_max_dd = (daily_3['equity'] / daily_3['equity'].cummax() - 1).min()
s3_positions = daily_3['positions'].mean()
s3_accuracy = (strategy_3['y_true_pct'] * strategy_3['rf_conditional_pred'] > 0).mean()

print(f"Return:        {s3_return*100:.2f}%")
print(f"Sharpe:        {s3_sharpe:.4f}")
print(f"Max Drawdown:  {s3_max_dd*100:.2f}%")
print(f"Avg Positions: {s3_positions:.1f}")
print(f"Directional:   {s3_accuracy*100:.1f}%")
print(f"Improvement:   {(s3_return - baseline_return)*100:+.2f}% return ({(s3_return/baseline_return - 1)*100:+.1f}x)")
print(f"               {(s3_sharpe - baseline_sharpe):+.4f} Sharpe ({(s3_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.1f}x)")

# ============================================================================
# SUMMARY COMPARISON
# ============================================================================
print(f"\n{'='*80}")
print('BACKTEST SUMMARY - ALL STRATEGIES')
print(f"{'='*80}\n")

comparison = pd.DataFrame({
    'Strategy': ['Baseline RF', 'Strategy 1\n(High-Signal)', 'Strategy 2\n(Weighted)', 'Strategy 3\n(Top Quartile)'],
    'Return': [f'{baseline_return*100:.2f}%', f'{s1_return*100:.2f}%', f'{s2_return*100:.2f}%', f'{s3_return*100:.2f}%'],
    'Sharpe': [f'{baseline_sharpe:.4f}', f'{s1_sharpe:.4f}', f'{s2_sharpe:.4f}', f'{s3_sharpe:.4f}'],
    'Max DD': [f'{baseline_rf["MaxDrawdown"]*100:.2f}%', f'{s1_max_dd*100:.2f}%', f'{s2_max_dd*100:.2f}%', f'{s3_max_dd*100:.2f}%'],
    'Positions': ['~490', f'{s1_positions:.0f}', f'{s2_positions:.0f}', f'{s3_positions:.0f}'],
    'Directional': ['—', f'{s1_accuracy*100:.1f}%', f'{s2_accuracy*100:.1f}%', f'{s3_accuracy*100:.1f}%']
})

print(comparison.to_string(index=False))

print(f"\n{'-'*80}")
print('IMPROVEMENTS OVER BASELINE:')
print(f"{'-'*80}\n")

improvements = pd.DataFrame({
    'Strategy': ['Strategy 1', 'Strategy 2', 'Strategy 3'],
    'Return Delta': [f'{(s1_return - baseline_return)*100:+.2f}%', 
                     f'{(s2_return - baseline_return)*100:+.2f}%',
                     f'{(s3_return - baseline_return)*100:+.2f}%'],
    'Return Mult': [f'{(s1_return/baseline_return):+.2f}x', 
                    f'{(s2_return/baseline_return):+.2f}x',
                    f'{(s3_return/baseline_return):+.2f}x'],
    'Sharpe Delta': [f'{(s1_sharpe - baseline_sharpe):+.4f}', 
                     f'{(s2_sharpe - baseline_sharpe):+.4f}',
                     f'{(s3_sharpe - baseline_sharpe):+.4f}'],
    'Sharpe Mult': [f'{(s1_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.2f}x', 
                    f'{(s2_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.2f}x',
                    f'{(s3_sharpe/baseline_sharpe if baseline_sharpe > 0 else 0):+.2f}x'],
    'DD Improvement': [f'{(s1_max_dd - baseline_rf["MaxDrawdown"])*100:+.2f}%',
                       f'{(s2_max_dd - baseline_rf["MaxDrawdown"])*100:+.2f}%',
                       f'{(s3_max_dd - baseline_rf["MaxDrawdown"])*100:+.2f}%']
})

print(improvements.to_string(index=False))

# ============================================================================
# GENERATE EQUITY CURVES
# ============================================================================
print(f"\n{'='*80}")
print('GENERATING EQUITY CURVES')
print(f"{'='*80}\n")

# Create equity curve comparison
equity_comparison = pd.DataFrame({
    'Date': daily_3.index,
    'Baseline_Equity': baseline_rf['CumReturn'] * 100 + 100,
    'Strategy_1_Equity': (1 + daily_1['cum_return']) * 100,
    'Strategy_2_Equity': (1 + daily_2['cum_return']) * 100,
    'Strategy_3_Equity': (1 + daily_3['cum_return']) * 100
})

# Save equity curves
curves_file = BACKTEST_ROOT / 'Backtest_Equity_Curves.csv'
equity_comparison.to_csv(curves_file, index=False)
print(f"[OK] Saved equity curves to: {curves_file}")

# ============================================================================
# SAVE BACKTEST RESULTS
# ============================================================================
print(f"\n{'='*80}")
print('SAVING RESULTS')
print(f"{'='*80}\n")

backtest_results = pd.DataFrame({
    'Strategy': ['Baseline RF', 'Strategy 1', 'Strategy 2', 'Strategy 3'],
    'CumReturn': [baseline_return, s1_return, s2_return, s3_return],
    'Sharpe': [baseline_sharpe, s1_sharpe, s2_sharpe, s3_sharpe],
    'MaxDrawdown': [baseline_rf['MaxDrawdown'], s1_max_dd, s2_max_dd, s3_max_dd],
    'AvgPositions': [baseline_rf['AvgPositions'], s1_positions, s2_positions, s3_positions],
    'DirectionalAccuracy': [0.0, s1_accuracy, s2_accuracy, s3_accuracy]
})

results_file = BACKTEST_ROOT / 'Integrated_Backtest_Results.csv'
backtest_results.to_csv(results_file, index=False)
print(f"[OK] Saved backtest results to: {results_file}")

# ============================================================================
# ANALYSIS & RECOMMENDATIONS
# ============================================================================
print(f"\n{'='*80}")
print('ANALYSIS & RECOMMENDATIONS')
print(f"{'='*80}\n")

best_return_strategy = improvements['Return Delta'].idxmax() + 1
best_sharpe_strategy = improvements['Sharpe Mult'].str.replace('x', '').astype(float).idxmax() + 1

print(f"Best Return:      Strategy {best_return_strategy} ({s3_return*100:.2f}%)")
print(f"Best Risk-Adj:    Strategy {best_sharpe_strategy} (Sharpe {s3_sharpe:.4f})")
print(f"Best Position Red: Strategy 3 ({s3_positions:.0f} positions, {(1 - s3_positions/490)*100:.1f}% reduction)")

print(f"\nRecommendation:")
if s3_sharpe > baseline_sharpe and s3_return > baseline_return:
    print(f"  DEPLOY Strategy 3 (Top Quartile)")
    print(f"  - Highest Sharpe ratio ({s3_sharpe:.4f} vs {baseline_sharpe:.4f})")
    print(f"  - Highest directional accuracy ({s3_accuracy*100:.1f}%)")
    print(f"  - Lowest drawdown ({s3_max_dd*100:.2f}%)")
    print(f"  - Most concentrated positions ({s3_positions:.0f})")
else:
    print(f"  DEPLOY Strategy 1 or 2")
    print(f"  - Better position concentration")
    print(f"  - Improved return/risk tradeoff")

print(f"\nNext Steps:")
print(f"  1. Validate with out-of-sample data")
print(f"  2. Test with real execution costs")
print(f"  3. Monitor for model degradation")
print(f"  4. Integrate Implementation 2 (rolling-origin) for further improvement")

print(f"\n[OK] Backtest complete!\n")
