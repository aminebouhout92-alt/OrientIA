# Guide d'utilisation — OrientIA

## 1. Démarrer l'application

1. Ouvrir le dossier `projet_big_data_application` dans VS Code.
2. Ouvrir le terminal intégré à la racine du projet (le terminal doit afficher le dossier qui contient `requirements.txt`).
3. Créer un environnement virtuel (recommandé) :

   ```powershell
   python -m venv .venv
   .venv\\Scripts\\Activate.ps1
   ```

4. Installer les bibliothèques :

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Démarrer l'application :

   ```powershell
   python -m streamlit run app/streamlit_app.py
   ```

6. Ouvrir l'adresse indiquée dans le terminal, généralement `http://localhost:8501`.

Pour arrêter le serveur, revenir au terminal et appuyer sur `Ctrl + C`.

## 2. Espace Décideur

L'espace Décideur permet d'explorer les taux de réussite regroupés par région et filière.

1. Sélectionner **Décideur** dans le menu latéral.
2. Ouvrir **Affiner l'analyse** pour accéder aux filtres.
3. Sélectionner une ou plusieurs régions et/ou filières. Laisser un filtre vide pour conserver toutes ses valeurs.
4. Consulter les indicateurs clés :
   - taux de réussite moyen ;
   - filière avec le taux moyen le plus élevé dans le périmètre filtré ;
   - région avec le taux moyen le plus élevé dans le périmètre filtré ;
   - nombre d'étudiants représentés, calculé à partir des effectifs.
5. Consulter les graphiques de taux par filière et par région.
6. Dans **Répartition des filières**, examiner la distribution des effectifs par filière.
7. Dans **Données détaillées**, consulter les lignes agrégées et utiliser le bouton d'export pour télécharger le résultat filtré au format CSV.

**À savoir :** le fichier de test ne contient pas de colonne année. Le filtre temporel n'est donc pas disponible avec cette source. Le tableau affiche des agrégats région–filière, pas les 100 000 lignes individuelles.

## 3. Espace Étudiant

L'espace Étudiant fournit un classement indicatif des filières à partir des notes et des intérêts renseignés.

1. Sélectionner **Étudiant** dans le menu latéral.
2. Dans **Ton profil**, saisir une note sur 20 pour chaque matière proposée. Les matières sont déterminées par les colonnes numériques présentes dans `profils_filieres.csv`.
3. Choisir la région.
4. Sélectionner, si souhaité, un ou plusieurs domaines d'intérêt.
5. Cliquer sur **Recommander**.
6. Consulter :
   - la meilleure recommandation ;
   - le score de compatibilité ;
   - le taux de réussite associé à la filière dans la région, ou à défaut dans les données disponibles ;
   - les autres filières proposées ;
   - le graphique comparatif des scores.

**Interprétation :** le score représente une proximité entre les notes saisies et les profils moyens des filières. Il s'agit d'une aide indicative. Il ne garantit ni admission ni réussite et ne remplace pas les critères officiels d'accès aux formations.

## 4. Données de test

Le jeu de données source est placé dans `data/raw/orientation_postbac_massive_100000.csv`. Il contient 100 000 observations. Les tables suivantes sont utilisées par l'application :

- `data/processed/taux_reussite.csv` : taux de réussite et effectifs par région et filière ;
- `data/processed/profils_filieres.csv` : profils moyens des matières par filière.

Les résultats sont destinés aux tests de l'application. Ils ne constituent pas des statistiques officielles. La source ne contenant pas d'année, il ne faut pas interpréter les résultats comme une évolution temporelle.

## 5. En cas de problème

- **`requirements.txt` introuvable** : vérifier que le terminal est à la racine du projet, dans le dossier qui contient ce fichier.
- **Commande pip incorrecte** : utiliser `python -m pip install -r requirements.txt` (le paramètre `-r` est nécessaire).
- **Port déjà utilisé** : arrêter l'autre instance Streamlit avec `Ctrl + C`, ou lancer `python -m streamlit run app/streamlit_app.py --server.port 8502`.
- **Fichier de données introuvable** : vérifier que les fichiers CSV sont bien présents dans `data/processed/`.

## 6. Arrêt et fermeture

Pour arrêter l'application, appuyer sur `Ctrl + C` dans le terminal. Les fichiers du projet restent inchangés.
