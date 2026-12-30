import json
import os
import sys
import time

import numpy as np
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ValidationError

load_dotenv(override=True)
client = genai.Client()
EMBED_MODEL = os.environ["GEMINI_EMBED_MODEL"]
MODEL = os.environ["GEMINI_MODEL"]
TOP_K = 3

with open("data/index.json") as f:
    records = json.load(f)
matrix = np.array([r["embedding"] for r in records])


class Answer(BaseModel):
    answer: str
    sources: list[int]


def retrieve(question, k=TOP_K):
    result = client.models.embed_content(model=EMBED_MODEL, contents=[question])
    q = np.array(result.embeddings[0].values, dtype=float)
    q /= np.linalg.norm(q)
    scores = matrix @ q  # similarity of the question to every chunk
    top = np.argsort(scores)[::-1][:k]
    return [(records[i], float(scores[i])) for i in top]


def generate(prompt):
    for attempt in range(4):
        try:
            return client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
        except Exception as e:
            print(f"  API error (attempt {attempt + 1}): {str(e)[:150]}")
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("API failed 4 times")


def ask(question):
    hits = retrieve(question)
    context = "\n\n".join(
        f"[doc {r['doc_id']}] {r['title']}: {r['text']}" for r, _ in hits
    )
    prompt = (
        "Answer the question using ONLY the documents below. If they do not "
        "contain the answer, say you don't know and use an empty sources list. "
        'Reply with JSON only: {"answer": "...", "sources": [doc ids you used]}.\n\n'
        f"Documents:\n{context}\n\nQuestion: {question}"
    )
    allowed = {r["doc_id"] for r, _ in hits}
    for attempt in range(3):
        response = generate(prompt)
        try:
            result = Answer.model_validate_json(response.text)
        except ValidationError as e:
            prompt += f"\n\nYour last reply was invalid: {e}. Reply with corrected JSON only."
            continue
        bad = [s for s in result.sources if s not in allowed]
        if bad:
            prompt += f"\n\nYou cited doc ids {bad} that were not provided. Cite only provided docs."
            continue
        return result, hits
    return None, hits


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or input("Question: ")
    result, hits = ask(question)

    print("\nRetrieved chunks:")
    for r, score in hits:
        print(f"  doc {r['doc_id']} (score {score:.3f}): {r['title']}")

    if result:
        print(f"\nAnswer: {result.answer}")
        print(f"Sources: {result.sources}")
    else:
        print("\nCould not get a valid answer.")