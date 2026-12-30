# Cadrage du projet loan-default-scoring

Statut : brouillon du 2026-12-28. Ce document fixe les règles **avant** tout résultat de modèle. Les éléments marqués « à fixer » seront décidés avant la modélisation, dans une pull request datée. Toute modification ultérieure sera tracée dans une section « Amendements ».

## 1. Question

À partir des informations connues **au moment de l'octroi** d'un prêt, peut-on estimer la probabilité qu'il soit passé en perte plutôt que remboursé en totalité ?

Le projet a trois volets : décrire le portefeuille de prêts, prédire le défaut, et restituer le tout à des décideurs dans un tableau de bord Power BI.

## 2. Données

- Source visée : historique de prêts Lending Club, 2007-2018.
- Lending Club est une plateforme américaine de prêt entre particuliers, pas une banque. Le projet porte sur le risque de crédit à la consommation sur cette plateforme et ne prétend pas se généraliser au secteur bancaire.
- Les dimensions (lignes, colonnes), les noms de variables et la licence varient selon les versions et les miroirs. Rien de cela n'est fixé avant d'avoir inspecté le fichier réellement téléchargé.
- À documenter dans `docs/DATA_PROVENANCE.md` : origine exacte du fichier, licence et conditions de redistribution, date de téléchargement, empreinte SHA-256.
- Les données brutes ne sont jamais versionnées ni supprimées.

## 3. Cible

- Cible principale `default` : `Charged Off` = 1, `Fully Paid` = 0.
- Les prêts en cours, en retard, en période de grâce et les autres statuts sont exclus de la cible principale. Ils servent aux analyses descriptives du portefeuille.
- Les statuts rares ou ambigus (par exemple `Default`, ou les mentions liées à la politique de crédit) seront examinés dans les données puis tranchés par écrit.

## 4. Maturité des prêts (censure temporelle)

Un prêt récent n'a pas eu le temps d'aboutir : le garder sous-estimerait le défaut. On ne retient que des prêts dont l'issue peut être connue.

- Premier périmètre : prêts à 36 mois. Les prêts à 60 mois seront éventuellement étudiés séparément.
- À vérifier avant de fixer la date limite : fin réelle de la période d'observation, durée contractuelle, délai pour atteindre un statut final, présence de prêts encore ouverts.
- Date limite d'octroi : à fixer après audit.

## 5. Variables

Trois familles, à documenter dans `docs/DATA_DICTIONARY.md` et `docs/DATA_LEAKAGE.md` :

1. **Autorisées** : connues à l'octroi (montant, durée, finalité, revenu, endettement, ancienneté d'emploi, logement, historique de crédit connu à cette date).
2. **Interdites** : issues du remboursement ou de l'après-octroi (paiements reçus, capital restant, recouvrements, date du dernier paiement, statut final). Une liste nominative sera écrite et testée automatiquement avant l'entraînement.
3. **Discutables** : `grade`, `sub_grade`, `int_rate`. Elles sont connues à l'octroi mais incorporent l'évaluation du risque faite par le prêteur.

Trois expériences, décidées avant les résultats :

- **Modèle A** : variables de l'emprunteur et du prêt, sans `grade`, `sub_grade` ni `int_rate`.
- **Modèle B** : mêmes variables, avec ces trois colonnes.
- **Modèle C** : modèle de référence simple (à définir).

La comparaison mesure la valeur prédictive ajoutée par la notation de Lending Club.

Les variables créées (ratios mensualité/revenu, montant/revenu, etc.) n'utilisent que des informations disponibles à l'octroi.

## 6. Découpage temporel

- Découpage par date d'octroi : entraînement, validation, test, dans l'ordre chronologique. Dates **à fixer** après l'audit de la répartition des prêts par année et de leur maturité.
- Le test est évalué **une seule fois**, avec un script validé au préalable.
- Pendant l'audit et la conception du découpage, on ne regarde pas le taux de défaut de la période de test.

## 7. Modèles

1. Régression logistique (modèle principal, lisible).
2. Gradient boosting (HistGradientBoosting, ou LightGBM s'il s'installe sans difficulté) pour comparaison.
3. Calibration des probabilités.
4. SHAP en option, après le reste.

À performance proche, le modèle le plus simple est retenu. La marge à fixer avant les résultats.

## 8. Métriques et critère de réussite

- Métrique principale : PR-AUC. Mesures complémentaires : ROC-AUC, KS, Gini, Brier, calibration, précision et rappel dans le haut du classement, taux de défaut observé par tranche de risque.
- Un seuil de décision, s'il est utilisé, vient d'un coût d'erreur justifié et écrit, pas de 0,5 par défaut.
- Critère de réussite : modèle de référence, seuil minimal, conditions de comparaison et rôle de la calibration, **à fixer** après avoir documenté la prévalence du défaut sur les données de développement, sans utiliser le test pour ajuster la règle.

## 9. Équité

Ne pas utiliser de variable explicitement protégée ne garantit pas l'absence de discrimination. Les variables géographiques (code postal, État) et d'autres (emploi, logement) peuvent servir de proxys. On les examinera, on documentera ceux qui sont à risque, et on comparera les performances entre groupes quand les données le permettent.

## 10. Power BI

Le dashboard distingue deux analyses :

- **Portefeuille historique** : défauts réellement observés, par année d'octroi, durée, finalité, notation, et autres statuts.
- **Scoring prédictif** : probabilités estimées, tranches de risque, comparaison risque estimé / défaut observé, performance des modèles.

Power BI ne fait pas l'apprentissage : Python produit des tables agrégées et documentées. Périmètre initial : trois pages ; une extension est possible si le reste est terminé.

## 11. Limites

Données historiques d'une plateforme américaine, de 2007 à 2018. Seuls les prêts accordés sont observés, pas les demandes refusées, ce qui biaise la population étudiée. Les variables déclaratives peuvent contenir des erreurs. Les associations ne sont pas des causes, et SHAP n'établit aucune causalité. Les performances peuvent changer avec la conjoncture. Un modèle de scoring ne doit pas servir à une décision de crédit réelle sans validation réglementaire, contrôle d'équité et gouvernance.

## 12. Livrables

Dépôt structuré et documenté, requêtes SQL reproductibles, tables préparées (Parquet, hors dépôt), tests automatiques anti-fuite et sur le découpage, deux modèles comparés et évalués, probabilités calibrées, dashboard Power BI, README. Pas d'application de prédiction dans le périmètre initial.

## 13. Règles de travail

Une étape à la fois ; issue, branche, commit, pull request ; chaque résultat vérifié avant de continuer ; aucune statistique inventée ; aucune donnée brute supprimée ; règles de validation fixées avant les résultats ; test consulté une seule fois.

## 14. Décisions ouvertes

Version et licence exactes du fichier ; date limite d'octroi et traitement des prêts à 60 mois ; statuts rares ; périodes d'entraînement, validation et test ; modèle de référence et seuil de réussite ; liste nominative des variables interdites ; usage des variables géographiques.
