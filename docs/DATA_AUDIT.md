# Audit de la structure des données

Cet audit décrit le fichier brut `accepted_2007_to_2018Q4.csv.gz` (voir [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md)). Il a été réalisé avec DuckDB, en lisant toutes les colonnes comme du texte. Il peut être reproduit avec :

```bash
python src/loan_scoring/audit_structure.py
```

## Ce que cet audit ne regarde pas

Il n'utilise ni le statut des prêts (`loan_status`) ni aucun taux de défaut, par période ou non. Ces éléments seront examinés plus tard, une fois la période de développement fixée, conformément à la charte du projet.

## Structure du fichier

| Élément | Valeur |
|---|---|
| Colonnes | 151 |
| Lignes de données (hors en-tête) | 2 260 701 |
| Identifiants distincts | 2 260 701 (aucun doublon) |
| Lignes qui ne sont pas des prêts | 33 |
| Prêts | 2 260 668 |

Les 33 lignes qui ne sont pas des prêts ont un identifiant non numérique : 32 lignes de totaux (« Total amount funded in policy code… ») et une ligne de texte (« Loans that do not meet the credit policy »). Elles sont à écarter avant tout traitement.

## Dates d'émission et durées

- `issue_d` va de juin 2007 à décembre 2018, sans valeur manquante.
- Deux durées seulement : 36 mois (1 609 754 prêts) et 60 mois (650 914 prêts).

| Année d'émission | 36 mois | 60 mois |
|---|---|---|
| 2007 | 603 | 0 |
| 2008 | 2 393 | 0 |
| 2009 | 5 281 | 0 |
| 2010 | 9 156 | 3 381 |
| 2011 | 14 101 | 7 620 |
| 2012 | 43 470 | 9 897 |
| 2013 | 100 422 | 34 392 |
| 2014 | 162 570 | 73 059 |
| 2015 | 283 173 | 137 922 |
| 2016 | 323 495 | 110 912 |
| 2017 | 320 419 | 123 160 |
| 2018 | 344 671 | 150 571 |

Les volumes sont très faibles de 2007 à 2009. Les prêts à 60 mois n'apparaissent qu'à partir de 2010.

## Date de photographie des données

| Colonne | Date minimale | Date maximale | Valeurs vides |
|---|---|---|---|
| `last_pymnt_d` | 2007-12 | 2019-03 | 2 427 |
| `next_pymnt_d` | 2008-01 | 2019-05 | 1 345 310 |
| `last_credit_pull_d` | 2007-05 | 2019-04 | 72 |

Les données ont donc été extraites vers avril 2019. À cette date, un prêt à 36 mois émis après avril 2016, ou un prêt à 60 mois émis après avril 2014, n'a pas pu aller jusqu'à son terme. La règle de maturité, qui dit quels prêts ont eu le temps de produire une issue finale, sera fixée à partir de cette date, avec une marge, dans le document de définition de la cible.

## Valeurs manquantes

38 colonnes sur 151 n'ont aucune valeur manquante. Les colonnes vides à plus de 50 % se regroupent ainsi :

| Groupe | Colonnes | Part de valeurs vides |
|---|---|---|
| Identifiant de membre | `member_id` | 100 % |
| Difficultés de paiement (`hardship_*`) | `hardship_type`, `hardship_reason`, `hardship_status`, `hardship_amount`, `hardship_loan_status` et autres | 99,5 % |
| Règlements amiables (`settlement_*`) | `settlement_status`, `settlement_date`, `settlement_amount` et autres | 98,5 % |
| Demandes à deux emprunteurs | `sec_app_*`, `revol_bal_joint` | 95,2 % à 98,4 % |
| Revenus et statut conjoints | `annual_inc_joint`, `dti_joint`, `verification_status_joint` | 94,7 % à 94,9 % |
| Texte libre | `desc` | 94,4 % |
| Délais depuis un incident | `mths_since_last_record` (84,1 %), `mths_since_recent_bc_dlq` (77,0 %), `mths_since_last_major_derog` (74,3 %), `mths_since_recent_revol_delinq` (67,3 %), `mths_since_last_delinq` (51,2 %) | 51 % à 84 % |
| Prochain paiement | `next_pymnt_d` | 59,5 % |
| Intérêts supplémentaires projetés | `orig_projected_additional_accrued_interest` | 99,6 % |

