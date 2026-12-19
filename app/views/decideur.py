"""Espace décideur : pilotage analytique des taux de réussite OrientIA."""
from html import escape
from io import BytesIO

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import afficher_avertissement_demo, exiger_taux
from utils.theme import ORANGE, GREEN, PALETTE, entete, kpi, style_fig


def _moyenne_ponderee(frame: pd.DataFrame) -> float:
    if frame.empty:
        return 0.0
    if "effectif" in frame.columns and frame["effectif"].sum() > 0:
        return float((frame["taux"] * frame["effectif"]).sum() / frame["effectif"].sum())
    return float(frame["taux"].mean())


def _serie_groupe(frame: pd.DataFrame, colonne: str) -> pd.Series:
    if "effectif" in frame.columns and frame["effectif"].sum() > 0:
        tmp = frame.assign(_numerateur=frame["taux"] * frame["effectif"])
        grouped = tmp.groupby(colonne, dropna=False).agg(
            numerateur=("_numerateur", "sum"), denominateur=("effectif", "sum")
        )
        return (grouped["numerateur"] / grouped["denominateur"].replace(0, pd.NA)).dropna().sort_values(ascending=False)
    return frame.groupby(colonne)["taux"].mean().sort_values(ascending=False)


def _export_excel(frame: pd.DataFrame, by_field: pd.Series, by_region: pd.Series) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        frame.to_excel(writer, sheet_name="Donnees filtrees", index=False)
        by_field.rename("Taux de réussite (%)").to_frame().to_excel(writer, sheet_name="Par filiere")
        by_region.rename("Taux de réussite (%)").to_frame().to_excel(writer, sheet_name="Par region")
    output.seek(0)
    return output.getvalue()


def _insights(frame: pd.DataFrame, by_field: pd.Series, by_region: pd.Series, moyenne: float) -> list[str]:
    insights = []
    if not by_field.empty:
        insights.append(f"La filière la mieux classée est {by_field.index[0]} avec {by_field.iloc[0]:.1f} % de réussite.")
        insights.append(f"L'écart entre la filière la mieux et la moins bien classée est de {by_field.iloc[0] - by_field.iloc[-1]:.1f} points.")
    if not by_region.empty:
        insights.append(f"La région en tête est {by_region.index[0]} avec {by_region.iloc[0]:.1f} %.")
        insights.append(f"L'écart entre les régions extrêmes est de {by_region.iloc[0] - by_region.iloc[-1]:.1f} points.")
    insights.append(f"Le taux moyen pondéré du périmètre sélectionné est de {moyenne:.1f} %.")
    return insights


