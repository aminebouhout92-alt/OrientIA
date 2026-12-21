
"""Agrégations Spark pour EduOrient AI."""

from pyspark.sql import functions as F

import config as cfg


def calculate_success_rates(df):
    """Calculer le taux de réussite par région et filière."""

    print("Calcul des taux de réussite...")

    result = (
        df.groupBy(
            "region",
            "filiere_inscrit"
        )
        .agg(
            (
                F.avg(F.col("success")) * 100
            ).alias("taux"),
            F.count("*").alias("effectif")
        )
        .withColumnRenamed(
            "filiere_inscrit",
            "filiere"
        )
        .withColumn(
            "taux",
            F.round(F.col("taux"), 2)
        )
        .orderBy(
            "region",
            "filiere"
        )
    )

    return result


def calculate_field_profiles(df):
    """Calculer le profil scolaire moyen de chaque filière."""

    print("Calcul des profils des filières...")

    aggregations = [
        F.round(
            F.avg(F.col(column)),
            2
        ).alias(column)
        for column in cfg.GRADE_COLS
    ]

    result = (
        df.filter(F.col("success") == 1)
        .groupBy("filiere_inscrit")
        .agg(*aggregations)
        .withColumnRenamed(
            "filiere_inscrit",
            "filiere"
        )
        .orderBy("filiere")
    )

    return result


def export_csv(df, filename):
    """Exporter un petit agrégat en CSV (écrit par le driver, local ou HDFS)."""
    cfg.APP_DIR.mkdir(parents=True, exist_ok=True)
    path = cfg.APP_DIR / filename
    df.toPandas().to_csv(path, index=False, encoding="utf-8-sig")
    df.write.mode("overwrite").parquet(f"{cfg.AGG_DIR}/{path.stem}")
    print(f"Fichier exporté : {path}")


def run(df):
    """Exécuter toutes les agrégations."""

    print("\n========== AGGREGATIONS EDUORIENT AI ==========")

    success_rates = calculate_success_rates(df)

    profiles = calculate_field_profiles(df)

    export_csv(
        success_rates,
        "taux_reussite.csv"
    )

    export_csv(
        profiles,
        "profils_filieres.csv"
    )

    print("Agrégations terminées avec succès.")

    return success_rates, profiles
