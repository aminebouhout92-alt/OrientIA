# Orientation Post-Bac

Projet d'analyse, de preparation des donnees, d'evaluation des modeles et de
recommandation de filieres pour les etudiants.

## Installation

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

## Structure

- `src/` : scripts de preparation, entrainement, evaluation, equite et recommandation
- `data/raw/` : donnees source
- `data/processed/` : donnees preparees
- `models/` : modeles entrenes
- `reports/` : rapports et metriques
- `notebooks/` : analyses interactives

## Scripts principaux

1. `src/preprocessing.py` : nettoie les donnees brutes.
2. `src/train_random_forest_v2_threshold.py` : entraine le modele Random Forest final avec seuil.
3. `src/evaluate_final_threshold_v2.py` : evalue ce modele.
4. `src/recommendation_engine.py` : genere les recommandations de filieres.
5. `src/test_recommendations.py` : teste les recommandations et le chargement des modeles.

## Tests

```powershell
python -m unittest discover -s src -p "test_*.py" -v
```
