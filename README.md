# EduOrient AI

## Lancement (Windows, PowerShell, depuis ce dossier)
Prérequis : Python 3.10+, Docker Desktop démarré (au moins 8 Go de mémoire).

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1          # environnement Python
.\scripts\start_project.ps1  # HDFS + Spark
.\scripts\run_pipeline.ps1   # envoi HDFS + traitement
.\scripts\start_app.ps1      # http://localhost:8501
.\scripts\stop_project.ps1
```
Des résultats réels, calculés en mode local, sont déjà inclus : `setup.ps1` puis `start_app.ps1` suffisent pour voir l’application.

## Modifications
- Correction majeure : le nettoyage supprimait 100 % des lignes (notes vides selon la série).
- L’application lisait des données de démo ; elle lit désormais les sorties Spark (`data/processed`), la démo est isolée dans `data/demo`.
- Une seule configuration Docker, Spark/PySpark 3.5.3 partout (fin du mélange 3.1.1 / 3.5.3).
- Chemins corrigés, doublon `OrientIA` supprimé, `.venv` exclus.
- Profils calculés sur les étudiants ayant réussi ; matières non suivies ignorées.
- Panneau qualité des données ajouté ; thème sombre existant conservé.

## Limites
- Les modèles Random Forest et le moteur de `03_ML_DATASET_SOURCE` sont conservés mais **non intégrés ni testés** : l’application utilise un score de proximité, pas un modèle ML.
- Pas de refonte visuelle complète.
- Le jeu de données ne contient pas de colonne année : pas de filtre temporel.

## Tests
**Réussis (Linux, Python 3.12, Spark 3.5.3 local)** : pipeline sur 1 000 000 lignes (0 écartée) ; 3 tests application + 1 test Spark ; démarrage simulé Streamlit 1.68.0 (AppTest : vue Décideur, vue Étudiant, recommandation) ; syntaxe Python ; lecture YAML du Compose.

**Non exécutés** : Docker Compose (`config`, build, HDFS, cluster Spark), scripts PowerShell, affichage dans un navigateur, exécution sous Windows, scripts ML.
