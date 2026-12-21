# Rapport final - Orientation post-bac au Maroc

## 1. Introduction et problematique

Ce projet a pour objectif d'analyser les facteurs associes a la reussite des
etudiants apres le baccalaureat, d'evaluer plusieurs modeles predictifs et de
proposer des recommandations de filieres a partir de la serie du bac et de la
moyenne generale.

Le projet ne vise pas a etablir des regles officielles d'admission ni a produire
une causalite individuelle. Les resultats sont des analyses observationnelles
sur un jeu de donnees synthetique.

## 2. Objectifs

- Decrire la reussite selon la filiere, la serie du bac, la moyenne generale et la region.
- Auditer la preparation des donnees et la reproductibilite des separations.
- Evaluer une regression logistique, des arbres/forets aleatoires et les comparer.
- Evaluer la calibration des probabilites.
- Analyser les disparites de performance entre regions.
- Construire un moteur de recommandations statistiquement transparent.
- Documenter les limites du jeu synthetique et les incoherences possibles.

## 3. Jeu de donnees

Le fichier exploite est `data/processed/students_clean.parquet`. Il contient
1 000 000 de lignes et 34 colonnes. Le projet contient egalement
`data/raw/students.csv.gz` (archive gzip du fichier source).

La variable `success` est definie comme cible binaire. Sur les 1 000 000
d'observations, 598 712 sont egales a 1 et 401 288 a 0.

**Avertissement important :** les donnees sont synthetiques. `filiere_inscrit`
correspond a la filiere frequentee et `filiere_voeu1`/`admis_voeu1` au premier
voeu. Ces variables ne doivent pas etre interpretees comme des effets causaux
ni comme des regles officielles d'admission.

## 4. Analyse exploratoire

### 4.1 Reussite par serie du bac

La serie la plus favorable est `Sciences et technologies electriques`
(68,35 %), suivie de `Sciences et technologies mecaniques` (67,36 %) et
`Sciences mathematiques A` (66,77 %). La serie la plus faible est
`Sciences de la charia` (52,88 %).

Le tableau detaille est disponible dans
[`success_by_serie.csv`](./success_by_serie.csv).

### 4.2 Reussite par filiere

Les taux les plus eleves concernent notamment `ENS_CRMEF` (89,03 %),
`ENCG` (87,93 %) et `Medecine_Dentaire` (87,36 %). Les taux les plus faibles
concernent `Fac_Eco_Gestion` (42,67 %) et `Fac_Droit` (40,85 %).

Voir [`success_by_filiere.csv`](./success_by_filiere.csv) et la figure
[`success_by_filiere.png`](./figures/success_by_filiere.png).

### 4.3 Reussite par region

La reussite varie de 54,50 % dans `Draa-Tafilalet` a 63,44 % dans
`Casablanca-Settat`. Le detail est dans
[`success_by_region.csv`](./success_by_region.csv).

### 4.4 Moyenne generale

Les distributions de la moyenne generale pour les classes success=0 et success=1
sont analysees dans [`average_by_success.csv`](./average_by_success.csv) et
[`average_by_success.png`](./figures/average_by_success.png).

Les analyses complementaires couvrent les croisements serie/filiere, les
caracteristiques socio-demographiques et les correlations.

## 5. Pretraitement des donnees

Les pipelines existants utilisent:

- une imputation mediane pour les variables numeriques;
- une imputation par la valeur la plus frequente pour les categoriels;
- un `StandardScaler` pour les variables numeriques dans la regression logistique;
- un `OneHotEncoder(handle_unknown="ignore")` pour les variables categoriels;
- des transformations encapsulees dans des pipelines `sklearn`.

Les transformations sont ajustees uniquement sur les ensembles d'entraînement.
Les fichiers existants utilisent une separation stratifiée. Le script de
comparaison principal utilise 70 % entraînement, 15 % validation et 15 % test
pour les analyses a trois ensembles. Les comparaisons V2 utilisent 80 %
d'entraînement et 20 % de test.

Les variables de renseignement post-inscription, notamment
`filiere_inscrit`, `filiere_voeu1` et `admis_voeu1`, ne sont pas utilisees comme
caracteristiques des modeles predictifs principaux.

## 6. Resultats Logistic Regression

