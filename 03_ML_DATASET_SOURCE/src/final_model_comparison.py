
import pandas as pd
import os

print("CHARGEMENT DES RAPPORTS...")

# 1. Performance globale
performance = pd.read_csv(
    "reports/performance_sensitive_comparison.csv"
)

print("\n========== PERFORMANCE ==========")
print(performance.to_string(index=False))

# 2. Fairness comparison
groups = [
    "sexe",
    "milieu",
    "region",
    "type_lycee"
]

fairness_results = []

for group in groups:

    path = f"reports/fairness_comparison_{group}.csv"

    df = pd.read_csv(path)

    for model in ["Modele A", "Modele B"]:

        subset = df[df["Modele"] == model]

        false_alert_gap = (
            subset["Taux_Faux_Alertes_%"].max()
            - subset["Taux_Faux_Alertes_%"].min()
        )

        missed_failure_gap = (
            subset["Taux_Echecs_Manques_%"].max()
            - subset["Taux_Echecs_Manques_%"].min()
        )

        fairness_results.append({
            "Dimension": group,
            "Modele": model,
            "Ecart_Faux_Alertes": round(
                false_alert_gap, 2
            ),
            "Ecart_Echecs_Manques": round(
                missed_failure_gap, 2
            )
        })

fairness_summary = pd.DataFrame(fairness_results)

print("\n========== FAIRNESS GAPS ==========")
print(fairness_summary.to_string(index=False))

# 3. Threshold selection for Model B
thresholds = pd.read_csv(
    "reports/threshold_comparison_without_sensitive.csv"
)

selected = thresholds[
    thresholds["Threshold"] == 0.60
]

print("\n========== THRESHOLD B ==========")
print(selected.to_string(index=False))

# 4. Save unified results
os.makedirs("reports", exist_ok=True)

performance.to_csv(
    "reports/final_performance_comparison.csv",
    index=False
)

fairness_summary.to_csv(
    "reports/final_fairness_summary.csv",
    index=False
)

selected.to_csv(
    "reports/final_selected_threshold.csv",
    index=False
)

print("\nRAPPORTS FINAUX GENERES :")
print("- reports/final_performance_comparison.csv")
print("- reports/final_fairness_summary.csv")
print("- reports/final_selected_threshold.csv")

print("\nCOMPARAISON TERMINEE.")
