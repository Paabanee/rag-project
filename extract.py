import json
import os
from db import connect

conn = connect()

with conn.cursor() as cur:
    cur.execute("select id, title, body from docs order by id")
    columns = [c[0].lower() for c in cur.description]
    rows = [dict(zip(columns, r)) for r in cur.fetchall()]
conn.close()

os.makedirs("data", exist_ok=True)
with open("data/docs.json", "w") as f:
    json.dump(rows, f, indent=2)

print(f"Wrote {len(rows)} rows to data/docs.json")