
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
        df.groupBy("filiere_inscrit")
        .agg(*aggregations)
        .withColumnRenamed(
            "filiere_inscrit",
            "filiere"
        )
        .orderBy("filiere")
    )

    return result


def export_csv(df, filename):
    """Exporter un DataFrame Spark vers un CSV unique."""

    output_path = cfg.APP_DIR / filename

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_path = cfg.APP_DIR / f"_tmp_{filename}"

    (
        df.coalesce(1)
        .write
        .mode("overwrite")
        .option("header", True)
        .option("encoding", "UTF-8")
        .option("emptyValue", "")
        .csv(temp_path.as_posix())
    )

    # Récupérer le CSV généré par Spark
    part_files = list(temp_path.glob("part-*.csv"))

    if not part_files:
        raise FileNotFoundError(
            f"Aucun fichier CSV généré dans {temp_path}"
        )

    # Remplacer uniquement le fichier de sortie ciblé
    if output_path.exists():
        output_path.unlink()

    part_files[0].replace(output_path)

    # Supprimer le dossier temporaire
    import shutil
    shutil.rmtree(temp_path)

    print(f"Fichier exporté : {output_path}")

    return output_path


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
