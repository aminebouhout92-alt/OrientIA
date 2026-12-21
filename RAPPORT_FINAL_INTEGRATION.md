# EduOrient AI — Rapport final d'intégration

## 1. Résultat global

La chaîne Spark/HDFS/Streamlit a été finalisée et vérifiée sur le dataset complet de 1 million d'étudiants.

| Domaine | Résultat |
|---|---|
| Audit initial | Terminé |
| Pipeline Spark | Terminé |
| Dataset complet | Terminé |
| Parquet, agrégations et CSV | Terminé |
| Rapport qualité | Terminé |
| Spark/Hadoop | Terminé |
| Docker | Terminé |
| HDFS transfert/lecture | Terminé |
| Spark depuis HDFS | Terminé |
| ML/recommandations | Terminé |
| Intégration Streamlit | Terminé |
| Tests bout en bout | Terminé |

## 2. Architecture validée

```text
students.csv (1 000 000 lignes)
  -> HDFS /orientia/raw/students.csv
  -> Spark 3.5.3
  -> ingestion et nettoyage
  -> HDFS /orientia/processed/clean
  -> agrégations région/filière et profils de filières
  -> CSV dans data/integration_staging
  -> CSV promus dans data/processed
  -> Streamlit Décideur / Étudiant
  -> moteur observationnel ML
```

## 3. Versions vérifiées

- Python : 3.12.10
- Java local : OpenJDK 25 avec JDK 21 disponible
- Spark Docker : 3.5.3
- Java Spark Docker : 11.0.24
- Hadoop Docker : 3.2.1
- pandas : 2.3.3
- scikit-learn : 1.9.1
- PyArrow : 26.0.1
- PySpark : 4.3.0 local
- Streamlit : 1.68.0
- Docker : 29.10.2
- Docker Compose : v5.8.1

## 4. Résultats du pipeline

### Dataset

- Lignes source : 1 000 000
- Colonnes : 34
- Lignes conservées après nettoyage : 1 000 000
- Lignes supprimées : 0
- Doublons `student_id` : 0

Le nettoyage conserve les valeurs manquantes des matières pour permettre l'imputation future. Les valeurs numériques hors limites sont rejetées.

### Sorties

- `data/processed/taux_reussite.csv`
  - 204 lignes agrégées
  - 12 régions
  - 17 filières
  - Somme des effectifs : 1 000 000

- `data/processed/profils_filieres.csv`
  - 17 lignes de filières
  - 11 colonnes

- `data/processed/rapport_qualite.json`
  - nombre de lignes
  - nombre de colonnes
  - valeurs nulles par colonne
  - doublons

- HDFS `orientia/processed/clean` : données nettoyées en Parquet

## 5. Bugs corrigés

1. Le filtre Spark supprimait toutes les lignes lorsque une matière était manquante.
   - Correction : les valeurs nulles sont conservées; seules les valeurs non nulles hors bornes sont filtrées.
2. La Spark Master Docker utilisait Spark 3.1.1 tandis que le pipeline utilisait 3.5.3.
   - Correction : Master, Worker et pipeline utilisent Spark 3.5.3.
3. Le port Docker 8080 était occupé sur l'hôte.
   - Correction : Spark UI est exposée sur `8081`.
4. Le pipeline exportait les CSV avec des dossiers temporaires Spark sur le volume partagé.
   - Correction : les tables agrégées sont converties en Pandas uniquement après agrégation, puis exportées directement en CSV.
5. Le pipeline Docker ne disposait pas de Pandas/PyArrow.
   - Correction : dépendances ajoutées au manifeste Spark et installation dans la commande pipeline.
6. Le rapport qualité indiquait toujours zéro doublon.
   - Correction : le compteur est calculé à partir du dataset brut.
7. Le chemin d'application n'était pas intégré aux recommandations ML.
   - Correction : une recommandation observationnelle est ajoutée à la page Étudiant.

## 6. Configuration Docker/HDFS

Commandes validées :

```powershell
docker compose up -d namenode datanode spark-master spark-worker
docker cp C:\Users\Adam\Downloads\EduOrientAI_Complete\EduOrientAI_Complete\EduOrientAI_Complete\03_ML_DATASET_SOURCE\data\raw\students.csv namenode:/tmp/students.csv
docker exec namenode hdfs dfs -mkdir -p /orientia/raw
docker exec namenode hdfs dfs -put -f /tmp/students.csv /orientia/raw/students.csv
docker exec namenode hdfs dfs -ls -h /orientia/raw/students.csv
docker compose run --rm pipeline
```

Interfaces :

- HDFS : `http://localhost:9870`
- Spark : `http://localhost:8081`

