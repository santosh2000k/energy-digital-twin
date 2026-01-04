import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "db" / "energy_twin.db"


def load_table(limit=5000):
    if not DB_PATH.exists():
        return pd.DataFrame()

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        f"""
        SELECT *
        FROM energy_insights
        ORDER BY timestamp DESC
        LIMIT {limit}
        """,
        conn
    )

    conn.close()

    if df.empty:
        return df

    # normalize timestamps safely
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # fallback alias for compatibility
    df.rename(columns={"timestamp": "ts"}, inplace=True)

    return df
