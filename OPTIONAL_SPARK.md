# Optional PySpark exercise

Spark is a separate, optional learning demonstration. The core training pipeline uses pandas and SQLite; **do not claim Spark is already part of training**.

## How to run (Windows)

1. Install and verify a compatible Java JDK for the installed PySpark release, then ensure `java -version` works. Check the matching PySpark official requirements for the versions you select.
2. Install Spark Python bindings in the existing project environment:

```powershell
.\.venv\Scripts\python.exe -m pip install pyspark
```

3. Execute a distributed-style batch aggregation locally:

```powershell
.\.venv\Scripts\python.exe optional_spark.py
```

4. Results go to `reports/spark_aggregates/` as Parquet files.

## Interview explanation

`SparkSession` creates a local execution engine; `groupBy(segment, product_id)` computes exposure volume, positive responses and mean acceptance. For real-scale workloads, ingest managed Parquet/Delta tables, partition by date, optimize shuffles, ensure time-correct joins, avoid collecting customer-level data to the driver, and manage lineage and access permissions.

Do not assert large-scale performance from this local example.
