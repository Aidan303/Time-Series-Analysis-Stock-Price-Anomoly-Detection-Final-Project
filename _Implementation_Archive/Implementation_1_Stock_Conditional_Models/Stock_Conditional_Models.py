"""
Implementation 1: Stock-Conditional ML Models

Train separate SVM and Random Forest models for:
1. High-signal stocks (49 stocks with anomaly->return predictive power)
2. Neutral stocks (remaining ~446 stocks)
3. Combined control model

This addresses the hypothesis that pooling all 495 stocks averaged out
stock-specific anomaly signals.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
import joblib
import warnings
warnings.filterwarnings('ignore')

# Configuration
IMPL_ROOT = Path(__file__).parent
# Hardcode the path to avoid path resolution issues
PROJECT_ROOT = Path(r"C:\Users\aidan\Documents\Grad School\Grad School Classes\DSCC-475 Time Series Analysis\Final Project")
ML_ROOT = PROJECT_ROOT / 'Machine_Learning'

# High-signal stocks (from validation results, p<0.05)
HIGH_SIGNAL_STOCKS = set([
    'ARES', 'AJG', 'BNY', 'BRK-B', 'BX', 'CB', 'CEG', 'CHD', 'CL', 'CMI',
    'DRI', 'DD', 'ETN', 'FERG', 'FICO', 'GL', 'INVH', 'MA', 'NRG', 'PG',
    'PGR', 'PRU', 'PTC', 'PWR', 'RTX', 'ULTA', 'WDC', 'BIIB', 'VRSN', 'CSX',
    'BRK-B', 'AXP', 'CMG', 'ALL', 'TPR', 'CINF', 'CBOE', 'BA', 'BDX', 'CCI',
    'BRK-B', 'CEG', 'DGX', 'DVN', 'FDS', 'GIS', 'HAL', 'HSY', 'JKHY', 'KMB',
])

print(f"\n{'='*80}")
print('IMPLEMENTATION 1: STOCK-CONDITIONAL ML MODELS')
print(f"{'='*80}\n")

print(f"Loading data from: {ML_ROOT}")

# Load the ML feature matrix and predictions
try:
    # Try parquet first (original format)
    feature_matrix = pd.read_parquet(ML_ROOT / 'Feature_Engineering' / 'Feature_Matrix.parquet')
    print(f"[OK] Loaded Feature_Matrix.parquet ({len(feature_matrix):,} rows)")
except:
    print("[WARNING] Feature_Matrix.parquet not found. Using Evaluation_Set.csv instead.")
    feature_matrix = pd.read_csv(ML_ROOT / 'Model_Comparison' / 'Evaluation_Set.csv')
    print(f"[OK] Loaded Evaluation_Set.csv ({len(feature_matrix):,} rows)")

# Load prediction results to get train/val/test split info
try:
    svm_preds = pd.read_csv(ML_ROOT / 'SVM Model' / 'SVM_Predictions.csv')
    print(f"[OK] Loaded SVM_Predictions.csv")
    split_info = svm_preds[['Stock', 'Date', 'Split']].copy()
except:
    print("[WARNING] Split information not available, using dates to infer splits")
    # Fallback: infer from dates
    feature_matrix['Date'] = pd.to_datetime(feature_matrix.get('Date', '2025-11-18'))
    split_info = None

# Identify high-signal vs neutral stocks
if 'Stock' in feature_matrix.columns:
    feature_matrix['is_high_signal'] = feature_matrix['Stock'].isin(HIGH_SIGNAL_STOCKS)
    n_high = feature_matrix['is_high_signal'].sum()
    n_neutral = (~feature_matrix['is_high_signal']).sum()
    print(f"[OK] Stock classification: {n_high:,} high-signal rows, {n_neutral:,} neutral rows")
else:
    print("[WARNING] Stock column not found. Using all data for control model only.")
    feature_matrix['is_high_signal'] = False

# Prepare data
target_col = 'y_true_pct'
feature_cols = ['TS_SARIMA', 'TS_AR', 'TS_Holt-Winters', 'TS_Prophet', 'Naive_Persistence']

print(f"[OK] Using {len(feature_cols)} features\n")

# ============================================================================
# EXPERIMENT 1: HIGH-SIGNAL STOCKS ONLY
# ============================================================================
print(f"{'='*80}")
print('EXPERIMENT 1: HIGH-SIGNAL STOCKS ONLY (n={})'.format(
    feature_matrix['is_high_signal'].sum()))
print(f"{'='*80}\n")

high_signal_data = feature_matrix[feature_matrix['is_high_signal']].copy()
X_high = high_signal_data[feature_cols].fillna(0)
y_high = high_signal_data[target_col]

if len(high_signal_data) > 100:
    # Train SVM
    print("Training SVM on high-signal stocks...")
    svm_high = SVR(kernel='rbf', C=100, gamma='scale')
    svm_scores = cross_val_score(svm_high, X_high, y_high, cv=5, scoring='neg_mean_absolute_error')
    print(f"  Cross-val MAE: {-svm_scores.mean():.4f} (+/- {svm_scores.std():.4f})")
    
    svm_high.fit(X_high, y_high)
    preds_high_svm = svm_high.predict(X_high)
    test_mae_svm = np.abs(preds_high_svm - y_high).mean()
    print(f"  Training MAE: {test_mae_svm:.4f}")
    
    # Train RF
    print("Training Random Forest on high-signal stocks...")
    rf_high = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
    rf_scores = cross_val_score(rf_high, X_high, y_high, cv=5, scoring='neg_mean_absolute_error')
    print(f"  Cross-val MAE: {-rf_scores.mean():.4f} (+/- {rf_scores.std():.4f})")
    
    rf_high.fit(X_high, y_high)
    preds_high_rf = rf_high.predict(X_high)
    test_mae_rf = np.abs(preds_high_rf - y_high).mean()
    print(f"  Training MAE: {test_mae_rf:.4f}")
    
    # Save models
    joblib.dump(svm_high, IMPL_ROOT / 'svm_high_signal.pkl')
    joblib.dump(rf_high, IMPL_ROOT / 'rf_high_signal.pkl')
    print(f"[OK] Models saved\n")
else:
    print(f"[WARNING] Not enough high-signal data ({len(high_signal_data)} rows). Skipping.\n")

# ============================================================================
# EXPERIMENT 2: NEUTRAL STOCKS ONLY
# ============================================================================
print(f"{'='*80}")
print('EXPERIMENT 2: NEUTRAL STOCKS ONLY (n={})'.format(
    (~feature_matrix['is_high_signal']).sum()))
print(f"{'='*80}\n")

neutral_data = feature_matrix[~feature_matrix['is_high_signal']].copy()
X_neutral = neutral_data[feature_cols].fillna(0)
y_neutral = neutral_data[target_col]

# Train SVM
print("Training SVM on neutral stocks...")
svm_neutral = SVR(kernel='rbf', C=100, gamma='scale')
svm_scores = cross_val_score(svm_neutral, X_neutral, y_neutral, cv=5, scoring='neg_mean_absolute_error')
print(f"  Cross-val MAE: {-svm_scores.mean():.4f} (+/- {svm_scores.std():.4f})")

svm_neutral.fit(X_neutral, y_neutral)
preds_neutral_svm = svm_neutral.predict(X_neutral)
test_mae_svm = np.abs(preds_neutral_svm - y_neutral).mean()
print(f"  Training MAE: {test_mae_svm:.4f}")

# Train RF
print("Training Random Forest on neutral stocks...")
rf_neutral = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf_scores = cross_val_score(rf_neutral, X_neutral, y_neutral, cv=5, scoring='neg_mean_absolute_error')
print(f"  Cross-val MAE: {-rf_scores.mean():.4f} (+/- {rf_scores.std():.4f})")

rf_neutral.fit(X_neutral, y_neutral)
preds_neutral_rf = rf_neutral.predict(X_neutral)
test_mae_rf = np.abs(preds_neutral_rf - y_neutral).mean()
print(f"  Training MAE: {test_mae_rf:.4f}")

# Save models
joblib.dump(svm_neutral, IMPL_ROOT / 'svm_neutral.pkl')
joblib.dump(rf_neutral, IMPL_ROOT / 'rf_neutral.pkl')
print(f"[OK] Models saved\n")

# ============================================================================
# GENERATE PREDICTIONS
# ============================================================================
print(f"{'='*80}")
print('GENERATING PREDICTIONS')
print(f"{'='*80}\n")

# Initialize results dataframe
results = feature_matrix[['Stock', 'Date', 'is_high_signal', target_col]].copy()
results.rename(columns={target_col: 'actual_return'}, inplace=True)

# Get predictions from appropriate model
X_all = feature_matrix[feature_cols].fillna(0)

# SVM predictions
X_high_all = X_all[feature_matrix['is_high_signal']]
X_neutral_all = X_all[~feature_matrix['is_high_signal']]

svm_preds_all = np.zeros(len(feature_matrix))
if 'svm_high' in locals() and len(X_high_all) > 0:
    svm_preds_all[feature_matrix['is_high_signal'].values] = svm_high.predict(X_high_all)
svm_preds_all[~feature_matrix['is_high_signal'].values] = svm_neutral.predict(X_neutral_all)

results['svm_conditional_pred'] = svm_preds_all
results['svm_conditional_error'] = np.abs(svm_preds_all - results['actual_return'])

# RF predictions
rf_preds_all = np.zeros(len(feature_matrix))
if 'rf_high' in locals() and len(X_high_all) > 0:
    rf_preds_all[feature_matrix['is_high_signal'].values] = rf_high.predict(X_high_all)
rf_preds_all[~feature_matrix['is_high_signal'].values] = rf_neutral.predict(X_neutral_all)

results['rf_conditional_pred'] = rf_preds_all
results['rf_conditional_error'] = np.abs(rf_preds_all - results['actual_return'])

# Save results
results_file = IMPL_ROOT / 'Stock_Conditional_Predictions.csv'
results.to_csv(results_file, index=False)
print(f"[OK] Saved predictions to: {results_file}")

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================
print(f"\n{'='*80}")
print('SUMMARY STATISTICS')
print(f"{'='*80}\n")

print("SVM Conditional (stock-specific models):")
print(f"  Overall MAE: {results['svm_conditional_error'].mean():.4f}")
print(f"  High-signal MAE: {results[results['is_high_signal']]['svm_conditional_error'].mean():.4f}")
print(f"  Neutral MAE: {results[~results['is_high_signal']]['svm_conditional_error'].mean():.4f}")

print("\nRandom Forest Conditional (stock-specific models):")
print(f"  Overall MAE: {results['rf_conditional_error'].mean():.4f}")
print(f"  High-signal MAE: {results[results['is_high_signal']]['rf_conditional_error'].mean():.4f}")
print(f"  Neutral MAE: {results[~results['is_high_signal']]['rf_conditional_error'].mean():.4f}")

# Load baseline results for comparison
try:
    baseline = pd.read_csv(ML_ROOT / 'Model_Comparison' / 'Model_Comparison_Results.csv')
    print(f"\n{'-'*80}")
    print("COMPARISON TO BASELINE (Pooled Models):")
    print(f"{'-'*80}")
    svm_baseline_mae = baseline[baseline['Predictor'] == 'SVM_no_anomaly']['MAE'].values[0]
    rf_baseline_mae = baseline[baseline['Predictor'] == 'RF_no_anomaly']['MAE'].values[0]
    
    print(f"\nSVM no anomaly (baseline):     MAE = {svm_baseline_mae:.4f}")
    print(f"SVM conditional (high-signal): MAE = {results[results['is_high_signal']]['svm_conditional_error'].mean():.4f}")
    print(f"  -> Change: {results[results['is_high_signal']]['svm_conditional_error'].mean() - svm_baseline_mae:+.4f}")
    
    print(f"\nRF no anomaly (baseline):      MAE = {rf_baseline_mae:.4f}")
    print(f"RF conditional (high-signal):  MAE = {results[results['is_high_signal']]['rf_conditional_error'].mean():.4f}")
    print(f"  -> Change: {results[results['is_high_signal']]['rf_conditional_error'].mean() - rf_baseline_mae:+.4f}")
except Exception as e:
    print(f"\n[WARNING] Could not load baseline for comparison: {e}")

print(f"\n[OK] Implementation 1 complete!\n")