La Logistic Regression V2 utilise les caracteristiques pre-inscription:

`age_bac`, `sexe`, `region`, `milieu`, `type_lycee`,
`moyenne_national`, `moyenne_regional`, `serie_bac` et
`moyenne_generale`.

Sur le test V2 (20 %), les resultats sont:

| Metrique | Valeur |
|---|---:|
| Accuracy | 0.654050 |
| Precision | 0.685662 |
| Recall | 0.779559 |
| F1-score | 0.729602 |
| ROC-AUC | 0.696748 |

## 7. Resultats Random Forest

Le Random Forest V2 a ete evalue sur le meme split 80/20 que la regression
logistique:

| Metrique | Valeur |
|---|---:|
| Accuracy | 0.653855 |
| Precision | 0.684124 |
| Recall | 0.783702 |
| F1-score | 0.730535 |
| ROC-AUC | 0.696869 |

Le Decision Tree V2 atteint une accuracy de 0.651425, une precision de
0.685868, un recall de 0.770841, un F1-score de 0.725876 et un ROC-AUC de
0.692488.

## 8. Comparaison des modeles

| Modele | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression V2 | 0.654050 | 0.685662 | 0.779559 | 0.729602 | 0.696748 |
| Decision Tree V2 | 0.651425 | 0.685868 | 0.770841 | 0.725876 | 0.692488 |
| Random Forest V2 | 0.653855 | 0.684124 | 0.783702 | 0.730535 | 0.696869 |

Le Random Forest V2 presente le meilleur F1-score et le meilleur ROC-AUC dans
cette comparaison. La difference avec la regression logistique reste faible.
La meilleure option n'est donc pas seulement le meilleur score brut, mais un
compromis entre performance, interpretabilite et coherence operationnelle.

## 9. Calibration

La calibration finale, evaluee sur un test de 150 000 observations, donne:

| Modele | Brier Score | Log Loss | ROC-AUC |
|---|---:|---:|---:|
| Random Forest Original | 0.2134534888 | 0.6139262009 | 0.6956169914 |
| Random Forest Calibre | 0.2136155581 | 0.6146065312 | 0.6956169914 |

Le modele original conserve les meilleurs Brier Score et Log Loss. La version
calibree n'a pas ete retenue pour remplacer le modele original. Le ROC-AUC est
exactement identique. La courbe est disponible dans
[`calibration_test_curve.png`](./calibration_test_curve.png).

## 10. Fairness et disparites regionales

L'analyse finale utilise le seuil 0,60 selectionne sur la validation du Random
Forest avec variables sensibles. Sur le test, l'accuracy regionale varie entre
61,17 % a `Beni Mellal-Khenifra` et 65,15 % a `Casablanca-Settat`.

Autres ecarts observes:

- precision: 71,77 % a 75,93 %;
- recall: 49,11 % a 66,23 %;
- F1-score: 56,14 % a 70,75 %;
- faux positifs: 18,26 % a 36,74 %;
- faux negatifs: 33,77 % a 54,94 %.

Les effectifs vont de 811 observations dans `Dakhla-Oued Ed-Dahab` a 33 177
dans `Casablanca-Settat`. Les plus petits groupes sont donc plus sensibles au
bruit. Le rapport detaille est
[`fairness_region_complete.csv`](../../reports/fairness_region_complete.csv).

Ces ecarts montrent que la performance n'est pas uniforme. Ils ne permettent
pas d'affirmer que le modele est juste simplement parce que certaines moyennes
sont proches. L'analyse mesure les erreurs sur les groupes disponibles mais ne
prouve ni la causalite des differences ni l'absence d'autres biais.

## 11. Moteur de recommandations

Le moteur utilise uniquement `serie_bac`, `filiere_inscrit`,
`moyenne_generale` et `success`. Il:

1. filtre les etudiants de la meme serie;
2. conserve une fenetre de moyenne de plus ou moins 1 point;
3. exige au moins 100 observations par filiere;
4. calcule le taux observe;
5. calcule la borne inferieure Wilson a 95 %;
6. classe d'abord par borne inferieure Wilson, puis par taux observe et effectif;
7. indique une fiabilite: elevee a partir de 500 observations, moyenne de 200
   a 499, limitee de 100 a 199.

