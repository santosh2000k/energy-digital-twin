
# Energy Digital Twin — Streaming Analytics Pipeline

This project implements a real‑time Energy Usage Digital Twin using Apache Spark Structured Streaming, Kafka, and SQLite. The pipeline ingests IoT appliance telemetry data, performs feature engineering, rule‑based anomaly detection, z‑score ML anomaly scoring, and stores enriched insights to a local SQLite database for dashboard visualization.

---

## Project Architecture

1. IoT Simulator publishes appliance telemetry to Kafka topic `iot.energy.events`
2. Spark Structured Streaming consumes events
3. Feature engineering and anomaly detection are applied
4. Results are written to SQLite
5. Streamlit dashboard visualizes insights

---

## Technologies Used

- Python 3.13
- Apache Spark 4.x (Structured Streaming)
- Kafka 3.x
- SQLite
- Pandas
- Streamlit
- Plotly

---

## Repository Structure

```
spark_pipeline/
 ├─ stream_processor.py
 ├─ feature_engineering.py
 ├─ anomaly_rules.py
 ├─ anomaly_ml_zscore.py
 ├─ cost_insights.py
 ├─ schema.py
 ├─ sqlite_sink.py

dashboard/
 ├─ dashboard_app.py
 ├─ db_utils.py
 ├─ styles.css

db/
 ├─ energy_twin.db
 ├─ checkpoints/
```

---

## Spark Streaming Pipeline

The streaming processor performs:

- Kafka ingestion
- JSON parsing
- Event‑time watermarking
- Feature engineering
- Rule‑based anomaly detection
- Z‑score anomaly detection (per device)
- Cost‑saving recommendation tagging
- Batch persistence to SQLite

Data is written using `foreachBatch` to ensure strong consistency.

---

## SQLite Output Tables

### Table: `energy_insights`

| Column | Type | Description |
|-------|------|------------|
| timestamp | TEXT | Event timestamp |
| device_id | TEXT | Appliance identifier |
| appliance_type | TEXT | Device category |
| room | TEXT | Room location |
| power_watts | REAL | Instant power draw |
| kwh | REAL | Power converted to kWh |
| rule_anomaly | TEXT | Rule‑based anomaly flag |
| ml_anomaly | INTEGER | ML anomaly flag |
| recommendation | TEXT | Cost‑saving guidance |
| batch_id | INTEGER | Streaming batch identifier |

---

## Streamlit Dashboard

The dashboard displays:

- Power consumption trends
- Appliance usage distribution
- Rule‑based anomaly events
- Cost‑saving recommendations
- Per‑device filtering
- Recent historical window

Dashboard reads from:

```
./db/energy_twin.db
```

Ensure the Spark pipeline is running before loading dashboard.

---

## Running the Pipeline

### Start Kafka and Topic

Ensure Kafka broker is running and topic exists:

```
iot.energy.events
```

### Start Spark Streaming Processor

```
python spark_pipeline/stream_processor.py
```

### Start Dashboard

```
streamlit run dashboard/dashboard_app.py
```

---

## Troubleshooting Notes

If you encounter streaming mode errors, ensure:

- Watermark is applied only at source
- Output mode remains `append`
- Aggregations run inside `foreachBatch`
- SQLite writes occur per‑batch

If `DIVIDE_BY_ZERO` occurs, it is automatically handled in the z‑score logic using `try_divide` to avoid crashes.

---

## Future Enhancements

- TimescaleDB or DuckDB instead of SQLite
- Real‑time notification alerts
- Appliance behavioral learning model
- Household energy optimization agent

---

## License

This project is provided for educational and research purposes.
