"""
Return Validation Module
Tests if anomalies predict future returns
"""

import numpy as np
import pandas as pd
from scipy import stats
from datetime import timedelta


def calculate_forward_returns(prices, forward_days=5):
    """
    Calculate forward returns for each date
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    forward_days : int
        Number of trading days to project forward
    
    Returns:
    --------
    forward_returns : pd.Series
        Forward returns for each date (% change)
    """
    forward_prices = prices.shift(-forward_days)
    forward_returns = ((forward_prices - prices) / prices) * 100
    return forward_returns


def filter_anomaly_returns(prices, anomaly_dates, forward_days=5, min_lookforward=0):
    """
    Extract returns that follow anomaly dates
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    anomaly_dates : list
        Dates where anomalies detected
    forward_days : int
        Days to look ahead for return
    min_lookforward : int
        Minimum trading days after anomaly to allow (default 0)
    
    Returns:
    --------
    anomaly_returns : list
        Returns following anomalies
    valid_anomaly_dates : list
        Anomaly dates with valid forward returns
    """
    forward_returns = calculate_forward_returns(prices, forward_days)
    
    anomaly_returns = []
    valid_anomaly_dates = []
    
    for anom_date in anomaly_dates:
        # Find position of anomaly date
        if anom_date not in prices.index:
            continue
        
        # Get forward return
        try:
            ret = forward_returns.loc[anom_date]
            if pd.notna(ret):
                anomaly_returns.append(ret)
                valid_anomaly_dates.append(anom_date)
        except:
            continue
    
    return anomaly_returns, valid_anomaly_dates


def filter_normal_returns(prices, anomaly_dates, forward_days=5):
    """
    Extract returns that follow normal (non-anomaly) dates
    
    Parameters:
    -----------
    prices : pd.Series
        Price time series
    anomaly_dates : list
        Dates where anomalies detected
    forward_days : int
        Days to look ahead for return
    
    Returns:
    --------
    normal_returns : list
        Returns following normal dates
    valid_normal_dates : list
        Normal dates with valid forward returns
    """
    forward_returns = calculate_forward_returns(prices, forward_days)
    anomaly_set = set(anomaly_dates)
    
    normal_returns = []
    valid_normal_dates = []
    
    for date in prices.index:
        if date in anomaly_set:
            continue
        
        try:
            ret = forward_returns.loc[date]
            if pd.notna(ret):
                normal_returns.append(ret)
                valid_normal_dates.append(date)
        except:
            continue
    
    return normal_returns, valid_normal_dates


def compare_return_distributions(anomaly_returns, normal_returns):
    """
    Statistical comparison of anomaly vs normal returns
    
    Parameters:
    -----------
    anomaly_returns : list
        Returns following anomalies
    normal_returns : list
        Returns following normal dates
    
    Returns:
    --------
    results : dict
        Statistical test results
    """
    if len(anomaly_returns) < 3 or len(normal_returns) < 3:
        return {
            'anomaly_mean': np.nan,
            'normal_mean': np.nan,
            'difference': np.nan,
            't_stat': np.nan,
            'p_value': np.nan,
            'significant': False,
            'effect_size': np.nan,
            'anomaly_count': len(anomaly_returns),
            'normal_count': len(normal_returns),
            'error': 'Insufficient data'
        }
    
    # Calculate statistics
    anom_mean = np.mean(anomaly_returns)
    norm_mean = np.mean(normal_returns)
    anom_std = np.std(anomaly_returns)
    norm_std = np.std(normal_returns)
    
    # T-test
    t_stat, p_value = stats.ttest_ind(anomaly_returns, normal_returns)
    
    # Cohen's d (effect size)
    pooled_std = np.sqrt(((len(anomaly_returns)-1)*anom_std**2 + 
                           (len(normal_returns)-1)*norm_std**2) / 
                          (len(anomaly_returns) + len(normal_returns) - 2))
    cohens_d = (anom_mean - norm_mean) / pooled_std if pooled_std > 0 else 0
    
    # Mann-Whitney U test (non-parametric alternative)
    u_stat, p_value_mw = stats.mannwhitneyu(anomaly_returns, normal_returns)
    
    return {
        'anomaly_mean': anom_mean,
        'normal_mean': norm_mean,
        'anomaly_std': anom_std,
        'normal_std': norm_std,
        'difference': anom_mean - norm_mean,
        't_stat': t_stat,
        'p_value': p_value,
        'p_value_mw': p_value_mw,
        'significant': p_value < 0.05,
        'effect_size': cohens_d,
        'anomaly_count': len(anomaly_returns),
        'normal_count': len(normal_returns),
        'error': None
    }


