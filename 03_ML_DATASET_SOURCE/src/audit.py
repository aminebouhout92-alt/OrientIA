
import pandas as pd
import numpy as np
from pathlib import Path

# Configuration
DATA_PATH = Path("data/raw/students.csv.gz")
REPORT_PATH = Path("data/reports")
CHUNK_SIZE = 100_000

REPORT_PATH.mkdir(parents=True, exist_ok=True)

NOTE_COLS = [
    "note_math", "note_physique_chimie", "note_svt",
    "note_sci_ing", "note_eco_gestion", "note_arabe",
    "note_francais", "note_anglais", "note_philo",
    "note_hist_geo"
]

NUMERIC_COLS = [
    "age_bac", "revenu_menage_mensuel_mad",
    "distance_etablissement_km",
    "moyenne_cc", "moyenne_regional",
    "moyenne_national", "moyenne_generale"
] + NOTE_COLS

CATEGORICAL_COLS = [
    "sexe", "region", "milieu", "type_lycee",
    "niveau_etudes_pere", "niveau_etudes_mere",
    "serie_bac", "mention", "filiere_voeu1",
    "filiere_inscrit", "statut_annee1"
]

print("DEBUT DE L'AUDIT")

# Détection du séparateur
sample = pd.read_csv(DATA_PATH, nrows=5, sep=None, engine="python")
print("\nColonnes détectées :")
print(sample.columns.tolist())

# Lecture par blocs pour limiter la mémoire
missing = {}
invalid_notes = {}
category_values = {}
numeric_min = {}
numeric_max = {}
status_counts = {}
total_rows = 0
formula_errors = 0
duplicate_ids = 0
unique_ids = set()

for chunk in pd.read_csv(
    DATA_PATH,
    sep=None,
    engine="python",
    chunksize=CHUNK_SIZE
):
    total_rows += len(chunk)

    # Valeurs manquantes
    for col in chunk.columns:
        missing[col] = missing.get(col, 0) + chunk[col].isna().sum()

    # Identifiants
    if "student_id" in chunk.columns:
        ids = chunk["student_id"].dropna()
        duplicate_ids += ids.duplicated().sum()
        duplicate_ids += ids[ids.isin(unique_ids)].shape[0]
        unique_ids.update(ids.tolist())

    # Notes hors intervalle
    for col in NOTE_COLS:
        if col in chunk.columns:
            values = pd.to_numeric(chunk[col], errors="coerce")
            invalid_notes[col] = (
                invalid_notes.get(col, 0)
                + ((values < 0) | (values > 20)).sum()
            )

    # Valeurs numériques min/max
    for col in NUMERIC_COLS:
        if col in chunk.columns:
            values = pd.to_numeric(chunk[col], errors="coerce")
            if values.notna().any():
                numeric_min[col] = min(
                    numeric_min.get(col, float("inf")),
                    values.min()
                )
                numeric_max[col] = max(
                    numeric_max.get(col, float("-inf")),
                    values.max()
                )

    # Répartition des catégories
    for col in CATEGORICAL_COLS:
        if col in chunk.columns:
            counts = chunk[col].value_counts(dropna=False)
            category_values.setdefault(col, {})
            for value, count in counts.items():
                category_values[col][str(value)] = (
                    category_values[col].get(str(value), 0) + count
                )

    # Répartition du statut
    if "statut_annee1" in chunk.columns:
        counts = chunk["statut_annee1"].value_counts()
        for value, count in counts.items():
            status_counts[value] = status_counts.get(value, 0) + count

    # Vérification de la formule de moyenne générale
    required = [
        "moyenne_cc", "moyenne_regional",
        "moyenne_national", "moyenne_generale"
    ]

    if all(c in chunk.columns for c in required):
        expected = (
            0.25 * chunk["moyenne_cc"]
            + 0.25 * chunk["moyenne_regional"]
            + 0.50 * chunk["moyenne_national"]
        )
        diff = (expected - chunk["moyenne_generale"]).abs()
        formula_errors += (diff > 0.03).sum()

# Rapport final
print("\n========== AUDIT GLOBAL ==========")
print("Nombre de lignes :", total_rows)
print("Identifiants uniques :", len(unique_ids))
print("Identifiants dupliqués :", duplicate_ids)

print("\n========== VALEURS MANQUANTES ==========")
missing_df = pd.DataFrame({
    "colonne": list(missing.keys()),
    "missing": list(missing.values())
})
missing_df["pourcentage"] = (
    missing_df["missing"] / total_rows * 100
)
print(missing_df.sort_values("pourcentage", ascending=False))

missing_df.to_csv(REPORT_PATH / "missing_values.csv", index=False)

print("\n========== NOTES INVALIDES ==========")
print(invalid_notes)

print("\n========== MIN / MAX ==========")
for col in numeric_min:
    print(col, numeric_min[col], numeric_max[col])

print("\n========== CATEGORIES ==========")
for col, values in category_values.items():
    print(f"\n{col}:")
    print(values)

print("\n========== STATUTS ==========")
print(status_counts)

print("\n========== FORMULE ==========")
print("Nombre de moyennes incohérentes :", formula_errors)

# Exporter le rapport catégoriel
pd.DataFrame([
    {"colonne": col, "valeur": value, "effectif": count}
    for col, values in category_values.items()
    for value, count in values.items()
]).to_csv(REPORT_PATH / "categories.csv", index=False)

print("\nAUDIT TERMINE")
