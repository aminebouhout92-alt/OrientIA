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

import numpy as np
import pandas as pd
import streamlit as st

from utils.data_loader import en_nombre, lire_table, nom_colonne, trouver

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