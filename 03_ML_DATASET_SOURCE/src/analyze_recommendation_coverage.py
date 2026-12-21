
import pandas as pd
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"

OUTPUT_DIR = BASE_DIR / "data" / "reports"

MIN_STUDENTS = 100

# ==========================================
# CHARGEMENT DES DONNEES
# ==========================================

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet(
    DATA_PATH,
    columns=[
        "serie_bac",
        "filiere_inscrit",
        "success",
        "moyenne_generale"
    ]
)

df = df.dropna(
    subset=[
        "serie_bac",
        "filiere_inscrit",
        "success",
        "moyenne_generale"
    ]
)

print("\nNOMBRE TOTAL D'ETUDIANTS :", len(df))

# ==========================================
# ANALYSE PAR SERIE ET FILIERE
# ==========================================

print("\nANALYSE DE LA COUVERTURE...")

coverage = (
    df.groupby(["serie_bac", "filiere_inscrit"])
    .agg(
        nombre_etudiants=("success", "count"),
        nombre_reussites=("success", "sum"),
        taux_reussite=("success", "mean"),
        moyenne_moyenne=("moyenne_generale", "mean")
    )
    .reset_index()
)

coverage["taux_reussite"] *= 100

coverage["eligible_recommendation"] = (
    coverage["nombre_etudiants"] >= MIN_STUDENTS
)

coverage["fiabilite"] = coverage["nombre_etudiants"].apply(
    lambda n: "Elevee" if n >= 500
    else "Moyenne" if n >= 200
    else "Limitee" if n >= MIN_STUDENTS
    else "Insuffisante"
)

# ==========================================
# RESUME PAR SERIE
# ==========================================

summary = (
    coverage.groupby("serie_bac")
    .agg(
        nombre_filieres=("filiere_inscrit", "nunique"),
        nombre_filieres_eligibles=("eligible_recommendation", "sum"),
        nombre_etudiants=("nombre_etudiants", "sum")
    )
    .reset_index()
)

summary["couverture_pct"] = (
    summary["nombre_filieres_eligibles"]
    / summary["nombre_filieres"]
    * 100
)

print("\n========== COUVERTURE PAR SERIE ==========\n")

print(
    summary.round(2).to_string(index=False)
)

# ==========================================
# TOP FILIERES PAR SERIE
# ==========================================

print("\n========== DETAIL DES FILIERES ==========\n")

for serie in sorted(coverage["serie_bac"].unique()):

    print("\n" + "=" * 65)
    print("SERIE :", serie)
    print("=" * 65)

    subset = coverage[
        coverage["serie_bac"] == serie
    ].sort_values(
        by="nombre_etudiants",
        ascending=False
    )

    print(
        subset[
            [
                "filiere_inscrit",
                "nombre_etudiants",
                "taux_reussite",
                "fiabilite",
                "eligible_recommendation"
            ]
        ].head(15).round(2).to_string(index=False)
    )

# ==========================================
# SAUVEGARDE
# ==========================================

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

coverage.to_csv(
    OUTPUT_DIR / "recommendation_coverage.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    OUTPUT_DIR / "recommendation_coverage_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFICHIERS GENERES :")
print("- recommendation_coverage.csv")
print("- recommendation_coverage_summary.csv")

print("\nANALYSE DE COUVERTURE TERMINEE.")

