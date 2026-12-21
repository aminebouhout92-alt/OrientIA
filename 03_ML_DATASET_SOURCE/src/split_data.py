
import pandas as pd

from sklearn.model_selection import train_test_split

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

# Separation Train / Test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\n=== DIMENSIONS DES ENSEMBLES ===")

print("X_train :", X_train.shape)
print("X_test  :", X_test.shape)

print("y_train :", y_train.shape)
print("y_test  :", y_test.shape)

print("\n=== DISTRIBUTION TRAIN ===")
print(y_train.value_counts(normalize=True) * 100)

print("\n=== DISTRIBUTION TEST ===")
print(y_test.value_counts(normalize=True) * 100)

print("\nSPLIT TRAIN / TEST TERMINE")
