# Variables autorisées, interdites et à trancher

Ce document classe les 151 colonnes du fichier brut (voir [`DATA_AUDIT.md`](DATA_AUDIT.md)). C'est une proposition de départ, établie à partir des noms des colonnes et de leur sens usuel : elle devra être confirmée avec le dictionnaire de données de la plateforme, puis révisée si l'exploration des données le justifie. Aucun statut de prêt ni taux de défaut n'a été utilisé pour la construire.

## Règle

Une variable est autorisée seulement si elle est connue **au moment où la décision d'octroi est prise**. Toute information qui apparaît après l'octroi du prêt (paiements reçus, solde restant dû, difficultés de paiement, règlements amiables) est interdite : elle révélerait en partie l'issue du prêt au modèle, qui obtiendrait alors de bons résultats qu'il ne pourrait pas reproduire en situation réelle.

## Résumé

| Classe | Colonnes |
|---|---|
| Interdites (information postérieure à l'octroi) | 38 |
| Autorisées | 78 |
| À trancher | 26 |
| Exclues (cible, dates de découpage, identifiants, textes libres) | 9 |
| **Total** | **151** |

## Interdites (38)

| Groupe | Colonnes | Raison |
|---|---|---|
| Paiements et soldes | `out_prncp`, `out_prncp_inv`, `total_pymnt`, `total_pymnt_inv`, `total_rec_prncp`, `total_rec_int`, `total_rec_late_fee`, `recoveries`, `collection_recovery_fee`, `last_pymnt_d`, `last_pymnt_amnt`, `next_pymnt_d`, `last_credit_pull_d` | Décrivent ce qui est payé ou dû après l'octroi. |
| Score de crédit actualisé | `last_fico_range_high`, `last_fico_range_low` | Score mesuré après l'octroi, à ne pas confondre avec `fico_range_low` et `fico_range_high`, mesurés à la demande. |
| Plan de paiement | `pymnt_plan` | État du prêt après l'octroi. |
| Difficultés de paiement | `hardship_flag`, `hardship_type`, `hardship_reason`, `hardship_status`, `hardship_amount`, `hardship_start_date`, `hardship_end_date`, `hardship_length`, `hardship_dpd`, `hardship_loan_status`, `hardship_payoff_balance_amount`, `hardship_last_payment_amount`, `deferral_term`, `payment_plan_start_date`, `orig_projected_additional_accrued_interest` | Apparaissent quand l'emprunteur est déjà en difficulté. |
| Règlements amiables | `debt_settlement_flag`, `debt_settlement_flag_date`, `settlement_status`, `settlement_date`, `settlement_amount`, `settlement_percentage`, `settlement_term` | Apparaissent après un défaut de paiement. |

## Autorisées (78)

**Profil de l'emprunteur et de la demande (28)** : `loan_amnt`, `term`, `emp_length`, `home_ownership`, `annual_inc`, `verification_status`, `purpose`, `dti`, `delinq_2yrs`, `earliest_cr_line`, `fico_range_low`, `fico_range_high`, `inq_last_6mths`, `mths_since_last_delinq`, `mths_since_last_record`, `open_acc`, `pub_rec`, `revol_bal`, `revol_util`, `total_acc`, `collections_12_mths_ex_med`, `mths_since_last_major_derog`, `application_type`, `acc_now_delinq`, `chargeoff_within_12_mths`, `delinq_amnt`, `pub_rec_bankruptcies`, `tax_liens`.

**Bilan de crédit détaillé (50)** : `tot_coll_amt`, `tot_cur_bal`, `open_acc_6m`, `open_act_il`, `open_il_12m`, `open_il_24m`, `mths_since_rcnt_il`, `total_bal_il`, `il_util`, `open_rv_12m`, `open_rv_24m`, `max_bal_bc`, `all_util`, `total_rev_hi_lim`, `inq_fi`, `total_cu_tl`, `inq_last_12m`, `acc_open_past_24mths`, `avg_cur_bal`, `bc_open_to_buy`, `bc_util`, `mo_sin_old_il_acct`, `mo_sin_old_rev_tl_op`, `mo_sin_rcnt_rev_tl_op`, `mo_sin_rcnt_tl`, `mort_acc`, `mths_since_recent_bc`, `mths_since_recent_bc_dlq`, `mths_since_recent_inq`, `mths_since_recent_revol_delinq`, `num_accts_ever_120_pd`, `num_actv_bc_tl`, `num_actv_rev_tl`, `num_bc_sats`, `num_bc_tl`, `num_il_tl`, `num_op_rev_tl`, `num_rev_accts`, `num_rev_tl_bal_gt_0`, `num_sats`, `num_tl_120dpd_2m`, `num_tl_30dpd`, `num_tl_90g_dpd_24m`, `num_tl_op_past_12m`, `pct_tl_nvr_dlq`, `percent_bc_gt_75`, `tot_hi_cred_lim`, `total_bal_ex_mort`, `total_bc_limit`, `total_il_high_credit_limit`.

Pour le bilan de crédit détaillé, l'usage est autorisé, sous réserve de deux vérifications : ces informations sont bien mesurées à la demande, et elles ne sont pas disponibles de la même façon selon la période (une partie de ces colonnes est vide pour 38,3 % des prêts, une autre pour environ 3 %). Il faudra regarder leur disponibilité par année d'émission avant de les utiliser, sans toucher aux statuts.

## À trancher (26)

| Groupe | Colonnes | Question |
|---|---|---|
| Conditions fixées par la plateforme | `grade`, `sub_grade`, `int_rate`, `installment` | `grade`, `sub_grade` et `int_rate` reflètent déjà l'évaluation du risque faite par la plateforme. `installment` se calcule à partir du montant, de la durée et du taux : elle contient donc l'information de `int_rate`. Elles seront testées dans un modèle B, face à un modèle A qui les exclut. |
| Montant financé | `funded_amnt`, `funded_amnt_inv` | Fixé lors du financement, très proche de `loan_amnt` ; `funded_amnt_inv` dépend des investisseurs. Exclues par défaut, car redondantes. |
| Localisation | `zip_code`, `addr_state` | Peut servir de substitut à des critères discriminatoires. Utilisation à justifier, avec comparaison des performances entre groupes. |
| Fonctionnement de la plateforme | `initial_list_status`, `disbursement_method` | Informations sur le canal de mise en ligne et de versement. Utilité et disponibilité par période à vérifier. |
| Demandes à deux emprunteurs | `annual_inc_joint`, `dti_joint`, `verification_status_joint`, `revol_bal_joint`, `sec_app_fico_range_low`, `sec_app_fico_range_high`, `sec_app_earliest_cr_line`, `sec_app_inq_last_6mths`, `sec_app_mort_acc`, `sec_app_open_acc`, `sec_app_revol_util`, `sec_app_open_act_il`, `sec_app_num_rev_accts`, `sec_app_chargeoff_within_12_mths`, `sec_app_collections_12_mths_ex_med`, `sec_app_mths_since_last_major_derog` | Vides à environ 95 %. Exclues du premier modèle sauf raison contraire. |

## Exclues (9)

| Groupe | Colonnes | Raison |
|---|---|---|
| Cible et date de découpage | `loan_status`, `issue_d` | `loan_status` est la cible ; `issue_d` sert à découper les périodes et n'est pas une variable du modèle. |
| Identifiants et colonnes sans usage | `id`, `member_id`, `url`, `policy_code` | Identifiants, lien web, colonne entièrement vide (`member_id`) et code de politique à vérifier. |
| Textes libres | `emp_title`, `title`, `desc` | Trop variables et trop vides pour la première version. |

## Points à vérifier

- Les sens des colonnes sont à confirmer avec le dictionnaire de données de la plateforme.
- La disponibilité par année d'émission des colonnes vides à 38,3 % et à environ 3 % reste à mesurer.
- Les valeurs de `policy_code` et de `application_type` restent à examiner.
