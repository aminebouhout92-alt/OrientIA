import sys
from pathlib import Path
from pyspark.sql import SparkSession
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import ingestion


def test_notes_absentes_conservees_et_hors_bornes_rejetees():
    spark = SparkSession.builder.master("local[1]").getOrCreate()
    df = spark.createDataFrame(
        [("1", "R", "F", 1.0, None), ("2", "R", "F", 0.0, 25.0), ("1", "R", "F", 1.0, None)],
        "student_id string, region string, filiere_inscrit string, success double, note_svt double")
    assert [r.student_id for r in ingestion.clean(df).collect()] == ["1"]
