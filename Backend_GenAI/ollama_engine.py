
import json
from collections import Counter
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

OLLAMA_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2:1b"
REQUEST_TIMEOUT = 300

SENTIMENTS = ["Positive", "Negative", "Neutral"]


def send_request(url, payload=None):

    if payload is None:
        request = Request(url, method="GET")
    else:
        body = json.dumps(payload, default=str).encode("utf-8")
        request = Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as e:
        details = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama HTTP Error {e.code}: {details}")

    except URLError as e:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running."
        ) from e

    except TimeoutError:
        raise RuntimeError("Ollama response timed out.")


def check_ollama():

    result = send_request(f"{OLLAMA_URL}/api/tags")

    installed_models = [
        item.get("name", "")
        for item in result.get("models", [])
    ]

    if DEFAULT_MODEL not in installed_models:
        raise RuntimeError(
            f"Model {DEFAULT_MODEL} is not installed. "
            "Run: ollama pull llama3.2:1b"
        )


def get_value(record, keys):

    for key in keys:
        value = record.get(key)

        if value is None:
            continue

        value = str(value).strip()

        if value and value.lower() not in ("nan", "none", "null"):
            return value

    return "Not available"


def normalize_sentiment(value):

    if value == "Not available":
        return None

    value = str(value).strip().lower()

    aliases = {
        "positive": "Positive",
        "pos": "Positive",
        "negative": "Negative",
        "neg": "Negative",
        "neutral": "Neutral",
        "neu": "Neutral"
    }

    return aliases.get(value)


def get_model_majority(counts):

    total = sum(counts.values())

    if total == 0:
        return None

    highest = max(counts.values())

    winners = [
        sentiment
        for sentiment, count in counts.items()
        if count == highest
    ]

    if len(winners) > 1:
        return "Mixed"

    return winners[0]


def calculate_statistics(records):

    finbert_labels = [
        normalize_sentiment(r["finbert_sentiment"])
        for r in records
    ]

    general_labels = [
        normalize_sentiment(r["general_sentiment"])
        for r in records
    ]

    finbert_counts = Counter(
        label for label in finbert_labels if label
    )

    general_counts = Counter(
        label for label in general_labels if label
    )

    agreement = 0
    disagreement = 0
    comparable = 0

    for f_label, g_label in zip(finbert_labels, general_labels):

        if f_label and g_label:
            comparable += 1

            if f_label == g_label:
                agreement += 1
            else:
                disagreement += 1

    f_majority = get_model_majority(finbert_counts)
    g_majority = get_model_majority(general_counts)

    available_majorities = [
        label for label in (f_majority, g_majority)
        if label is not None
    ]

    if not available_majorities:
        outlook = "Inconclusive"

    elif len(available_majorities) == 1:
        outlook = available_majorities[0]

    elif f_majority == g_majority:
        outlook = f_majority

    elif "Mixed" in available_majorities:
        outlook = "Mixed"

    elif set(available_majorities) == {"Positive", "Negative"}:
        outlook = "Mixed"

    elif "Negative" in available_majorities:
        outlook = "Negative"

    elif "Positive" in available_majorities:
        outlook = "Positive"

    else:
        outlook = "Neutral"

    return {
        "total_records": len(records),
        "finbert_counts": finbert_counts,
        "general_counts": general_counts,
        "finbert_total": sum(finbert_counts.values()),
        "general_total": sum(general_counts.values()),
        "finbert_majority": f_majority,
        "general_majority": g_majority,
        "agreement": agreement,
        "disagreement": disagreement,
        "comparable": comparable,
        "outlook": outlook
    }


def format_sentiment_table(stats):

    lines = [
        "| Sentiment | FinBERT | General Sentiment |",
        "|---|---:|---:|"
    ]

    for sentiment in SENTIMENTS:

        f_count = stats["finbert_counts"].get(sentiment, 0)
        g_count = stats["general_counts"].get(sentiment, 0)

        f_total = stats["finbert_total"]
        g_total = stats["general_total"]

        f_percent = f_count / f_total * 100 if f_total else 0
        g_percent = g_count / g_total * 100 if g_total else 0

        f_value = (
            f"{f_count} ({f_percent:.1f}%)"
            if f_total else "No data"
        )

        g_value = (
            f"{g_count} ({g_percent:.1f}%)"
            if g_total else "No data"
        )

        lines.append(
            f"| {sentiment} | {f_value} | {g_value} |"
        )

    return "\n".join(lines)


def create_sentiment_explanation(stats):

    if stats["comparable"] == 0:
        return (
            "There is not enough common data to compare "
            "the two sentiment models."
        )

    agreement = stats["agreement"]
    disagreement = stats["disagreement"]
    total = stats["comparable"]

    if disagreement == 0:
        comparison = (
            f"Both models agreed on all {total} comparable news records."
        )
    else:
        comparison = (
            f"The models agreed on {agreement} records and "
            f"disagreed on {disagreement} out of {total} comparable records."
        )

    f_majority = stats["finbert_majority"]
    g_majority = stats["general_majority"]

    if f_majority and g_majority and f_majority != g_majority:
        comparison += (
            f" FinBERT's most common result is {f_majority}, "
            f"while General Sentiment's most common result is "
            f"{g_majority}."
        )

    return comparison


