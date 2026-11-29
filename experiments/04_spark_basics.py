from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("semantic-lakehouse-ai")
    .master("local[*]")
    .getOrCreate()
)

print("Spark version:", spark.version)
print("Scala version:", spark._jvm.scala.util.Properties.versionNumberString())

spark.stop()