"""Espace décideur — tableau de bord analytique OrientIA."""
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import afficher_avertissement_demo, exiger_taux
from utils.theme import ORANGE, GREEN, entete, kpi, style_fig


def _moyenne_ponderee(frame):
    if frame.empty:
        return 0.0
    if "effectif" in frame.columns and frame["effectif"].sum() > 0:
        return float((frame["taux"] * frame["effectif"]).sum() / frame["effectif"].sum())
    return float(frame["taux"].mean())


def afficher():
    df = exiger_taux()
    afficher_avertissement_demo()

    total_source = int(df["effectif"].sum()) if "effectif" in df.columns else None
    badge = f'<span class="badge-live">{total_source:,} observations sources'.replace(",", " ") + '</span>' if total_source else f'<span class="badge-live">{len(df)} agrégats chargés</span>'
    entete("Vue d’ensemble", "Analyse des taux de réussite par région et filière", badge)

    # Filters stay compact until the user needs them.
    with st.expander("⚙️  Affiner l’analyse", expanded=False):
        f1, f2, f3 = st.columns([1, 1, 1])
        all_regions = sorted(df["region"].dropna().unique().tolist())
        all_fields = sorted(df["filiere"].dropna().unique().tolist())
        regions = f1.multiselect("Régions", all_regions, placeholder="Toutes les régions")
        fields = f2.multiselect("Filières", all_fields, placeholder="Toutes les filières")
        if "annee" in df.columns and df["annee"].notna().any():
            years = sorted(df["annee"].dropna().astype(int).unique().tolist())
            selected_years = f3.multiselect("Années", years, default=years)
        else:
            selected_years = []
            f3.markdown("**Période**")
            f3.caption("Non disponible dans cette source")

    f = df.copy()
    if regions:
        f = f[f["region"].isin(regions)]
    if fields:
        f = f[f["filiere"].isin(fields)]
    if selected_years and "annee" in f.columns:
        f = f[f["annee"].isin(selected_years)]

    if f.empty:
        st.warning("Aucun résultat pour ces filtres. Élargis ta sélection.")
        return

    avg = _moyenne_ponderee(f)
    def serie_groupe(colonne):
        if "effectif" in f.columns and f["effectif"].sum() > 0:
            tmp = f.assign(_numerateur=f["taux"] * f["effectif"])
            grouped = tmp.groupby(colonne).agg(
                numerateur=("_numerateur", "sum"), denominateur=("effectif", "sum")
            )
            return (grouped["numerateur"] / grouped["denominateur"].replace(0, pd.NA)).fillna(0).sort_values(ascending=False)
        return f.groupby(colonne)["taux"].mean().sort_values(ascending=False)

    by_field = serie_groupe("filiere")
    by_region = serie_groupe("region")
    n_source = int(f["effectif"].sum()) if "effectif" in f.columns else len(f)
    n_label = f"{n_source:,}".replace(",", " ")

    st.markdown('<div class="section-kicker">INDICATEURS CLÉS</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Taux de réussite moyen", f"{avg:.1f} %", "Moyenne pondérée par effectif", 0)
    with c2:
        kpi("Filière la plus performante", escape(str(by_field.index[0])), f"{by_field.iloc[0]:.1f} % de réussite", 1)
    with c3:
        kpi("Région en tête", escape(str(by_region.index[0])), f"{by_region.iloc[0]:.1f} % de réussite", 2)
    with c4:
        kpi("Étudiants représentés", n_label, "Observations dans le périmètre", 3)

    st.markdown('<div class="dashboard-meta">', unsafe_allow_html=True)
    st.caption(f"Analyse de {len(f)} combinaisons région–filière · {len(f['region'].unique())} régions · {len(f['filiere'].unique())} filières")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">ANALYSE DES PERFORMANCES</div>', unsafe_allow_html=True)
    left, right = st.columns([1.35, 1])
    with left:
        top = by_field.head(10).sort_values()
        fig = go.Figure(go.Bar(
            x=top.values, y=top.index, orientation="h",
            marker=dict(color=top.values, colorscale=[[0, "#6F4935"], [1, ORANGE]], showscale=False),
            text=[f"{v:.1f} %" for v in top.values], textposition="outside",
            cliponaxis=False, hovertemplate="%{y}<br>Taux : %{x:.1f} %<extra></extra>"
        ))
        fig.update_layout(title="Taux de réussite par filière", xaxis_title="Taux (%)", yaxis_title="")
        fig.update_xaxes(range=[0, 112])
        st.plotly_chart(style_fig(fig, 410), use_container_width=True)
    with right:
        region_top = by_region.head(10).sort_values(ascending=True)
        fig = go.Figure(go.Bar(
            x=region_top.values, y=region_top.index, orientation="h",
            marker_color=GREEN, text=[f"{v:.1f} %" for v in region_top.values],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>Taux : %{x:.1f} %<extra></extra>"
        ))
        fig.update_layout(title="Performance par région", xaxis_title="Taux (%)", yaxis_title="")
        fig.update_xaxes(range=[0, 112])
        st.plotly_chart(style_fig(fig, 410), use_container_width=True)

    st.markdown('<div class="section-kicker">EXPLORATION DES DONNÉES</div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Répartition des filières", "Données détaillées"])
    with tab1:
        share = f.groupby("filiere")["effectif"].sum() if "effectif" in f.columns else f.groupby("filiere").size()
        fig = px.pie(values=share.values, names=share.index, hole=.62)
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          marker=dict(line=dict(color="#15110F", width=2)))
        fig.update_layout(title="Répartition des observations par filière", showlegend=False)
        st.plotly_chart(style_fig(fig, 430), use_container_width=True)
    with tab2:
        display_cols = [c for c in ["region", "filiere", "taux", "effectif", "annee"] if c in f.columns]
        st.dataframe(
            f[display_cols].sort_values(["region", "filiere"]),
            use_container_width=True, hide_index=True,
            column_config={
                "taux": st.column_config.NumberColumn("Taux de réussite", format="%.1f %%"),
                "effectif": st.column_config.NumberColumn("Effectif", format="%d"),
            }
        )
        st.download_button(
            "⬇️  Exporter les données filtrées",
            data=f.to_csv(index=False).encode("utf-8-sig"),
            file_name="orientia_analyse_filtree.csv",
            mime="text/csv",
        )
