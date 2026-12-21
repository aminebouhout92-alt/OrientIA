
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data/processed/students_clean.parquet"
REPORT_DIR = BASE_DIR / "data/reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("CHARGEMENT DES DONNEES...")

columns = [
    "success",
    "serie_bac",
    "filiere_inscrit",
    "sexe",
    "milieu",
    "type_lycee",
    "moyenne_cc",
    "moyenne_regional",
    "moyenne_national",
    "moyenne_generale",
    "age_bac"
]

df = pd.read_parquet(DATA_PATH, columns=columns)

# ==========================================
# 1. SERIE BAC ET FILIERE
# ==========================================

print("\n=== REUSSITE PAR SERIE ET FILIERE ===")

cross_analysis = (
    df.groupby(["serie_bac", "filiere_inscrit"])
    .agg(
        effectif=("success", "size"),
        taux_reussite=("success", "mean")
    )
    .reset_index()
)

cross_analysis["taux_reussite"] *= 100

# Garder les groupes suffisamment représentés
cross_analysis = cross_analysis[
    cross_analysis["effectif"] >= 100
]

cross_analysis = cross_analysis.sort_values(
    "taux_reussite",
    ascending=False
)

print(cross_analysis.head(20).round(2))

cross_analysis.to_csv(
    REPORT_DIR / "success_by_serie_filiere.csv",
    index=False
)

# ==========================================
# 2. SEXE, MILIEU ET TYPE DE LYCEE
# ==========================================

print("\n=== REUSSITE SELON LES CARACTERISTIQUES ===")

for column in ["sexe", "milieu", "type_lycee"]:

    result = (
        df.groupby(column)
        .agg(
            effectif=("success", "size"),
            taux_reussite=("success", "mean")
        )
    )

    result["taux_reussite"] *= 100

    print(f"\n--- {column} ---")
    print(result.round(2))

    result.to_csv(
        REPORT_DIR / f"success_by_{column}.csv"
    )

# ==========================================
# 3. ANALYSE DES CORRELATIONS
# ==========================================

print("\n=== CORRELATIONS ===")

numeric_columns = [
    "success",
    "age_bac",
    "moyenne_cc",
    "moyenne_regional",
    "moyenne_national",
    "moyenne_generale"
]

correlations = df[numeric_columns].corr()

print(correlations.round(3))

correlations.to_csv(
    REPORT_DIR / "correlations.csv"
)

print("\nEDA COMPLEMENTAIRE TERMINEE")
