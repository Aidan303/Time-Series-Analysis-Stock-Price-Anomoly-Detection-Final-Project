import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# File paths - construct paths relative to script location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ML_DIR = os.path.dirname(SCRIPT_DIR)                          # Machine_Learning
FEATURE_FILE = os.path.join(ML_DIR, "Feature_Engineering", "Feature_Matrix.parquet")
FORECAST_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "Data_Preparation", "Consolidated_Predictions.parquet")
RAW_DATA_FILE = os.path.join(os.path.dirname(ML_DIR), "Sample YFinance Test", "sp500_top500_data.csv")
SVM_FILE = os.path.join(ML_DIR, "SVM Model", "SVM_Predictions.csv")
RF_FILE = os.path.join(ML_DIR, "Random Forest Model", "RF_Predictions.csv")
EVAL_SET_FILE = os.path.join(ML_DIR, "Model_Comparison", "Evaluation_Set.csv")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "Trading_Results.csv")
EQUITY_FILE = os.path.join(SCRIPT_DIR, "Equity_Curves.csv")
PLOT_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "docs", "trading_equity.png")

PRICE_TYPE = "Close"
TS_MODELS = ["SARIMA", "AR", "Holt-Winters", "Prophet"]
FWD_HORIZON = 5
PREDICTION_THRESHOLD = 0.0   # Go long when predicted 5-day return > 0
HOLDING_DAYS = 5             # Position held for the prediction horizon
TRANSACTION_COST = 0.001     # 10 bps charged on every unit of weight change
TRADING_DAYS_PER_YEAR = 252
INITIAL_EQUITY = 1.0


def load_signals():
    """
    Load TEST-period ML predictions only and build signal flags.
    Only test-period signals are used so that pre-test predictions
    (produced by models retrained on train+validation) cannot
    initialize test positions - the backtest starts in cash.
    """
    svm = pd.read_csv(SVM_FILE)
    svm["Date"] = pd.to_datetime(svm["Date"])
    svm = svm.rename(columns={
        "y_pred_baseline": "SVM_no_anomaly",
        "y_pred_anomaly": "SVM_with_anomaly"})
    rf = pd.read_csv(RF_FILE)
    rf["Date"] = pd.to_datetime(rf["Date"])
    rf = rf.rename(columns={
        "y_pred_baseline": "RF_no_anomaly",
        "y_pred_anomaly": "RF_with_anomaly"})

    ml = svm.merge(rf, on=["Stock", "Date", "Split"], how="inner")
    ml = ml[ml["Split"] == "test"].copy()

    signals = ml[["Stock", "Date"]].copy()
    for col in ["SVM_no_anomaly", "SVM_with_anomaly", "RF_no_anomaly", "RF_with_anomaly"]:
        signals[col] = (ml[col] > PREDICTION_THRESHOLD).astype(int)

    return signals


def add_ts_signals(signals, matrix):
    """
    Add time-series model signals for TEST dates only:
    implied 5-day return forecast > 0. Same fixed-origin forecasts
    used in model comparison.
    """
    fc = pd.read_parquet(FORECAST_FILE)
    fc = fc[fc["Price_Type"] == PRICE_TYPE]
    pred_pivot = fc.pivot_table(index=["Stock", "Date"], columns="Model",
                                values="Predicted", aggfunc="first")[TS_MODELS]
    pred_pivot = pred_pivot.sort_index()

    test_stocks = signals["Stock"].unique()
    test_dates = set(signals["Date"].unique())
    frames = []
    for stock in test_stocks:
        if stock not in pred_pivot.index.get_level_values("Stock"):
            continue
        g = pred_pivot.loc[stock].sort_index()
        g = g[g.index.isin(test_dates)]
        if len(g) == 0:
            continue
        # Actual close at signal date from the feature matrix
        close_map = (matrix[matrix["Stock"] == stock]
                     .set_index("Date")["close_price"])
        actual = close_map.reindex(g.index)
        # Forecast price 5 trading days ahead on this stock's calendar
        full_g = pred_pivot.loc[stock].sort_index()
        future = full_g.shift(-FWD_HORIZON).reindex(g.index)
        stock_out = pd.DataFrame({"Stock": stock, "Date": g.index})
        for m in TS_MODELS:
            ts_ret = ((future[m] / actual - 1) * 100).values
            stock_out[f"TS_{m}"] = (ts_ret > PREDICTION_THRESHOLD).astype(int)
        frames.append(stock_out)

    ts_signals = pd.concat(frames, ignore_index=True)
    return signals.merge(ts_signals, on=["Stock", "Date"], how="outer")


