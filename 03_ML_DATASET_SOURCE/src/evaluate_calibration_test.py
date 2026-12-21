
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    roc_auc_score
)
from sklearn.calibration import calibration_curve
import matplotlib.pyplot as plt

print("CHARGEMENT DES DONNEES...")

# ==========================================
# 1. CHARGEMENT DES DONNEES
# ==========================================

df = pd.read_parquet(
    "data/processed/students_clean.parquet"
)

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

# ==========================================
# 2. REPRODUIRE EXACTEMENT LE SPLIT
# ==========================================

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

print("\nTAILLE TEST :", len(X_test))

# ==========================================
# 3. CHARGER LES DEUX MODELES
# ==========================================

print("\nCHARGEMENT DES MODELES...")

original_model = joblib.load(
    "models/random_forest_v2_threshold.pkl"
)

calibrated_model = joblib.load(
    "models/random_forest_v2_calibrated.pkl"
)

# ==========================================
# 4. PREDICTIONS SUR TEST
# ==========================================

print("\nPREDICTIONS SUR TEST...")

proba_original = original_model.predict_proba(X_test)[:, 1]

proba_calibrated = calibrated_model.predict_proba(X_test)[:, 1]

# ==========================================
# 5. CALCUL DES METRIQUES
# ==========================================

results = []

for name, probabilities in [
    ("Random Forest Original", proba_original),
    ("Random Forest Calibre", proba_calibrated)
]:

    results.append({
        "Modele": name,
        "Brier_Score": brier_score_loss(
            y_test, probabilities
        ),
        "Log_Loss": log_loss(
            y_test, probabilities
        ),
        "ROC_AUC": roc_auc_score(
            y_test, probabilities
        )
    })

results_df = pd.DataFrame(results)

print("\n========== RESULTATS FINAUX TEST ==========")
print(results_df.round(5).to_string(index=False))

# ==========================================
# 6. COURBE DE CALIBRATION
# ==========================================

fraction_original, mean_original = calibration_curve(
    y_test,
    proba_original,
    n_bins=10,
    strategy="quantile"
)

fraction_calibrated, mean_calibrated = calibration_curve(
    y_test,
    proba_calibrated,
    n_bins=10,
    strategy="quantile"
)

plt.figure(figsize=(9, 7))

plt.plot(
    mean_original,
    fraction_original,
    marker="o",
    label="Random Forest Original"
)

plt.plot(
    mean_calibrated,
    fraction_calibrated,
    marker="s",
    label="Random Forest Calibre"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Calibration parfaite"
)

plt.xlabel("Probabilite moyenne predite")
plt.ylabel("Taux de reussite observe")
plt.title("Calibration finale - Test")

plt.legend()
plt.grid(alpha=0.3)

os.makedirs("data/reports", exist_ok=True)

plt.savefig(
    "data/reports/calibration_test_curve.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 7. SAUVEGARDE DES RESULTATS
# ==========================================

results_df.to_csv(
    "data/reports/calibration_test_metrics.csv",
    index=False
)

print("\nFICHIERS GENERES :")
print("- data/reports/calibration_test_metrics.csv")
print("- data/reports/calibration_test_curve.png")

print("\nEVALUATION CALIBRATION TEST TERMINEE.")
