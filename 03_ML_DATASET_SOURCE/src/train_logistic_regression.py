
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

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
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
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
    ("classifier", LogisticRegression(
        max_iter=1000,
        random_state=42
    ))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20,
    random_state=42, stratify=y
)

print("ENTRAINEMENT LOGISTIC REGRESSION V2...")

model.fit(X_train, y_train)

joblib.dump(model, "models/logistic_regression_v2.pkl")

print("MODELE V2 SAUVEGARDE AVEC SUCCES !")
