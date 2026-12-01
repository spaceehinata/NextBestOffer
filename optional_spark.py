"""Optional local Spark batch aggregation, independent of the ML pipeline."""
from pathlib import Path
import pandas as pd
from src.model import load_tables


def main():
    try:
        from pyspark.sql import SparkSession
        import pyspark.sql.functions as F
    except ImportError as e:
        raise SystemExit("Install optional PySpark with: py -m pip install pyspark") from e

    root = Path(__file__).resolve().parent
    customers, products, offers, _ = load_tables()
    spark = SparkSession.builder.master("local[2]").appName("NextBestOffer-Demo").getOrCreate()
    try:
        sdf = spark.createDataFrame(offers.merge(customers[["customer_id", "segment"]], on="customer_id"))
        agg = sdf.groupBy("segment", "product_id").agg(
            F.count("*").alias("offers"),
            F.sum("accepted").alias("accepted"),
            F.avg("accepted").alias("acceptance_rate"),
        ).orderBy("segment", "product_id")
        out = root / "reports" / "spark_aggregates"
        agg.coalesce(1).write.mode("overwrite").parquet(str(out))
        agg.show(20, truncate=False)
        print("Saved optional PySpark batch output:", out)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
