# ---- Python 3.13 Compatibility Patch ----
import spark_patch

import os
from pathlib import Path

# ---- Windows Hadoop Runtime ----
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["hadoop.home.dir"] = r"C:\hadoop"
os.environ["PATH"] += r";C:\hadoop\bin"

# ---- Spark 4.x Kafka Connector ----
os.environ["PYSPARK_SUBMIT_ARGS"] = (
    "--packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.0 "
    "pyspark-shell"
)

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, to_timestamp

# ---- Pipeline Modules ----
from schema import event_schema
from feature_engineering import add_features
from anomaly_rules import apply_rule_flags
from cost_insights import recommend_actions
from anomaly_ml_zscore import zscore_anomaly_batch
from sqlite_sink import write_to_sqlite




# ---- Create Spark Session ----
spark = (
    SparkSession.builder
    .appName("EnergyDigitalTwin")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.streaming.stopGracefullyOnShutdown", "true")
    .config("spark.driver.host", "127.0.0.1")
    .config("spark.executor.id", "driver")
    .config("spark.network.timeout", "600s")
    .config("spark.sql.streaming.metricsEnabled", "false")
    .config("spark.executor.heartbeatInterval", "30s")

    # Kafka streaming stability fixes
    .config("spark.sql.streaming.kafka.allowMetrics", "false")
    .config("spark.sql.streaming.kafka.consumer.pollTimeoutMs", "2000")
    .config("spark.sql.streaming.noDataProgressEventInterval", "10s")
    .config("spark.sql.streaming.kafka.allowNonConsecutiveOffsets", "true")
    .config("spark.sql.streaming.kafka.enableProgress", "false")

    .getOrCreate()
)


print(" Spark Streaming Pipeline Started")


# ---- Read Kafka Stream ----
raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "iot.energy.events")
    .option("startingOffsets", "latest")
    .load()
)


# ---- Parse Kafka JSON ----
events = (
    raw.selectExpr("CAST(value AS STRING) AS json")
       .select(from_json("json", event_schema).alias("d"))
       .select("d.*")
)

# ---- Create event-time column ----
events = events.withColumn("ts", to_timestamp(col("timestamp")))

# ---- (Optional) Source watermark only ----
events_wm = events.withWatermark("ts", "10 minutes")


# ---- Processing Pipeline (NO aggregations here) ----
features = add_features(events_wm)
rules    = apply_rule_flags(features)


# ---- foreachBatch Execution ----
def process_batch(batch_df, batch_id):
    print(f"\n Processing batch {batch_id} ...")

    # Run ML + z-score inside batch context
    scored = zscore_anomaly_batch(batch_df)

    enriched = recommend_actions(scored)

    write_to_sqlite(enriched, batch_id)

    print(f" Batch {batch_id} saved\n")


query = (
    rules.writeStream
    .foreachBatch(process_batch)
    .outputMode("append")     # always valid now
    .option("checkpointLocation", "./db/checkpoints/")
    .start()
)

query.awaitTermination()
