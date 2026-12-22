import os
from db import connect

conn = connect()

with conn.cursor() as cur:
    cur.execute("select 'connected' from dual")
    print(cur.fetchone()[0])
conn.close()