def load_open_prices():
    """
    Load Open prices for all stocks from the raw OHLCV CSV.
    Used for open-to-open returns and next-open execution.
    """
    df = pd.read_csv(RAW_DATA_FILE, index_col=0, low_memory=False)
    data_rows = df.iloc[2:]  # Skip 'Price' and 'Date' label rows
    dates = pd.to_datetime(data_rows.index)

    stocks = sorted({c.split(".")[0] for c in df.columns})
    records = []
    for stock in stocks:
        s = pd.DataFrame({
            "Date": dates,
            "Open": pd.to_numeric(data_rows[stock], errors="coerce"),
        }).dropna(subset=["Open"])
        s["Stock"] = stock
        records.append(s)

    return pd.concat(records, ignore_index=True)


def build_position_panel(signals, opens, eligible_stocks):
    """
    Build per-stock daily panel on each stock's own trading calendar:
    open-to-open forward returns and holding flags per predictor.

    Holding rule: a signal at the close of day s opens a position at the
    NEXT trading day's open and is held for HOLDING_DAYS trading days.
    A stock is therefore held during the open period of day d if it
    signaled on any of the HOLDING_DAYS trading days before d.
    """
    opens = opens[opens["Stock"].isin(eligible_stocks)].copy()
    opens = opens.sort_values(["Stock", "Date"]).reset_index(drop=True)

    # Open-to-open return: buy at today's open, mark at next open
    opens["oo_ret"] = opens.groupby("Stock")["Open"].shift(-1) / opens["Open"] - 1

    signal_cols = [c for c in signals.columns if c not in ["Stock", "Date"]]
    for col in signal_cols:
        opens[col] = 0

    # Place signal flags on the stock's own trading calendar
    sig_map = signals.set_index(["Stock", "Date"])
    for col in signal_cols:
        flagged = sig_map[col][sig_map[col] == 1].reset_index()
        flagged = flagged[flagged["Stock"].isin(eligible_stocks)]
        key_index = pd.MultiIndex.from_frame(
            opens[["Stock", "Date"]])
        pos_in_panel = key_index.get_indexer(
            pd.MultiIndex.from_frame(flagged[["Stock", "Date"]]))
        valid = pos_in_panel >= 0
        opens.loc[opens.index[pos_in_panel[valid]], col] = 1

    # Held flag: any signal in the previous HOLDING_DAYS trading days
    for col in signal_cols:
        opens[f"held_{col}"] = (opens.groupby("Stock")[col]
                                .transform(lambda s: s.shift(1)
                                           .rolling(HOLDING_DAYS,
                                                    min_periods=1).max())
                                .fillna(0))

    return opens


