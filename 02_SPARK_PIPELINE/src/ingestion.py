"""Tâches 10 et 11 : ingestion, nettoyage et contrôles qualité (PySpark)."""
import json

from pyspark.sql import DataFrame, SparkSession, functions as F
from pyspark.sql.types import (DoubleType, IntegerType, StringType,
                               StructField, StructType)

import config as cfg

# Schéma explicite : plus rapide qu'inferSchema et détecte les colonnes manquantes.
SCHEMA = StructType([
    StructField("student_id", IntegerType()),
    StructField("region", StringType()),
    StructField("age", IntegerType()),
    StructField("bac_type", StringType()),
    StructField("bac_average", DoubleType()),
    StructField("math_score", DoubleType()),
    StructField("physics_score", DoubleType()),
    StructField("svt_score", DoubleType()),
    StructField("french_score", DoubleType()),
    StructField("english_score", DoubleType()),
    StructField("economics_score", DoubleType()),
    StructField("study_hours_week", IntegerType()),
    StructField("attendance_rate", IntegerType()),
    StructField("chosen_field", StringType()),
    StructField("institution_type", StringType()),
    StructField("success", IntegerType()),
    StructField("employment_rate_field", DoubleType()),
    StructField("satisfaction_score", IntegerType()),
    StructField("choice_reason", StringType()),
])

TEXT_COLS = ["region", "bac_type", "chosen_field", "institution_type", "choice_reason"]
KEY_COLS = ["student_id", "region", "chosen_field", "success"]

# colonne -> (min, max) autorisés
RANGES = {
    **{c: (0, 20) for c in cfg.GRADE_COLS},
    "bac_average": (0, 20),
    "age": (15, 30),
    "attendance_rate": (0, 100),
    "study_hours_week": (0, 80),
    "success": (0, 1),
    "satisfaction_score": (1, 5),
    "employment_rate_field": (0, 100),
}


def get_spark() -> SparkSession:
    return (SparkSession.builder.appName("OrientIA")
            .master(cfg.SPARK_MASTER)
            .config("spark.sql.shuffle.partitions", "8")
            .config("spark.hadoop.dfs.replication", "1")  # 1 seul datanode
            .getOrCreate())


def read_raw(spark: SparkSession) -> DataFrame:
    return (spark.read.option("header", True).option("encoding", "UTF-8")
            .schema(SCHEMA).csv(cfg.RAW_PATH))


def _bad_range(col: str):
    lo, hi = RANGES[col]
    return F.col(col).isNotNull() & ((F.col(col) < lo) | (F.col(col) > hi))


def quality_report(df: DataFrame) -> dict:
    """Mesure les problèmes sur les données brutes (avant nettoyage)."""
    n = df.count()
    exprs = [F.count(F.when(F.col(c).isNull(), 1)).alias(f"null_{c}") for c in df.columns]
    exprs += [F.count(F.when(_bad_range(c), 1)).alias(f"range_{c}") for c in RANGES]
    exprs += [F.count(F.when(F.col(c) != F.trim(F.col(c)), 1)).alias(f"space_{c}") for c in TEXT_COLS]
    row = df.agg(*exprs).first().asDict()
    return {
        "lignes_brutes": n,
        "doublons_exacts": n - df.dropDuplicates().count(),
        "doublons_student_id": n - df.select("student_id").distinct().count(),
        "valeurs_nulles": {c: row[f"null_{c}"] for c in df.columns if row[f"null_{c}"]},
        "valeurs_hors_bornes": {c: row[f"range_{c}"] for c in RANGES if row[f"range_{c}"]},
        "espaces_parasites": {c: row[f"space_{c}"] for c in TEXT_COLS if row[f"space_{c}"]},
        "modalites": {c: df.select(c).distinct().count() for c in TEXT_COLS},
    }


def clean(df: DataFrame) -> DataFrame:
    """Trim, doublons, clés nulles, valeurs hors bornes."""
    for c in TEXT_COLS:
        df = df.withColumn(c, F.trim(F.col(c)))
    df = df.dropDuplicates(["student_id"]).dropna(subset=KEY_COLS)
    for c in RANGES:
        df = df.filter(F.col(c).isNull() | ~_bad_range(c))
    return df


def run(spark: SparkSession) -> DataFrame:
    raw = read_raw(spark).cache()
    report = quality_report(raw)
    df = clean(raw)
    report["lignes_propres"] = df.count()
    report["lignes_supprimees"] = report["lignes_brutes"] - report["lignes_propres"]
    cfg.QUALITY_REPORT.parent.mkdir(parents=True, exist_ok=True)
    cfg.QUALITY_REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    df.write.mode("overwrite").parquet(cfg.CLEAN_PATH)
    return df


if __name__ == "__main__":
    s = get_spark()
    run(s)
    s.stop()
