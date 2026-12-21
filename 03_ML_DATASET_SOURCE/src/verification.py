
import pandas as pd

DATA_PATH = "data/raw/students.csv.gz"

print("CHARGEMENT DES DONNEES...")

df = pd.read_csv(
    DATA_PATH,
    usecols=[
        "statut_annee1",
        "success",
        "serie_bac",
        "note_math",
        "note_physique_chimie",
        "note_svt",
        "note_sci_ing",
        "note_eco_gestion"
    ]
)

# 1. Vérifier la correspondance entre statut et success
print("\n=== VERIFICATION DE SUCCESS ===")
print(pd.crosstab(
    df["statut_annee1"],
    df["success"],
    margins=True
))

# 2. Vérifier les valeurs possibles de success
print("\nValeurs de success :")
print(df["success"].value_counts(dropna=False))

# 3. Examiner les notes manquantes selon la série du bac
notes = [
    "note_math",
    "note_physique_chimie",
    "note_svt",
    "note_sci_ing",
    "note_eco_gestion"
]

print("\n=== NOTES MANQUANTES PAR SERIE ===")
print(
    df.groupby("serie_bac")[notes]
      .apply(lambda x: x.isna().mean() * 100)
      .round(2)
)

print("\nVERIFICATION TERMINEE")