def afficher():
    df = exiger_taux()
    afficher_avertissement_demo()
    total_source = int(df["effectif"].sum()) if "effectif" in df.columns else len(df)
    badge = f'<span class="badge-live">{total_source:,} observations sources'.replace(",", " ") + "</span>"
    entete("Vue d’ensemble", "Analyse des taux de réussite par région et filière", badge)

    with st.expander("⚙️  Affiner l’analyse", expanded=False):
        f1, f2, f3 = st.columns(3)
        all_regions = sorted(df["region"].dropna().unique().tolist())
        all_fields = sorted(df["filiere"].dropna().unique().tolist())
        regions = f1.multiselect("Régions", all_regions, placeholder="Toutes les régions")
        fields = f2.multiselect("Filières", all_fields, placeholder="Toutes les filières")
        if "annee" in df.columns and df["annee"].notna().any():
            years = sorted(df["annee"].dropna().astype(int).unique().tolist())
            selected_years = f3.multiselect("Années", years, default=years)
        else:
            selected_years = []
            f3.caption("Période : non disponible dans cette source")

    filtered = df.copy()
    if regions:
        filtered = filtered[filtered["region"].isin(regions)]
    if fields:
        filtered = filtered[filtered["filiere"].isin(fields)]
    if selected_years and "annee" in filtered.columns:
        filtered = filtered[filtered["annee"].isin(selected_years)]
    if filtered.empty:
        st.warning("Aucun résultat pour ces filtres. Élargis ta sélection.")
        return

    avg = _moyenne_ponderee(filtered)
    by_field = _serie_groupe(filtered, "filiere")
    by_region = _serie_groupe(filtered, "region")
    n_source = int(filtered["effectif"].sum()) if "effectif" in filtered.columns else len(filtered)
    n_label = f"{n_source:,}".replace(",", " ")

    st.markdown('<div class="section-kicker">INDICATEURS CLÉS</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Taux de réussite moyen", f"{avg:.1f} %", "Moyenne pondérée par effectif", 0)
    with c2:
        kpi("Filière en tête", escape(str(by_field.index[0])), f"{by_field.iloc[0]:.1f} % de réussite", 1)
    with c3:
        kpi("Région en tête", escape(str(by_region.index[0])), f"{by_region.iloc[0]:.1f} % de réussite", 2)
    with c4:
        kpi("Étudiants représentés", n_label, "Observations dans le périmètre", 3)
    st.caption(f"{len(filtered)} combinaisons région–filière · {filtered['region'].nunique()} régions · {filtered['filiere'].nunique()} filières")

    st.markdown('<div class="section-kicker">SYNTHÈSE EXÉCUTIVE</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(f"**Le taux de réussite moyen pondéré est de {avg:.1f} %.** Le périmètre comprend {n_label} observations, {filtered['region'].nunique()} régions et {filtered['filiere'].nunique()} filières.")
        insight_cols = st.columns(2)
        for i, insight in enumerate(_insights(filtered, by_field, by_region, avg)):
            insight_cols[i % 2].markdown(f"- {insight}")

    st.markdown('<div class="section-kicker">ANALYSE DES PERFORMANCES</div>', unsafe_allow_html=True)
    left, right = st.columns([1.25, 1])
    with left:
        top = by_field.head(10).sort_values()
        fig = go.Figure(go.Bar(
            x=top.values, y=top.index, orientation="h",
            marker=dict(color=top.values, colorscale=[[0, "#76513B"], [1, ORANGE]], showscale=False),
            text=[f"{v:.1f} %" for v in top.values], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>Taux : %{x:.1f} %<extra></extra>"))
        fig.update_layout(title="Taux de réussite par filière", xaxis_title="Taux (%)", yaxis_title="")
        fig.update_xaxes(range=[0, min(120, max(100, float(top.max()) + 12))], fixedrange=True)
        st.plotly_chart(style_fig(fig, 390), use_container_width=True, config={"displayModeBar": False, "scrollZoom": False, "responsive": True})
    with right:
        region_top = by_region.head(10).sort_values()
        fig = go.Figure(go.Bar(
            x=region_top.values, y=region_top.index, orientation="h", marker_color=GREEN,
            text=[f"{v:.1f} %" for v in region_top.values], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>Taux : %{x:.1f} %<extra></extra>"))
        fig.update_layout(title="Performance par région", xaxis_title="Taux (%)", yaxis_title="")
        fig.update_xaxes(range=[0, min(120, max(100, float(region_top.max()) + 12))], fixedrange=True)
        st.plotly_chart(style_fig(fig, 390), use_container_width=True, config={"displayModeBar": False, "scrollZoom": False, "responsive": True})

    st.markdown('<div class="section-kicker">CLASSEMENTS</div>', unsafe_allow_html=True)
    rank1, rank2 = st.columns(2)
    with rank1:
        st.markdown("##### Top 5 des filières")
        st.dataframe(by_field.head(5).rename("Taux de réussite (%)").to_frame(), use_container_width=True)
    with rank2:
        st.markdown("##### 5 filières à surveiller")
        st.dataframe(by_field.tail(5).sort_values().rename("Taux de réussite (%)").to_frame(), use_container_width=True)

    st.markdown('<div class="section-kicker">EXPLORATION DES DONNÉES</div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Répartition des filières", "Données détaillées"])
    with tab1:
        share = filtered.groupby("filiere")["effectif"].sum() if "effectif" in filtered.columns else filtered.groupby("filiere").size()
        fig = go.Figure(go.Pie(values=share.values, labels=share.index, hole=.64, marker_colors=PALETTE,
                               textinfo="percent", hovertemplate="%{label}<br>%{value:,} observations<extra></extra>"))
        fig.update_layout(title="Répartition des observations par filière", showlegend=True)
        st.plotly_chart(style_fig(fig, 390), use_container_width=True, config={"displayModeBar": False, "responsive": True})
    with tab2:
        display_cols = [c for c in ["region", "filiere", "taux", "effectif", "annee"] if c in filtered.columns]
        st.dataframe(filtered[display_cols].sort_values(["region", "filiere"]), use_container_width=True, hide_index=True,
                     column_config={"taux": st.column_config.NumberColumn("Taux de réussite", format="%.1f %%"),
                                    "effectif": st.column_config.NumberColumn("Effectif", format="%d")})
        st.download_button("⬇️ Exporter en CSV", filtered.to_csv(index=False).encode("utf-8-sig"),
                           "orientia_donnees_filtrees.csv", "text/csv")
        st.download_button("⬇️ Exporter le rapport Excel", _export_excel(filtered, by_field, by_region),
                           "orientia_rapport_analytique.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
