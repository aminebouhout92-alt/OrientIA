
"""Ingestion et nettoyage du dataset EduOrient AI."""

import json
from pathlib import Path

from pyspark.sql import functions as F
from pyspark.sql.types import StringType

import config as cfg


# Colonnes textuelles à nettoyer
TEXT_COLS = [
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "cours_soutien",
    "niveau_etudes_pere",
    "niveau_etudes_mere",
    "quartile_revenu",
    "serie_bac",
    "mention",
    "filiere_voeu1",
    "admis_voeu1",
    "filiere_inscrit",
    "boursier",
    "statut_annee1",
]

# Colonnes numériques
NUMERIC_COLS = [
    "age_bac",
    "revenu_menage_mensuel_mad",
    "note_math",
    "note_physique_chimie",
    "note_svt",
    "note_sci_ing",
    "note_eco_gestion",
    "note_arabe",
    "note_francais",
    "note_anglais",
    "note_philo",
    "note_hist_geo",
    "moyenne_cc",
    "moyenne_regional",
    "moyenne_national",
    "moyenne_generale",
    "distance_etablissement_km",
    "success",
]

KEY_COLS = [
    "student_id",
    "region",
    "filiere_inscrit",
    "success",
]

GRADE_COLS = [
    "note_math",
    "note_physique_chimie",
    "note_svt",
    "note_sci_ing",
    "note_eco_gestion",
    "note_arabe",
    "note_francais",
    "note_anglais",
    "note_philo",
    "note_hist_geo",
]

AVERAGE_COLS = [
    "moyenne_cc",
    "moyenne_regional",
    "moyenne_national",
    "moyenne_generale",
]

RANGES = {
    "age_bac": (15, 30),
    "revenu_menage_mensuel_mad": (0, None),
    "distance_etablissement_km": (0, None),
    "success": (0, 1),
}

for column in GRADE_COLS + AVERAGE_COLS:
    RANGES[column] = (0, 20)


def read_raw(spark):
    """Lire le nouveau dataset CSV."""

    print("Lecture du dataset students.csv...")

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .option("encoding", "UTF-8")
        .option("mode", "PERMISSIVE")
        .csv(cfg.RAW_PATH)
    )

    if not df.columns:
        raise ValueError("Le dataset est vide ou illisible.")

    missing = [
        col for col in cfg.REQUIRED_COLS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Colonnes obligatoires manquantes : {missing}"
        )

    print(f"Colonnes détectées : {len(df.columns)}")

    return df


def clean(df):
    """Nettoyer les données et convertir les types."""

    print("Nettoyage du dataset...")

    # Nettoyage des espaces dans les colonnes texte
    for column in TEXT_COLS:
        if column in df.columns:
            if isinstance(
                df.schema[column].dataType,
                StringType
            ):
                df = df.withColumn(
                    column,
                    F.trim(F.col(column))
                )

                df = df.withColumn(
                    column,
                    F.when(
                        F.col(column) == "",
                        None
                    ).otherwise(F.col(column))
                )

    # Conversion des colonnes numériques
    for column in NUMERIC_COLS:
        if column in df.columns:
            df = df.withColumn(
                column,
                F.col(column).cast("double")
            )

    # Suppression des doublons
    df = df.dropDuplicates(["student_id"])

    # Suppression des lignes sans informations essentielles
    df = df.dropna(subset=KEY_COLS)

    # Filtrage des valeurs numériques hors limites
    for column, limits in RANGES.items():
        if column not in df.columns:
            continue

        minimum, maximum = limits

        # Une valeur absente (matière hors série) n'est pas une anomalie.
        valid = F.col(column) >= minimum
        if maximum is not None:
            valid = valid & (F.col(column) <= maximum)
        df = df.filter(F.col(column).isNull() | valid)

    return df


def quality_report(df, initial, doublons):
    """Générer un rapport de qualité des données."""

    print("Génération du rapport de qualité...")

    total = df.count()

    if total == 0:
        raise ValueError("Aucune ligne valide après nettoyage.")
    null_counts = df.select(
        [F.count(F.when(F.col(c).isNull(), 1)).alias(c) for c in df.columns]
    ).first().asDict()

    report = {
        "nombre_lignes": total,
        "nombre_colonnes": len(df.columns),
        "colonnes": df.columns,
        "valeurs_nulles": null_counts,
        "lignes_initiales": initial,
        "lignes_supprimees": initial - total,
        "doublons_student_id": doublons,
        "source": cfg.RAW_FILE,
    }

    report_path = Path(cfg.QUALITY_REPORT)
    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Rapport enregistré : {report_path}")

    return report


def run(spark):
    """Exécuter toute l'étape d'ingestion."""

    print("\n========== INGESTION EDUORIENT AI ==========")

    raw_df = read_raw(spark)

    initial_count = raw_df.count()

    print(f"Lignes initiales : {initial_count}")

    doublons = initial_count - raw_df.select("student_id").distinct().count()
    clean_df = clean(raw_df).cache()

    final_count = clean_df.count()

    print(f"Lignes après nettoyage : {final_count}")
    print(f"Lignes supprimées : {initial_count - final_count}")

    quality_report(clean_df, initial_count, doublons)

    # Sauvegarde dans un nouveau dossier Parquet
    print("Sauvegarde du dataset nettoyé...")

    (
        clean_df.write
        .mode("overwrite")
        .parquet(cfg.CLEAN_PATH)
    )

    print("Ingestion terminée avec succès.")

    return clean_df
