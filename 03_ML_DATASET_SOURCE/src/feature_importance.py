
import pandas as pd
import joblib
import os

print("CHARGEMENT DU MODELE RANDOM FOREST...")

# 1. Charger le modèle entraîné
model = joblib.load("models/random_forest.pkl")

# 2. Récupérer le préprocesseur et le classificateur
preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

# 3. Récupérer les noms des variables après transformation
feature_names = preprocessor.get_feature_names_out()

# 4. Récupérer les importances calculées par Random Forest
importances = classifier.feature_importances_

# 5. Créer un tableau des importances transformées
df_transformed = pd.DataFrame({
    "variable_transformee": feature_names,
    "importance": importances
})

# 6. Variables originales
numeric_features = [
    "age_bac",
    "revenu_menage_mensuel_mad",
    "moyenne_generale"
]

categorical_features = [
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "cours_soutien",
    "niveau_etudes_pere",
    "niveau_etudes_mere",
    "serie_bac"
]

all_features = numeric_features + categorical_features

# 7. Regrouper les importances par variable originale
results = []

for feature in all_features:

    if feature in numeric_features:
        mask = (
            df_transformed["variable_transformee"]
            == f"num__{feature}"
        )
    else:
        mask = df_transformed["variable_transformee"].str.startswith(
            f"cat__{feature}_"
        )

    total_importance = df_transformed.loc[
        mask, "importance"
    ].sum()

    results.append({
        "variable": feature,
        "importance": total_importance
    })

# 8. Trier les variables par importance décroissante
df_importance = pd.DataFrame(results)

df_importance = df_importance.sort_values(
    by="importance",
    ascending=False
)

# 9. Afficher les résultats
print("\n========== FEATURE IMPORTANCE ==========")

for _, row in df_importance.iterrows():
    print(
        f"{row['variable']:<35} "
        f"{row['importance']:.4f} "
        f"({row['importance'] * 100:.2f} %)"
    )

# 10. Sauvegarder les résultats
os.makedirs("reports", exist_ok=True)

df_importance.to_csv(
    "reports/feature_importance_random_forest.csv",
    index=False
)

print("\nRESULTATS SAUVEGARDES !")
print("reports/feature_importance_random_forest.csv")

print("\nANALYSE TERMINEE !")
