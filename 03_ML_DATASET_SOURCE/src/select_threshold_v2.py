
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    accuracy_score
)

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet("data/processed/students_clean.parquet")

features = [
    "age_bac",
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "moyenne_national",
    "moyenne_regional",
    "serie_bac",
    "moyenne_generale"
]

X = df[features]
y = df["success"]

# Reproduire exactement le meme split
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
)

print("\nCHARGEMENT DU MODELE...")

model = joblib.load("models/random_forest_v2_threshold.pkl")

print("\nPREDICTION SUR VALIDATION...")

y_proba = model.predict_proba(X_val)[:, 1]

thresholds = [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]

results = []

print("\n========== RESULTATS VALIDATION ==========")

for threshold in thresholds:

    # 0 = Echec, 1 = Reussite
    y_pred = (y_proba >= threshold).astype(int)

    recall_echec = recall_score(y_val, y_pred, pos_label=0)
    precision_echec = precision_score(y_val, y_pred, pos_label=0)
    f1_echec = f1_score(y_val, y_pred, pos_label=0)

    recall_reussite = recall_score(y_val, y_pred, pos_label=1)
    f1_reussite = f1_score(y_val, y_pred, pos_label=1)

    balanced_acc = balanced_accuracy_score(y_val, y_pred)
    accuracy = accuracy_score(y_val, y_pred)

    results.append({
        "Threshold": threshold,
        "Recall_Echec": recall_echec,
        "Precision_Echec": precision_echec,
        "F1_Echec": f1_echec,
        "Recall_Reussite": recall_reussite,
        "F1_Reussite": f1_reussite,
        "Balanced_Accuracy": balanced_acc,
        "Accuracy": accuracy
    })

result_df = pd.DataFrame(results)

print(result_df.round(4).to_string(index=False))

result_df.to_csv(
    "reports/threshold_comparison_validation.csv",
    index=False
)

print("\nRESULTATS ENREGISTRES DANS reports/")
