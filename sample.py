# Collecting random samples 
# Using Cochran's Sampling formula 

import json, csv, random, math 
import pandas as pd
# For piloting, we are adding a language detection for only english and dutch comments since we have a lot of languages in the sample
from langdetect import detect, LangDetectException

CONFIDENCE_Z = 1.96
P = 0.5
ERROR = 0.05

def detect_language(text):
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"

with open('data/post_comments.json', "r", encoding="utf-8") as f:
    comments = json.load(f)

rows = []

for item in comments:
    text = item.get("comment_text", "")
    language = detect_language(text)

    rows.append({
        "comment_id": item["id"],
        "post_id": item["post_id"],
        "comment_text": item["comment_text"],
        "language": language,
        "pos": item["pos"],
        "neg": item["neg"],
        "neu": item["neu"]
    })

df = pd.DataFrame(rows)

# Filtering the comments by language

df = df[df["language"].isin(["nl", "en"])]

#Cochran sample size

N = len(df)

n0 = (CONFIDENCE_Z**2 * P * (1 - P)) / (ERROR**2)

# Finite population size
n = n0 / (1 + ((n0 - 1) / N))

sample_size = math.ceil(n)

print(f"Population: {N}")
print(f"Sample Size: {sample_size}")

sample_df = df.sample(n=sample_size, random_state=42)

df.to_csv(
    "data/survey_comments_filtered.csv",
    index=False,
    encoding="utf-8-sig"
)

print(f"Population: {N}")
print(f"Sample Size: {sample_size}")
print("Survey sample created.")

