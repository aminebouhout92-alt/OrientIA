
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

print("\nCHARGEMENT DU MODELE V2...")

model = joblib.load("models/random_forest_v2.pkl")

# Train / validation / test
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
)

print("\nTAILLES DES ENSEMBLES")
print("Train      :", len(X_train))
print("Validation :", len(X_val))
print("Test       :", len(X_test))

print("\nPREDICTION SUR VALIDATION...")

# Le modele est deja entraine sur le split 80/20 initial.
# On utilise ici les memes 20% comme validation pour comparer
# les seuils, et on garde le nouveau test de 15% a part.
# Attention : le modele V2 a deja vu une partie de ces donnees.

y_proba = model.predict_proba(X_val)[:, 1]

thresholds = [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]

print("\n========== COMPARAISON DES THRESHOLDS ==========")

for threshold in thresholds:

    y_pred = (y_proba >= threshold).astype(int)

    print(f"\nTHRESHOLD = {threshold}")

    print("Accuracy           :", round(accuracy_score(y_val, y_pred), 4))
    print("Balanced Accuracy  :", round(balanced_accuracy_score(y_val, y_pred), 4))

    print("Recall Echec       :", round(recall_score(y_val, y_pred, pos_label=0), 4))
    print("Precision Echec    :", round(precision_score(y_val, y_pred, pos_label=0), 4))
    print("F1 Echec           :", round(f1_score(y_val, y_pred, pos_label=0), 4))

    print("Recall Reussite    :", round(recall_score(y_val, y_pred, pos_label=1), 4))
    print("F1 Reussite        :", round(f1_score(y_val, y_pred, pos_label=1), 4))