def categorize_anomaly_impact(anomaly_returns, normal_returns):
    """
    Categorize anomalies as predictors of up/down/neutral returns
    
    Parameters:
    -----------
    anomaly_returns : list
        Returns following anomalies
    normal_returns : list
        Returns following normal dates
    
    Returns:
    --------
    impact : dict
        Categorization of anomaly impact
    """
    if len(anomaly_returns) == 0:
        return {'category': 'No data', 'details': {}}
    
    anom_mean = np.mean(anomaly_returns)
    norm_mean = np.mean(normal_returns) if normal_returns else 0
    
    up_count = sum(1 for r in anomaly_returns if r > 0)
    down_count = sum(1 for r in anomaly_returns if r < 0)
    
    up_pct = (up_count / len(anomaly_returns)) * 100 if len(anomaly_returns) > 0 else 0
    down_pct = (down_count / len(anomaly_returns)) * 100 if len(anomaly_returns) > 0 else 0
    
    return {
        'anomaly_mean_return': anom_mean,
        'normal_mean_return': norm_mean,
        'up_count': up_count,
        'down_count': down_count,
        'up_pct': up_pct,
        'down_pct': down_pct,
        'category': 'Up-bias' if up_pct > 60 else ('Down-bias' if down_pct > 60 else 'Neutral'),
        'predictable_direction': up_pct > 65 or down_pct > 65
    }


def validate_anomaly_returns(stock_symbol, prices, anomaly_dates, 
                            forward_days_list=[5, 10, 20], verbose=True):
    """
    Complete validation pipeline for one stock
    
    Parameters:
    -----------
    stock_symbol : str
        Stock ticker
    prices : pd.Series
        Price time series
    anomaly_dates : list
        Anomaly dates detected
    forward_days_list : list
        Multiple forward horizons to test
    verbose : bool
        Print results
    
    Returns:
    --------
    results : dict
        Validation results for all horizons
    """
    results = {
        'stock': stock_symbol,
        'total_dates': len(prices),
        'total_anomalies': len(anomaly_dates),
        'anomaly_pct': (len(anomaly_dates) / len(prices)) * 100,
        'by_horizon': {}
    }
    
    for forward_days in forward_days_list:
        # Get returns
        anom_ret, valid_anom_dates = filter_anomaly_returns(
            prices, anomaly_dates, forward_days=forward_days
        )
        norm_ret, valid_norm_dates = filter_normal_returns(
            prices, anomaly_dates, forward_days=forward_days
        )
        
        # Compare
        comparison = compare_return_distributions(anom_ret, norm_ret)
        
        # Categorize
        impact = categorize_anomaly_impact(anom_ret, norm_ret)
        
        results['by_horizon'][forward_days] = {
            'comparison': comparison,
            'impact': impact,
            'anomaly_returns': anom_ret,
            'normal_returns': norm_ret
        }
        
        if verbose:
            print(f"\n{stock_symbol} - Forward {forward_days} days:")
            print(f"  Anomalies: {len(anom_ret)}, Normal: {len(norm_ret)}")
            print(f"  Anomaly return: {comparison['anomaly_mean']:.2f}%")
            print(f"  Normal return: {comparison['normal_mean']:.2f}%")
            print(f"  Difference: {comparison['difference']:.2f}%")
            print(f"  P-value: {comparison['p_value']:.4f} {'***' if comparison['significant'] else ''}")
            print(f"  Effect size (Cohen's d): {comparison['effect_size']:.3f}")
            print(f"  Category: {impact['category']}")
    
    return results


if __name__ == "__main__":
    # Test with sample data
    dates = pd.date_range('2023-01-01', periods=252, freq='D')
    prices = pd.Series(
        100 + np.cumsum(np.random.randn(252) * 2),
        index=dates
    )
    
    # Create fake anomalies
    anomaly_dates = dates[::20].tolist()
    
    print("Testing return validation...")
    results = validate_anomaly_returns("TEST", prices, anomaly_dates, forward_days_list=[5, 10, 20])
    print("\nTest complete!")
