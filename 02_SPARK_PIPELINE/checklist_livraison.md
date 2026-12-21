# Checklist de livraison — Partie Développement de l'application

Cette checklist concerne la partie application (maquette, espaces Décideur et Étudiant, tests de l'interface et documentation). L'intégration finale des sorties Spark/modèle et la préparation de la démonstration restent planifiées avec le groupe.

## Livrables

- [ ] Code source complet dans le dossier du projet.
- [ ] `requirements.txt` présent à la racine.
- [ ] Jeu de données de test et tables préparées présents dans `data/`.
- [ ] README à jour.
- [ ] Guide d'utilisation à jour.
- [ ] Captures d'écran de l'espace Décideur.
- [ ] Captures d'écran de l'espace Étudiant.
- [ ] Archive ZIP finale vérifiée.

## Vérifications locales

- [ ] L'installation fonctionne avec `python -m pip install -r requirements.txt`.
- [ ] L'application démarre avec `python -m streamlit run app/streamlit_app.py`.
- [ ] Les filtres Décideur réagissent correctement.
- [ ] Les indicateurs et graphiques changent selon les filtres.
- [ ] L'export CSV est téléchargeable et contient les lignes filtrées.
- [ ] Le formulaire Étudiant accepte les notes de 0 à 20.
- [ ] Le bouton Recommander produit un classement.
- [ ] Le message sur le caractère indicatif des recommandations est visible.
- [ ] Les tests unitaires passent avec `python -m pytest -q`.

## À transmettre à l'équipe pour l'intégration

- [ ] Nom et emplacement des fichiers de sortie attendus.
- [ ] Schéma des colonnes attendues pour `taux_reussite`.
- [ ] Schéma des colonnes attendues pour `profils_filieres`.
- [ ] Confirmation de la compatibilité des résultats Spark/modèle avec ces schémas.

## À préparer plus tard avec le groupe

- [ ] Scénario de démonstration final.
- [ ] Répétition de la démonstration.
- [ ] Captures définitives et support oral.
