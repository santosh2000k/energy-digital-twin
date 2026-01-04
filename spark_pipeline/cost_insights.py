from pyspark.sql.functions import when, col

def recommend_actions(df):
    return df.withColumn(
        "recommendation",
        when(col("rule_anomaly")=="Standby Leakage",
             "Turn off idle appliance or use smart plug")
        .when((col("is_peak")==1) & (col("power_watts")>800),
             "Shift usage to off-peak hours to reduce cost")
        .otherwise("Optimal usage")
    )
