
import os
import requests
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta, timezone

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Load API key from the project's .env file
load_dotenv(BASE_DIR / ".env")
API_KEY = os.getenv("NEWSAPI_API_KEY")

if not API_KEY:
    raise ValueError(
        "API key not found. Add NEWSAPI_API_KEY=your_key "
        "to the .env file in the project root."
    )

BASE_URL = "https://newsapi.org/v2/everything"

# Collect news from the last 30 days
today = datetime.now(timezone.utc).date()

start_date = today - timedelta(days=15)
end_date = today - timedelta(days=10)

companies = {
    "AAPL": '"Apple" OR AAPL',
    "TSLA": '"Tesla" OR TSLA'
}

all_articles = []

for ticker, query in companies.items():
    print(f"\nFetching news for {ticker}...")

    params = {
        "q": query,
        "from": start_date.isoformat(),
        "to": end_date.isoformat(),
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 100,
        "page": 1,
        "apiKey": API_KEY
    }

    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=30
        )

        # Handle HTTP errors, including the 426 response
        if response.status_code != 200:
            print(f"NewsAPI HTTP error for {ticker}")
            print("Status:", response.status_code)

            try:
                error = response.json()
                print("Code:", error.get("code"))
                print("Message:", error.get("message"))
            except ValueError:
                print("Response:", response.text[:500])

            print(f"Skipping {ticker}.")
            continue

        payload = response.json()

        if payload.get("status") != "ok":
            print(f"NewsAPI error for {ticker}:")
            print(payload.get("code"))
            print(payload.get("message"))
            continue

        articles = payload.get("articles", [])
        print(f"Articles returned for {ticker}: {len(articles)}")

        for article in articles:
            published_at = article.get("publishedAt")

            all_articles.append({
                "published_at": published_at,
                "date": (published_at or "")[:10],
                "ticker": ticker,
                "headline": article.get("title"),
                "description": article.get("description"),
                "source": (article.get("source") or {}).get("name"),
                "url": article.get("url"),
                "content": article.get("content")
            })

    except requests.RequestException as error:
        print(f"Network error for {ticker}: {error}")
        continue

# Save collected data without overwriting previous articles
output_file = DATA_DIR / "news.csv"

if all_articles:
    new_df = pd.DataFrame(all_articles)

    new_df = new_df.dropna(subset=["headline"])

    # Load existing dataset if available
    if output_file.exists():
        old_df = pd.read_csv(output_file)
        df = pd.concat([old_df, new_df], ignore_index=True)
        print(f"Previous records: {len(old_df)}")
    else:
        df = new_df

    # Remove duplicate articles
    df = df.drop_duplicates(subset=["ticker", "url"])

    # Sort by publication date
    df = df.sort_values(by="published_at")

    # Save combined dataset
    df.to_csv(output_file, index=False)

    print(f"\nNew articles collected: {len(new_df)}")
    print(f"Total unique articles: {len(df)}")
    print(f"Output file: {output_file}")

else:
    print("\nNo new articles collected. Existing dataset remains unchanged.")
