
import unittest
from pathlib import Path

import joblib
import pandas as pd

from recommendation_engine import load_data, recommend_fields


BASE_DIR = Path(__file__).resolve().parent.parent


class RecommendationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_data()
        cls.series = sorted(cls.df["serie_bac"].dropna().unique().tolist())

    def test_every_baccalaureate_series(self):
        self.assertGreater(len(self.series), 0)
        for serie in self.series:
            with self.subTest(serie=serie):
                result = recommend_fields(serie, 14, top_n=3)
                self.assertLessEqual(len(result), 3)
                if not result.empty:
                    self.assertIn(
                        "borne_inferieure_95",
                        result.columns
                    )

    def test_average_levels(self):
        for moyenne in [10, 11, 12, 14, 16, 18]:
            with self.subTest(moyenne=moyenne):
                result = recommend_fields(
                    "Sciences physiques", moyenne, top_n=3
                )
                self.assertLessEqual(len(result), 3)

    def test_unknown_series_and_missing_series(self):
        self.assertTrue(recommend_fields("Serie inconnue", 14).empty)
        self.assertTrue(recommend_fields(None, 14).empty)
        self.assertTrue(recommend_fields("", 14).empty)

    def test_invalid_averages(self):
        for moyenne in [-1, 21, float("nan"), None, "abc"]:
            with self.subTest(moyenne=moyenne):
                with self.assertRaises(ValueError):
                    recommend_fields("Sciences physiques", moyenne)

    def test_missing_and_insufficient_samples(self):
        result = recommend_fields("Serie inconnue", 14)
        self.assertTrue(result.empty)
        at_extreme = recommend_fields("Sciences physiques", 20)
        self.assertLessEqual(len(at_extreme), 3)

    def test_ranking_and_reproducibility(self):
        first = recommend_fields("Sciences physiques", 14)
        second = recommend_fields("Sciences physiques", 14)
        pd.testing.assert_frame_equal(first, second)
        if not first.empty:
            lower_bounds = first["borne_inferieure_95"].tolist()
            self.assertEqual(lower_bounds, sorted(lower_bounds, reverse=True))
            required = {
                "filiere_inscrit",
                "nombre_etudiants",
                "taux_reussite",
                "borne_inferieure_95",
                "fiabilite",
                "moyenne_comparaison",
                "explication"
            }
            self.assertTrue(required.issubset(first.columns))

    def test_model_loading_and_prediction(self):
        df = pd.read_parquet(
            BASE_DIR / "data" / "processed" / "students_clean.parquet"
        )
        features = [
            "age_bac", "sexe", "region", "milieu", "type_lycee",
            "moyenne_national", "moyenne_regional",
            "serie_bac", "moyenne_generale"
        ]
        sample = df.iloc[:500]
        X = sample[features]

        for model_name in [
            "logistic_regression_v2.pkl",
            "random_forest_v2.pkl"
        ]:
            with self.subTest(model=model_name):
                model = joblib.load(
                    BASE_DIR / "models" / model_name
                )
                predicted = model.predict(X)
                probabilities = model.predict_proba(X)[:, 1]
                self.assertEqual(len(predicted), len(X))
                self.assertTrue(
                    set(predicted).issubset({0, 1})
                )
                self.assertTrue(
                    (probabilities >= 0).all()
                    and (probabilities <= 1).all()
                )
                self.assertFalse(
                    pd.isna(predicted).any()
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
