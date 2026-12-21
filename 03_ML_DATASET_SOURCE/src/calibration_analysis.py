
import os
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss, log_loss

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
# 2. SPLIT IDENTIQUE : 70 / 15 / 15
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

print("\nDIMENSIONS :")
print("Train      :", len(X_train))
print("Validation :", len(X_val))
print("Test       :", len(X_test))

# ==========================================
# 3. CHARGEMENT DU MODELE
# ==========================================

print("\nCHARGEMENT DU RANDOM FOREST...")

model = joblib.load(
    "models/random_forest_v2_threshold.pkl"
)

# ==========================================
# 4. PROBABILITES SUR VALIDATION
# ==========================================

print("\nCALCUL DES PROBABILITES...")

proba_original = model.predict_proba(X_val)[:, 1]

# ==========================================
# 5. CALIBRATION SIGMOID
# ==========================================

print("\nCALIBRATION SIGMOID...")

from sklearn.frozen import FrozenEstimator

calibrated_model = CalibratedClassifierCV(
    estimator=FrozenEstimator(model),
    method="sigmoid"
)

calibrated_model.fit(X_val, y_val)

proba_calibrated = calibrated_model.predict_proba(X_val)[:, 1]

# ==========================================
# 6. METRIQUES DE CALIBRATION
# ==========================================

results = []

for name, probabilities in [
    ("Random Forest Original", proba_original),
    ("Random Forest Calibre", proba_calibrated)
]:

    results.append({
        "Modele": name,
        "Brier_Score": brier_score_loss(
            y_val, probabilities
        ),
        "Log_Loss": log_loss(
            y_val, probabilities
        )
    })

results_df = pd.DataFrame(results)

print("\n========== RESULTATS CALIBRATION ==========")
print(results_df.round(5).to_string(index=False))

# ==========================================
# 7. COURBES DE CALIBRATION
# ==========================================

fraction_original, mean_original = calibration_curve(
    y_val,
    proba_original,
    n_bins=10,
    strategy="quantile"
)

fraction_calibrated, mean_calibrated = calibration_curve(
    y_val,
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
plt.title("Courbe de calibration - Validation")

plt.legend()
plt.grid(alpha=0.3)

os.makedirs("data/reports", exist_ok=True)

plt.savefig(
    "data/reports/calibration_curve.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 8. SAUVEGARDE DES RESULTATS
# ==========================================

results_df.to_csv(
    "data/reports/calibration_metrics.csv",
    index=False
)

joblib.dump(
    calibrated_model,
    "models/random_forest_v2_calibrated.pkl"
)

print("\nFICHIERS GENERES :")
print("- data/reports/calibration_metrics.csv")
print("- data/reports/calibration_curve.png")
print("- models/random_forest_v2_calibrated.pkl")

print("\nANALYSE CALIBRATION TERMINEE.")
