"""
Anomaly Detection Module
Detects unusual price movements using statistical methods
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.seasonal import seasonal_decompose


def detect_anomalies_zscore(prices, window=20, threshold=2.5):
    """
    Detect anomalies using Z-score method on rolling windows
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    window : int
        Rolling window size for calculating mean/std
    threshold : float
        Z-score threshold (default 2.5 = 1.2% of data)
    
    Returns:
    --------
    anomaly_dates : list
        Dates where anomalies detected
    anomaly_scores : pd.Series
        Z-score for each point
    """
    rolling_mean = prices.rolling(window=window, center=True).mean()
    rolling_std = prices.rolling(window=window, center=True).std()
    
    z_scores = np.abs((prices - rolling_mean) / rolling_std)
    
    anomaly_mask = z_scores > threshold
    anomaly_dates = prices[anomaly_mask].index.tolist()
    
    return anomaly_dates, z_scores


def detect_anomalies_iqr(prices, window=20, multiplier=1.5):
    """
    Detect anomalies using Interquartile Range method
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    window : int
        Rolling window size
    multiplier : float
        IQR multiplier (default 1.5 = standard outlier threshold)
    
    Returns:
    --------
    anomaly_dates : list
        Dates where anomalies detected
    anomaly_scores : pd.Series
        Deviation from IQR bounds
    """
    rolling_q1 = prices.rolling(window=window, center=True).quantile(0.25)
    rolling_q3 = prices.rolling(window=window, center=True).quantile(0.75)
    iqr = rolling_q3 - rolling_q1
    
    lower_bound = rolling_q1 - multiplier * iqr
    upper_bound = rolling_q3 + multiplier * iqr
    
    anomaly_mask = (prices < lower_bound) | (prices > upper_bound)
    anomaly_dates = prices[anomaly_mask].index.tolist()
    
    return anomaly_dates, anomaly_mask.astype(int)


def detect_anomalies_isolation_forest(prices, contamination=0.05):
    """
    Detect anomalies using Isolation Forest (more sophisticated)
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    contamination : float
        Expected proportion of anomalies (default 0.05 = 5%)
    
    Returns:
    --------
    anomaly_dates : list
        Dates where anomalies detected
    anomaly_scores : pd.Series
        Anomaly scores (-1 for anomaly, 1 for normal)
    """
    try:
        from sklearn.ensemble import IsolationForest
        
        X = np.array(prices).reshape(-1, 1)
        iso_forest = IsolationForest(contamination=contamination, random_state=42)
        predictions = iso_forest.fit_predict(X)
        
        anomaly_mask = predictions == -1
        anomaly_dates = prices[anomaly_mask].index.tolist()
        
        return anomaly_dates, predictions
    except ImportError:
        print("sklearn not available, falling back to Z-score method")
        return detect_anomalies_zscore(prices)


def detect_anomalies_seasonal_decompose(prices, period=252):
    """
    Detect anomalies in residuals after seasonal decomposition
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    period : int
        Seasonal period (252 = trading days in year)
    
    Returns:
    --------
    anomaly_dates : list
        Dates where anomalies detected in residuals
    residuals : pd.Series
        Decomposition residuals
    """
    try:
        decomposition = seasonal_decompose(prices, model='additive', period=period)
        residuals = decomposition.resid.dropna()
        
        z_scores = np.abs(stats.zscore(residuals))
        anomaly_mask = z_scores > 2.5
        
        anomaly_dates = residuals[anomaly_mask].index.tolist()
        
        return anomaly_dates, residuals, decomposition
    except Exception as e:
        print(f"Decomposition failed: {e}")
        return [], prices, None


def get_price_changes(prices):
    """
    Calculate percentage changes in prices
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    
    Returns:
    --------
    changes : pd.Series
        Percentage change from previous day
    """
    return prices.pct_change() * 100


def detect_anomalies_on_changes(prices, threshold=2.5):
    """
    Detect anomalies on price changes (volatility spikes)
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    threshold : float
        Z-score threshold for change magnitude
    
    Returns:
    --------
    anomaly_dates : list
        Dates with unusual price movements
    changes : pd.Series
        Price changes
    """
    changes = get_price_changes(prices).dropna()
    
    z_scores = np.abs(stats.zscore(changes))
    anomaly_mask = z_scores > threshold
    
    anomaly_dates = changes[anomaly_mask].index.tolist()
    
    return anomaly_dates, changes


def combine_anomaly_methods(prices, z_threshold=2.5, iqr_mult=1.5, iso_contamination=0.05):
    """
    Combine multiple anomaly detection methods
    Uses consensus: dates flagged by 2+ methods count as anomalies
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    z_threshold : float
        Z-score threshold
    iqr_mult : float
        IQR multiplier
    iso_contamination : float
        Isolation forest contamination
    
    Returns:
    --------
    consensus_anomalies : list
        Anomaly dates flagged by 2+ methods
    all_anomalies : dict
        Anomalies by method
    """
    # Method 1: Z-score on prices
    anom1, _ = detect_anomalies_zscore(prices, threshold=z_threshold)
    
    # Method 2: IQR on prices
    anom2, _ = detect_anomalies_iqr(prices, multiplier=iqr_mult)
    
    # Method 3: Z-score on price changes
    anom3, _ = detect_anomalies_on_changes(prices, threshold=z_threshold)
    
    # Combine: consensus = flagged by 2+ methods
    all_anomalies_set = {}
    all_anomalies_set['zscore'] = set(anom1)
    all_anomalies_set['iqr'] = set(anom2)
    all_anomalies_set['changes'] = set(anom3)
    
    consensus = list(
        set(anom1) & set(anom2) |  # Both zscore and IQR, OR
        set(anom1) & set(anom3) |  # zscore and changes, OR
        set(anom2) & set(anom3)    # IQR and changes
    )
    
    return sorted(consensus), all_anomalies_set


if __name__ == "__main__":
    # Test with sample data
    dates = pd.date_range('2023-01-01', periods=252, freq='D')
    prices = pd.Series(
        100 + np.cumsum(np.random.randn(252) * 2),
        index=dates
    )
    
    print("Testing anomaly detection methods...")
    
    # Z-score
    anom_z, scores_z = detect_anomalies_zscore(prices)
    print(f"Z-score method: {len(anom_z)} anomalies detected")
    
    # IQR
    anom_iqr, scores_iqr = detect_anomalies_iqr(prices)
    print(f"IQR method: {len(anom_iqr)} anomalies detected")
    
    # Changes
    anom_chg, changes = detect_anomalies_on_changes(prices)
    print(f"Price changes method: {len(anom_chg)} anomalies detected")
    
    # Consensus
    consensus, all_anom = combine_anomaly_methods(prices)
    print(f"Consensus (2+ methods): {len(consensus)} anomalies detected")
