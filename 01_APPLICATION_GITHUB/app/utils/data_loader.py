"""Chargement des VRAIES données (tâche 20).

Fichiers attendus dans data/processed/ (CSV, Parquet, Excel ou dossier de sortie Spark) :
  - taux_reussite    : colonnes region, annee, filiere, taux
  - profils_filieres : voir utils/model_loader.py
"""
import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("EDUORIENT_DATA_DIR") or ROOT / "data" / "processed")

COLONNES_TAUX = ["region", "filiere", "taux"]
ALIAS = {
    "région": "region", "wilaya": "region", "académie": "region", "academie": "region",
    "année": "annee", "year": "annee",
    "filière": "filiere", "branche": "filiere", "spécialité": "filiere", "specialite": "filiere",
    "taux_reussite": "taux", "taux_de_reussite": "taux", "taux_réussite": "taux",
    "taux_de_réussite": "taux", "reussite": "taux", "success_rate": "taux",
}

AIDE_TAUX = """
Place ton fichier **`data/processed/taux_reussite.csv`** (ou `.parquet`, `.xlsx`,
ou le dossier de sortie Spark) avec les colonnes `region`, `filiere` et `taux`.
La colonne `annee` est facultative : sans elle, le tableau de bord fonctionne sans filtre temporel.

| region | filiere | taux |
|---|---|---|
| Marrakech-Safi | Informatique | 78.5 |

`taux` est un pourcentage (0 à 100). Les noms de colonnes avec accents
(`région`, `année`, `filière`) sont acceptés.
"""


def nom_colonne(c) -> str:
    c = str(c).strip().lower().replace(" ", "_")
    return ALIAS.get(c, c)


def en_nombre(serie: pd.Series) -> pd.Series:
    """Convertit en nombres (gère '85,5' et '85 %')."""
    texte = (serie.astype(str).str.replace(",", ".", regex=False)
             .str.replace("%", "", regex=False).str.strip())
    return pd.to_numeric(texte, errors="coerce")


def trouver(nom: str):
    """Cherche data/processed/<nom>.(csv|parquet|xlsx) ou un dossier <nom>/ (sortie Spark)."""
    for ext in (".csv", ".parquet", ".xlsx"):
        p = DATA_DIR / f"{nom}{ext}"
        if p.exists():
            return p
    d = DATA_DIR / nom
    return d if d.is_dir() else None


def _lire_csv(chemin: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(chemin, sep=None, engine="python", encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Encodage illisible : {chemin.name}")


def lire_table(chemin: Path) -> pd.DataFrame:
    if chemin.is_dir():  # sortie Spark : part-*.csv ou *.parquet
        csvs = sorted(chemin.glob("part-*.csv")) or sorted(chemin.glob("*.csv"))
        if csvs:
            return pd.concat([_lire_csv(p) for p in csvs], ignore_index=True)
        pqs = sorted(chemin.glob("*.parquet"))
        if pqs:
            return pd.concat([pd.read_parquet(p) for p in pqs], ignore_index=True)
        raise ValueError(f"Aucun fichier CSV/Parquet dans {chemin.name}")
    suffixe = chemin.suffix.lower()
    if suffixe == ".parquet":
        return pd.read_parquet(chemin)
    if suffixe in (".xlsx", ".xls"):
        return pd.read_excel(chemin)
    return _lire_csv(chemin)


@st.cache_data(show_spinner="Chargement des données…")
def _taux(chemin: str, modif: float) -> pd.DataFrame:
    df = lire_table(Path(chemin))
    df.columns = [nom_colonne(c) for c in df.columns]
    manquantes = [c for c in COLONNES_TAUX if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {manquantes}. Colonnes trouvées : {list(df.columns)}")
    colonnes = COLONNES_TAUX + (["annee"] if "annee" in df.columns else []) + (["effectif"] if "effectif" in df.columns else [])
    df = df[colonnes].copy()
    if "annee" in df.columns:
        df["annee"] = pd.to_numeric(df["annee"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    df["taux"] = en_nombre(df["taux"])
    if "effectif" in df.columns:
        df["effectif"] = en_nombre(df["effectif"]).fillna(0).clip(lower=0)
    df = df.dropna(subset=COLONNES_TAUX + (["annee"] if "annee" in df.columns else []))
    if df.empty:
        raise ValueError("Aucune ligne valide (vérifie les colonnes annee et taux).")
    if df["taux"].max() <= 1:  # taux donné en proportion (0.78) -> pourcentage
        df["taux"] = df["taux"] * 100
    if "annee" in df.columns:
        df["annee"] = df["annee"].astype(int)
    df["region"] = df["region"].astype(str).str.strip()
    df["filiere"] = df["filiere"].astype(str).str.strip()
    return df.reset_index(drop=True)


def exiger_taux() -> pd.DataFrame:
    """Charge les données de taux ou arrête proprement l'application avec une aide."""
    chemin = trouver("taux_reussite")
    if chemin is None:
        st.error("Fichier des taux de réussite introuvable.")
        st.markdown(AIDE_TAUX)
        st.stop()

    try:
        modif = chemin.stat().st_mtime if chemin.is_file() else sum(
            p.stat().st_mtime for p in chemin.rglob("*") if p.is_file()
        )
        return _taux(str(chemin), modif)
    except (OSError, ValueError, pd.errors.EmptyDataError) as exc:
        st.error(f"Impossible de charger les données de taux : {exc}")
        st.markdown(AIDE_TAUX)
        st.stop()


def afficher_avertissement_demo():
    """Affiche la provenance ; bloque si les résultats Spark ne sont pas validés."""
    try:
        r = json.loads((DATA_DIR / "rapport_qualite.json").read_text(encoding="utf-8"))
        assert r["nombre_lignes"] > 0
    except (OSError, ValueError, KeyError, AssertionError):
        st.error("Données non traitées : lancez scripts/run_pipeline.ps1.")
        st.stop()
    with st.expander("🧪  Qualité des données (pipeline Spark)"):
        a, b, c = st.columns(3)
        a.metric("Lignes validées", f"{r['nombre_lignes']:,}".replace(",", " "))
        b.metric("Lignes écartées", r.get("lignes_supprimees", "n/d"))
        c.metric("Doublons", r.get("doublons_student_id", "n/d"))
        st.caption(f"Source : {r.get('source', 'non précisée')}")
