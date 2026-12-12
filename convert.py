import json
import pandas as pd

with open("food-recall-analytics.json", encoding="utf-8") as f:
    data = json.load(f)

df = pd.json_normalize(data["results"])
print("shape:", df.shape)
print(df.columns.tolist())
df.to_csv("recalls_raw.csv", index=False)
print("saved recalls_raw.csv")
