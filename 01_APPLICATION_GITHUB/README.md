# OrientIA — Plateforme d'aide à l'orientation

OrientIA est une application web développée avec **Python, Streamlit, Pandas et Plotly** dans le cadre d'un projet Big Data. Elle propose deux espaces :

- **Décideur** : consultation des taux de réussite agrégés par région et filière, filtres, indicateurs, graphiques et export CSV.
- **Étudiant** : saisie des notes et des domaines d'intérêt, puis classement indicatif des filières à partir des profils moyens disponibles.

## 1. Pré-requis

- Python 3.10 ou supérieur
- pip

## 2. Installation sous Windows (PowerShell)

Ouvrir un terminal à la racine du dossier `projet_big_data_application`, puis exécuter :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell bloque l'activation de l'environnement, il est possible de lancer les commandes pip avec `python -m pip` sans activer l'environnement, mais l'environnement virtuel reste recommandé.

## 3. Lancement

Depuis la racine du projet :

```powershell
python -m streamlit run app/streamlit_app.py
```

Ouvrir ensuite l'adresse locale affichée par Streamlit, généralement `http://localhost:8501`.

## 4. Organisation des fichiers

```text
projet_big_data_application/
├── app/
│   ├── assets/          # Styles CSS et animations
│   ├── utils/           # Chargement des données, recommandation et thème
│   ├── views/           # Espaces Décideur et Étudiant
│   └── streamlit_app.py # Point d'entrée
├── data/
│   ├── raw/             # Jeu de données de test d'origine
│   └── processed/       # Tables agrégées et profils utilisés par l'application
├── docs/                # Guide et scénario de démonstration
├── tests/               # Tests unitaires du moteur de recommandation
├── requirements.txt
└── README.md
```

## 5. Données utilisées pour les tests

Le fichier `data/raw/orientation_postbac_massive_100000.csv` contient 100 000 observations de test. Deux tables préparées à partir de cette source alimentent l'application :

- `data/processed/taux_reussite.csv` : `region`, `filiere`, `taux`, `effectif`.
- `data/processed/profils_filieres.csv` : `filiere` et les moyennes des notes par matière utilisées pour calculer la compatibilité.

La table `taux_reussite.csv` contient des lignes agrégées région–filière. Le nombre d'agrégats n'est donc pas le nombre d'étudiants : la colonne `effectif` représente le nombre d'observations derrière chaque agrégat. Le tableau de bord utilise cette colonne pour afficher le volume source et calculer les taux moyens pondérés.

**Important :** ce jeu est utilisé pour tester l'application. Il ne doit pas être présenté comme une statistique officielle ou comme une sortie validée du traitement Spark du groupe. La source ne contenant pas de colonne année, aucune analyse temporelle n'est affichée.

## 6. Fonctionnement des espaces

### Décideur
- Afficher les indicateurs globaux.
- Filtrer les résultats par région et filière.
- Consulter les taux par filière et par région.
- Explorer la répartition des observations.
- Consulter et exporter les données filtrées en CSV.

### Étudiant
- Renseigner une note sur 20 pour chaque matière proposée.
- Choisir une région.
- Sélectionner éventuellement des filières d'intérêt.
- Lancer le calcul avec le bouton **Recommander**.
- Consulter la meilleure recommandation, les autres filières et le graphique de compatibilité.

## 7. Principe et limites du moteur de recommandation

Le moteur compare les notes saisies par l'étudiant aux profils moyens des filières. Il calcule un score de proximité et classe les filières. Les domaines sélectionnés comme intérêts peuvent apporter un bonus au score.

Ce score est une **indication de compatibilité**, pas une probabilité d'admission, une garantie de réussite ou une décision officielle d'orientation. Le moteur actuellement livré est une méthode de comparaison de profils ; il ne doit pas être décrit comme un modèle MLlib entraîné.

## 8. Tests

Depuis la racine du projet :

```powershell
python -m pytest -q
```

Les tests unitaires vérifient le tri et les bornes des scores, la prise en compte des intérêts et le comportement avec des notes nulles. Un test unitaire ne remplace pas une vérification manuelle des deux parcours dans le navigateur.

## 9. Intégration collective

La connexion aux sorties définitives du traitement Spark et au modèle éventuellement fourni par les autres membres est une étape d'intégration du groupe. Pour remplacer les tables de test, conserver les noms et structures de colonnes attendus, ou adapter le chargeur de données avec l'équipe.

## 10. Documentation complémentaire

- `docs/guide_utilisation.md` : utilisation détaillée des espaces.
- `docs/demo_scenario.md` : trame de démonstration à préparer ultérieurement.
- `docs/checklist_livraison.md` : vérification des livrables de la partie application.

## 11. Résultats intégrés

La version intégrée charge les sorties Spark suivantes :

- `data/processed/taux_reussite.csv`
- `data/processed/profils_filieres.csv`
- `data/processed/rapport_qualite.json`

La page Étudiant combine le score de compatibilité académique avec les recommandations observationnelles issues du dataset ML de 1 million de lignes.
