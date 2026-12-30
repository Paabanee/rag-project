import json
import os
import time

import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)
client = genai.Client()
EMBED_MODEL = os.environ["GEMINI_EMBED_MODEL"]

with open("data/index.json") as f:
    records = json.load(f)
matrix = np.array([r["embedding"] for r in records])

with open("data/eval_set.json") as f:
    cases = json.load(f)


def top_doc_ids(question, k=3):
    result = client.models.embed_content(model=EMBED_MODEL, contents=[question])
    q = np.array(result.embeddings[0].values, dtype=float)
    q /= np.linalg.norm(q)
    top = np.argsort(matrix @ q)[::-1][:k]
    return [records[i]["doc_id"] for i in top]


hit1 = hit3 = 0
for case in cases:
    ids = top_doc_ids(case["question"])
    if ids[0] == case["doc_id"]:
        hit1 += 1
    else:
        print(f"NOT FIRST: {case['question']}\n  expected {case['doc_id']}, got {ids}")
    if case["doc_id"] in ids:
        hit3 += 1
    else:
        print(f"MISS: {case['question']}\n  expected {case['doc_id']}, got {ids}")
    time.sleep(1)

n = len(cases)
print(f"\nHit@1: {hit1}/{n} = {hit1 / n:.0%}")
print(f"Hit@3: {hit3}/{n} = {hit3 / n:.0%}")