La borne inferieure penalise l'incertitude des petits groupes. Elle est donc
plus conservatrice qu'un classement direct sur le taux observe.

## 12. Exemples de recommandations

Exemples obtenus pour la serie `Sciences physiques`:

### Moyenne 10

| Filiere | Effectif | Taux observe | Borne Wilson | Fiabilite | Moyenne du groupe |
|---|---:|---:|---:|---|---:|
| ENS_CRMEF | 277 | 83.03 % | 78.17 % | Moyenne | 10.56 |
| ISPITS_Sante | 443 | 75.62 % | 71.41 % | Moyenne | 10.54 |
| BTS_Formation_Prof | 3 611 | 68.51 % | 66.98 % | Elevee | 10.51 |

### Moyenne 14

| Filiere | Effectif | Taux observe | Borne Wilson | Fiabilite | Moyenne du groupe |
|---|---:|---:|---:|---|---:|
| ISPITS_Sante | 886 | 91.53 % | 89.52 % | Elevee | 13.84 |
| ENS_CRMEF | 459 | 91.29 % | 88.35 % | Moyenne | 13.82 |
| ENCG | 1 824 | 89.69 % | 88.21 % | Elevee | 13.99 |

### Moyenne 18

| Filiere | Effectif | Taux observe | Borne Wilson | Fiabilite | Moyenne du groupe |
|---|---:|---:|---:|---|---:|
| Ecole_Ingenieurs | 511 | 96.67 % | 94.74 % | Elevee | 17.61 |
| CPGE | 558 | 95.16 % | 93.05 % | Elevee | 17.59 |
| Medecine_Dentaire | 149 | 96.64 % | 92.39 % | Limitee | 17.58 |

## 13. Audit de coherence des donnees

L'audit confirme:

- total: 1 000 000;
- `admis_voeu1 = "1"`: 589 710;
- `admis_voeu1 = "0"`: 410 290;
- `admis_voeu1 = "0"` avec `filiere_voeu1 == filiere_inscrit`: 13 329;
- aucune autre valeur que les chaines `"0"` et `"1"` n'a ete detectee.

Le resultat est disponible dans
[`data_consistency_audit.csv`](./data_consistency_audit.csv). Aucun
retraitement du dataset n'a ete effectue. La logique de generation brute n'est
pas presente dans le projet; cette incoherence reste donc une limite non
resolue.

## 14. Tests finaux

Le script [`test_recommendations.py`](../../src/test_recommendations.py) teste:

- toutes les series presentes;
- les moyennes 10, 11, 12, 14, 16 et 18;
- les series inconnues;
- les moyennes invalides et manquantes;
- les cas d'effectif insuffisant;
- le classement et la reproductibilite;
- le chargement des modeles Logistic Regression et Random Forest;
- la validite des predictions et probabilites.

Le test final retourne un statut OK sur les 7 groupes de cas.

## 15. Limites et risques

- Les donnees sont synthetiques.
- Les taux de filiere sont associes aux choix reels observes, pas aux resultats
  possibles d'une politique d'orientation.
- `filiere_inscrit` n'est pas utilise dans les predictions a priori.
- Les regles officielles marocaines d'admission ne sont pas inferees.
- Les petites regions et petits groupes peuvent produire des estimations instables.
- Les differences regionales doivent etre interpretees avec prudence.
- Le dataset contient une incoherence documentee entre admission et filiere.
- Les modeles existants varient selon les features, les seuils et les versions.
- Le moteur est observationnel et ne garantit pas une probabilite individuelle
  de reussite.

## 16. Conclusion

Le projet est maintenant complete au niveau des analyses existantes, des
audits, du moteur de recommandations et des tests. Les resultats principaux
montrent une performance moderee du Random Forest et de la regression
logistique, ainsi que des disparites regionales significatives.

Le Random Forest V2 reste le meilleur point de comparaison sur F1/ROC-AUC,
tandis que le Random Forest calibre n'est pas retenu car il degrade le Brier
Score et le Log Loss sur le test.

### Etat pour presentation

Le projet est presentable sous reserve d'indiquer clairement que les donnees
sont synthetiques, que les recommandations sont observationnelles et que les
limitations regionales ne permettent pas de conclure a une justice absolue.
