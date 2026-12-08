import pandas as pd
from transformers import pipeline

df=pd.read_csv("news_stock_aligned (1).csv")

#Loading Zero Shot Classification Model
zero_shot_classifier=pipeline("zero-shot-classification",model="facebook/bart-large-mnli")
    
event_labels=[
    "Financial Results and Earnings",
    "Stock Market and Investment News",
    "Product Launch and Announcements",
    "Product Updates and Features",
    "Product Reviews and Comparisons",
    "Discounts and Promotions",
    "Technology and AI Developments",
    "Automotive and EV Industry News",
    "Autonomous Driving and Robotaxi",
    "Energy and Battery Developments",
    "Corporate Strategy and Business Operations",
    "Partnerships and Collaborations",
    "Mergers and Acquisitions",
    "Executive and Leadership News",
    "Legal and Regulatory News",
    "Political and Policy News",
    "Entertainment and Sports News",
    "General and Unrelated News"
]

def classify_event(headline):
    classification_results=zero_shot_classifier(headline,candidate_labels=event_labels)
    #It resturns a dictionary containing "labels":["Technology",...] and "scores":[0.47,..]
    best_event=classification_results["labels"][0]
    best_score=classification_results["scores"][0]
    return best_event,best_score

def add_event_score():
    results=[]
    for i,headline in enumerate(df["headline"]):
        event,score=classify_event(headline)
        results.append((event,score))
        print("Processed: ",(i+1),"/",len(df))        
    df[["event_type","event_score"]]=pd.DataFrame(results,index=df.index)
    df.to_csv("news_stock_with_events.csv",index=False,encoding="utf-8-sig")
    print("Event Classification Completed!")

def events_count():
    df1=pd.read_csv("news_stock_with_events.csv")
    print(df1["event_type"].value_counts())
    
'''
Example and testing of 5 rows first

for i in range(5):
    headline=df.loc[i,"headline"]
    event,score=classify_event(headline)
    print("\nHeadline: ",headline)
    print("Best Event: ",event)
    print("Best Score: ",score)
'''

#Add event and score to the csv (already done)
#add_event_score()

#Function for checking the number of events happening
events_count()

