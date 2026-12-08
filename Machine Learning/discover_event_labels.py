import pandas as pd

df=pd.read_csv("news_stock_aligned (1).csv")
headline=df["headline"].dropna().to_list()
print(headline)

#event_labels (gemini-api is automatically doing it for all rows)

event_labels = [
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
