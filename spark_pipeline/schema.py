from pyspark.sql.types import *

event_schema = StructType([
    StructField("timestamp", StringType()),
    StructField("device_id", StringType()),
    StructField("appliance_type", StringType()),
    StructField("room", StringType()),
    StructField("state", StringType()),
    StructField("occupancy", StringType()),
    StructField("power_watts", DoubleType()),
    StructField("voltage", DoubleType()),
    StructField("current", DoubleType())
])
