
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("semantic-lakehouse-iceberg")
    .master("local[*]")
    .config(
        "spark.jars.packages",
        "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.12.0"
    )
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
    )
    .config(
        "spark.sql.catalog.local",
        "org.apache.iceberg.spark.SparkCatalog"
    )
    .config("spark.sql.catalog.local.type", "hadoop")
    .config(
        "spark.sql.catalog.local.warehouse",
        "data/warehouse/iceberg"
    )
    .getOrCreate()
)
print(
    "Hadoop version:",
    spark._jvm.org.apache.hadoop.util.VersionInfo.getVersion()
)

print("Spark:", spark.version)

spark.sql("""
    CREATE NAMESPACE IF NOT EXISTS local.sales
""")

spark.sql("SHOW NAMESPACES IN local").show()

spark.stop()

