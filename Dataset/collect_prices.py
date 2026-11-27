import yfinance as yf
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

tickers = ["AAPL", "TSLA"]
all_prices = []

for ticker in tickers:
    df = yf.download(ticker, period="2y", interval="1d", auto_adjust=False, progress=False)

    if df.empty:
        print(f"No price data returned for {ticker}")
        continue

    df = df.reset_index()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns={
        "Date": "date",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Adj Close": "adjusted_close",
        "Volume": "volume"
    })
    df["ticker"] = ticker
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    keep = ["date", "ticker", "open", "high", "low", "close", "adjusted_close", "volume"]
    all_prices.append(df[[c for c in keep if c in df.columns]])

if all_prices:
    prices = pd.concat(all_prices, ignore_index=True)
    prices.to_csv(DATA_DIR / "stock_prices.csv", index=False)
    print(f"Saved {len(prices)} daily price rows to data/stock_prices.csv")
else:
    print("No stock prices collected.")
