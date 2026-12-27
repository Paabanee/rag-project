from db import connect
import json
import os
import sys

conn = connect()
with conn.cursor() as cur:
    cur.execute("select table_name from user_tables")
    allowed_tables = [row[0].lower() for row in cur.fetchall()]

def get_table():
    if len(sys.argv)<2:
        raise ValueError("Please give a table name")
    table = sys.argv[1].lower()
    if table not in allowed_tables:
        raise ValueError(f"'{table}' not allowed.Choose from {allowed_tables}")
    return table
try:
    table=get_table()
except ValueError as e:
    print("Error", e)
    sys.exit(1)

with conn.cursor() as cur:
    cur.execute(f"select id,title,body from {table} order by id")
    columns= [c[0].lower() for c in cur.description]
    rows = cur.fetchall()
        
result = [dict(zip(columns,row)) for row in rows]

os.makedirs("data",exist_ok=True)

with open("data/docs_mine.json", "w") as f:
    json.dump(result, f, indent=2)

conn.close()
print(f"Wrote {len(result)} rows to data/docs_mine.json")
