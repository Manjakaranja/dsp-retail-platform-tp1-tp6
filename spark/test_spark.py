from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("Test Retail") \
	.master("local[2]").getOrCreate()
spark.range(10).show()
spark.stop()
