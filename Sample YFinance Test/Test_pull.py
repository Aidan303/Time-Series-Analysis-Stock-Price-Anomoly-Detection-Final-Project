import yfinance as yf

tickers = ["AAPL", "IBM", "MSFT"]

data = yf.download(tickers, period="2mo")
data.to_csv("Sample YFinance Test/All_data.csv")