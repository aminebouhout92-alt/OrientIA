
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance

print("CHARGEMENT DES DONNEES V2...")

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

# Même séparation que pendant l'entrainement
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("CHARGEMENT DU RANDOM FOREST V2...")

model = joblib.load("models/random_forest_v2.pkl")

print("CALCUL DES IMPORTANCES...")

result = permutation_importance(
    model,
    X_test,
    y_test,
    scoring="roc_auc",
    n_repeats=5,
    random_state=42,
    n_jobs=-1,
    max_samples=0.2
)

importance_df = pd.DataFrame({
    "Variable": features,
    "Importance": result.importances_mean,
    "Ecart_type": result.importances_std
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

importance_df["Importance_%"] = (
    importance_df["Importance"] * 100
)

print("\n========== IMPORTANCE DES VARIABLES V2 ==========")

print(
    importance_df[
        ["Variable", "Importance_%", "Ecart_type"]
    ].to_string(index=False)
)

importance_df.to_csv(
    "reports/feature_importance_random_forest_v2.csv",
    index=False
)

print("\nRESULTATS SAUVEGARDES AVEC SUCCES !")
