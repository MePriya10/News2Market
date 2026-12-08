import pandas as pd

df=pd.read_csv("news_stock_with_all_sentiment.csv")

#100 random headlines
sample=df.sample(n=100, random_state=42).copy()

#Prediction labels and confidence scores
validation_df = sample[
    [
        "headline",
        "event_type",
        "event_score",
        "sentiment",
        "sentiment_score",
        "general_sentiment",
        "general_sentiment_score"
    ]
].copy()

validation_df=validation_df.rename(columns={
    "event_type": "predicted_event",
    "sentiment": "finbert_prediction",
    "general_sentiment": "general_prediction"
})

#Empty manual-label columns
validation_df["manual_event"]=""
validation_df["manual_sentiment"]=""

validation_df.to_csv("manual_validation.csv", index=False)