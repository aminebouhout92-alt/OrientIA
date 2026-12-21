import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "students_clean.parquet"
REPORT_DIR = BASE_DIR / "data" / "reports"


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(
        DATA_PATH,
        columns=["admis_voeu1", "filiere_voeu1", "filiere_inscrit"]
    )

    admis = df["admis_voeu1"].astype("string").str.strip()
    voeu = df["filiere_voeu1"].astype("string").str.strip()
    inscrit = df["filiere_inscrit"].astype("string").str.strip()

    counts = admis.value_counts(dropna=False).sort_index()
    inconsistency_mask = (admis == "0") & (voeu == inscrit)

    summary = pd.DataFrame([
        {
            "indicateur": "total_records",
            "valeur": len(df)
        },
        {
            "indicateur": "admis_voeu1_egal_1",
            "valeur": int((admis == "1").sum())
        },
        {
            "indicateur": "admis_voeu1_egal_0",
            "valeur": int((admis == "0").sum())
        },
        {
            "indicateur": "admis_0_et_voeu_egal_inscrit",
            "valeur": int(inconsistency_mask.sum())
        },
        {
            "indicateur": "valeurs_admis_non_documentees",
            "valeur": int(
                (~admis.isin(["0", "1"]) | admis.isna()).sum()
            )
        }
    ])

    summary.to_csv(
        REPORT_DIR / "data_consistency_audit.csv",
        index=False
    )
    counts.rename("effectif").rename_axis("admis_voeu1").to_csv(
        REPORT_DIR / "admis_voeu1_counts.csv"
    )

    print(summary.to_string(index=False))
    print(
        "\nLimitation: la logique de generation brute n'est pas disponible "
        "dans le projet audite; aucune correction n'est appliquee au dataset."
    )


if __name__ == "__main__":
    main()
