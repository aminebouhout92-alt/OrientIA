
"""Point d'entrée du pipeline Big Data EduOrient AI."""

from pyspark.sql import SparkSession

import config as cfg
import ingestion
import aggregates


def main():
    print("\n" + "=" * 55)
    print("       EDUORIENT AI - SPARK PIPELINE")
    print("=" * 55)

    spark = (
        SparkSession.builder
        .appName("EduOrientAI-BigData-Pipeline")
        .master(cfg.SPARK_MASTER)
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.driver.memory", "4g")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:
        print("\n[1/2] INGESTION ET NETTOYAGE")

        clean_df = ingestion.run(spark)

        print("\n[2/2] AGREGATIONS")

        success_rates, profiles = aggregates.run(clean_df)

        print("\n" + "=" * 55)
        print("PIPELINE TERMINE AVEC SUCCES")
        print("=" * 55)

        print("\nAperçu des taux de réussite :")
        success_rates.show(10, truncate=False)

        print("\nAperçu des profils des filières :")
        profiles.show(10, truncate=False)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
