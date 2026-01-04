import sqlite3

DB_PATH = "./db/energy_twin.db"


def write_to_sqlite(df, batch_id):

    if df.isEmpty():
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS energy_insights (
            timestamp TEXT,
            device_id TEXT,
            appliance_type TEXT,
            room TEXT,
            power_watts REAL,
            kwh REAL,
            rule_anomaly TEXT,
            ml_anomaly INTEGER,
            recommendation TEXT,
            batch_id INTEGER
        )
    """)

    rows = [
        (
            r["timestamp"],
            r["device_id"],
            r["appliance_type"],
            r["room"],
            r["power_watts"],
            r["kwh"],
            r["rule_anomaly"],
            r["ml_anomaly"],
            r["recommendation"],
            batch_id
        )
        for r in df.collect()
    ]

    cur.executemany("""
        INSERT INTO energy_insights
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, rows)

    conn.commit()
    conn.close()

    print(f"💾 Saved {len(rows)} records (batch={batch_id})")
