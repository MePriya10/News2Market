
import pandas as pd
from pathlib import Path
from datetime import datetime
import sys

from ollama_engine import (
    DEFAULT_MODEL,
    check_ollama,
    generate_market_explanation
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent

CSV_PATH = (
    PROJECT_ROOT
    / "Machine Learning"
    / "news_stock_with_all_sentiment.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "GenAI_Output"

MAX_NEWS_ITEMS = 5


def load_prediction_data():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"CSV file not found: {CSV_PATH}"
        )

    try:
        df = pd.read_csv(CSV_PATH)
    except UnicodeDecodeError:
        df = pd.read_csv(CSV_PATH, encoding="latin-1")

    df.columns = [str(col).strip() for col in df.columns]

    if "ticker" not in df.columns:
        raise ValueError("Ticker column not found in CSV.")

    if df.empty:
        raise ValueError("CSV file is empty.")

    return df


def select_company_records(df, ticker):

    company_news = df[
        df["ticker"].astype(str).str.strip().str.upper()
        == ticker
    ].copy()

    if company_news.empty:
        available = sorted(
            df["ticker"].dropna().astype(str).str.upper().unique()
        )

        raise ValueError(
            f"No predictions found for {ticker}. "
            f"Available tickers: {available}"
        )

    if "date" in company_news.columns:

        company_news["_date"] = pd.to_datetime(
            company_news["date"],
            errors="coerce",
            utc=True
        )

        company_news = company_news.sort_values(
            "_date",
            ascending=False,
            na_position="last"
        )

    company_news = company_news.head(MAX_NEWS_ITEMS)

    fields = [
        "date",
        "headline",
        "event_type",
        "event_score",
        "sentiment",
        "sentiment_score",
        "general_sentiment",
        "general_sentiment_score"
    ]

    available_fields = [
        col for col in fields
        if col in company_news.columns
    ]

    if not available_fields:
        raise ValueError("ML prediction columns are missing.")

    selected = company_news[
        ["ticker"] + available_fields
    ]

    records = []

    for row in selected.to_dict(orient="records"):

        clean_row = {}

        for key, value in row.items():

            if pd.isna(value):
                clean_row[key] = "Not available"

            elif hasattr(value, "item"):
                clean_row[key] = value.item()

            else:
                clean_row[key] = value

        records.append(clean_row)

    records.reverse()

    return records


def save_briefing(ticker, records, explanation):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_file = (
        OUTPUT_DIR
        / f"GenAI_Briefing_{ticker}_{timestamp}.txt"
    )

    content = f"""
NEWS2MARKET - GENAI MARKET BRIEFING

Company: {ticker}
Model: {DEFAULT_MODEL}

ML PREDICTIONS:
{records}

AI-GENERATED EXPLANATION:
{explanation}
"""

    output_file.write_text(
        content,
        encoding="utf-8"
    )

    return output_file


def main():

    print("\n===== NEWS2MARKET GENAI MODULE =====")

    try:

        df = load_prediction_data()

        ticker = input(
            "\nEnter company ticker (AAPL/TSLA): "
        ).strip().upper()

        if not ticker:
            raise ValueError("Please enter a ticker.")

        records = select_company_records(df, ticker)

        print(f"\nFound {len(records)} ML predictions.")

        print("\nChecking Ollama connection...")

        check_ollama()

        print("\nGenerating AI explanation...")
        print("Please wait...\n")

        explanation = generate_market_explanation(
            ticker,
            records
        )

        print("\n===== GENAI MARKET EXPLANATION =====\n")

        print(explanation)

        saved_file = save_briefing(
            ticker,
            records,
            explanation
        )

        print("\nBriefing saved at:")
        print(saved_file)

    except Exception as e:

        print(f"\nERROR: {type(e).__name__}: {e}")

        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
