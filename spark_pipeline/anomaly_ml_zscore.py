from pyspark.sql.functions import avg, stddev, col

from pyspark.sql.functions import when, lit, try_divide

def zscore_anomaly_batch(df):
    stats = (
        df.groupBy("device_id")
          .agg(
              avg("power_watts").alias("mean"),
              stddev("power_watts").alias("std")
          )
    )

    joined = df.join(stats, "device_id")

    return (
        joined
        .withColumn(
            "z_score",
            when(col("std").isNull(), lit(0.0))         # not enough samples
            .when(col("std") == 0, lit(0.0))            # constant readings
            .otherwise(
                try_divide(col("power_watts") - col("mean"), col("std"))
            )
        )
        .withColumn(
            "ml_anomaly",
            (col("z_score") > 3).cast("int")
        )
    )
