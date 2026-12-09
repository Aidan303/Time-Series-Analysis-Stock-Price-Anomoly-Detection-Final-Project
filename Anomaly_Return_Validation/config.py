# Configuration for Anomaly Return Validation

## Anomaly Detection Parameters

ANOMALY_DETECTION_METHODS = {
    'zscore': {
        'enabled': True,
        'window': 20,           # Trading days for rolling window
        'threshold': 2.5        # Z-score threshold (1.2% of data)
    },
    'iqr': {
        'enabled': True,
        'window': 20,
        'multiplier': 1.5       # Standard outlier threshold
    },
    'price_changes': {
        'enabled': True,
        'threshold': 2.5        # Z-score on price changes
    },
    'isolation_forest': {
        'enabled': False,       # Requires scikit-learn
        'contamination': 0.05   # Expected proportion of anomalies
    }
}

CONSENSUS_THRESHOLD = 2         # Anomaly if flagged by 2+ methods

## Return Calculation Parameters

FORWARD_DAY_HORIZONS = [5, 10, 20]      # Trading days to look ahead

MINIMUM_ANOMALIES = 3                   # Min anomalies required for stock analysis
MINIMUM_DATA_POINTS = 100               # Min trading days required

## Statistical Test Parameters

SIGNIFICANCE_LEVEL = 0.05               # P-value threshold for significance
EFFECT_SIZE_THRESHOLD = 0.2             # Cohen's d threshold (small effect)

## Stock Selection Parameters

MIN_PRICE = 1.0                         # Minimum stock price (avoid penny stocks)
MIN_VOLUME_PERCENTILE = 10              # Only analyze liquid stocks (optional)

## Processing Parameters

BATCH_SIZE = 50                         # Stocks to process before logging
PARALLEL_PROCESSING = False             # Enable multiprocessing (future)
NUM_WORKERS = 4                         # Parallel workers if enabled

## Output Parameters

SAVE_INDIVIDUAL_PLOTS = True            # Save plots for each stock
SAVE_SUMMARY_PLOTS = True               # Save overall summary plots
SAVE_DETAILED_REPORT = True             # Save text report

OUTPUT_CSV_FILENAME = 'anomaly_validation_results.csv'
OUTPUT_REPORT_FILENAME = 'anomaly_validation_report.txt'
OUTPUT_PLOTS_FOLDER = 'plots'
OUTPUT_RESULTS_FOLDER = 'results'
