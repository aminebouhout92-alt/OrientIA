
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
    "serie_bac",
    "filiere_inscrit",
    "success",
    "moyenne_generale"
]

df = pd.read_parquet(DATA_PATH, columns=columns)

print("Dimensions :", df.shape)


# ==========================================
# 1. ANALYSE SERIE BAC × FILIERE
# ==========================================

print("\n========== ANALYSE SERIE BAC / FILIERE ==========")

analysis = (
    df.groupby(["serie_bac", "filiere_inscrit"])
    .agg(
        nombre_etudiants=("success", "count"),
        nombre_reussites=("success", "sum"),
        moyenne_generale=("moyenne_generale", "mean"),
        taux_reussite=("success", "mean")
    )
    .reset_index()
)

analysis["nombre_echecs"] = (
    analysis["nombre_etudiants"] - analysis["nombre_reussites"]
)

analysis["taux_reussite"] *= 100

analysis["moyenne_generale"] = (
    analysis["moyenne_generale"].round(2)
)

analysis["taux_reussite"] = (
    analysis["taux_reussite"].round(2)
)

analysis = analysis.sort_values(
    ["serie_bac", "taux_reussite"],
    ascending=[True, False]
)

print("\nRésultats (20 premières lignes) :")
print(analysis.head(20).to_string(index=False))


# ==========================================
# 2. SAUVEGARDE
# ==========================================

output_path = REPORT_DIR / "orientation_by_serie_filiere.csv"

analysis.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier sauvegardé :", output_path)


# ==========================================
# 3. GROUPES AVEC FAIBLE EFFECTIF
# ==========================================

print("\n========== CONTROLE DES EFFECTIFS ==========")

small_groups = analysis[
    analysis["nombre_etudiants"] < 100
]

print("Nombre de groupes avec moins de 100 étudiants :",
      len(small_groups))


# ==========================================
# 4. CLASSIFICATION DES GROUPES
# ==========================================

def classify_group(n):
    if n < 100:
        return "Effectif faible"
    elif n < 500:
        return "Effectif moyen"
    else:
        return "Effectif eleve"


analysis["categorie_effectif"] = (
    analysis["nombre_etudiants"].apply(classify_group)
)

print("\n========== REPARTITION DES GROUPES ==========")

print(
    analysis["categorie_effectif"]
    .value_counts()
)

# Garder uniquement les groupes avec au moins 100 étudiants
reliable_groups = analysis[
    analysis["nombre_etudiants"] >= 100
].copy()

reliable_groups.to_csv(
    REPORT_DIR / "orientation_groups_reliable.csv",
    index=False,
    encoding="utf-8-sig"
)

print(
    "\nNombre de groupes conserves :",
    len(reliable_groups)
)

print(
    "Nombre de groupes exclus :",
    len(analysis) - len(reliable_groups)
)

print("\nAnalyse terminée.")
