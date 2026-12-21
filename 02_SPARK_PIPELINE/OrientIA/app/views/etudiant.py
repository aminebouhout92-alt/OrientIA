"""Vue étudiant (tâche 17) : formulaire et recommandations (vraies données)."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import afficher_avertissement_demo, exiger_taux
from utils.model_loader import exiger_profils, libelle, liste_matieres, recommander
from utils.theme import BROWN, GREEN, entete, ligne, nombre_anime, style_fig


def afficher():
    entete("Espace étudiant", "Découvre les filières qui te correspondent")

    df = exiger_taux()
    afficher_avertissement_demo()
    profils = exiger_profils()
    matieres = liste_matieres(profils)

    st.markdown(
        '<div class="hero"><h2>Trouve la filière qui te ressemble</h2>'
        '<p>Renseigne tes notes et tes centres d\'intérêt, '
        'on te propose les filières les plus adaptées.</p></div>',
        unsafe_allow_html=True,
    )

    col_form, col_res = st.columns([1, 1.2])

    # ---------- Formulaire (les matières viennent des données) ----------
    with col_form:
        with st.form("profil"):
            st.markdown("##### Ton profil")
            cols = st.columns(2)
            notes = {}
            for i, m in enumerate(matieres):
                notes[m] = cols[i % 2].number_input(
                    f"{libelle(m)} (/20)", 0.0, 20.0, 12.0, 0.25, key=f"note_{m}"
                )
            region = st.selectbox("Région", sorted(df["region"].unique()))
            interets = st.multiselect("Domaines qui t'intéressent",
                                      sorted(profils["filiere"].unique()))
            envoye = st.form_submit_button("Recommander  →")

    # ---------- Résultats ----------
    with col_res:
        if not envoye:
            st.markdown(
                '<div class="carte"><div class="top-label">Résultats</div>'
                '<div style="margin-top:.5rem">Remplis le formulaire puis clique sur '
                '<b>Recommander</b> pour voir tes filières.</div></div>',
                unsafe_allow_html=True,
            )
            return

        try:
            resultat = recommander(profils, notes, interets)
        except ValueError as exc:
            st.error(f"Impossible de calculer les recommandations : {exc}")
            return
        if resultat.empty:
            st.warning("Aucune recommandation disponible pour ce profil.")
            return
        meilleure = resultat.iloc[0]
        st.toast("Recommandations prêtes", icon="✅")

        # Taux de réussite réel de la meilleure filière (dans la région, sinon national)
        sous = df[(df["filiere"] == meilleure["filiere"]) & (df["region"] == region)]
        if sous.empty:
            sous = df[df["filiere"] == meilleure["filiere"]]
        reussite = nombre_anime(sous["taux"].mean()) if not sous.empty else "n/d"

        st.markdown(
            '<div class="top-carte"><div class="top-label">Meilleure recommandation</div>'
            f'<div class="top-nom">{escape(str(meilleure["filiere"]))}</div>'
            f'<span class="pill">Compatibilité {nombre_anime(meilleure["score"])}</span>'
            f'<span class="pill">Réussite {reussite}</span></div>',
            unsafe_allow_html=True,
        )

        st.caption("Le score mesure la proximité entre tes notes et les profils moyens des filières. Il s’agit d’une aide indicative, pas d’une garantie d’admission ou de réussite.")
        st.markdown("##### Autres filières")
        lignes = "".join(
            ligne(rang + 1, row["filiere"], f'{row["score"]} %', barre=row["score"], ordre=k)
            for k, (rang, row) in enumerate(resultat.iloc[1:8].iterrows())
        )
        st.markdown(lignes, unsafe_allow_html=True)

    # ---------- Graphique ----------
    top = resultat.head(10)
    couleurs = [GREEN if i == 0 else BROWN for i in range(len(top))]
    fig = go.Figure(go.Bar(
        x=top["filiere"], y=top["score"], marker_color=couleurs,
        text=[f"{s}%" for s in top["score"]], textposition="outside",
        cliponaxis=False,
    ))
    fig.update_layout(title="Compatibilité avec chaque filière", xaxis_title="Filière", yaxis_title="Score (%)")
    fig.update_yaxes(range=[0, 115])
    st.plotly_chart(style_fig(fig), use_container_width=True)