"""Tâche 12 : agrégats consommés par l'application Streamlit.

Schémas imposés par l'application (voir README) :
  taux_reussite.csv    : region, filiere, taux (en %), effectif
  profils_filieres.csv : filiere + moyenne des notes par matière (étudiants ayant réussi)
"""
import csv

from pyspark.sql import DataFrame, functions as F

import config as cfg


def taux_reussite(df: DataFrame) -> DataFrame:
    return (df.groupBy("region", F.col("chosen_field").alias("filiere"))
            .agg(F.round(F.avg("success") * 100, 1).alias("taux"),
                 F.count("*").alias("effectif"))
            .orderBy("region", "filiere"))


def profils_filieres(df: DataFrame) -> DataFrame:
    return (df.filter(F.col("success") == 1)
            .groupBy(F.col("chosen_field").alias("filiere"))
            .agg(*[F.avg(c).alias(c) for c in cfg.GRADE_COLS])
            .orderBy("filiere"))


def run(df: DataFrame) -> None:
    taux, profils = taux_reussite(df), profils_filieres(df)
    # 1) Stockage distribué (HDFS ou dossier local) en Parquet
    taux.write.mode("overwrite").parquet(f"{cfg.AGG_DIR}/taux_reussite")
    profils.write.mode("overwrite").parquet(f"{cfg.AGG_DIR}/profils_filieres")
    # 2) Export CSV unique pour l'application (tables minuscules : 144 et 12 lignes).
    #    Sans pandas : collect() + module csv (utf-8-sig comme les tables d'origine).
    _export_csv(taux, cfg.APP_DIR / "taux_reussite.csv")
    _export_csv(profils, cfg.APP_DIR / "profils_filieres.csv")


def _export_csv(df: DataFrame, path) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(df.columns)
        w.writerows(tuple(r) for r in df.collect())
