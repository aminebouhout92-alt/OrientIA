# Scripts de la partie Data Scientist

Ces scripts réalisent l'analyse exploratoire, le prétraitement, l'entraînement,
l'évaluation, les analyses de biais et les recommandations.

## Préparer l'environnement

Depuis la racine du dépôt :

```powershell
python -m pip install -r requirements.txt
```

Le jeu source synthétique est fourni sous `data/raw/students.csv.gz`. Pour
préparer les données utilisées par les scripts :

```powershell
python src/preprocessing.py
```

Les scripts d'entraînement et d'évaluation lisent ensuite
`data/processed/students_clean.parquet` et enregistrent les modèles dans
`models/`. Les sorties d'analyse sont enregistrées dans `reports/` ou
`data/reports/`.

Lancer les tests depuis la racine :

```powershell
python -m unittest discover -s src -p "test_*.py" -v
```

Les résultats sont observationnels; ils ne constituent ni des règles
d'admission ni des garanties individuelles de réussite.
