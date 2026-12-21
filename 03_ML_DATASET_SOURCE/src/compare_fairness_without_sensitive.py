
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
    roc_auc_score
)

print("CHARGEMENT DES DONNEES...")

df = pd.read_parquet("data/processed/students_clean.parquet")

# Variables du modele actuel
features_A = [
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

# Variables du modele sans variables sensibles
features_B = [
    "age_bac",
    "moyenne_national",
    "moyenne_regional",
    "serie_bac",
    "moyenne_generale"
]

sensitive_groups = [
    "sexe",
    "milieu",
    "region",
    "type_lycee"
]

X = df[features_A]
y = df["success"]

# Split 70% / 15% / 15%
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

THRESHOLD = 0.60

print("\nCHARGEMENT DU MODELE A...")

model_A = joblib.load(
    "models/random_forest_v2_threshold.pkl"
)

# --------------------------------------------------
# Construction du modele B
# --------------------------------------------------

print("\nPREPARATION DU MODELE B...")

numeric_features = [
    "age_bac",
    "moyenne_national",
    "moyenne_regional",
    "moyenne_generale"
]

categorical_features = ["serie_bac"]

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

model_B = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_leaf=100,
        random_state=42,
        n_jobs=-1
    ))
])

print("\nENTRAINEMENT DU MODELE B...")

model_B.fit(X_train[features_B], y_train)

os.makedirs("models", exist_ok=True)

joblib.dump(
    model_B,
    "models/random_forest_without_sensitive.pkl"
)

print("MODELE B SAUVEGARDE.")

# --------------------------------------------------
# Predictions
# --------------------------------------------------

print("\nPREDICTIONS SUR TEST...")

proba_A = model_A.predict_proba(X_test)[:, 1]
proba_B = model_B.predict_proba(X_test[features_B])[:, 1]

pred_A = (proba_A >= THRESHOLD).astype(int)
pred_B = (proba_B >= THRESHOLD).astype(int)

# --------------------------------------------------
# Performance globale
# --------------------------------------------------

def evaluate_model(name, y_true, y_pred, probabilities):

    return {
        "Modele": name,
        "Accuracy_%": round(accuracy_score(y_true, y_pred) * 100, 2),
        "Precision_%": round(
            precision_score(y_true, y_pred, zero_division=0) * 100, 2
        ),
        "Recall_Success_%": round(
            recall_score(y_true, y_pred) * 100, 2
        ),
        "F1_Success_%": round(
            f1_score(y_true, y_pred) * 100, 2
        ),
        "Balanced_Accuracy_%": round(
            balanced_accuracy_score(y_true, y_pred) * 100, 2
        ),
        "ROC_AUC_%": round(
            roc_auc_score(y_true, probabilities) * 100, 2
        )
    }


performance = pd.DataFrame([
    evaluate_model("Modele A - Avec variables sensibles",
                   y_test, pred_A, proba_A),

    evaluate_model("Modele B - Sans variables sensibles",
                   y_test, pred_B, proba_B)
])

print("\n========== PERFORMANCE COMPARISON ==========")
print(performance.to_string(index=False))

performance.to_csv(
    "reports/performance_sensitive_comparison.csv",
    index=False
)

# --------------------------------------------------
# Fairness par groupe
# --------------------------------------------------

def fairness_analysis(data, column, predictions, model_name):

    subset_data = data.copy()
    subset_data["y_pred"] = predictions

    rows = []

    for group, subset in subset_data.groupby(column):

        actual_failure = subset["y_true"] == 0
        actual_success = subset["y_true"] == 1

        predicted_failure = subset["y_pred"] == 0

        n_failure = actual_failure.sum()
        n_success = actual_success.sum()
        n_total = len(subset)

        false_alerts = (
            actual_success & predicted_failure
        ).sum()

        missed_failures = (
            actual_failure & (subset["y_pred"] == 1)
        ).sum()

        false_alert_rate = (
            false_alerts / n_success * 100
            if n_success else np.nan
        )

        missed_failure_rate = (
            missed_failures / n_failure * 100
            if n_failure else np.nan
        )

        alert_rate = (
            predicted_failure.sum() / n_total * 100
        )

        rows.append({
            "Modele": model_name,
            "Groupe": group,
            "Effectif": n_total,
            "Taux_Faux_Alertes_%": round(false_alert_rate, 2),
            "Taux_Echecs_Manques_%": round(missed_failure_rate, 2),
            "Taux_Alerte_Echec_%": round(alert_rate, 2)
        })

    return pd.DataFrame(rows)


print("\n========== FAIRNESS COMPARISON ==========")

test_data = X_test[sensitive_groups].copy()
test_data["y_true"] = y_test

all_fairness = []

for column in sensitive_groups:

    result_A = fairness_analysis(
        test_data, column, pred_A, "Modele A"
    )

    result_B = fairness_analysis(
        test_data, column, pred_B, "Modele B"
    )

    comparison = pd.concat(
        [result_A, result_B],
        ignore_index=True
    )

    print(f"\n===== {column.upper()} =====")
    print(comparison.to_string(index=False))

    all_fairness.append(comparison)

    comparison.to_csv(
        f"reports/fairness_comparison_{column}.csv",
        index=False
    )

print("\nANALYSE TERMINEE.")

print("\nFICHIERS GENERES :")
print("- reports/performance_sensitive_comparison.csv")
print("- reports/fairness_comparison_sexe.csv")
print("- reports/fairness_comparison_milieu.csv")
print("- reports/fairness_comparison_region.csv")
print("- reports/fairness_comparison_type_lycee.csv")
