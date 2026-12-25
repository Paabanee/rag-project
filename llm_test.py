import json
import os
import time
from typing import Literal

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ValidationError

load_dotenv(override=True)
client = genai.Client()  # reads GEMINI_API_KEY


class DocSummary(BaseModel):
    title: str
    summary: str
    topics: list[str]
    category: Literal["policy", "process", "technical", "other"]
    risk_level: Literal["low", "medium", "high"]


def summarize(doc):
    prompt = (
        "Summarize this document. Reply with JSON only, with keys "
        '"title" (string), "summary" (one sentence), "topics" (list of strings), '
        '"category" (one of: policy, process, technical, other) '
        'and "risk_level"(one of low, medium, high) .\n\n'
        f"Title: {doc['title']}\nBody: {doc['body']}"
    )
    for attempt in range(3):
        response = client.models.generate_content(
            model=os.environ["GEMINI_MODEL"],
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        try:
            return DocSummary.model_validate_json(response.text)
        except ValidationError as e:
            print(f"  attempt {attempt + 1} failed validation: {e}")
            prompt += f"\n\nYour last reply was invalid: {e}. Reply with corrected JSON only."
    return None


with open("data/docs.json") as f:
    docs = json.load(f)

results = []
for doc in docs:
    print(f"Summarizing doc {doc['id']}: {doc['title']}")
    result = summarize(doc)
    if result:
        results.append({"id": doc["id"], **result.model_dump()})
        print(" ", result)
    else:
        print("  gave up")
    time.sleep(2)  # stay under free-tier rate limits

with open("data/summaries.json", "w") as f:
    json.dump(results, f, indent=2)
print(f"Saved {len(results)} summaries to data/summaries.json")