def backtest(panel, predictor_col, test_dates):
    """
    Backtest one predictor over the test dates.

    - Equal-weight portfolio across stocks held at each day's open.
    - Daily return = weighted mean of open-to-open stock returns.
    - Turnover cost = TRANSACTION_COST per unit of absolute weight change
      (both entries and exits are charged; initial entry included).
    - Starts in cash: no positions exist before the first test signal.
    """
    held_col = f"held_{predictor_col}"
    px = panel[panel["Date"].isin(test_dates)].copy()

    # Equal-weight portfolio gross return per day. Stocks with a missing
    # open-to-open return (e.g., final calendar date) are excluded; a day
    # with no valid held returns becomes NaN and is dropped below.
    def day_return(g):
        if g[held_col].sum() == 0:
            return pd.Series({"gross_ret": 0.0, "n_held": 0})  # fully in cash
        valid = g[(g[held_col] > 0) & g["oo_ret"].notna()]
        if len(valid) == 0:
            return pd.Series({"gross_ret": np.nan, "n_held": g[held_col].sum()})
        return pd.Series({"gross_ret": valid["oo_ret"].mean(),
                          "n_held": g[held_col].sum()})

    daily = px.groupby("Date").apply(day_return, include_groups=False)

    # Daily weights per stock for turnover calculation
    weight_panel = (px.pivot_table(index="Date", columns="Stock",
                                   values=held_col, aggfunc="first")
                    .reindex(test_dates).fillna(0))
    counts = weight_panel.sum(axis=1)
    weights = weight_panel.div(counts.replace(0, np.nan), axis=0).fillna(0)
    # Charge cost on every unit of absolute weight change (buys + sells)
    turnover = weights.diff().abs().sum(axis=1).fillna(0)
    turnover.iloc[0] = weights.iloc[0].abs().sum()  # initial entry from cash

    port = pd.DataFrame({
        "gross_ret": daily["gross_ret"].reindex(test_dates),
        "turnover": turnover,
        "n_held": daily["n_held"].reindex(test_dates),
    }).dropna(subset=["gross_ret"])
    port["net_ret"] = port["gross_ret"] - TRANSACTION_COST * port["turnover"]
    return port


def performance_metrics(returns):
    """
    Cumulative return, annualized Sharpe, and max drawdown.
    Equity curve starts at INITIAL_EQUITY so day-one losses count
    toward drawdown.
    """
    equity = (1 + returns).cumprod()
    equity_full = pd.concat([pd.Series([INITIAL_EQUITY]), equity])
    cum_ret = equity.iloc[-1] - 1
    sharpe = (returns.mean() / returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)
              if returns.std() > 0 else 0)
    drawdown = (equity_full / equity_full.cummax() - 1).min()
    return cum_ret, sharpe, drawdown


