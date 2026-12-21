"""Thème : chargement du CSS, couleurs, composants HTML et style des graphiques."""
from html import escape
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FICHIERS_CSS = ("style.css", "animation.css")

ORANGE = "#F2803A"
GREEN = "#5EF0A8"
BROWN = "#4A3426"
TEXT = "#F5EDE6"
MUTED = "#9A8B80"
PALETTE = [ORANGE, GREEN, "#F5C16C", "#C0562A", "#8C6A52", "#E8A87C"]


def charger_css():
    css = "\n".join(
        (ASSETS / f).read_text(encoding="utf-8")
        for f in FICHIERS_CSS if (ASSETS / f).exists()
    )
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def badge_live(texte: str) -> str:
    """Pastille verte qui pulse (HTML à passer à entete)."""
    return f'<span class="badge-live">{escape(texte)}</span>'


def entete(titre: str, sous_titre: str = "", badge: str = ""):
    st.markdown(
        f'<div class="entete"><div><h1>{titre}</h1><p>{sous_titre}</p></div>{badge}</div>',
        unsafe_allow_html=True,
    )


def nombre_anime(valeur: float, unite: str = "%") -> str:
    """Nombre qui compte de 0 jusqu'à sa valeur (valeurs positives).

    unite = "%" -> 78.5 %  |  unite = "entier" -> 1200
    """
    if unite == "entier":
        return f'<span class="compte entier" style="--i:{int(round(valeur))};--d:0"></span>'
    dixiemes = int(round(abs(valeur) * 10))
    entier, dec = divmod(dixiemes, 10)
    return f'<span class="compte pct" style="--i:{entier};--d:{dec}"></span>'


def kpi(titre: str, valeur: str, detail: str = "", ordre: int = 0):
    """Carte indicateur. `valeur` est du HTML (texte ou nombre_anime)."""
    st.markdown(
        f'<div class="kpi" style="animation-delay:{ordre * 0.1:.2f}s">'
        f'<div class="kpi-titre">{titre}</div>'
        f'<div class="kpi-valeur">{valeur}</div>'
        f'<div class="kpi-detail">{detail}</div></div>',
        unsafe_allow_html=True,
    )


def ligne(rang, nom, valeur: str, barre=None, ordre: int = 0) -> str:
    """Ligne de classement animée (HTML). `barre` = pourcentage 0-100 ou None."""
    b = ""
    if barre is not None:
        largeur = max(0, min(100, float(barre)))
        b = (f'<div class="barre"><div style="width:{largeur}%;'
             f'animation-delay:{ordre * 0.07 + 0.3:.2f}s"></div></div>')
    return (
        f'<div class="item" style="animation-delay:{ordre * 0.07:.2f}s">'
        f'<div class="item-rang">{rang}</div>'
        f'<div class="item-corps"><div class="item-nom">{escape(str(nom))}</div>{b}</div>'
        f'<div class="item-val">{valeur}</div></div>'
    )


def style_fig(fig, hauteur: int = 360):
    """Applique le thème sombre orange à un graphique Plotly."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family="Poppins, sans-serif"),
        height=hauteur,
        margin=dict(l=10, r=10, t=55, b=10),
        title=dict(font=dict(size=17)),
        legend=dict(orientation="h", y=-0.2, bgcolor="rgba(0,0,0,0)"),
        colorway=PALETTE,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, color=MUTED)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False, color=MUTED)
    return fig