def create_overall_outcome(stats):

    outlook = stats["outlook"]

    if outlook == "Negative":
        heading = "Negative News Outlook"
        explanation = (
            "The analysed news shows a stronger negative sentiment. "
            "This indicates a negative tone in the available news, "
            "but it does not confirm that the stock price will fall."
        )
        perspective = (
            "Caution is recommended. Review company performance "
            "and other market factors before making an investment decision."
        )

    elif outlook == "Positive":
        heading = "Positive News Outlook"
        explanation = (
            "The analysed news shows a stronger positive sentiment. "
            "This indicates a positive tone in the available news, "
            "but it does not guarantee that the stock price will rise."
        )
        perspective = (
            "Consider company performance and other market factors "
            "before making an investment decision."
        )

    elif outlook == "Neutral":
        heading = "Neutral News Outlook"
        explanation = (
            "The analysed news is mostly neutral. The available "
            "predictions do not show a strong positive or negative tone."
        )
        perspective = (
            "The available news sentiment does not provide "
            "a clear investment direction."
        )

    elif outlook == "Mixed":
        heading = "Mixed News Outlook"
        explanation = (
            "The models show conflicting or mixed sentiment signals. "
            "There is no single clear direction in the available results."
        )
        perspective = (
            "Review additional company and market information "
            "before making an investment decision."
        )

    else:
        heading = "Inconclusive News Outlook"
        explanation = (
            "There is not enough usable sentiment data "
            "to determine an overall news outlook."
        )
        perspective = (
            "More reliable sentiment information is needed "
            "before drawing a conclusion."
        )

    f_majority = stats["finbert_majority"] or "Unavailable"
    g_majority = stats["general_majority"] or "Unavailable"

    return f"""
## 6. OVERALL OUTCOME

### {heading}

{explanation}

FinBERT overall result: {f_majority}
General Sentiment overall result: {g_majority}

{perspective}

This is a news-based outlook, not a stock price prediction
or an investment recommendation.
"""


def generate_market_explanation(ticker, prediction_records):

    if not prediction_records:
        raise ValueError("No ML predictions available.")

    normalized_records = []

    for index, record in enumerate(prediction_records, start=1):

        normalized_records.append({
            "record_number": index,

            "headline": get_value(
                record,
                ["headline", "title", "news", "text", "article"]
            ),

            "event_type": get_value(
                record,
                ["event_type", "event_category", "event"]
            ),

            "event_score": get_value(
                record,
                ["event_score"]
            ),

            "finbert_sentiment": get_value(
                record,
                [
                    "sentiment",
                    "finbert_sentiment",
                    "sentiment_label"
                ]
            ),

            "general_sentiment": get_value(
                record,
                [
                    "general_sentiment",
                    "general_sentiment_label"
                ]
            )
        })

    stats = calculate_statistics(normalized_records)

    records_json = json.dumps(
        normalized_records,
        indent=2,
        ensure_ascii=False
    )

    system_instruction = """
You are the News2Market AI Financial News Interpreter.

Explain financial news to ordinary people in simple English.

Rules:
1. Use only the supplied headlines and ML results.
2. Never invent facts or events.
3. Do not assume every headline is directly related to the company.
4. Explain uncertain relevance honestly.
5. Preserve the supplied event and sentiment labels.
6. Do not invent scores, counts or percentages.
7. Do not predict stock prices.
8. Do not give Buy, Sell or Hold recommendations.
9. Do not claim that news caused stock price movements.
10. Avoid technical language and repetition.
"""

    prompt = f"""
Prepare a simple news briefing for {ticker}.

Write these sections only:

1. WHAT HAPPENED?

Give a short overall summary of the supplied news.

2. NEWS EXPLAINED IN SIMPLE WORDS

Explain EVERY supplied news record.

For each record include:

News [number]: [headline]

What happened?
Explain in 1-2 simple sentences.

Event category:
Mention the supplied event category.

Why it matters:
Explain its possible relevance without inventing facts.

News tone:
Mention the original FinBERT sentiment label.

If a headline has no clear connection to {ticker},
say that clearly.

3. Do not create a sentiment table.
4. Do not calculate sentiment percentages.
5. Do not write an overall outcome.
Python will add those sections using verified calculations.

5. KEY FINDINGS

Give exactly 3 short observations from the supplied records.

Use simple English. Keep the explanation concise.

NEWS AND EXISTING ML RESULTS:

{records_json}
"""

    payload = {
        "model": DEFAULT_MODEL,
        "system": system_instruction,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 850
        }
    }

    result = send_request(
        f"{OLLAMA_URL}/api/generate",
        payload
    )

    explanation = result.get("response", "").strip()

    if not explanation:
        raise RuntimeError("Empty response received from Llama.")

    sentiment_section = f"""
## 4. SENTIMENT ANALYSIS

{format_sentiment_table(stats)}

What does it mean?

{create_sentiment_explanation(stats)}
"""

    final_briefing = (
        explanation
        + "\n\n"
        + sentiment_section
        + "\n\n"
        + create_overall_outcome(stats)
        + """

## DISCLAIMER

AI-generated analysis based on existing Machine Learning
predictions and supplied news records. Not investment advice.
"""
    )

    return final_briefing
