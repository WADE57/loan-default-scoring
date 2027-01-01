# Définition de la cible et de la période d'étude

Règles écrites le 2027-01-01, **avant d'examiner les statuts des prêts**. Elles s'appuient uniquement sur l'audit de la structure et de la disponibilité des variables ([`DATA_AUDIT.md`](DATA_AUDIT.md)).

## 1. Objectif

Prédire, au moment de l'octroi, si un prêt à 36 mois sera passé en perte (« charged off ») avant son terme, plutôt que remboursé intégralement.

## 2. Population

- **Prêts à 36 mois uniquement** dans la première version. Les prêts à 60 mois sont écartés : à la date de photographie (avril 2019), seuls ceux émis avant avril 2014 sont terminés, ce qui ne laisse qu'une quinzaine de mois depuis 2013, début de la disponibilité du bilan de crédit détaillé.
- **Début de la fenêtre : janvier 2013**, car le bilan de crédit détaillé n'est renseigné qu'à partir de cette date.
- **Fin de la fenêtre** : fixée par la règle de maturité (section 4).
- Les 33 lignes qui ne sont pas des prêts sont exclues.

## 3. Cible

- Cible = 1 : le prêt est passé en perte.
- Cible = 0 : le prêt a été remboursé intégralement.
- Les autres statuts (en cours, en retard, en période de grâce…) n'entrent pas dans la cible.

La correspondance exacte entre les valeurs de `loan_status` et ces deux classes sera établie en deux temps : d'abord à partir de la liste des valeurs distinctes, sans effectifs ; puis vérifiée sur la période d'apprentissage uniquement.

## 4. Règle de maturité, fixée avant tout calcul

Une cohorte mensuelle de prêts à 36 mois est dite **mûre** si au moins **99 %** de ses prêts ont un statut final : remboursé intégralement, passé en perte ou en défaut. Les statuts non finaux sont ceux d'un prêt encore en cours, en retard ou en période de grâce.

La fin de la fenêtre est le dernier mois tel que tous les mois depuis janvier 2013 soient mûrs.

Ce contrôle compte les statuts finaux et non finaux ensemble. Il ne distingue pas les prêts remboursés des prêts passés en perte, donc il ne calcule aucun taux de défaut.

## 5. Découpage dans le temps

Le découpage se fait sur la date d'émission (`issue_d`) :

- **test** : les six derniers mois de la fenêtre ;
- **validation** : les six mois précédents ;
- **apprentissage** : tout ce qui précède, à partir de janvier 2013.

Les dates exactes seront fixées une fois la règle de maturité appliquée. Le jeu de test n'est utilisé qu'une seule fois, pour évaluer le modèle final. Aucun prêt de la période de test ne sert à choisir les variables, le modèle ou le seuil de décision.

## 6. Ordre des examens

1. Maturité (section 4), sans distinction entre remboursés et passés en perte.
2. Liste des valeurs de `loan_status`, puis taux de défaut **sur la période d'apprentissage uniquement**.
3. Critère de réussite (modèle de référence, métrique, seuil minimal) fixé à partir de ce taux, avant tout modèle.
4. Modélisation, puis évaluation unique sur le test.

Le taux de défaut de la période de test n'est jamais examiné avant l'évaluation finale.

## 7. Limites connues

- Seuls les prêts acceptés sont observés : on ignore ce qu'auraient donné les demandes refusées, donc les conclusions valent pour la population des prêts accordés.
- La fenêtre est courte (environ trois ans) et limitée aux prêts à 36 mois.
- Les critères d'octroi de la plateforme ont pu changer sur la période : un modèle appris sur le début peut être moins bon sur la fin, ce que le découpage dans le temps mesure justement.
