
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# -------------------------------
# 1. Clean the news dataset
# -------------------------------

news = pd.read_csv(DATA_DIR / "news.csv")

news["published_at"] = pd.to_datetime(
    news["published_at"], errors="coerce", utc=True
)

news["ticker"] = news["ticker"].astype("string").str.strip().str.upper()
news["headline"] = news["headline"].astype("string").str.strip()

news = news.dropna(
    subset=["published_at", "ticker", "headline"]
)

news = news[
    (news["ticker"] != "") &
    (news["headline"] != "")
]

# Remove duplicate articles using their URL when available.
has_url = (
    news["url"].notna() &
    news["url"].astype(str).str.strip().ne("")
)

with_url = news[has_url].drop_duplicates(
    subset=["ticker", "url"]
)

without_url = news[~has_url].drop_duplicates(
    subset=["ticker", "published_at", "headline"]
)

news_clean = pd.concat(
    [with_url, without_url], ignore_index=True
)

news_clean = news_clean.sort_values("published_at")

news_clean.to_csv(DATA_DIR / "news_clean.csv", index=False)

# -------------------------------
# 2. Clean the stock-price dataset
# -------------------------------

stocks = pd.read_csv(DATA_DIR / "stock_prices.csv")

stocks["date"] = pd.to_datetime(
    stocks["date"], errors="coerce"
).dt.date

stocks["ticker"] = (
    stocks["ticker"].astype("string").str.strip().str.upper()
)

# Convert price columns to numeric values.
price_columns = [
    "open", "high", "low", "close",
    "adjusted_close", "volume"
]

for column in price_columns:
    stocks[column] = pd.to_numeric(
        stocks[column], errors="coerce"
    )

stocks = stocks.dropna(
    subset=["date", "ticker", "close", "adjusted_close"]
)

stocks = stocks[
    (stocks["close"] > 0) &
    (stocks["adjusted_close"] > 0)
]

stocks = stocks[
    stocks["ticker"].notna() &
    stocks["ticker"].ne("")
]

stocks_clean = (
    stocks.sort_values("date")
    .drop_duplicates(subset=["ticker", "date"], keep="last")
)

stocks_clean = stocks_clean.sort_values(["ticker", "date"])

stocks_clean.to_csv(
    DATA_DIR / "stock_prices_clean.csv", index=False
)

# -------------------------------
# 3. Report the results
# -------------------------------

print("DATA CLEANING COMPLETE")
print("-" * 40)

print("News rows before cleaning:", len(pd.read_csv(DATA_DIR / "news.csv")))
print("News rows after cleaning:", len(news_clean))
print("Stock rows before cleaning:", len(pd.read_csv(DATA_DIR / "stock_prices.csv")))
print("Stock rows after cleaning:", len(stocks_clean))

print("\nNews articles by ticker:")
print(news_clean["ticker"].value_counts().to_string())

print("\nStock records by ticker:")
print(stocks_clean["ticker"].value_counts().to_string())

print("\nStock date coverage:")
for ticker, group in stocks_clean.groupby("ticker"):
    print(
        ticker,
        "from", group["date"].min(),
        "to", group["date"].max()
    )

print("\nSaved files:")
print(DATA_DIR / "news_clean.csv")
print(DATA_DIR / "stock_prices_clean.csv")
