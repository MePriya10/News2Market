import pandas as pd
from sklearn.metrics import(
    accuracy_score,
    cohen_kappa_score,
    classification_report,
    confusion_matrix
)

df=pd.read_csv("manual_validation.csv")

df["manual_event"]=df["manual_event"].str.strip()
df["manual_sentiment"]=df["manual_sentiment"].str.strip().str.lower()
df["finbert_prediction"]=df["finbert_prediction"].str.strip().str.lower()
df["general_prediction"]=df["general_prediction"].str.strip().str.lower()

def evaluate_model(actual, predicted, model_name):
    print("\n================================")
    print(model_name)
    print("================================")

    #Accuracy
    accuracy = accuracy_score(actual, predicted)
    print("Accuracy:", round(accuracy, 4))

    # Cohen's Kappa
    kappa=cohen_kappa_score(actual, predicted)
    print("Cohen's Kappa:", round(kappa, 4))

    # Classification report
    print("\nClassification Report:")
    print(classification_report(actual,predicted,zero_division=0))

    # Confusion matrix
    print("\nConfusion Matrix:")
    print(confusion_matrix(actual, predicted))

#Event Classification Evaluation
evaluate_model(df["manual_event"],df["predicted_event"],"Zero-Shot Event Classification")

#FinBERT Evaluation
evaluate_model(df["manual_sentiment"],df["finbert_prediction"],"FinBERT Sentiment")

#General Sentiment Evaluation
evaluate_model(df["manual_sentiment"],df["general_prediction"],"General Sentiment Model")

#Confidence Analysis

print("\n================================")
print("CONFIDENCE ANALYSIS")
print("================================")

#Determine whether each prediction is correct
df["event_correct"]=(df["predicted_event"]==df["manual_event"])
df["finbert_correct"]=(df["finbert_prediction"]==df["manual_sentiment"])
df["general_correct"]=(df["general_prediction"]==df["manual_sentiment"])

#Average confidence for correct and incorrect predictions
confidence_analysis=pd.DataFrame({
    "Event Classification": df.groupby("event_correct")["event_score"].mean(),
    "FinBERT": df.groupby("finbert_correct")["sentiment_score"].mean(),
    "General Sentiment": df.groupby("general_correct")["general_sentiment_score"].mean()
})
print(confidence_analysis.round(4))

#Disagreement Analysis

print("\n================================")
print("DISAGREEMENT ANALYSIS")
print("================================")

#Count disagreements
print("Event disagreements:",(~df["event_correct"]).sum())
print("FinBERT disagreements:",(~df["finbert_correct"]).sum())
print("General sentiment disagreements:",(~df["general_correct"]).sum())

#Rows where models disagree with human labels
event_disagreements=df[~df["event_correct"]]
finbert_disagreements=df[~df["finbert_correct"]]
general_disagreements=df[~df["general_correct"]]

event_disagreements.to_csv("event_disagreements.csv", index=False)
finbert_disagreements.to_csv("finbert_disagreements.csv", index=False)
general_disagreements.to_csv("general_sentiment_disagreements.csv", index=False)


df.to_csv("evaluation_results.csv", index=False)
print("\nEvaluation completed successfully!")
