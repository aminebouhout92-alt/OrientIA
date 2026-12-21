
import pandas as pd

DATA_PATH = "data/raw/students.csv.gz"

print("CHARGEMENT DES DONNEES...")

df = pd.read_csv(DATA_PATH, nrows=100000)

print("\n=== VERIFICATION DES CHAINES NAN ===")

for col in df.select_dtypes(include="object").columns:
    count = df[col].astype(str).str.strip().str.lower().eq("nan").sum()

    if count > 0:
        print(f"{col}: {count} valeurs 'nan'")

print("\n=== VERIFICATION DES VALEURS UNIQUES ===")

for col in ["niveau_etudes_pere", "niveau_etudes_mere"]:
    print(f"\n{col}")
    print(df[col].value_counts(dropna=False))

print("\nVERIFICATION TERMINEE")
