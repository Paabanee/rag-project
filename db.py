import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

def connect(admin=False):
    prefix = "ORA_ADMIN" if admin else "ORA"
    return oracledb.connect(
        user=os.environ[f"{prefix}_USER"],
        password=os.environ[f"{prefix}_PASSWORD"],
        dsn=os.environ["ORA_DSN"],
    )