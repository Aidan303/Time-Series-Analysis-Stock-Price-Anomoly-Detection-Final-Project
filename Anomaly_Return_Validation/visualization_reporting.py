"""
Visualization and Reporting Module
Creates plots and comprehensive reports
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def plot_anomaly_returns_distribution(anomaly_returns, normal_returns, 
                                     stock_symbol, forward_days, output_path=None):
    """
    Plot distribution of anomaly vs normal returns
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Histogram
    ax = axes[0]
    ax.hist(normal_returns, bins=30, alpha=0.6, label='Normal days', color='blue', edgecolor='black')
    ax.hist(anomaly_returns, bins=30, alpha=0.6, label='Anomaly days', color='red', edgecolor='black')
    ax.axvline(np.mean(normal_returns), color='blue', linestyle='--', linewidth=2, label='Normal mean')
    ax.axvline(np.mean(anomaly_returns), color='red', linestyle='--', linewidth=2, label='Anomaly mean')
    ax.set_xlabel('Return (%)')
    ax.set_ylabel('Frequency')
    ax.set_title(f'{stock_symbol}: {forward_days}-day Forward Return Distribution')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Box plot
    ax = axes[1]
    data_to_plot = [normal_returns, anomaly_returns]
    bp = ax.boxplot(data_to_plot, labels=['Normal', 'Anomaly'], patch_artist=True)
    bp['boxes'][0].set_facecolor('lightblue')
    bp['boxes'][1].set_facecolor('lightcoral')
    ax.set_ylabel('Return (%)')
    ax.set_title(f'{stock_symbol}: {forward_days}-day Return Comparison')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
    else:
        plt.show()
    
    return fig


