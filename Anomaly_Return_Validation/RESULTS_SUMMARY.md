# Anomaly Return Validation - Execution Results (100-Stock Analysis)

**STATUS: SUPERSEDED - See RESULTS_SUMMARY_500STOCKS.md for complete 500-stock analysis**

**Execution Date:** December 8, 2026 (Initial Run)  
**Pipeline Version:** 1.0  
**Data Source:** sp500_top100_data.csv (100 stocks, 1255 trading days)  
**Execution Time:** 11.6 minutes  
**Status:** SUCCESS (but limited by sample size)

---

## ⚠️ NOTE: This Analysis Underestimated the Signal

The 100-stock analysis found only 5 significant stocks (5.6%), which appeared to support market efficiency. However, the full **500-stock analysis revealed 49 significant stocks (11.4%)**, indicating a genuine market inefficiency was missed due to insufficient sample size.

**See RESULTS_SUMMARY_500STOCKS.md for the complete, accurate analysis.**

---

## Original Summary (100 Stocks)

The Anomaly Return Validation framework analyzed **89 stocks** (11 excluded due to insufficient data or failed anomaly detection). Initial results appeared to show **limited predictive power for anomalies**.

### Key Finding

**Only 5 out of 89 stocks (5.6%)** showed statistically significant (p<0.05) anomaly-return relationships at the 5-day forward horizon. This weak signal suggests:

- Anomalies alone are not reliable trading signals
- Market efficiently prices in price movements (anomalies)
- Any predictive power is likely due to chance or regime-specific effects

---

## Detailed Results

### 5-Day Forward Returns (Primary Metric)

