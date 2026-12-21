
import pandas as pd
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "raw" / "students.csv.gz"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_PATH = OUTPUT_DIR / "students_clean.parquet"

CHUNK_SIZE = 100_000

# ==========================================
# COLONNES
# ==========================================

CATEGORICAL_COLUMNS = [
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

PARENT_COLUMNS = [
    "niveau_etudes_pere",
    "niveau_etudes_mere"
]

# ==========================================
# PREPARATION
# ==========================================

def clean_chunk(df):

    # Normaliser les espaces dans les colonnes textuelles
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # Valeurs manquantes des parents
    for col in PARENT_COLUMNS:
        if col in df.columns:
            df[col] = df[col].fillna("Non renseigne")

    # Vérifier la cible
    df["success"] = pd.to_numeric(
        df["success"], errors="coerce"
    )

    # Vérifier la cohérence de la cible avec le statut
    expected = df["statut_annee1"].map({
        "valide": 1,
        "redouble": 0,
        "abandon": 0
    })

    if expected.isna().any():
        raise ValueError("Statut inconnu détecté.")

    if not df["success"].equals(expected.astype("int64")):
        raise ValueError("Incohérence entre statut et success.")

    # Vérifier les notes : conserver les NaN
    note_columns = [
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

    for col in note_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

        invalid = df[col].notna() & (
            (df[col] < 0) | (df[col] > 20)
        )

        if invalid.any():
            raise ValueError(f"Note invalide dans {col}")

    return df


# ==========================================
# EXECUTION
# ==========================================


import pyarrow as pa
import pyarrow.parquet as pq

def main():

    print("DEBUT DU PREPROCESSING")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_PATH.exists():
        OUTPUT_PATH.unlink()

    writer = None
    total_rows = 0

    try:
        for i, chunk in enumerate(
            pd.read_csv(INPUT_PATH, chunksize=CHUNK_SIZE)
        ):

            chunk = clean_chunk(chunk)

            table = pa.Table.from_pandas(
                chunk,
                preserve_index=False
            )

            if writer is None:
                writer = pq.ParquetWriter(
                    OUTPUT_PATH,
                    table.schema,
                    compression="snappy"
                )

            writer.write_table(table)

            total_rows += len(chunk)

            print(
                f"Lot {i + 1} terminé : {total_rows:,} lignes"
            )

    finally:
        if writer is not None:
            writer.close()

    print("\nPREPROCESSING TERMINE")
    print(f"Total : {total_rows:,}")
    print(f"Fichier : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
