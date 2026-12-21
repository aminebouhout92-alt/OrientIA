
import pandas as pd
import numpy as np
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

# Même séparation 70% / 15% / 15%
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    stratify=y,
    random_state=42
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    stratify=y_temp,
    random_state=42
)

print("CHARGEMENT DU MODELE...")

model = joblib.load("models/random_forest_v2_threshold.pkl")

# Seuil choisi sur la validation
THRESHOLD = 0.60

proba_success = model.predict_proba(X_test)[:, 1]

# 1 = réussite prédite, 0 = échec prédit
y_pred = (proba_success >= THRESHOLD).astype(int)

results = X_test.copy()
results["y_true"] = y_test
results["y_pred"] = y_pred

# Calcul des indicateurs par groupe
def calculate_metrics(data, column):

    rows = []

    for group, subset in data.groupby(column):

        actual_failure = subset["y_true"] == 0
        actual_success = subset["y_true"] == 1

        predicted_failure = subset["y_pred"] == 0

        n_failure = actual_failure.sum()
        n_success = actual_success.sum()
        n_total = len(subset)

        # Faux alertes : réussites prédites comme échecs
        false_alerts = (
            actual_success & predicted_failure
        ).sum()

        # Échecs réels prédits comme réussites
        missed_failures = (
            actual_failure & (subset["y_pred"] == 1)
        ).sum()

        # Taux de faux alertes
        false_alert_rate = (
            false_alerts / n_success * 100
            if n_success > 0 else np.nan
        )

        # Taux d'échecs manqués
        missed_failure_rate = (
            missed_failures / n_failure * 100
            if n_failure > 0 else np.nan
        )

        # Pourcentage du groupe recevant une alerte échec
        alert_rate = predicted_failure.sum() / n_total * 100

        # Précision des alertes échec
        alert_precision = (
            (actual_failure & predicted_failure).sum()
            / predicted_failure.sum() * 100
            if predicted_failure.sum() > 0 else np.nan
        )

        rows.append({
            "Groupe": group,
            "Effectif": n_total,
            "Nb_Echecs_Reels": n_failure,
            "Nb_Reussites_Reelles": n_success,
            "Taux_Faux_Alertes_%": round(false_alert_rate, 2),
            "Taux_Echecs_Manques_%": round(missed_failure_rate, 2),
            "Taux_Alerte_Echec_%": round(alert_rate, 2),
            "Precision_Alerte_Echec_%": round(alert_precision, 2)
        })

    return pd.DataFrame(rows)


print("\nANALYSE FAIRNESS...")

groups = ["sexe", "milieu", "region", "type_lycee"]

for column in groups:

    print(f"\n===== ANALYSE : {column.upper()} =====")

    report = calculate_metrics(results, column)

    print(report.to_string(index=False))

    output_path = f"reports/fairness_metrics_{column}.csv"

    report.to_csv(output_path, index=False)

    print(f"\nFichier sauvegarde : {output_path}")

print("\nANALYSE TERMINEE.")
