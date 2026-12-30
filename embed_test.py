import os

from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)
client = genai.Client()
model = os.environ["GEMINI_EMBED_MODEL"]
print("model:", model)

result = client.models.embed_content(model=model, contents=["hello world"])
print("dims:", len(result.embeddings[0].values))