from pyspark.sql.functions import when, col

def apply_rule_flags(df):
    return df.withColumn(
        "rule_anomaly",
        when((col("state")=="OFF") & (col("power_watts") > 30), "Standby Leakage")
        .when((col("is_peak")==1) & (col("power_watts") > 1000), "Peak Overload")
        .otherwise("Normal")
    )
