
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    balanced_accuracy_score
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

# Reproduire exactement le split 70/15/15
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

print("\nCHARGEMENT DU MODELE...")

model = joblib.load("models/random_forest_v2_threshold.pkl")

print("\nPREDICTION SUR TEST FINAL...")

y_proba = model.predict_proba(X_test)[:, 1]

# Seuil choisi uniquement sur validation
THRESHOLD = 0.60

y_pred = (y_proba >= THRESHOLD).astype(int)

print("\n========== RAPPORT FINAL ==========")

print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Echec (0)", "Reussite (1)"],
    digits=4
))

print("\n========== MATRICE DE CONFUSION ==========")

print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

print("\n========== METRIQUES GLOBALES ==========")

print("Threshold:", THRESHOLD)
print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
print("Balanced Accuracy:", round(
    balanced_accuracy_score(y_test, y_pred), 4
))
