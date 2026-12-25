import os
import time

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ValidationError

from db import connect

load_dotenv(override=True)
client = genai.Client()

TOPICS = [
    "database backups and restore tests", "access requests and approvals",
    "nightly batch loads", "database migrations and upgrades",
    "monitoring and alerting", "incident response and root cause analysis",
    "patching and maintenance windows", "query performance tuning",
    "data retention and archiving", "security and audit logging",
    "change management", "disaster recovery",
    "capacity planning", "new developer onboarding", "reporting and dashboards",
]


class NewDoc(BaseModel):
    title: str
    body: str


class DocBatch(BaseModel):
    docs: list[NewDoc]


def generate(topic):
    prompt = (
        f"Write 10 short, realistic internal documents about: {topic}. "
        "They are for a fictional company's database team. Each body is 3 to 5 "
        "sentences and under 600 characters, with concrete details (times, "
        "limits, steps). No real company or person names. Reply with JSON only: "
        '{"docs": [{"title": "...", "body": "..."}]}'
    )
    for attempt in range(3):
        response = client.models.generate_content(
            model=os.environ["GEMINI_MODEL"],
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        try:
            return DocBatch.model_validate_json(response.text).docs
        except ValidationError as e:
            print(f"  attempt {attempt + 1} failed validation: {e}")
            prompt += f"\n\nYour last reply was invalid: {e}. Reply with corrected JSON only."
    return []


conn = connect()
with conn.cursor() as cur:
    cur.execute("select count(*), nvl(max(id), 0) from docs")
    count, max_id = cur.fetchone()
    if count > 20:
        print(f"docs already has {count} rows; not adding more.")
        conn.close()
        raise SystemExit

    next_id = max_id + 1
    for topic in TOPICS:
        docs = generate(topic)
        rows = []
        for d in docs:
            rows.append((next_id, d.title[:200], d.body[:4000]))
            next_id += 1
        if rows:
            cur.executemany("insert into docs values (:1, :2, :3)", rows)
            conn.commit()
        print(f"{topic}: added {len(rows)} docs")
        time.sleep(4)  # stay under free-tier rate limits

    cur.execute("select count(*) from docs")
    print("Total rows in docs:", cur.fetchone()[0])
conn.close()