def plot_time_series_with_anomalies(prices, anomaly_dates, stock_symbol, output_path=None):
    """
    Plot price time series with anomalies highlighted
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    
    ax.plot(prices.index, prices.values, label='Price', color='black', linewidth=1.5)
    
    if anomaly_dates:
        anomaly_prices = prices.loc[prices.index.isin(anomaly_dates)]
        ax.scatter(anomaly_prices.index, anomaly_prices.values, 
                  color='red', s=100, marker='o', label='Anomaly', zorder=5, alpha=0.7)
    
    ax.set_xlabel('Date')
    ax.set_ylabel('Price ($)')
    ax.set_title(f'{stock_symbol}: Price Time Series with Detected Anomalies')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
    else:
        plt.show()
    
    return fig


def plot_summary_statistics(results_df, output_path=None):
    """
    Plot summary statistics across all stocks
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Plot 1: Distribution of effect sizes (5-day)
    ax = axes[0, 0]
    effect_sizes = results_df['forward_5d_cohens_d'].dropna()
    ax.hist(effect_sizes, bins=30, color='steelblue', edgecolor='black', alpha=0.7)
    ax.axvline(0, color='red', linestyle='--', linewidth=2)
    ax.set_xlabel("Cohen's d (Effect Size)")
    ax.set_ylabel('Number of Stocks')
    ax.set_title('Distribution of Effect Sizes (5-day forward)')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Plot 2: P-value distribution
    ax = axes[0, 1]
    pvalues = results_df['forward_5d_pvalue'].dropna()
    sig_count = sum(pvalues < 0.05)
    ax.hist(pvalues, bins=30, color='coral', edgecolor='black', alpha=0.7)
    ax.axvline(0.05, color='red', linestyle='--', linewidth=2, label='p=0.05')
    ax.set_xlabel('P-value')
    ax.set_ylabel('Number of Stocks')
    ax.set_title(f'P-value Distribution (5-day) - {sig_count} significant at p<0.05')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    # Plot 3: Return difference by category
    ax = axes[1, 0]
    categories = results_df['forward_5d_category'].value_counts()
    colors = ['green' if cat == 'Up-bias' else 'red' if cat == 'Down-bias' else 'gray' 
              for cat in categories.index]
    ax.bar(categories.index, categories.values, color=colors, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Number of Stocks')
    ax.set_title('Anomaly Categories (5-day forward)')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Plot 4: Return difference across horizons
    ax = axes[1, 1]
    horizons = [5, 10, 20]
    means = []
    stds = []
    for h in horizons:
        col = f'forward_{h}d_diff'
        if col in results_df.columns:
            diff = results_df[col].dropna()
            means.append(diff.mean())
            stds.append(diff.std())
    
    ax.bar([str(h) for h in horizons], means, yerr=stds, capsize=10, 
           color='teal', alpha=0.7, edgecolor='black')
    ax.axhline(0, color='red', linestyle='--', linewidth=1)
    ax.set_xlabel('Forward Days')
    ax.set_ylabel('Avg Return Difference (%)')
    ax.set_title('Average Anomaly-Normal Return Difference')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
    else:
        plt.show()
    
    return fig


def generate_summary_report(results_df, output_path=None):
    """
    Generate text summary report
    """
    report = []
    report.append("=" * 80)
    report.append("ANOMALY RETURN VALIDATION - COMPREHENSIVE REPORT")
    report.append("=" * 80)
    report.append("")
    
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 80)
    report.append(f"Total stocks analyzed: {len(results_df)}")
    report.append(f"Date generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    # 5-day analysis
    report.append("5-DAY FORWARD RETURNS")
    report.append("-" * 80)
    sig_5d = sum(results_df['forward_5d_pvalue'] < 0.05)
    report.append(f"Stocks with significant anomaly-return relationship (p<0.05): {sig_5d}/{len(results_df)}")
    report.append(f"  Percentage: {(sig_5d/len(results_df))*100:.1f}%")
    report.append("")
    
    report.append(f"Mean return anomaly days: {results_df['forward_5d_anomaly_ret'].mean():.3f}%")
    report.append(f"Mean return normal days: {results_df['forward_5d_normal_ret'].mean():.3f}%")
    report.append(f"Average difference: {results_df['forward_5d_diff'].mean():.3f}%")
    report.append(f"Std dev of difference: {results_df['forward_5d_diff'].std():.3f}%")
    report.append("")
    
    # Category breakdown
    report.append("ANOMALY CATEGORIES (5-day):")
    for cat in ['Up-bias', 'Down-bias', 'Neutral']:
        cat_count = sum(results_df['forward_5d_category'] == cat)
        report.append(f"  {cat}: {cat_count} stocks")
    report.append("")
    
    # 10-day analysis
    report.append("10-DAY FORWARD RETURNS")
    report.append("-" * 80)
    sig_10d = sum(results_df['forward_10d_pvalue'] < 0.05)
    report.append(f"Stocks with significant relationship (p<0.05): {sig_10d}/{len(results_df)}")
    report.append(f"Mean return difference: {results_df['forward_10d_diff'].mean():.3f}%")
    report.append("")
    
    # 20-day analysis
    report.append("20-DAY FORWARD RETURNS")
    report.append("-" * 80)
    sig_20d = sum(results_df['forward_20d_pvalue'] < 0.05)
    report.append(f"Stocks with significant relationship (p<0.05): {sig_20d}/{len(results_df)}")
    report.append(f"Mean return difference: {results_df['forward_20d_diff'].mean():.3f}%")
    report.append("")
    
    # Top performers
    report.append("TOP 10 STOCKS: STRONGEST ANOMALY-RETURN SIGNAL (5-day)")
    report.append("-" * 80)
    top_stocks = results_df.nlargest(10, 'forward_5d_cohens_d')
    for idx, row in top_stocks.iterrows():
        report.append(f"{row['stock']:6s}: "
                     f"Effect={row['forward_5d_cohens_d']:6.3f}, "
                     f"Diff={row['forward_5d_diff']:6.2f}%, "
                     f"P={row['forward_5d_pvalue']:.4f} "
                     f"({row['forward_5d_category']})")
    report.append("")
    
    # Key findings
    report.append("KEY FINDINGS")
    report.append("-" * 80)
    
    # Overall question
    pct_sig = (sig_5d / len(results_df)) * 100
    if pct_sig > 10:
        report.append(f"✓ YES: Anomalies appear to predict returns in {pct_sig:.1f}% of stocks")
    else:
        report.append(f"✗ WEAK: Anomalies predict returns in only {pct_sig:.1f}% of stocks")
    
    # Magnitude
    avg_diff = results_df['forward_5d_diff'].mean()
    if abs(avg_diff) > 0.1:
        direction = "positive" if avg_diff > 0 else "negative"
        report.append(f"✓ SIGNIFICANT: Average {direction} return difference of {avg_diff:.3f}%")
    else:
        report.append(f"✗ SMALL: Average return difference of {avg_diff:.3f}% (economically insignificant)")
    
    # Consistency
    if sig_5d > sig_10d > sig_20d:
        report.append("✓ CONSISTENT: Signal strength decreases with time (expected)")
    else:
        report.append("⚠ INCONSISTENT: Signal pattern across time horizons is unusual")
    
    report.append("")
    report.append("=" * 80)
    
    report_text = "\n".join(report)
    
    if output_path:
        with open(output_path, 'w') as f:
            f.write(report_text)
    
    return report_text


if __name__ == "__main__":
    # Test
    print("Visualization and reporting module loaded")
    print("Use in validate_anomalies_multi.py or directly import functions")
