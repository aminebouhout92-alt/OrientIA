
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

columns = [
    "filiere_inscrit",
    "moyenne_generale",
    "success"
]

df = pd.read_parquet(DATA_PATH, columns=columns)

print("Dimensions :", df.shape)


# ==========================================
# 1. CREATION DES CATEGORIES DE MOYENNE
# ==========================================

print("\nCREATION DES CATEGORIES...")

bins = [0, 10, 12, 14, 16, 20]
labels = [
    "Faible",
    "Moyen",
    "Bien",
    "Tres bien",
    "Excellent"
]

df["categorie_moyenne"] = pd.cut(
    df["moyenne_generale"],
    bins=bins,
    labels=labels,
    right=False,
    include_lowest=True
)

print(df["categorie_moyenne"].value_counts().sort_index())


# ==========================================
# 2. ANALYSE FILIERE × CATEGORIE MOYENNE
# ==========================================

print("\n========== REUSSITE PAR FILIERE ET MOYENNE ==========")

analysis = (
    df.groupby(
        ["filiere_inscrit", "categorie_moyenne"],
        observed=True
    )
    .agg(
        nombre_etudiants=("success", "count"),
        nombre_reussites=("success", "sum"),
        taux_reussite=("success", "mean")
    )
    .reset_index()
)

analysis["nombre_echecs"] = (
    analysis["nombre_etudiants"] -
    analysis["nombre_reussites"]
)

analysis["taux_reussite"] *= 100

analysis["taux_reussite"] = (
    analysis["taux_reussite"].round(2)
)

analysis = analysis.sort_values(
    ["filiere_inscrit", "categorie_moyenne"]
)

print("\n20 premieres lignes :")
print(analysis.head(20).to_string(index=False))


# ==========================================
# 3. SAUVEGARDE
# ==========================================

output_path = REPORT_DIR / "success_by_filiere_and_average.csv"

analysis.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nRapport sauvegarde :", output_path)


# ==========================================
# 4. GROUPES AVEC EFFECTIF SUFFISANT
# ==========================================

reliable = analysis[
    analysis["nombre_etudiants"] >= 100
].copy()

reliable.to_csv(
    REPORT_DIR / "success_by_filiere_and_average_reliable.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nNombre total de groupes :", len(analysis))
print("Groupes avec au moins 100 etudiants :", len(reliable))
print("Groupes avec moins de 100 etudiants :",
      len(analysis) - len(reliable))

print("\nANALYSE TERMINEE.")