## 7. Résultats des tests

### Application Streamlit

- 4 tests pytest réussis.
- Tests couvrant le tri des recommandations, la compatibilité des scores, les intérêts et les notes nulles.
- Test supplémentaire du moteur observationnel ML.

### Machine Learning

- 7 tests unittest réussis.
- Toutes les séries testées.
- Moyennes 10, 11, 12, 14, 16 et 18 testées.
- Séries inconnues et moyennes invalides testées.
- Chargement des modèles Logistic Regression et Random Forest vérifié.
- Prédictions et probabilités vérifiées.

### HTTP

- Streamlit lancé sur `http://localhost:8501`.
- Réponse HTTP `200 OK` vérifiée.

### Résultats pytest enregistrés

```text
tests/test_app.py::test_recommandation_trie_et_bornee PASSED
tests/test_app.py::test_interets_ameliorent_le_classement PASSED
tests/test_app.py::test_notes_nulles PASSED
3 passed in 0.52s

test_pipeline.py::test_notes_absentes_conservees_et_hors_bornes_rejetees PASSED
1 passed in 27.93s
```

## 7.1. Figures de preuve

### Interface Spark

![Interface Spark Master](./figures/spark_interface.png)

L'interface affiche Spark 3.5.3, un worker actif, 8 cœurs disponibles et 14.3 GiB de mémoire totale.

### Interface HDFS

![Interface HDFS NameNode](./figures/hdfs_interface.png)

L'interface confirme le NameNode actif, le DataNode vivant, le mode hors safemode et l'état du stockage HDFS.

### Dépôt GitHub

![Dépôt GitHub OrientIA](./figures/github_repository.png)

Le dépôt public contient les dossiers application, Spark et données ML ainsi que le rapport final d'intégration.

## 8. Intégration Streamlit

La page Décideur lit désormais les agrégats Spark réels de `data/processed`.

La page Étudiant affiche :

- le score de compatibilité académique existant;
- la région;
- les filières d'intérêt;
- les recommandations observationnelles basées sur la série du bac et la moyenne proche;
- les bornes Wilson, effectifs, taux observés et niveaux de fiabilité.

Les sorties des deux moteurs sont clairement présentées comme indicatives.

## 9. Modifications principales

- `02_SPARK_PIPELINE/OrientIA/src/ingestion.py`
- `02_SPARK_PIPELINE/OrientIA/src/aggregates.py`
- `02_SPARK_PIPELINE/OrientIA/src/config.py`
- `02_SPARK_PIPELINE/OrientIA/docker-compose.yml`
- `02_SPARK_PIPELINE/OrientIA/requirements-spark.txt`
- `01_APPLICATION_GITHUB/app/utils/model_loader.py`
- `01_APPLICATION_GITHUB/app/views/etudiant.py`
- `01_APPLICATION_GITHUB/tests/test_app.py`
- `01_APPLICATION_GITHUB/data/processed/taux_reussite.csv`
- `01_APPLICATION_GITHUB/data/processed/profils_filieres.csv`
- `01_APPLICATION_GITHUB/data/processed/rapport_qualite.json`

## 10. Limites restantes

- Les données restent synthétiques.
- Les résultats ne constituent pas des règles officielles d'admission.
- Le moteur ML n'établit pas de causalité individuelle.
- Les écarts régionaux doivent être interprétés avec prudence.
- Le modèle final n'a pas été exporté vers une API de production.
- Le replay de bout en bout suppose Docker Desktop actif et les conteneurs démarrés.
- Un run local Spark sur Windows nécessite encore Hadoop native/winutils; le parcours Docker/Linux validé évite cette dépendance.

## 11. Commandes finales

### Spark/HDFS

```powershell
cd C:\Users\Adam\Downloads\EduOrientAI_Complete\EduOrientAI_Complete\EduOrientAI_Complete\02_SPARK_PIPELINE\OrientIA
docker compose up -d namenode datanode spark-master spark-worker
docker compose run --rm pipeline
```

### Streamlit

```powershell
cd C:\Users\Adam\Downloads\EduOrientAI_Complete\EduOrientAI_Complete\EduOrientAI_Complete\01_APPLICATION_GITHUB
python -m streamlit run app/streamlit_app.py
```

### Tests

```powershell
cd C:\Users\Adam\Downloads\EduOrientAI_Complete\EduOrientAI_Complete\EduOrientAI_Complete\01_APPLICATION_GITHUB
python -m pytest -q

cd C:\Users\Adam\Downloads\EduOrientAI_Complete\EduOrientAI_Complete\EduOrientAI_Complete\03_ML_DATASET_SOURCE
python -m unittest discover -s src -p "test_*.py" -v
```
