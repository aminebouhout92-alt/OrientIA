import pandas as pd
import joblib
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)
from sklearn.model_selection import train_test_split


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"
MODEL_PATH = BASE_DIR / "models" / "random_forest_v2_threshold.pkl"
REPORT_DIR = BASE_DIR / "reports"


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(DATA_PATH)
    features = [
        "age_bac", "sexe", "region", "milieu", "type_lycee",
        "moyenne_national", "moyenne_regional",
        "serie_bac", "moyenne_generale"
    ]
    X = df[features]
    y = df["success"]

    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50,
        random_state=42, stratify=y_temp
    )

    model = joblib.load(MODEL_PATH)
    threshold = 0.60
    y_pred = (
        model.predict_proba(X_test)[:, 1] >= threshold
    ).astype(int)

    rows = []
    for region, subset in X_test.groupby("region", sort=True):
        positions = subset.index
        y_true_group = y_test.loc[positions]
        y_pred_group = y_pred[X_test.index.get_indexer(positions)]

        tn, fp, fn, tp = confusion_matrix(
            y_true_group, y_pred_group, labels=[0, 1]
        ).ravel()

        rows.append({
            "region": region,
            "effectif": len(y_true_group),
            "accuracy": accuracy_score(y_true_group, y_pred_group),
            "precision": precision_score(
                y_true_group, y_pred_group, zero_division=0
            ),
            "recall": recall_score(
                y_true_group, y_pred_group, zero_division=0
            ),
            "f1": f1_score(
                y_true_group, y_pred_group, zero_division=0
            ),
            "false_positive_rate": fp / (fp + tn) if (fp + tn) else 0,
            "false_negative_rate": fn / (fn + tp) if (fn + tp) else 0,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp
        })

    report = pd.DataFrame(rows).sort_values("region")
    report.to_csv(
        REPORT_DIR / "fairness_region_complete.csv",
        index=False
    )
    print(report.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
