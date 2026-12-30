# Provenance des données

Ce document décrit d'où viennent les données du projet, sous quelle licence elles sont publiées et comment vérifier que le fichier utilisé est le bon. Les données ne sont pas versionnées dans ce dépôt.

## Source

| Élément | Valeur |
|---|---|
| Jeu de données | Lending Club, prêts acceptés de 2007 à 2018 (T4) |
| Fichier utilisé | `accepted_2007_to_2018Q4.csv.gz` |
| Page de téléchargement | https://www.kaggle.com/datasets/wordsforthewise/lending-club |
| Publié sur Kaggle par | le compte `wordsforthewise` (d'après l'adresse de la page) |
| Version indiquée sur la page | version 3 |
| Origine des données | LendingClub, plateforme de prêts entre particuliers (information donnée par la page Kaggle, non vérifiée auprès de LendingClub) |

## Licence

La page Kaggle indique la licence **CC0 1.0, domaine public** (https://creativecommons.org/publicdomain/zero/1.0/). Cette mention a été relevée sur la page le 2026-12-30. Il s'agit de la licence déclarée par l'éditeur du jeu de données sur Kaggle ; ce projet ne la vérifie pas auprès de LendingClub.

## Téléchargement

- Téléchargé le 2026-12-28, vers 21:08 (heure de Paris), sous la forme d'une archive `archive.zip` de 1 356 507 910 octets.
- L'archive contient quatre fichiers : les prêts acceptés et les demandes refusées, chacun en `.csv` et en `.csv.gz`.
- Seul le fichier des prêts acceptés est utilisé. Les demandes refusées ne sont pas exploitées à ce stade et ne figurent pas dans le dépôt.
- Date de modification des fichiers dans l'archive : 2019-12-17 (23:30 pour les prêts acceptés).

## Empreintes et tailles

| Fichier | Taille (octets) | SHA-256 |
|---|---|---|
| `accepted_2007_to_2018Q4.csv.gz` | 392 582 231 | `55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d` |
| contenu décompressé (équivalent du `.csv`) | 1 675 133 810 | `3eae03c28fd9d2e8a076ebeb73507e8d4d0f44d90500decdb0936e0933d1f36a` |

Le `.csv` de l'archive et le contenu décompressé du `.csv.gz` ont la même empreinte : ce sont les mêmes données. Le fichier de référence du projet est le `.csv.gz`.

## Contenu relevé avant tout traitement

- 2 260 702 lignes d'après `wc -l` sur le fichier décompressé, en-tête comprise. Ce nombre est un décompte de retours à la ligne ; le nombre exact d'enregistrements sera établi lors de l'audit.
- Les colonnes comprennent des informations connues à l'octroi du prêt (montant, durée, taux, note, date d'émission, profil de l'emprunteur) et des informations postérieures à l'octroi (paiements reçus, capital restant dû, recouvrements, date du dernier paiement). Ces dernières ne seront pas utilisées comme variables du modèle.

## Emplacement et vérification

Le fichier est rangé dans `data/raw/accepted_2007_to_2018Q4.csv.gz`. Le dossier `data/` est ignoré par Git.

Pour reconstituer le jeu de données : télécharger le jeu de données depuis la page indiquée plus haut, extraire `accepted_2007_to_2018Q4.csv.gz` dans `data/raw/`, puis vérifier :

```bash
sha256sum data/raw/accepted_2007_to_2018Q4.csv.gz
```

Le résultat doit être identique à l'empreinte du tableau ci-dessus.

## Limites connues de la source

- Seuls les prêts acceptés sont observés : on ne connaît pas l'issue des demandes refusées, ce qui limite la portée des conclusions du modèle à la population des prêts accordés.
- Les prêts récents n'ont pas encore atteint leur terme : leur issue finale n'est pas connue. Le traitement de ces prêts est décrit dans les documents de méthode.
