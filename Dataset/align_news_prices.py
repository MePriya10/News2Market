
from pathlib import Path
from bisect import bisect_left
from datetime import time
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load cleaned datasets
news = pd.read_csv(DATA_DIR / "news_clean.csv")
stocks = pd.read_csv(DATA_DIR / "stock_prices_clean.csv")

# Prepare timestamps and prices
news["published_at"] = pd.to_datetime(
    news["published_at"], errors="coerce", utc=True
)

stocks["date"] = pd.to_datetime(
    stocks["date"], errors="coerce"
).dt.date

stocks["adjusted_close"] = pd.to_numeric(
    stocks["adjusted_close"], errors="coerce"
)

news = news.dropna(subset=["published_at", "ticker"])
stocks = stocks.dropna(
    subset=["date", "ticker", "adjusted_close"]
)

# US market timezone
market_timezone = "America/New_York"

# Use adjusted closing prices for return calculations
results = []

for ticker, articles in news.groupby("ticker"):

    price_data = (
        stocks[stocks["ticker"] == ticker]
        .sort_values("date")
        .drop_duplicates(subset=["date"], keep="last")
    )

    if price_data.empty:
        print(f"No stock prices found for {ticker}.")
        continue

    dates = price_data["date"].tolist()
    prices = price_data["adjusted_close"].tolist()

    for _, article in articles.iterrows():

        local_time = article["published_at"].tz_convert(
            market_timezone
        )

        article_date = local_time.date()

        # Find the first available trading session on or after
        # the article date.
        session_index = bisect_left(dates, article_date)

        # News published at or after the 4 PM market close
        # is assigned to the next available trading session.
        if (
            local_time.time().replace(tzinfo=None) >= time(16, 0)
            and session_index < len(dates)
            and dates[session_index] == article_date
        ):
            session_index += 1

        row = article.to_dict()
        row["market_local_time"] = local_time.isoformat()
        row["event_session"] = None
        row["previous_adjusted_close"] = None

        for horizon in [0, 1, 3, 5]:
            row[f"adjusted_close_t{horizon}"] = None
            row[f"return_t{horizon}"] = None

        # No future trading session in the available price data
        if session_index >= len(dates):
            results.append(row)
            continue

        row["event_session"] = str(dates[session_index])

        # A previous trading session is needed for returns
        if session_index == 0:
            results.append(row)
            continue

        previous_price = prices[session_index - 1]
        row["previous_adjusted_close"] = previous_price

        for horizon in [0, 1, 3, 5]:
            future_index = session_index + horizon

            if future_index < len(prices):
                future_price = prices[future_index]

                row[f"adjusted_close_t{horizon}"] = future_price

                row[f"return_t{horizon}"] = (
                    future_price / previous_price - 1
                ) * 100

        results.append(row)

# Save aligned dataset
aligned = pd.DataFrame(results)

output_file = DATA_DIR / "news_stock_aligned.csv"
aligned.to_csv(output_file, index=False)

print("-" * 40)
print("Articles processed:", len(aligned))
print(
    "Articles assigned a trading session:",
    aligned["event_session"].notna().sum()
)
print(
    "Articles with a previous closing price:",
    aligned["previous_adjusted_close"].notna().sum()
)
print(
    "Articles with a t+5 return:",
    aligned["return_t5"].notna().sum()
)
print("\nReturn columns: return_t0, return_t1, return_t3, return_t5")
print("Output saved to:", output_file)

print("\nArticles by ticker:")
print(aligned.groupby("ticker").size().to_string())
