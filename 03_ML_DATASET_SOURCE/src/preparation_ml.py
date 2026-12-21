
import pandas as pd

# 1. Chargement des données nettoyées
print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet("data/processed/students_clean.parquet")

# 2. Variables explicatives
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

# 3. Variable cible
target = "success"

# 4. Vérification des colonnes
print("\n=== VERIFICATION DES COLONNES ===")

missing_columns = [
    col for col in features + [target]
    if col not in df.columns
]

if missing_columns:
    print("Colonnes manquantes :", missing_columns)
else:
    print("Toutes les colonnes existent.")

# 5. Vérification de la cible
print("\n=== DISTRIBUTION DE LA CIBLE ===")
print(df[target].value_counts())
print("\nPourcentages :")
print(df[target].value_counts(normalize=True) * 100)

# 6. Vérification des valeurs manquantes
print("\n=== VALEURS MANQUANTES ===")
print(df[features].isnull().sum())

# 7. Dimensions des données sélectionnées
X = df[features]
y = df[target]

print("\n=== DIMENSIONS ===")
print("X :", X.shape)
print("y :", y.shape)

print("\nPREPARATION ML : VERIFICATION TERMINEE")
