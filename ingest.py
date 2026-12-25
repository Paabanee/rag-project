import json
import os
import time

import numpy as np
from dotenv import load_dotenv
from google import genai

from db import connect

load_dotenv(override=True)
client = genai.Client()
EMBED_MODEL = os.environ["GEMINI_EMBED_MODEL"]



def chunk_text(text, size=800, overlap=100):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def embed(texts):
    for attempt in range(3):
        try:
            result = client.models.embed_content(
                model=EMBED_MODEL,
                contents=texts,
            )
            return [e.values for e in result.embeddings]
        except Exception as e:
            print(f"  embed attempt {attempt + 1} failed: {e}")
            time.sleep(30)
    raise RuntimeError("Embedding failed 3 times")


conn = connect()
with conn.cursor() as cur:
    cur.execute("select id, title, body from docs order by id")
    docs = cur.fetchall()
conn.close()

records = []
for doc_id, title, body in docs:
    for i, chunk in enumerate(chunk_text(body)):
        records.append({"doc_id": doc_id, "title": title, "chunk_index": i, "text": chunk})
print(f"{len(docs)} docs -> {len(records)} chunks")

BATCH = 10
for start in range(0, len(records), BATCH):
    batch = records[start:start + BATCH]
    vectors = embed([f"{r['title']}\n{r['text']}" for r in batch])
    for r, v in zip(batch, vectors):
        v = np.array(v, dtype=float)
        r["embedding"] = (v / np.linalg.norm(v)).round(6).tolist()  # unit length
    print(f"  embedded {min(start + BATCH, len(records))}/{len(records)}")
    time.sleep(7)

with open("data/index.json", "w") as f:
    json.dump(records, f)
print(f"Saved {len(records)} chunks to data/index.json")