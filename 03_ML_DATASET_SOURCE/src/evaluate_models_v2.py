
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

print("CHARGEMENT DES DONNEES V2...")

df = pd.read_parquet(
    "data/processed/students_clean.parquet"
)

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

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

models = {
    "Logistic Regression V2": "models/logistic_regression_v2.pkl",
    "Decision Tree V2": "models/decision_tree_v2.pkl",
    "Random Forest V2": "models/random_forest_v2.pkl"
}

results = []

for name, path in models.items():

    print(f"\nEVALUATION : {name}")

    model = joblib.load(path)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_proba)

    print(f"Accuracy  : {accuracy:.4f}")
    print(f"Precision : {precision:.4f}")
    print(f"Recall    : {recall:.4f}")
    print(f"F1-score  : {f1:.4f}")
    print(f"ROC-AUC   : {roc_auc:.4f}")

    results.append({
        "Modele": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1,
        "ROC-AUC": roc_auc
    })

df_results = pd.DataFrame(results)

print("\n========== COMPARAISON DES MODELES V2 ==========")
print(df_results.to_string(index=False))

df_results.to_csv(
    "reports/comparaison_modeles_v2.csv",
    index=False
)

print("\nRESULTATS SAUVEGARDES !")
