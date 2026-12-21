
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier

print("CHARGEMENT DES DONNEES V2 SANS MOYENNE GENERALE...")

df = pd.read_parquet("data/processed/students_clean.parquet")

# 8 variables explicatives
features = [
    "age_bac",
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "moyenne_national",
    "moyenne_regional",
    "serie_bac"
]

X = df[features]
y = df["success"]

numeric_features = [
    "age_bac",
    "moyenne_national",
    "moyenne_regional"
]

categorical_features = [
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "serie_bac"
]

numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_leaf=100,
        random_state=42,
        n_jobs=-1
    ))
])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("ENTRAINEMENT RANDOM FOREST...")

model.fit(X_train, y_train)

joblib.dump(
    model,
    "models/random_forest_v2_without_general.pkl"
)

print("MODELE SANS MOYENNE GENERALE SAUVEGARDE !")
print("Nombre de variables :", len(features))
print("X_train :", X_train.shape)
print("X_test :", X_test.shape)