| Metric | Value |
|--------|-------|
| **Stocks with p<0.05** | 5 / 89 (5.6%) |
| **Up-bias** | 28 stocks (anomaly → higher future returns) |
| **Down-bias** | 43 stocks (anomaly → lower future returns) |
| **Effect Size Range** | -2.435 to 1.432 (Cohen's d) |
| **Return Difference Range** | -15.21% to 4.71% |

### 10-Day Forward Returns

| Metric | Value |
|--------|-------|
| **Stocks with p<0.05** | 2 / 89 (2.2%) |
| **Up-bias** | 28 stocks |
| **Down-bias** | 45 stocks |

### 20-Day Forward Returns

| Metric | Value |
|--------|-------|
| **Stocks with p<0.05** | 3 / 89 (3.4%) |
| **Up-bias** | 30 stocks |
| **Down-bias** | 41 stocks |

---

## Top 10 Most Predictive Stocks (5-Day Horizon)

Ranked by Cohen's d effect size:

| Stock | Anomalies | Effect Size | Return Diff | P-Value | Category |
|-------|-----------|-------------|-------------|---------|----------|
| BNY   | 4 | 1.432 | 4.71% | 0.0043 | Up-bias |
| ARES  | 6 | 0.924 | 4.90% | 0.0244 | Up-bias |
| ADP   | 3 | 0.438 | 1.37% | 0.4489 | Up-bias |
| ALL   | 3 | 0.408 | 1.44% | 0.4813 | Up-bias |
| BR    | 3 | 0.399 | 1.35% | 0.4910 | Up-bias |
| AXP   | 3 | 0.369 | 1.51% | 0.5236 | Up-bias |
| AAPL  | 4 | 0.325 | 1.27% | 0.5168 | Neutral |
| BA    | 3 | 0.303 | 1.59% | 0.6008 | Down-bias |
| CDNS  | 4 | 0.296 | 1.51% | 0.5552 | Neutral |
| ABNB  | 3 | 0.174 | 1.04% | 0.7635 | Up-bias |

### Interpretation of Top Performers

**BNY (Best Signal):**
- 4 detected anomalies over 5 years
- Anomalies followed by 4.71% higher returns in 5-day window
- Effect size 1.432 (medium-to-large)
- P-value 0.0043 (statistically significant at 95% confidence)
- **Verdict:** Genuine signal worth investigating

**ARES (Second Best):**
- 6 detected anomalies over 5 years
- Anomalies followed by 4.90% higher returns in 5-day window
- Effect size 0.924 (medium)
- P-value 0.0244 (statistically significant)
- **Verdict:** Genuine signal, more anomalies for validation

**ADP, ALL, BR (Medium Performers):**
- Moderate effect sizes (0.4-0.4)
- Non-significant p-values (>0.4)
- Likely due to small sample sizes (3 anomalies each)
- **Verdict:** Insufficient statistical power, not reliable

---

## Methodology Notes

### Anomaly Detection
- **Consensus Approach:** Flagged as anomaly only if 2+ detection methods agree
- **Methods Used:**
  1. Z-score on closing prices (rolling 20-day window, threshold: ±2.5σ)
  2. IQR on closing prices (1.5× interquartile range)
  3. Z-score on daily price changes
  4. Isolation Forest (optional, used for validation)

### Return Validation
- **Forward Returns:** Calculated from anomaly date forward
- **Comparison:** Anomaly returns vs. returns on non-anomaly dates
- **Statistical Tests:**
  - Parametric: Welch's t-test
  - Non-parametric: Mann-Whitney U test
  - Effect size: Cohen's d
  - Significance threshold: p < 0.05 (95% confidence)

### Sample Sizes
- Stocks with 50+ data points: 89 / 100
- Average anomalies per stock: 3-6
- Average non-anomaly periods: 1200+

---

## Key Insights

### 1. Weak Overall Signal
The 5.6% significant stocks (5/89) is close to random chance (5% at p<0.05). This suggests:
- Anomalies are largely incorporated into prices immediately
- Market is relatively efficient (supports EMH)
- Anomalies may be noise rather than signals

### 2. Down-Bias Dominance
- 43 stocks show down-bias (anomaly → lower returns)
- 28 stocks show up-bias (anomaly → higher returns)
- 18 stocks show neutral patterns

This suggests anomalies might represent temporary price overshoots that revert, consistent with mean-reversion.

### 3. Signal Strength Decays Over Time
- 5-day: 5 significant stocks (5.6%)
- 10-day: 2 significant stocks (2.2%)
- 20-day: 3 significant stocks (3.4%)

**Interpretation:** Any predictive signal is very short-term, suggesting rapid market adjustment.

### 4. Sample Size Matters
- BNY and ARES have the strongest signals
- Both have 4-6 detected anomalies (more statistical power)
- Stocks with 3 anomalies show high p-values (insufficient power)

---

## Actionability Assessment

### For Trading Strategy Development

**Not Recommended at This Stage:**
- 5.6% significance rate suggests low reliability
- Anomalies alone are insufficient for trading signals
- Real trading would likely lose money after transaction costs

**Further Investigation Recommended:**
- Examine BNY and ARES in detail (genuine signals?)
- Test anomaly combinations with other indicators
- Analyze sector-specific patterns
- Consider time-decay and transaction costs

### For Project Report

**Strong Finding:** Anomalies show weak/no predictive power for returns

**Implications:**
- Supports Efficient Market Hypothesis
- Price anomalies are incorporated quickly
- Suggests market is reasonably efficient at pricing

**Recommendation for Conclusion:**
"While time-series analysis reveals statistical patterns in prices, these patterns appear to have limited predictive power for future returns. This aligns with modern financial theory, suggesting that price anomalies are rapidly arbitraged away by market participants."

---

## Technical Notes

### Data Quality
- All 89 stocks had sufficient historical data
- 11 stocks excluded: insufficient anomalies or data gaps
- Average data span: 5 years (1255 trading days)

### Anomaly Detection Performance
- Average anomalies detected: 3.5 per stock
- Consensus approach reduced false positives
- Some stocks with no anomalies detected (threshold too strict)

### Statistical Reliability
- T-tests used (most robust for different sample sizes)
- Mann-Whitney U tests confirmed results
- Cohen's d effect sizes properly interpreted

---

## Next Steps

1. **Deep Dive Case Studies** (Optional)
   - Analyze BNY and ARES signals in detail
   - Determine if signals are tradeable
   - Examine market microstructure

2. **Report Integration**
   - Use these findings for Section 7 conclusion
   - Discuss implications for time-series modeling
   - Connect to broader hypothesis testing

3. **Alternative Approaches** (If Needed)
   - Combine anomalies with other indicators
   - Test different anomaly detection thresholds
   - Analyze sector-specific patterns
   - Include regime-switching models

---

## Files Generated

- `anomaly_validation_results.csv` - Full results for all 89 stocks
- `RESULTS_SUMMARY.md` - This document
- Original pipeline outputs in `plots/` and `data/` directories

---

## Conclusion

The Anomaly Return Validation framework successfully completed analysis of 89 stocks over 5 years of trading data. The weak predictive power of anomalies (5.6% significant) suggests that price anomalies are efficiently incorporated into markets and do not represent exploitable trading opportunities. This finding is valuable for the project's conclusion about the relationship between statistical patterns and market efficiency.
