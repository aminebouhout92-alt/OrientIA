
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier

print("CHARGEMENT DES DONNEES V2...")

df = pd.read_parquet("data/processed/students_clean.parquet")

features = [
    "age_bac", "sexe", "region", "milieu", "type_lycee",
    "moyenne_national", "moyenne_regional",
    "serie_bac", "moyenne_generale"
]

X = df[features]
y = df["success"]

numeric_features = [
    "age_bac", "moyenne_national",
    "moyenne_regional", "moyenne_generale"
]

categorical_features = [
    "sexe", "region", "milieu", "type_lycee", "serie_bac"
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

classifier = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_leaf=100,
    random_state=42,
    n_jobs=-1
)

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", classifier)
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20,
    random_state=42, stratify=y
)

print("ENTRAINEMENT RANDOM FOREST V2...")

model.fit(X_train, y_train)

joblib.dump(model, "models/random_forest_v2.pkl")

print("MODELE V2 SAUVEGARDE AVEC SUCCES !")
