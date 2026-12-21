
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

print("CHARGEMENT DES DONNEES...")

# Chargement du dataset
df = pd.read_parquet("data/processed/students_clean.parquet")

features = [
    "age_bac",
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "cours_soutien",
    "niveau_etudes_pere",
    "niveau_etudes_mere",
    "revenu_menage_mensuel_mad",
    "serie_bac",
    "moyenne_generale"
]

X = df[features]
y = df["success"]

# Refaire exactement la meme separation
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Chargement du modele deja entraine
print("\nCHARGEMENT DU MODELE...")

model = joblib.load("models/logistic_regression.pkl")

# Predictions
print("\nPREDICTION SUR LES DONNEES TEST...")

y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

# Calcul des metriques
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)
roc_auc = roc_auc_score(y_test, y_proba)

# Affichage des resultats
print("\n========== RESULTATS DU MODELE ==========")

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1-score  : {f1:.4f}")
print(f"ROC-AUC   : {roc_auc:.4f}")

# Matrice de confusion
print("\n========== MATRICE DE CONFUSION ==========")

cm = confusion_matrix(y_test, y_pred)

print(cm)

print("\nOrdre des classes : [0, 1]")
print("Lignes = valeurs reelles")
print("Colonnes = predictions")

# Rapport detaille
print("\n========== RAPPORT DE CLASSIFICATION ==========")

print(classification_report(
    y_test,
    y_pred,
    target_names=["Echec (0)", "Reussite (1)"]
))

# Baseline : toujours predire la classe majoritaire
baseline = y_test.value_counts(normalize=True).max()

print(f"\nBaseline (classe majoritaire) : {baseline:.4f}")

print("\nEVALUATION TERMINEE")
