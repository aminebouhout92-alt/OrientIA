"""Espace étudiant : formulaire guidé et recommandations indicatives."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import afficher_avertissement_demo, exiger_taux
from utils.model_loader import (
    exiger_profils,
    libelle,
    liste_matieres,
    listes_series_observationnelles,
    recommander,
    recommander_observationnel,
)
from utils.theme import BROWN, GREEN, ORANGE, entete, style_fig


def _taux_region(df, filiere, region):
    subset = df[(df["filiere"] == filiere) & (df["region"] == region)]
    if subset.empty:
        subset = df[df["filiere"] == filiere]
    if subset.empty:
        return None
    if "effectif" in subset.columns and subset["effectif"].sum() > 0:
        return float((subset["taux"] * subset["effectif"]).sum() / subset["effectif"].sum())
    return float(subset["taux"].mean())


def afficher():
    entete("Espace étudiant", "Découvre les filières qui correspondent à ton profil")
    df = exiger_taux()
    afficher_avertissement_demo()
    profils = exiger_profils()
    matieres = liste_matieres(profils)

    st.markdown('<div class="hero"><h2>Construis ton profil d’orientation</h2><p>Renseigne tes résultats scolaires et tes centres d’intérêt pour découvrir les filières les plus proches de ton profil.</p></div>', unsafe_allow_html=True)
    col_form, col_res = st.columns([1, 1.15], gap="large")

    with col_form:
        with st.form("profil_orientia"):
            st.markdown("#### 01 · Profil académique")
            st.caption("Saisis tes notes sur 20. Tu peux utiliser des valeurs décimales.")
            cols = st.columns(2)
            notes = {}
            for i, matiere in enumerate(matieres):
                notes[matiere] = cols[i % 2].number_input(
                    f"{libelle(matiere)} (/20)", min_value=0.0, max_value=20.0,
                    value=12.0, step=0.25, key=f"orientia_note_{matiere}")
            st.markdown("#### 02 · Préférences")
            regions = sorted(df["region"].dropna().unique().tolist())
            region = st.selectbox("Région de référence", regions)
            series = listes_series_observationnelles()
            serie = st.selectbox(
                "Série du baccalauréat",
                series,
                help="Série utilisée par le moteur de recommandation observationnel.",
            ) if series else None
            moyenne_generale = st.number_input(
                "Moyenne générale (/20)",
                min_value=0.0,
                max_value=20.0,
                value=12.0,
                step=0.25,
                key="orientia_moyenne_generale",
            )
            interets = st.multiselect("Filières qui t’intéressent (facultatif)",
                                      sorted(profils["filiere"].dropna().unique()))
            submitted = st.form_submit_button("✨  Générer mes recommandations", use_container_width=True)

    with col_res:
        st.markdown('<div class="section-kicker">TES RÉSULTATS</div>', unsafe_allow_html=True)
        if not submitted:
            st.markdown('<div class="carte student-empty"><div class="top-label">Prêt à commencer ?</div><h3>Ton orientation commence ici.</h3><p>Complète ton profil à gauche pour obtenir un classement indicatif des filières, accompagné de données de réussite observées.</p><div class="student-empty-steps"><span>01 · Notes</span><span>02 · Préférences</span><span>03 · Résultats</span></div></div>', unsafe_allow_html=True)
            st.info("Le score de compatibilité est une indication calculée à partir des profils moyens disponibles. Il ne représente pas une probabilité d'admission.")
            return
        try:
            resultat = recommander(profils, notes, interets)
        except ValueError as exc:
            st.error(f"Impossible de calculer les recommandations : {exc}")
            return
        if resultat.empty:
            st.warning("Aucune recommandation disponible pour ce profil.")
            return

        best = resultat.iloc[0]
        rate = _taux_region(df, best["filiere"], region)
        rate_label = f"{rate:.1f} %" if rate is not None else "Non disponible"
        st.markdown(f'<div class="top-carte"><div class="top-label">Meilleure correspondance</div><div class="top-nom">{escape(str(best["filiere"]))}</div><div class="student-score-row"><span>Compatibilité du profil</span><strong>{best["score"]:.1f} %</strong></div><div class="student-score-track"><span style="width:{float(best["score"]):.1f}%"></span></div><div class="student-result-meta"><span>Réussite observée · {escape(region)}</span><b>{rate_label}</b></div></div>', unsafe_allow_html=True)
        st.caption("Le score mesure la proximité entre tes notes et les profils moyens des filières. Le taux de réussite est une statistique descriptive issue du jeu de données ; ce n'est ni une prédiction individuelle ni une garantie d'admission.")

        st.markdown("##### Tes 3 premières recommandations")
        for rank, (_, row) in enumerate(resultat.head(3).iterrows(), start=1):
            regional_rate = _taux_region(df, row["filiere"], region)
            regional_label = f"{regional_rate:.1f} %" if regional_rate is not None else "n/d"
            st.markdown(f'<div class="recommendation-row"><div class="recommendation-rank">{rank:02d}</div><div class="recommendation-main"><b>{escape(str(row["filiere"]))}</b><span>Réussite observée dans la région : {regional_label}</span></div><strong>{row["score"]:.1f} %</strong></div>', unsafe_allow_html=True)
        st.download_button("⬇️ Télécharger mes recommandations (CSV)", resultat.to_csv(index=False).encode("utf-8-sig"),
                           "orientia_mes_recommandations.csv", "text/csv", use_container_width=True)

        if serie:
            try:
                resultats_observationnels = recommander_observationnel(
                    serie,
                    moyenne_generale,
                    top_n=3,
                )
                if not resultats_observationnels.empty:
                    st.markdown("##### Recommandations statistiquement observées")
                    st.caption("Basées sur les données synthétiques, filtrées par série et moyenne proche.")
                    for _, row in resultats_observationnels.iterrows():
                        st.markdown(
                            f"- **{escape(str(row['filiere_inscrit']))}** — "
                            f"{row['taux_reussite']:.2f} % observés, "
                            f"borne Wilson : {row['borne_inferieure_95']:.2f} %, "
                            f"fiabilité : {row['fiabilite']}"
                        )
            except (FileNotFoundError, ValueError) as exc:
                st.warning(f"Recommandations statistiques indisponibles : {exc}")

    if submitted and "resultat" in locals() and not resultat.empty:
        st.markdown('<div class="section-kicker">COMPARAISON DES FILIÈRES</div>', unsafe_allow_html=True)
        top = resultat.head(8).sort_values("score")
        colors = [GREEN if name == best["filiere"] else BROWN for name in top["filiere"]]
        fig = go.Figure(go.Bar(x=top["score"], y=top["filiere"], orientation="h", marker_color=colors,
                               text=[f"{v:.1f} %" for v in top["score"]], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br>Compatibilité : %{x:.1f} %<extra></extra>"))
        fig.update_layout(title="Compatibilité avec les filières", xaxis_title="Score de compatibilité (%)", yaxis_title="")
        fig.update_xaxes(range=[0, 112], fixedrange=True)
        st.plotly_chart(style_fig(fig, max(330, 42 * len(top) + 100)), use_container_width=True,
                        config={"displayModeBar": False, "scrollZoom": False, "responsive": True})
