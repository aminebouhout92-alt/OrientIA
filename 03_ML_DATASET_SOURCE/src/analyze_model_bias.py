
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split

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

# Reproduire exactement le split 70/15/15
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

print("\nCHARGEMENT DU MODELE...")

model = joblib.load("models/random_forest_v2_threshold.pkl")

print("\nPREDICTION SUR TEST...")

THRESHOLD = 0.60

y_proba = model.predict_proba(X_test)[:, 1]
y_pred = (y_proba >= THRESHOLD).astype(int)

# Construire le tableau d'analyse
results = X_test[
    ["sexe", "region", "milieu", "type_lycee"]
].copy()

results["y_true"] = y_test.to_numpy()
results["y_pred"] = y_pred

def calculate_group_metrics(data, column):

    rows = []

    for group, subset in data.groupby(column, dropna=False):

        actual_failure = subset["y_true"] == 0
        actual_success = subset["y_true"] == 1

        predicted_failure = subset["y_pred"] == 0
        predicted_success = subset["y_pred"] == 1

        n_failure = actual_failure.sum()
        n_success = actual_success.sum()

        recall_failure = (
            ((actual_failure) & (predicted_failure)).sum() / n_failure
            if n_failure > 0 else 0
        )

        recall_success = (
            ((actual_success) & (predicted_success)).sum() / n_success
            if n_success > 0 else 0
        )

        precision_failure = (
            ((actual_failure) & (predicted_failure)).sum()
            / predicted_failure.sum()
            if predicted_failure.sum() > 0 else 0
        )

        accuracy = (subset["y_true"] == subset["y_pred"]).mean()

        rows.append({
            "Groupe": str(group),
            "Effectif": len(subset),
            "Nb_Echecs": n_failure,
            "Recall_Echec_%": recall_failure * 100,
            "Precision_Echec_%": precision_failure * 100,
            "Nb_Reussites": n_success,
            "Recall_Reussite_%": recall_success * 100,
            "Accuracy_%": accuracy * 100
        })

    return pd.DataFrame(rows)

columns_to_analyze = [
    "sexe",
    "milieu",
    "region",
    "type_lycee"
]

for column in columns_to_analyze:

    print(f"\n========== ANALYSE PAR {column.upper()} ==========")

    report = calculate_group_metrics(results, column)

    print(report.round(2).to_string(index=False))

    report.to_csv(
        f"reports/bias_analysis_{column}.csv",
        index=False
    )

print("\nANALYSE TERMINEE !")
print("Rapports sauvegardes dans le dossier reports/")
