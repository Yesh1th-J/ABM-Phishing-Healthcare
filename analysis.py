import pandas as pd

data = pd.read_csv("phishing_email.csv")

print(data.shape)

print(data.head())

print(data["label"].value_counts())

print(data["label"].value_counts(normalize=True))

print(data["text_combined"].str.len().describe())

print("Missing values per column:")

print(data.isnull().sum())

import matplotlib.pyplot as plt

counts = data["label"].value_counts()

counts.plot(kind="bar")

plt.title("Phishing vs Legitimate Emails")

plt.xlabel("Label (0 = Legitimate, 1 = Phishing)")

plt.ylabel("Number of Emails")

plt.tight_layout()

plt.savefig("label_distribution.png")

print("Chart saved")

print(data.columns.tolist())

sources = ["CEAS_08", "Enron", "Ling", "Nazario", "Nigerian_Fraud", "SpamAssasin"]

print("Emails per source file:")

for name in sources:
    source_data = pd.read_csv(name + ".csv")
    print(name, len(source_data))

print("Two legitimate emails (label 0):")
print(data[data["label"] == 0]["text_combined"].head(2).tolist())

print("Two phishing emails (label 1):")
print(data[data["label"] == 1]["text_combined"].head(2).tolist())