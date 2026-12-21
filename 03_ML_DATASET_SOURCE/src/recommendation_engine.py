import math
import pandas as pd
from pathlib import Path
from functools import lru_cache


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"

MIN_STUDENTS = 100
AVERAGE_RANGE = 1.0


# ==========================================
# LOAD DATA
# ==========================================

@lru_cache(maxsize=1)
def load_data():

    columns = [
        "serie_bac",
        "filiere_inscrit",
        "moyenne_generale",
        "success"
    ]

    df = pd.read_parquet(DATA_PATH, columns=columns)

    df = df.dropna(subset=columns)
    df["serie_bac"] = df["serie_bac"].astype("string").str.strip()
    df["filiere_inscrit"] = df["filiere_inscrit"].astype("string").str.strip()
    df["moyenne_generale"] = pd.to_numeric(
        df["moyenne_generale"], errors="coerce"
    )
    df["success"] = pd.to_numeric(df["success"], errors="coerce")
    df = df[
        df["moyenne_generale"].between(0, 20)
        & df["success"].isin([0, 1])
    ].copy()

    return df


# ==========================================
# RECOMMENDATION ENGINE
# ==========================================
def wilson_lower_bound(successes, total, z=1.96):

    if total == 0:
        return 0

    p = successes / total
    denominator = 1 + (z ** 2 / total)

    center = p + (z ** 2 / (2 * total))

    margin = z * math.sqrt(
        (p * (1 - p) / total)
        + (z ** 2 / (4 * total ** 2))
    )

    return ((center - margin) / denominator) * 100

def recommend_fields(serie_bac, moyenne, top_n=3):

    df = load_data()

    try:
        top_n = int(top_n)
    except (TypeError, ValueError):
        raise ValueError("top_n doit être un entier positif.")
    if top_n <= 0:
        raise ValueError("top_n doit être supérieur à 0.")

    if pd.isna(moyenne):
        raise ValueError("La moyenne ne peut pas être manquante.")

    try:
        moyenne = float(moyenne)
    except (TypeError, ValueError):
        raise ValueError("La moyenne doit être une valeur numerique.")

    if not 0 <= moyenne <= 20:
        raise ValueError("La moyenne doit être comprise entre 0 et 20.")

    if pd.isna(serie_bac) or not str(serie_bac).strip():
        return pd.DataFrame(columns=[
            "filiere_inscrit", "nombre_etudiants", "nombre_reussites",
            "taux_reussite", "borne_inferieure_95",
            "moyenne_observee", "moyenne_comparaison", "fiabilite",
            "explication"
        ])

    serie_bac = str(serie_bac).strip()
    df = df[df["serie_bac"] == serie_bac]

    if df.empty:
        return pd.DataFrame()

    # Sélectionner les étudiants ayant une moyenne proche
    df = df[
        (df["moyenne_generale"] >= moyenne - AVERAGE_RANGE)
        &
        (df["moyenne_generale"] <= moyenne + AVERAGE_RANGE)
    ]

    # Calculer les statistiques par filière
    results = (
        df.groupby("filiere_inscrit")
        .agg(
            nombre_etudiants=("success", "count"),
            nombre_reussites=("success", "sum"),
            taux_reussite=("success", "mean"),
            moyenne_observee=("moyenne_generale", "mean")
        )
        .reset_index()
    )

    # Convertir le taux en pourcentage
    results["taux_reussite"] *= 100

    results["borne_inferieure_95"] = results.apply(
    	lambda row: wilson_lower_bound(
        	row["nombre_reussites"],
        	row["nombre_etudiants"]
    ),
    axis=1
)

    # Garder les filières avec un effectif suffisant
    results = results[
        results["nombre_etudiants"] >= MIN_STUDENTS
    ].copy()

    if results.empty:
        return pd.DataFrame(columns=[
            "filiere_inscrit", "nombre_etudiants", "nombre_reussites",
            "taux_reussite", "borne_inferieure_95",
            "moyenne_observee", "moyenne_comparaison", "fiabilite",
            "explication"
        ])

    # Définir la fiabilité selon l'effectif
    results["fiabilite"] = results["nombre_etudiants"].apply(
        lambda n: "Élevée" if n >= 500
        else "Moyenne" if n >= 200
        else "Limitée"
    )

    results["moyenne_comparaison"] = results["moyenne_observee"]
    results["borne_inferieure_95"] = results["borne_inferieure_95"].round(2)
    results["taux_reussite"] = results["taux_reussite"].round(2)
    results["moyenne_observee"] = results["moyenne_observee"].round(2)
    results["moyenne_comparaison"] = results["moyenne_comparaison"].round(2)

    # Trier les recommandations
    results = results.sort_values(
    	by=["borne_inferieure_95", "taux_reussite", "nombre_etudiants"],
    	ascending=[False, False, False],
    	kind="mergesort"
)
 
    # Ajouter une explication pour chaque recommandation
    results["explication"] = results.apply(
    	lambda row: (
        	f"Cette filière présente un taux de réussite observé de "
        	f"{row['taux_reussite']:.2f}% parmi "
        	f"{int(row['nombre_etudiants'])} étudiants "
        	f"ayant la série '{serie_bac}' et une moyenne comprise "
        	f"entre {moyenne - AVERAGE_RANGE:.1f} et "
        	f"{moyenne + AVERAGE_RANGE:.1f}. "
        	f"La moyenne observee du groupe est "
        	f"{row['moyenne_observee']:.2f}. "
        	f"Cette estimation reste observationnelle."
    ),
    	axis=1
)

    return results.head(top_n).reset_index(drop=True)


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    recommendations = recommend_fields(
        serie_bac="Sciences physiques",
        moyenne=14
    )

    print("\n========== RECOMMANDATIONS ==========\n")

    if recommendations.empty:
        print("Aucune filière avec un effectif suffisant.")
    else:
        print(recommendations.to_string(index=False))
