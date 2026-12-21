
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier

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

# Division : 70% Train, 15% Validation, 15% Test
X_train, X_temp, y_train, y_temp = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

print("\nTAILLES DES ENSEMBLES")
print("Train      :", len(X_train))
print("Validation :", len(X_val))
print("Test       :", len(X_test))

numeric_features = [
    "age_bac",
    "moyenne_national",
    "moyenne_regional",
    "moyenne_generale"
]

categorical_features = [
    "sexe",
    "region",
    "milieu",
    "type_lycee",
    "serie_bac"
]

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])

model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_leaf=100,
    random_state=42,
    n_jobs=-1
)

pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", model)
])

print("\nENTRAINEMENT DU MODELE V2...")

pipeline.fit(X_train, y_train)

joblib.dump(
    pipeline,
    "models/random_forest_v2_threshold.pkl"
)

print("\nMODELE ENREGISTRE AVEC SUCCES !")
