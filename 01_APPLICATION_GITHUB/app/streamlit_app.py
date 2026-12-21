"""Application OrientIA — plateforme d'aide à l'orientation."""
import streamlit as st

from utils.theme import charger_css
from views import decideur, etudiant

st.set_page_config(
    page_title="OrientIA | Plateforme d'orientation",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)
charger_css()

with st.sidebar:
    st.markdown(
        '<div class="brand-lockup">'
        '<div class="brand-mark">🎓</div>'
        '<div><div class="brand-name">Orient<span>IA</span></div>'
        '<div class="brand-caption">PLATEFORME D’ORIENTATION</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sidebar-section-label">ESPACE DE TRAVAIL</div>', unsafe_allow_html=True)
    vue = st.radio(
        "Navigation principale",
        ["📊  Décideur", "🎓  Étudiant"],
        label_visibility="collapsed",
        key="navigation_orientia",
    )
    st.markdown('<div class="sidebar-separator"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-project">'
        '<span class="project-dot"></span><b>Projet Big Data</b>'
        '<p>Une orientation éclairée par les données.</p>'
        '<div class="tech-tags"><span>Python</span><span>Streamlit</span><span>ML</span></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sidebar-bottom">ORIENTIA · VERSION PROJET</div>', unsafe_allow_html=True)

if "Décideur" in vue:
    decideur.afficher()
else:
    etudiant.afficher()
