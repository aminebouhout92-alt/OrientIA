# Documentation technique — pipeline Big Data (tâche 23)

## 1. Objectif
Transformer le jeu brut (100 000 étudiants) en deux tables agrégées lues par l'application
Streamlit, avec Hadoop (HDFS) pour le stockage et Spark (PySpark) pour le traitement.

## 2. Architecture
```
data/raw/*.csv -> HDFS /orientia/raw -> Spark : ingestion + nettoyage + contrôles qualité
   -> HDFS /orientia/processed/clean (Parquet)
   -> Spark : agrégats -> HDFS /orientia/processed/{taux_reussite,profils_filieres} (Parquet)
   -> export CSV -> data/processed/ (lu par app/)
```

## 3. Code (`src/`)
| Fichier | Rôle |
|---|---|
| `config.py` | Chemins et mode (`local` ou `hdfs`) via variables d'environnement |
| `ingestion.py` | Lecture avec schéma explicite, rapport qualité, nettoyage, écriture Parquet |
| `aggregates.py` | Calcul de `taux_reussite` et `profils_filieres` |
| `run_pipeline.py` | Enchaîne toutes les étapes |

## 4. Contrôles qualité
Mesurés sur les données brutes et écrits dans `data/processed/rapport_qualite.json` :
valeurs nulles, doublons (exacts et sur `student_id`), valeurs hors bornes (notes hors 0-20, âge,
assiduité, `success` hors 0/1…), espaces parasites, nombre de modalités par colonne catégorielle.
Nettoyage : trim des textes, suppression des doublons sur `student_id`, des lignes à clé nulle
et des valeurs hors bornes.
**Résultat sur le jeu actuel** : 100 000 lignes, 0 problème détecté, 0 ligne supprimée
(le jeu synthétique est déjà propre).

## 5. Exécution
**Mode local (sans Hadoop)**
```bash
pip install -r requirements-spark.txt      # Java 8/11/17 requis
python src/run_pipeline.py
```
**Mode HDFS (Docker)**
```bash
docker compose up -d
docker exec namenode hdfs dfs -mkdir -p /orientia/raw
docker cp data/raw/orientation_postbac_massive_100000.csv namenode:/tmp/
docker exec namenode hdfs dfs -put /tmp/orientation_postbac_massive_100000.csv /orientia/raw/
docker exec namenode hdfs dfs -ls /orientia/raw          # capture d'écran pour le rapport
docker exec namenode hdfs dfs -setrep -w 1 /orientia/raw/orientation_postbac_massive_100000.csv
docker compose run --rm pipeline                         # pipeline dans le réseau Docker
docker exec namenode hdfs dfs -ls -h /orientia/processed
```
Interfaces : HDFS http://localhost:9870, Spark http://localhost:8080.
Attention : la machine qui lance Spark doit résoudre le nom `namenode`
(ajouter `127.0.0.1 namenode datanode` au fichier hosts) ou lancer le job depuis le conteneur
`spark-master` (`/project` y est monté).

## 6. Limites
- Données synthétiques : les taux ne reflètent pas la réalité marocaine.
- Pas de colonne année : aucune analyse temporelle.
- Le mode HDFS n'a pas pu être testé dans l'environnement de rédaction (pas de Docker) ;
  le mode local a été exécuté et validé.

## 7. Validation
Les sorties Spark reproduisent exactement les tables de test existantes (144 lignes pour
`taux_reussite`, mêmes valeurs ; 12 filières pour `profils_filieres`, écart < 1e-13).
