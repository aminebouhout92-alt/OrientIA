
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet("data/processed/students_clean.parquet")

# Variables explicatives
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

target = "success"

X = df[features]
y = df[target]

# Séparation des variables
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

# Pipeline numérique
numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Pipeline catégoriel
categorical_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Combinaison des deux pipelines
preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_pipeline, numeric_features),
    ("cat", categorical_pipeline, categorical_features)
])

print("\n=== PREPROCESSING CONFIGURE ===")
print("Variables numeriques :", len(numeric_features))
print("Variables categorielles :", len(categorical_features))

print("\n=== TEST DU PREPROCESSING ===")

# Test uniquement sur un échantillon
X_sample = X.sample(n=10000, random_state=42)

X_transformed = preprocessor.fit_transform(X_sample)

print("Dimensions initiales :", X_sample.shape)
print("Dimensions apres transformation :", X_transformed.shape)

print("\nValeurs manquantes apres transformation :",
      "Aucune" if not pd.isna(X_transformed.data if hasattr(X_transformed, "data") else X_transformed).any()
      else "Présentes")

print("\nPREPROCESSING ML : TEST TERMINE")
