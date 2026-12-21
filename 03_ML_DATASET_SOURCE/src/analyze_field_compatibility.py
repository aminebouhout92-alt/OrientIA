
import pandas as pd
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"
REPORT_DIR = BASE_DIR / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet(
    DATA_PATH,
    columns=["serie_bac", "filiere_inscrit", "success"]
)

print("Dimensions :", df.shape)


# ==========================================
# 1. DISTRIBUTION DES FILIERES PAR SERIE
# ==========================================

print("\n========== DISTRIBUTION DES FILIERES PAR SERIE ==========")

distribution = (
    df.groupby(["serie_bac", "filiere_inscrit"])
    .size()
    .reset_index(name="nombre_etudiants")
)

# Pourcentage du choix de chaque filiere dans sa serie
distribution["pourcentage_dans_serie"] = (
    distribution["nombre_etudiants"]
    / distribution.groupby("serie_bac")["nombre_etudiants"].transform("sum")
    * 100
)

distribution["pourcentage_dans_serie"] = (
    distribution["pourcentage_dans_serie"].round(2)
)

distribution = distribution.sort_values(
    ["serie_bac", "pourcentage_dans_serie"],
    ascending=[True, False]
)

print("\n20 premieres lignes :")
print(distribution.head(20).to_string(index=False))


# ==========================================
# 2. MATRICE SERIE × FILIERE
# ==========================================

print("\n========== MATRICE DE DISTRIBUTION ==========")

matrix = pd.crosstab(
    df["serie_bac"],
    df["filiere_inscrit"],
    normalize="index"
) * 100

matrix = matrix.round(2)

matrix.to_csv(
    REPORT_DIR / "field_distribution_by_serie_matrix.csv",
    encoding="utf-8-sig"
)


# ==========================================
# 3. TOP 5 FILIERES PAR SERIE
# ==========================================

print("\n========== TOP 5 FILIERES PAR SERIE ==========")

top5 = (
    distribution
    .groupby("serie_bac", group_keys=False)
    .head(5)
)

print(top5.to_string(index=False))

top5.to_csv(
    REPORT_DIR / "top5_fields_by_serie.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 4. TAUX DE REUSSITE PAR SERIE ET FILIERE
# ==========================================

print("\n========== TAUX DE REUSSITE PAR GROUPE ==========")

success_analysis = (
    df.groupby(["serie_bac", "filiere_inscrit"])
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
    .reset_index()
)

success_analysis["taux_reussite"] *= 100

success_analysis["taux_reussite"] = (
    success_analysis["taux_reussite"].round(2)
)

success_analysis.to_csv(
    REPORT_DIR / "success_by_serie_and_field.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 5. SAUVEGARDE
# ==========================================

distribution.to_csv(
    REPORT_DIR / "field_distribution_by_serie.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFICHIERS GENERES :")
print("- field_distribution_by_serie.csv")
print("- field_distribution_by_serie_matrix.csv")
print("- top5_fields_by_serie.csv")
print("- success_by_serie_and_field.csv")

print("\nANALYSE TERMINEE.")
