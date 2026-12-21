
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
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

print("\nCHARGEMENT DU MODELE V3...")

model = joblib.load("models/random_forest_v3_balanced.pkl")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nPREDICTION...")

y_pred = model.predict(X_test)

print("\n========== RAPPORT PAR CLASSE V3 ==========")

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
print("Accuracy:", accuracy_score(y_test, y_pred))
print("Balanced Accuracy:", balanced_accuracy_score(y_test, y_pred))