## Conséquences pour la suite

Ces points guideront les documents de méthode, qui restent à rédiger :

- Les lignes de totaux sont exclues dès la lecture du fichier.
- `member_id` est inutilisable.
- Les colonnes `hardship_*`, `settlement_*`, `next_pymnt_d` et les colonnes de paiements décrivent des événements postérieurs à l'octroi du prêt. Elles seront classées comme interdites dans la liste des variables autorisées et interdites.
- Les colonnes `sec_app_*` et `*_joint` ne concernent que les demandes à deux emprunteurs ; leur usage éventuel est à décider.
- Pour les délais depuis un incident (`mths_since_*`), une valeur vide signifie souvent que l'événement ne s'est jamais produit. Le traitement de ces valeurs est à décider.
- La règle de maturité et la période de développement seront fixées avant d'examiner les statuts, en utilisant la date de photographie ci-dessus.

## Disponibilité des variables selon l'année d'émission

Certaines colonnes n'existent que pour les prêts récents : la plateforme a ajouté des informations au fil du temps. Le script suivant mesure, par année d'émission, la part de valeurs vides des colonnes dont ce taux varie de plus de 20 points :

```bash
python src/loan_scoring/audit_availability.py
```

Il ne regarde ni le statut des prêts ni aucun taux de défaut. Résultats principaux (part de valeurs vides, en %) :

| Groupe | 2007 à 2011 | 2012 | 2013 | 2014 | 2015 | 2016 à 2018 |
|---|---|---|---|---|---|---|
| Bilan de crédit détaillé (34 colonnes dont `tot_cur_bal`, `mort_acc`, `num_sats`, `bc_util`, `total_bc_limit`) | 100 | 14 à 54 | 0 à 12 | 0 à 12 | 0 à 12 | 0 à 12 |
| Quatorze colonnes récentes (`open_acc_6m`, `open_il_12m`, `all_util`, `inq_fi`, `inq_last_12m`…) | 100 | 100 | 100 | 100 | 95 à 96 | 0 à 16 |
| `desc` (texte libre) | 0 à 41 | 39 | 64 | 94 | 100 | 100 |

Autres constats :

- `pub_rec_bankruptcies` est vide à 97 % en 2007 et à 33 % en 2008, puis renseignée ensuite.
- `collections_12_mths_ex_med` et `chargeoff_within_12_mths` sont vides à 24 % en 2007, puis renseignées ensuite.
- `mths_since_last_delinq`, `mths_since_last_record`, `mths_since_last_major_derog`, `mths_since_recent_bc_dlq` et `mths_since_recent_revol_delinq` restent vides pour une grande part des prêts (de 47 % à 97 % entre 2012 et 2018 selon la colonne) : elles ne sont renseignées que lorsque l'événement s'est produit.
- `next_pymnt_d` varie fortement d'une année à l'autre (100 % de vides de 2011 à 2013, 11 % en 2018). Cela concorde avec son classement parmi les variables interdites : elle dépend de l'état du prêt après l'octroi.

Conséquences pour le choix de la période d'étude, à fixer dans la définition de la cible :

- Le bilan de crédit détaillé n'est exploitable qu'à partir de 2013.
- Les quatorze colonnes récentes n'existent pas avant 2016 : elles ne peuvent pas servir à un modèle appris sur des prêts plus anciens.
- Cette contrainte s'ajoute à la règle de maturité : à la date de photographie (avril 2019), les prêts à 36 mois émis après avril 2016 ne sont pas terminés.
