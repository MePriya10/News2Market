import pandas as pd
from transformers import pipeline

df=pd.read_csv("news_stock_with_sentiment.csv")

#Loading general purpose model
general_sentiment=pipeline("sentiment-analysis",model="distilbert-base-uncased-finetuned-sst-2-english")

def add_general_sentiment():
    results=[]
    for i,headline in enumerate(df["headline"]):
        result=general_sentiment(headline)[0]
        sentiment=result["label"]
        score=result["score"]
        results.append((sentiment,score))
        print("Processed:",i+1,"/",len(df))
    df[["general_sentiment","general_sentiment_score"]]=pd.DataFrame(results,index=df.index)
    df.to_csv("news_stock_with_all_sentiment.csv",index=False,encoding="utf-8-sig")
    print("General Sentiment Analysis Completed!")

def events_counts():
    df1=pd.read_csv("news_stock_with_all_sentiment.csv")
    print(df1["general_sentiment"].value_counts())

#For adding sentiment and their score(already done)
add_general_sentiment()

events_counts()