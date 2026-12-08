import pandas as pd
from transformers import pipeline

df=pd.read_csv("news_stock_with_events.csv")

#Loading finbert
finbert=pipeline("sentiment-analysis",model="ProsusAI/finbert")

def add_sentiment_score():
    results=[]
    for i,headline in enumerate(df["headline"]):
        result=finbert(headline)
        #result is a list(only 1) of 'label' and 'score'
        sentiment=result[0]["label"]
        score=result[0]["score"]
        results.append((sentiment,score))
        print("Processing: ",(i+1),"/",len(df))
    df[["sentiment","sentiment_score"]]=pd.DataFrame(results,index=df.index)
    df.to_csv("news_stock_with_sentiment.csv",index=False,encoding="utf-8-sig")
    print("Financial Sentiment Analysis Completed!!")

def events_counts():
    df1=pd.read_csv("news_stock_with_sentiment.csv")
    print(df1["sentiment"].value_counts())

#For adding sentiment and their score(already done)
#add_sentiment_score()

events_counts()