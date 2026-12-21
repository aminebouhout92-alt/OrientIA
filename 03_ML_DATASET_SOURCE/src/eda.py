
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"
REPORT_DIR = BASE_DIR / "data" / "reports"
FIGURE_DIR = REPORT_DIR / "figures"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

print("CHARGEMENT DES DONNEES...")

# Charger uniquement les colonnes utiles pour l'EDA
columns = [
    "success",
    "serie_bac",
    "region",
    "milieu",
    "filiere_inscrit",
    "moyenne_generale",
    "moyenne_cc",
    "moyenne_regional",
    "moyenne_national",
    "age_bac",
    "sexe",
    "type_lycee"
]

df = pd.read_parquet(DATA_PATH, columns=columns)

print("Dimensions :", df.shape)


# ==========================================
# 1. STATISTIQUES GENERALES
# ==========================================

print("\n========== STATISTIQUES GENERALES ==========")

print("\nStatistiques des moyennes :")

print(
    df[
        [
            "moyenne_cc",
            "moyenne_regional",
            "moyenne_national",
            "moyenne_generale"
        ]
    ].describe().round(2)
)

print("\nRépartition de la réussite :")

success_distribution = (
    df["success"]
    .value_counts()
    .sort_index()
)

print(success_distribution)

success_distribution.to_csv(
    REPORT_DIR / "success_distribution.csv"
)


# ==========================================
# 2. REUSSITE SELON LA SERIE DU BAC
# ==========================================

print("\n========== REUSSITE PAR SERIE ==========")

serie_analysis = (
    df.groupby("serie_bac")
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
)

serie_analysis["taux_reussite"] *= 100

serie_analysis = serie_analysis.sort_values(
    "taux_reussite",
    ascending=False
)

print(serie_analysis.round(2))

serie_analysis.to_csv(
    REPORT_DIR / "success_by_serie.csv"
)

plt.figure(figsize=(12, 7))

serie_analysis["taux_reussite"].sort_values().plot(
    kind="barh"
)

plt.title("Taux de réussite selon la série du bac")
plt.xlabel("Taux de réussite (%)")
plt.ylabel("Série du bac")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "success_by_serie.png",
    dpi=150
)

plt.close()


# ==========================================
# 3. REUSSITE SELON LA REGION
# ==========================================

print("\n========== REUSSITE PAR REGION ==========")

region_analysis = (
    df.groupby("region")
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
)

region_analysis["taux_reussite"] *= 100

region_analysis = region_analysis.sort_values(
    "taux_reussite",
    ascending=False
)

print(region_analysis.round(2))

region_analysis.to_csv(
    REPORT_DIR / "success_by_region.csv"
)

plt.figure(figsize=(12, 7))

region_analysis["taux_reussite"].sort_values().plot(
    kind="barh"
)

plt.title("Taux de réussite selon la région")
plt.xlabel("Taux de réussite (%)")
plt.ylabel("Région")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "success_by_region.png",
    dpi=150
)

plt.close()


# ==========================================
# 4. REUSSITE SELON LE MILIEU
# ==========================================

print("\n========== REUSSITE PAR MILIEU ==========")

milieu_analysis = (
    df.groupby("milieu")
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
)

milieu_analysis["taux_reussite"] *= 100

print(milieu_analysis.round(2))

milieu_analysis.to_csv(
    REPORT_DIR / "success_by_milieu.csv"
)


# ==========================================
# 5. REUSSITE SELON LA FILIERE
# ==========================================

print("\n========== REUSSITE PAR FILIERE ==========")

filiere_analysis = (
    df.groupby("filiere_inscrit")
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
)

filiere_analysis["taux_reussite"] *= 100

filiere_analysis = filiere_analysis.sort_values(
    "taux_reussite",
    ascending=False
)

print(filiere_analysis.round(2))

filiere_analysis.to_csv(
    REPORT_DIR / "success_by_filiere.csv"
)

plt.figure(figsize=(12, 7))

filiere_analysis["taux_reussite"].sort_values().plot(
    kind="barh"
)

plt.title("Taux de réussite selon la filière")
plt.xlabel("Taux de réussite (%)")
plt.ylabel("Filière")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "success_by_filiere.png",
    dpi=150
)

plt.close()


# ==========================================
# 6. MOYENNE GENERALE ET REUSSITE
# ==========================================

print("\n========== MOYENNE ET REUSSITE ==========")

average_analysis = (
    df.groupby("success")["moyenne_generale"]
    .agg(["count", "mean", "median", "std"])
)

print(average_analysis.round(2))

average_analysis.to_csv(
    REPORT_DIR / "average_by_success.csv"
)

plt.figure(figsize=(9, 6))

df.boxplot(
    column="moyenne_generale",
    by="success"
)

plt.title("Moyenne générale selon la réussite")
plt.suptitle("")
plt.xlabel("Réussite (0 = non, 1 = oui)")
plt.ylabel("Moyenne générale")

plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "average_by_success.png",
    dpi=150
)

plt.close()


# ==========================================
# 7. REUSSITE SELON LE TYPE DE LYCEE
# ==========================================

print("\n========== REUSSITE PAR TYPE DE LYCEE ==========")

school_analysis = (
    df.groupby("type_lycee")
    .agg(
        nombre_etudiants=("success", "count"),
        taux_reussite=("success", "mean")
    )
)

school_analysis["taux_reussite"] *= 100

print(school_analysis.round(2))

school_analysis.to_csv(
    REPORT_DIR / "success_by_school_type.csv"
)


# ==========================================
# FIN
# ==========================================

print("\n========== EDA TERMINEE ==========")

print("Rapports CSV :", REPORT_DIR)
print("Graphiques PNG :", FIGURE_DIR)
