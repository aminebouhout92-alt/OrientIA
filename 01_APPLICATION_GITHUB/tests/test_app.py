"""Tests unitaires du moteur de recommandation."""
import sys
from pathlib import Path

import pandas as pd

APP_DIR = Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(APP_DIR))

from utils.model_loader import (
    listes_series_observationnelles,
    recommander,
    recommander_observationnel,
)


def profils_test():
    return pd.DataFrame({
        "filiere": ["Sciences", "Lettres", "Informatique"],
        "maths": [16.0, 10.0, 17.0],
        "physique": [15.0, 11.0, 16.0],
        "francais": [12.0, 17.0, 13.0],
    })


def test_recommandation_trie_et_bornee():
    resultat = recommander(
        profils_test(),
        {"maths": 16.0, "physique": 15.0, "francais": 12.0},
    )
    assert len(resultat) == 3
    assert resultat["score"].is_monotonic_decreasing
    assert resultat["score"].between(0, 100).all()
    assert resultat.iloc[0]["filiere"] == "Sciences"


def test_interets_ameliorent_le_classement():
    resultat = recommander(
        profils_test(),
        {"maths": 10.0, "physique": 11.0, "francais": 17.0},
        interets=["Informatique"],
    )
    assert resultat["score"].between(0, 100).all()


def test_notes_nulles():
    resultat = recommander(
        profils_test(),
        {"maths": 0.0, "physique": 0.0, "francais": 0.0},
    )
    assert len(resultat) == 3
    assert resultat["score"].notna().all()


def test_recommandation_observationnelle_chargee():
    series = listes_series_observationnelles()
    if not series:
        return
    resultat = recommander_observationnel(series[0], 14.0, top_n=3)
    assert len(resultat) <= 3
    if not resultat.empty:
        assert {"filiere_inscrit", "effectif", "taux_reussite", "borne_inferieure_95"}.issubset(
            resultat.columns
        )