def main():
    """
    Main function: apply one consistent trading rule to every model's
    test-period predictions and compare risk-adjusted performance.
    """
    print("=" * 80)
    print("TRADING STRATEGY BACKTEST")
    print("=" * 80)
    print(f"Rule: signal at close of day t -> enter at next open, "
          f"long if predicted 5d return > {PREDICTION_THRESHOLD}, "
          f"hold {HOLDING_DAYS} trading days, cost={TRANSACTION_COST}/weight-change")
    print("Test period starts in cash; only test-period signals used.\n")

    full_mode = os.path.exists(FEATURE_FILE)
    if full_mode:
        matrix = pd.read_parquet(FEATURE_FILE)
        eligible_stocks = sorted(matrix["Stock"].unique())
        test_dates = np.sort(matrix.loc[matrix["Split"] == "test", "Date"].unique())
    else:
        # Reproduction mode: derive universe/dates from tracked files
        # (prediction CSVs + Evaluation_Set.csv)
        print("[OK] Feature matrix not found - reproduction mode using "
              "prediction CSVs + Evaluation_Set.csv")
        eval_set = pd.read_csv(EVAL_SET_FILE, parse_dates=["Date"])
        eligible_stocks = None
        test_dates = None

    signals = load_signals()
    if full_mode:
        signals = add_ts_signals(signals, matrix)
    else:
        # TS signals from the saved evaluation set: same fixed-origin
        # implied-return forecasts, thresholded identically
        ts_cols = [f"TS_{m}" for m in TS_MODELS]
        ts_sig = eval_set[["Stock", "Date"] + ts_cols].copy()
        for col in ts_cols:
            ts_sig[col] = (ts_sig[col] > PREDICTION_THRESHOLD).astype(int)
        signals = signals.merge(ts_sig, on=["Stock", "Date"], how="left")
        signals[ts_cols] = signals[ts_cols].fillna(0).astype(int)

    opens = None
    if eligible_stocks is None:
        eligible_stocks = sorted(signals["Stock"].unique())
        sig_dates = np.sort(signals["Date"].unique())
        # Prediction files only cover rows with valid targets, so the
        # last ~FWD_HORIZON test dates have no signals. Recover the
        # trailing test dates from the raw trading calendar (raw data
        # ends at the forecast horizon end, same as the test split).
        opens = load_open_prices()
        cal = np.sort(opens["Date"].unique())
        test_dates = np.sort(np.concatenate(
            [sig_dates, cal[cal > sig_dates[-1]]]))
    print(f"[OK] Test dates: {len(test_dates)} "
          f"({pd.Timestamp(test_dates[0]).date()} -> {pd.Timestamp(test_dates[-1]).date()})")
    predictor_cols = [c for c in signals.columns if c not in ["Stock", "Date"]]
    print(f"[OK] Predictors: {predictor_cols}")

    if opens is None:
        opens = load_open_prices()
    panel = build_position_panel(signals, opens, eligible_stocks)
    print(f"[OK] Position panel built for {panel['Stock'].nunique()} stocks")

    # Benchmark: equal-weight daily-rebalanced portfolio of the eligible
    # universe (gross returns; no transaction costs applied to benchmark)
    bench_px = panel[panel["Date"].isin(test_dates)]
    bench = bench_px.groupby("Date")["oo_ret"].mean().dropna()
    bm_cum, bm_sharpe, bm_dd = performance_metrics(bench)

    results = []
    equity_curves = {"EqualWeight_DailyRebalanced": (1 + bench).cumprod()}
    results.append({"Predictor": "EqualWeight_DailyRebalanced",
                    "CumReturn": bm_cum, "Sharpe": bm_sharpe,
                    "MaxDrawdown": bm_dd, "AvgDailyTurnover": np.nan,
                    "AvgPositions": np.nan})
    print(f"  EqualWeight_DailyRebalanced: cum={bm_cum:.2%}, "
          f"Sharpe={bm_sharpe:.2f}, maxDD={bm_dd:.2%}")

    for col in predictor_cols:
        port = backtest(panel, col, test_dates)
        cum, sharpe, dd = performance_metrics(port["net_ret"])
        results.append({
            "Predictor": col,
            "CumReturn": cum,
            "Sharpe": sharpe,
            "MaxDrawdown": dd,
            "AvgDailyTurnover": port["turnover"].mean(),
            "AvgPositions": port["n_held"].mean(),
        })
        equity_curves[col] = (1 + port["net_ret"]).cumprod()
        print(f"  {col}: cum={cum:.2%}, Sharpe={sharpe:.2f}, maxDD={dd:.2%}, "
              f"avg_pos={port['n_held'].mean():.0f}")

    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_FILE, index=False)

    eq = pd.DataFrame(equity_curves)
    eq.index.name = "Date"
    eq.reset_index().to_csv(EQUITY_FILE, index=False)

    # Equity curve plot for the final report
    fig, ax = plt.subplots(figsize=(12, 6))
    for col in eq.columns:
        ax.plot(eq.index, eq[col], label=col, linewidth=1.2)
    ax.axhline(1.0, color="black", linestyle="--", linewidth=0.8)
    ax.set_title("Strategy Equity Curves - Test Period (net of costs)")
    ax.set_ylabel("Cumulative equity (start = 1.0)")
    ax.legend(fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(PLOT_FILE, dpi=150)
    plt.close()
    print(f"[OK] Saved {PLOT_FILE}")

    print(f"\n[OK] Saved {OUTPUT_FILE} and {EQUITY_FILE}")
    print("\n" + results_df.to_string(index=False))


if __name__ == "__main__":
    main()
