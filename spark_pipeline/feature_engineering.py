from pyspark.sql.functions import *

def add_features(df):
    return (df
        .withColumn("ts", col("timestamp").cast("timestamp"))
        .withColumn("hour", hour("ts"))
        .withColumn("kwh", col("power_watts") / 1000.0)
        .withColumn("is_peak", when(col("hour").between(18, 22), 1).otherwise(0))
    )
