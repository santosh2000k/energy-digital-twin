from pyspark.sql.functions import avg, stddev, col

def zscore_anomaly(batch_df, batch_id):
    """
    Runs ML anomaly logic per-microbatch
    (prevents streaming-streaming joins)
    """

    stats = (
        batch_df.groupBy("device_id")
        .agg(
            avg("power_watts").alias("mean"),
            stddev("power_watts").alias("std")
        )
    )

    enriched = (
        batch_df.join(stats, "device_id", "left")
        .withColumn(
            "z_score",
            (col("power_watts") - col("mean")) / col("std")
        )
        .withColumn(
            "ml_anomaly",
            (col("z_score") > 3).cast("int")
        )
    )

    return enriched
