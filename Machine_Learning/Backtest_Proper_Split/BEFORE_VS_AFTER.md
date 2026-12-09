# Before vs After: The Data Leakage Problem

## The Issue

Previous "backtest" results were completely misleading because they used data the models had already seen during training.

---

## BEFORE: Flawed Methodology (What We Fixed)

### Setup (The Problem)
- Models trained on early data
- **Models also evaluated on overlapping evaluation/validation data**
- Backtest used same data as training (data leakage)
- Results: Models "predict" data they already saw

### Results (Unrealistic)
| Metric | Value |
|--------|-------|
| Correlation | 95%+ |
| Annual Return | 100%+ |
| Sharpe Ratio | 5-20 |
| Conclusion | Models are amazing! Deploy immediately! |

### Why It Was Wrong
```
Training Data: Jan-Aug 2026
Eval Data:     Sep-Nov 2026 (models tested here)
Backtest Data: Sep-Nov 2026 (SAME AS EVAL!)
                        ^
                   Data Leakage!
```

The models couldn't be "wrong" - they were predicting data they'd seen.

---

## AFTER: Proper Methodology (What We Implemented)

### Setup (The Solution)
- **Clear temporal split with NO overlap**
- Training: 2025-11-18 to 2026-06-20 (61.3%)
- Validation: 2026-06-20 to 2026-08-30 (19.2%)  
- **Test: 2026-08-30 to 2026-11-10 (19.6%) - NEVER SEEN**
- Backtest uses ONLY test data
- Zero data leakage

### Results (Realistic)
| Metric | RF Anomaly | SVM Anomaly | Benchmark |
|--------|-----------|-----------|-----------|
| R² Score | -0.2349 | -0.0187 | — |
| Return | -16.85% | -19.58% | +16.08% |
| Sharpe Ratio | -5.76 | -9.85 | 4.28 |
| Max Drawdown | -25.91% | -20.39% | -9.81% |
| Conclusion | Models fail miserably | Models fail even worse | Baseline wins |

### Why This Is Right
```
Training Data: Nov 2025 - Jun 2026 (models trained HERE only)
Validation:    Jun 2026 - Aug 2026 (for tuning)
Test Data:     Aug 2026 - Nov 2026 (COMPLETELY NEW)
                        ^
                  No data leakage!
```

Models must predict unseen future data - this is what real trading requires.

---

## The Reality Check

### What Changed?
Only the methodology - the actual models are identical.

### Why Results Flipped?
When tested on unseen data:
- Patterns learned in training don't generalize
- Models were overfit to training conditions
- Market changed between training and test periods
- Real trading would have been a disaster

### The Critical Lesson
**High backtest performance on seen data = meaningless**

A model that gets 95% accuracy on its own training data tells you nothing about future performance. Real value is measured on completely unseen, out-of-sample data.

---

## Example: Why This Matters

### Scenario A (Flawed - Using Same Data)
```
1. Train model on stock returns from Sep-Oct
2. "Backtest" model on Sep-Oct returns (data it saw)
3. Model predicts previous returns with 95% accuracy
4. Conclusion: "Great model! Deploy!"
5. Result in Nov: Loses 20% in real trading
```

This is what the previous backtest was doing.

### Scenario B (Proper - Using Different Data)
```
1. Train model on stock returns from Sep-Oct
2. Backtest model on NOV returns (data it never saw)
3. Model predicts Nov returns with -23% R² (worse than mean)
4. Conclusion: "Model has no predictive power"
5. Result if deployed: Would lose money
```

This is proper validation, and it caught the problem.

---

## Impact Summary

### Previous (Flawed) Recommendation
- "Models show 95%+ correlation!"
- "Deploy immediately for 100%+ returns!"
- "Risk-adjusted Sharpe of 15!"

### Current (Proper) Recommendation
- "Models have negative predictive power"
- "Do not deploy under any circumstances"
- "Requires significant redesign before trading"

### Decision Made Because of This Analysis
- **DO NOT TRADE** with current models
- Use proper backtest framework going forward
- Focus on feature engineering and model selection

---

## Key Metrics Comparison

| Aspect | Flawed | Proper | Difference |
|--------|--------|--------|-----------|
| Data Leakage | YES (fatal) | NO (fixed) | — |
| Correlation | 95%+ | R²: -0.23 | Completely different |
| Return | +100%+ | -16.85% | 117 point swing |
| Sharpe | 15+ | -5.76 | Complete reversal |
| Max Drawdown | Low | -25.91% | 20+ point worse |
| Trading Decision | DEPLOY | DO NOT USE | Opposite conclusion |

---

## Why Proper Methodology Matters

### In Research
- Flawed methods lead to false conclusions
- Publish results that don't replicate
- Build on faulty foundations

### In Trading
- Flawed backtests lose real money
- Investors lose capital on overfitted strategies
- Careers/reputations damaged

### Best Practice
- Always use hold-out test data
- Never tune on data you backtest on
- Use walk-forward validation for time series
- Understand data leakage risks

---

## Going Forward

### What We're Keeping
- Proper temporal split
- Rigorous out-of-sample testing
- Clear success criteria

### What We're Fixing
- Feature engineering (current features are weak)
- Model selection (try different algorithms)
- Strategy design (maybe prediction isn't the approach)

### The Framework Is Sound
Even though these models failed, the **validation framework is now bulletproof**. Any future models will be rigorously tested on truly unseen data.

---

**Summary:** The difference between flawed and proper backtesting is the difference between illusion and reality. We found the illusion, fixed the methodology, and revealed the truth: current models don't work. Now we can build something better.

---

*Generated: December 9, 2026*  
*Lesson: Trust the data. Question the methodology. Test rigorously.*
