import pandas as pd
import requests
from urllib.request import urlopen, Request
import yfinance as yf


def get_sp500_top500_tickers():
    """
    Fetches the top 500 stocks in the S&P 500 by market cap.
    Returns a list of ticker symbols.
    """
    try:
        # Fetch S&P 500 list from Wikipedia with user agent
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Create request with headers
        req = Request(url, headers=headers)
        tables = pd.read_html(urlopen(req))
        
        # The first table contains the S&P 500 companies
        sp500_df = tables[0]
        
        # Get the ticker symbols (first column is typically the symbol)
        # The column name is usually 'Symbol' or similar
        if 'Symbol' in sp500_df.columns:
            tickers = sp500_df['Symbol'].head(500).tolist()
        else:
            # If column name is different, use the first column
            tickers = sp500_df.iloc[:, 0].head(500).tolist()
        
        # Replace dots with dashes in ticker symbols (e.g., BRK.B -> BRK-B)
        tickers = [ticker.replace('.', '-') for ticker in tickers]
        
        return tickers
    
    except Exception as e:
        print(f"Error fetching S&P 500 list: {e}")
        return []

# Get the top 500 tickers
tickers = get_sp500_top500_tickers()

# Display results
if tickers:
    print(f"Successfully fetched {len(tickers)} tickers from S&P 500")
    print("\nTop 500 S&P 500 Tickers:")
    #print(tickers)
else:
    print("Failed to fetch tickers")


#tickers = ['MMM', 'AOS', 'ABT', 'ABBV', 'ACN', 'ADBE', 'AMD', 'AES', 'AFL', 'A', 'APD', 'ABNB', 'AKAM', 'ALB', 'ARE', 'ALGN', 'ALLE', 'LNT', 'ALL', 'GOOGL', 'GOOG', 'MO', 'AMZN', 'AMCR', 'AEE', 'AEP', 'AXP', 'AIG', 'AMT', 'AWK', 'AMP', 'AME', 'AMGN', 'APH', 'ADI', 'AON', 'APA', 'APO', 'AAPL', 'AMAT', 'APP', 'APTV', 'ACGL', 'ADM', 'ARES', 'ANET', 'AJG', 'AIZ', 'T', 'ATO', 'ADSK', 'ADP', 'AZO', 'AVY', 'AXON', 'BKR', 'BALL', 'BAC', 'BAX', 'BDX', 'BRK.B', 'BBY', 'TECH', 'BIIB', 'BLK', 'BX', 'XYZ', 'BE', 'BNY', 'BA', 'BKNG', 'BSX', 'BMY', 'AVGO', 'BR', 'BRO', 'BF.B', 'BG', 'BXP', 'CHRW', 'CDNS', 'CPT', 'COF', 'CAH', 'CCL', 'CARR', 'CVNA', 'CASY', 'CAT', 'CBOE', 'CBRE', 'CDW', 'COR', 'CNC', 'CNP', 'CF', 'CRL', 'SCHW', 'CHTR', 'CVX']
data = yf.download(tickers, period="5y", interval="1d", group_by='ticker')
data.to_csv("sp500_top500_data.csv")

