
"""Configuration du pipeline Big Data EduOrient AI."""

import os
from pathlib import Path

# Racine du projet EduOrientAI_Complete
PROJECT_ROOT = Path(
    os.getenv(
        "ORIENTIA_PROJECT_ROOT",
        str(Path(__file__).resolve().parents[3]),
    )
).resolve()

# Dossier du pipeline Spark
ROOT = Path(__file__).resolve().parents[1]

# Dataset source : 1 million d'étudiants
DATASET_ROOT = PROJECT_ROOT / "03_ML_DATASET_SOURCE"
RAW_FILE = "students.csv"
RAW_LOCAL_PATH = DATASET_ROOT / "data" / "raw" / RAW_FILE

# Mode d'exécution
MODE = os.getenv("ORIENTIA_MODE", "local").lower()

HDFS_URI = os.getenv(
    "ORIENTIA_HDFS_URI",
    "hdfs://namenode:9000"
)

SPARK_MASTER = os.getenv(
    "ORIENTIA_SPARK_MASTER",
    "local[*]"
)

if MODE == "hdfs":
    RAW_PATH = f"{HDFS_URI}/orientia/raw/{RAW_FILE}"
    CLEAN_PATH = f"{HDFS_URI}/orientia/processed/clean"
    AGG_DIR = f"{HDFS_URI}/orientia/processed/spark_out"
else:
    RAW_PATH = RAW_LOCAL_PATH.resolve().as_uri()

    CLEAN_PATH = (
        ROOT / "data" / "processed" / "spark_clean"
    ).as_uri()

    AGG_DIR = (
        ROOT / "data" / "processed" / "spark_out"
    ).as_uri()

# Sorties temporaires : on protège les anciens CSV de l'application
APP_ROOT = PROJECT_ROOT / "01_APPLICATION_GITHUB"

APP_DIR = APP_ROOT / "data" / "integration_staging"

QUALITY_REPORT = APP_DIR / "rapport_qualite.json"

# Notes scolaires utilisées pour les profils des filières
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

# Colonnes nécessaires aux agrégations
REQUIRED_COLS = [
    "student_id",
    "region",
    "filiere_inscrit",
    "success",
    *GRADE_COLS,
]
