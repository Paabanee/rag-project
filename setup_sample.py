import os

import oracledb

from db import connect

# Admin connection (local practice database only)
admin = connect(admin=True)
with admin.cursor() as cur:
    try:
        app_password = os.environ["ORA_PASSWORD"]
        cur.execute(f'create user app identified by "{app_password}" quota unlimited on users')
        cur.execute("grant create session, create table to app")
    except oracledb.DatabaseError as e:
        print("User step skipped:", e)
admin.close()

# Connect as the app user
conn = connect()
with conn.cursor() as cur:
    try:
        cur.execute("""create table docs (
            id number primary key,
            title varchar2(200),
            body varchar2(4000))""")
    except oracledb.DatabaseError as e:
        print("Table step skipped:", e)
    cur.execute("delete from docs")
    rows = [
        (1, "Backup policy", "Production databases are backed up nightly and kept for 30 days."),
        (2, "Access requests", "Request database access through the ticket system and get manager approval."),
        (3, "Batch loads", "The daily load sends validated records to the message queue and updates row status."),
        (4, "Migration notes", "Upgrade testing covers parity checks on row counts and key columns."),
    ]
    cur.executemany("insert into docs values (:1, :2, :3)", rows)
conn.commit()
conn.close()
print("Sample data ready")