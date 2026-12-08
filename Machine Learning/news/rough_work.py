#Ignore this file
import pandas as pd

df = pd.read_csv("news_stock_with_all_sentiment.csv")

return_columns = [
    "return_t0",
    "return_t1",
    "return_t3",
    "return_t5"
]
'''
event_return_analysis = df.groupby("event_type")[
    return_columns
].mean()

print(event_return_analysis.round(2))

event_counts = df["event_type"].value_counts()

print(event_counts)


event_analysis = df.groupby("event_type").agg(
    headline_count=("event_type", "count"),
    avg_return_t0=("return_t0", "mean"),
    avg_return_t1=("return_t1", "mean"),
    avg_return_t3=("return_t3", "mean"),
    avg_return_t5=("return_t5", "mean")
)

print(event_analysis.round(2))

finbert_analysis = df.groupby("sentiment").agg(
    headline_count=("sentiment", "count"),
    avg_return_t0=("return_t0", "mean"),
    avg_return_t1=("return_t1", "mean"),
    avg_return_t3=("return_t3", "mean"),
    avg_return_t5=("return_t5", "mean")
)

print(finbert_analysis.round(2))

general_analysis = df.groupby("general_sentiment").agg(
    headline_count=("general_sentiment", "count"),
    avg_return_t0=("return_t0", "mean"),
    avg_return_t1=("return_t1", "mean"),
    avg_return_t3=("return_t3", "mean"),
    avg_return_t5=("return_t5", "mean")
)

print(general_analysis.round(2))

combined_analysis = df.groupby(
    ["event_type", "sentiment"]
).agg(
    headline_count=("sentiment", "count"),
    avg_return_t0=("return_t0", "mean"),
    avg_return_t1=("return_t1", "mean"),
    avg_return_t3=("return_t3", "mean"),
    avg_return_t5=("return_t5", "mean")
)

print(combined_analysis.round(2))'''
general_combined_analysis = df.groupby(
    ["event_type", "general_sentiment"]
).agg(
    headline_count=("general_sentiment", "count"),
    avg_return_t0=("return_t0", "mean"),
    avg_return_t1=("return_t1", "mean"),
    avg_return_t3=("return_t3", "mean"),
    avg_return_t5=("return_t5", "mean")
)

print(general_combined_analysis.round(2))