# Dictionnaire de données (tâche 2)

**Source** : `data/raw/orientation_postbac_massive_100000.csv` — jeu de **test synthétique**
(aucune source réelle exploitable n'a été trouvée). Ne pas présenter comme statistique officielle.
100 000 lignes, 19 colonnes, UTF-8 avec BOM, séparateur `,`. Aucune colonne année.

| Colonne | Type | Signification | Valeurs / bornes |
|---|---|---|---|
| student_id | entier | Identifiant unique de l'étudiant | 1 à 100 000 |
| region | texte | Région du Maroc | 12 régions |
| age | entier | Âge | 17 à 22 |
| bac_type | texte | Filière du baccalauréat | 8 modalités (Sciences Physiques, SVT, Lettres…) |
| bac_average | décimal | Moyenne au bac | 0 à 20 (observé 2,16 à 20) |
| math_score | décimal | Note de mathématiques | 0 à 20 |
| physics_score | décimal | Note de physique | 0 à 20 |
| svt_score | décimal | Note de SVT | 0 à 20 |
| french_score | décimal | Note de français | 0 à 20 |
| english_score | décimal | Note d'anglais | 0 à 20 |
| economics_score | décimal | Note d'économie | 0 à 20 |
| study_hours_week | entier | Heures d'étude par semaine | 0 à 40 |
| attendance_rate | entier | Taux d'assiduité (%) | 40 à 100 |
| chosen_field | texte | Filière post-bac choisie (devient `filiere`) | 12 filières |
| institution_type | texte | Type d'établissement | 7 modalités (Université, EST, ENSA, FST, CPGE…) |
| success | entier | Réussite (cible) | 0 = échec, 1 = réussite |
| employment_rate_field | décimal | Taux d'emploi de la filière (%) | 51,5 à 100 |
| satisfaction_score | entier | Satisfaction | 1 à 5 |
| choice_reason | texte | Motif du choix | 6 modalités (Débouchés, Passion, Notes…) |

## Tables produites pour l'application

| Table | Colonnes | Définition |
|---|---|---|
| `taux_reussite.csv` | region, filiere, taux, effectif | `taux` = moyenne de `success` × 100 (1 décimale) par région × filière ; `effectif` = nombre d'étudiants. 144 lignes |
| `profils_filieres.csv` | filiere + 6 notes | moyenne de chaque note, par filière, **sur les étudiants ayant réussi** (`success = 1`). 12 lignes |
