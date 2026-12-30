import json
import random

with open("data/docs.json") as f:
    docs = json.load(f)

random.seed(42)  # same sample every time
for d in random.sample(docs, 25):
    print(f"[{d['id']}] {d['title']}\n{d['body']}\n")