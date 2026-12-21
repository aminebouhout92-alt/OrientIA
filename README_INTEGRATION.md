# EduOrient AI – Dossier de travail regroupé

Ce dossier rassemble les trois sources reçues, sans écraser les fichiers homonymes.

## Structure

- `01_APPLICATION_GITHUB/` : version de l'application provenant de l'archive GitHub (branche de travail premium-dark-upgrade selon les éléments fournis).
- `02_SPARK_PIPELINE/` : projet Spark complet, avec son application embarquée, ses scripts, ses données et ses configurations Docker.
- `03_ML_DATASET_SOURCE/Orientation_Post_Bac1.rar` : archive source ML/données fournie séparément, conservée intacte.

## Important

Les composants sont regroupés dans un seul dossier, mais ne sont pas encore fusionnés dans une seule arborescence exécutable. Les deux versions de l'application et les deux configurations Docker sont conservées séparément pour éviter les écrasements.

## Prochaine étape d'intégration

1. Extraire et inventorier l'archive RAR.
2. Comparer les schémas des datasets et identifier le dataset de référence.
3. Choisir la version de l'application à conserver.
4. Aligner les versions Spark/PySpark et corriger les chemins Docker/HDFS.
5. Intégrer le modèle de recommandation et les sorties Spark dans Streamlit.
6. Exécuter les tests unitaires puis un test de bout en bout.

Aucune donnée source n'a été supprimée ou modifiée lors du regroupement.
