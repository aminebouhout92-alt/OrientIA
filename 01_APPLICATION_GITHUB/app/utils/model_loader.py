"""Recommandation de filières à partir des VRAIES données (tâche 20).

Fichier attendu : data/processed/profils_filieres.csv
Une ligne par filière, avec la moyenne des notes des étudiants qui y ont réussi :

| filiere | maths | physique | francais | anglais |
|---|---|---|---|---|
| Sciences | 15.2 | 14.8 | 11.0 | 11.5 |

Les matières sont lues automatiquement : toute colonne numérique autre que
filiere / taux / effectif devient un champ du formulaire étudiant.
"""
from pathlib import Path

import math
import numpy as np
import pandas as pd
import streamlit as st

from utils.data_loader import en_nombre, lire_table, nom_colonne, trouver

ROOT = Path(__file__).resolve().parents[2]

NON_MATIERES = {"filiere", "taux", "taux_reussite", "effectif", "nb_etudiants"}

AIDE_PROFILS = """
Place ton fichier **`data/processed/profils_filieres.csv`** avec une ligne par filière
et la moyenne des notes des étudiants qui y ont réussi :

| filiere | maths | physique | francais | anglais |
|---|---|---|---|---|
| Sciences | 15.2 | 14.8 | 11.0 | 11.5 |

Tu peux utiliser d'autres matières : elles apparaîtront dans le formulaire.
"""


@st.cache_data(show_spinner="Chargement du modèle…")
def _profils(chemin: str, modif: float) -> pd.DataFrame:
    df = lire_table(Path(chemin))
    df.columns = [nom_colonne(c) for c in df.columns]
    if "filiere" not in df.columns:
        raise ValueError(f"Colonne 'filiere' manquante. Colonnes trouvées : {list(df.columns)}")
    for c in df.columns:
        if c != "filiere":
            df[c] = en_nombre(df[c])
    df["filiere"] = df["filiere"].astype(str).str.strip()
    df = df.dropna(axis=1, how="all")
    if not [c for c in df.columns if c not in NON_MATIERES]:
        raise ValueError("Aucune colonne de notes trouvée (maths, physique...).")
    return df.groupby("filiere", as_index=False).mean(numeric_only=True)


def exiger_profils() -> pd.DataFrame:
    chemin = trouver("profils_filieres")
    if chemin is None:
        st.error("Aucune donnée trouvée : `profils_filieres` est absent de data/processed/.")
        st.markdown(AIDE_PROFILS)
        st.stop()
    try:
        return _profils(str(chemin), chemin.stat().st_mtime)
    except Exception as e:
        st.error(f"Impossible de lire `{chemin.name}` : {e}")
        st.markdown(AIDE_PROFILS)
        st.stop()


def liste_matieres(profils: pd.DataFrame) -> list[str]:
    return [c for c in profils.columns if c not in NON_MATIERES and c != "filiere"]


def libelle(matiere: str) -> str:
    return matiere.replace("_", " ").capitalize()


def recommander(profils: pd.DataFrame, notes: dict, interets=None) -> pd.DataFrame:
    """Compare les notes de l'étudiant au profil moyen de chaque filière.

    Retourne un DataFrame (filiere, score sur 100) trié par score décroissant.
    """
    interets = interets or []
    if profils.empty:
        raise ValueError("Aucun profil de filière disponible.")
    mats = [m for m in notes if m in profils.columns]
    if not mats:
        raise ValueError("Aucune matière commune entre les notes et les profils des filières.")
    valeurs = pd.Series(notes, dtype="float64")[mats]
    if not np.isfinite(valeurs.to_numpy()).all() or ((valeurs < 0) | (valeurs > 20)).any():
        raise ValueError("Les notes doivent être comprises entre 0 et 20.")
    ecart = (profils[mats] - valeurs).abs().mean(axis=1)
    # 95 % proximité académique + 5 points maximum pour un intérêt déclaré.
    proximite = 100 * np.exp(-ecart / 6)
    score = proximite * 0.95 + profils["filiere"].isin(interets) * 5
    res = pd.DataFrame({"filiere": profils["filiere"], "score": score.clip(upper=100).round(1)})
    return res.sort_values("score", ascending=False).reset_index(drop=True)


ML_DATA_PATH = ROOT.parent / "03_ML_DATASET_SOURCE" / "data" / "processed" / "students_clean.parquet"


@st.cache_data(show_spinner=False)
def listes_series_observationnelles() -> list[str]:
    if not ML_DATA_PATH.exists():
        return []
    data = pd.read_parquet(ML_DATA_PATH, columns=["serie_bac"])
    return sorted(data["serie_bac"].dropna().astype(str).str.strip().unique().tolist())


def _wilson_lower_bound(successes: int, total: int, z: float = 1.96) -> float:
    if total <= 0:
        return 0.0
    proportion = successes / total
    denominator = 1 + (z ** 2 / total)
    center = proportion + (z ** 2 / (2 * total))
    margin = z * math.sqrt(
        (proportion * (1 - proportion) / total)
        + (z ** 2 / (4 * total ** 2))
    )
    return ((center - margin) / denominator) * 100


@st.cache_data(show_spinner="Analyse des données recommandées…")
def recommander_observationnel(serie_bac: str, moyenne: float, top_n: int = 3) -> pd.DataFrame:
    """Recommande des filières à partir du moteur statistique du dossier ML."""
    if not ML_DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset ML introuvable : {ML_DATA_PATH}")
    try:
        moyenne = float(moyenne)
    except (TypeError, ValueError):
        raise ValueError("La moyenne doit être une valeur numérique.")
    if not pd.notna(moyenne) or not 0 <= moyenne <= 20:
        raise ValueError("La moyenne doit être comprise entre 0 et 20.")
    if not serie_bac or not str(serie_bac).strip():
        raise ValueError("La série du baccalauréat est requise.")

    columns = ["serie_bac", "filiere_inscrit", "moyenne_generale", "success"]
    data = pd.read_parquet(ML_DATA_PATH, columns=columns)
    data = data.dropna(subset=columns)
    data["serie_bac"] = data["serie_bac"].astype("string").str.strip()
    data = data[
        (data["serie_bac"] == str(serie_bac).strip())
        & data["moyenne_generale"].between(moyenne - 1.0, moyenne + 1.0)
        & data["success"].isin([0, 1])
    ]
    if data.empty:
        return pd.DataFrame()

    grouped = (
        data.groupby("filiere_inscrit", as_index=False)
        .agg(
            effectif=("success", "count"),
            reussites=("success", "sum"),
            taux_reussite=("success", "mean"),
            moyenne_observee=("moyenne_generale", "mean"),
        )
    )
    grouped = grouped[grouped["effectif"] >= 100].copy()
    if grouped.empty:
        return pd.DataFrame()
    grouped["taux_reussite"] *= 100
    grouped["borne_inferieure_95"] = grouped.apply(
        lambda row: _wilson_lower_bound(int(row["reussites"]), int(row["effectif"])),
        axis=1,
    )
    grouped["fiabilite"] = grouped["effectif"].apply(
        lambda count: "Élevée" if count >= 500 else "Moyenne" if count >= 200 else "Limitée"
    )
    grouped["taux_reussite"] = grouped["taux_reussite"].round(2)
    grouped["borne_inferieure_95"] = grouped["borne_inferieure_95"].round(2)
    grouped["moyenne_observee"] = grouped["moyenne_observee"].round(2)
    return grouped.sort_values(
        ["borne_inferieure_95", "taux_reussite", "effectif"],
        ascending=[False, False, False],
        kind="mergesort",
    ).head(top_n).reset_index(drop=True)