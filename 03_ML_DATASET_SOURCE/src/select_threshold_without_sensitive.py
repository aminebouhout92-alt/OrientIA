
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    accuracy_score,
    balanced_accuracy_score
)

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet("data/processed/students_clean.parquet")

features = [
    "age_bac",
    "moyenne_national",
    "moyenne_regional",
    "serie_bac",
    "moyenne_generale"
]

X = df[features]
y = df["success"]

# Split 70% / 15% / 15%
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    stratify=y,
    random_state=42
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    stratify=y_temp,
    random_state=42
)

print("\nCHARGEMENT DU MODELE B...")

model = joblib.load(
    "models/random_forest_without_sensitive.pkl"
)

print("\nPREDICTIONS SUR VALIDATION...")

proba = model.predict_proba(X_val)[:, 1]

thresholds = [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]

results = []

for threshold in thresholds:

    y_pred = (proba >= threshold).astype(int)

    # Classe 0 = Echec
    recall_failure = recall_score(
        y_val, y_pred, pos_label=0
    )

    precision_failure = precision_score(
        y_val, y_pred, pos_label=0, zero_division=0
    )

    f1_failure = f1_score(
        y_val, y_pred, pos_label=0
    )

    recall_success = recall_score(
        y_val, y_pred, pos_label=1
    )

    f1_success = f1_score(
        y_val, y_pred, pos_label=1
    )

    balanced_acc = balanced_accuracy_score(
        y_val, y_pred
    )

    accuracy = accuracy_score(y_val, y_pred)

    results.append({
        "Threshold": threshold,
        "Recall_Echec_%": round(recall_failure * 100, 2),
        "Precision_Echec_%": round(precision_failure * 100, 2),
        "F1_Echec_%": round(f1_failure * 100, 2),
        "Recall_Success_%": round(recall_success * 100, 2),
        "F1_Success_%": round(f1_success * 100, 2),
        "Balanced_Accuracy_%": round(balanced_acc * 100, 2),
        "Accuracy_%": round(accuracy * 100, 2)
    })

report = pd.DataFrame(results)

print("\n========== THRESHOLD COMPARISON - VALIDATION ==========")
print(report.to_string(index=False))

report.to_csv(
    "reports/threshold_comparison_without_sensitive.csv",
    index=False
)

print("\nFICHIER SAUVEGARDE.")
print("TEST SET NON UTILISE POUR LE CHOIX DU SEUIL.")
