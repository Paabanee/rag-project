import json
import os

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ValidationError

load_dotenv(override=True)
client = genai.Client()  # reads GEMINI_API_KEY from the environment


class DocSummary(BaseModel):
    title: str
    summary: str
    topics: list[str]


with open("data/docs.json") as f:
    doc = json.load(f)[0]

prompt = (
    "Summarize this document. Reply with JSON only, with keys "
    '"title" (string), "summary" (one sentence) and "topics" (list of strings).\n\n'
    f"Title: {doc['title']}\nBody: {doc['body']}"
)

for attempt in range(3):
    response = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"],
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    try:
        print(DocSummary.model_validate_json(response.text))
        break
    except ValidationError as e:
        print(f"Attempt {attempt + 1} failed validation: {e}")
        prompt += f"\n\nYour last reply was invalid: {e}. Reply with corrected JSON only."
else:
    print("Gave up after 3 attempts")