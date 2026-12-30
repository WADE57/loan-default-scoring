# loan-default-scoring

Prédiction du défaut de remboursement de prêts (Lending Club) : SQL, scoring, validation temporelle, Power BI

Projet en cours. Le cadrage (objectif, cible, principes de validation) est décrit dans [`docs/PROJECT_CHARTER.md`](docs/PROJECT_CHARTER.md).

## Prérequis et installation

- Git
- Python 3.14 (testé avec la version 3.14.4)
- Les données Lending Club, à placer dans `data/raw/` (voir ci-dessous)
- Power BI Desktop (Windows uniquement), nécessaire seulement pour la dernière phase du projet

```bash
git clone https://github.com/WADE57/loan-default-scoring.git
cd loan-default-scoring
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Les versions des paquets sont fixées dans `requirements.txt` (DuckDB, pandas, PyArrow, NumPy, scikit-learn, Matplotlib, pytest).

## Données

Les données ne sont pas dans le dépôt. Il faut télécharger le fichier `accepted_2007_to_2018Q4.csv.gz` (375 Mo compressé, environ 1,6 Go décompressé) depuis [Kaggle](https://www.kaggle.com/datasets/wordsforthewise/lending-club), le placer dans `data/raw/`, puis vérifier son empreinte SHA-256 avec la valeur indiquée dans [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md), qui précise aussi la source et la licence.

## Licences

- Code : licence MIT (voir le fichier [`LICENSE`](LICENSE)).
- Données : le jeu de données Lending Club est publié sur Kaggle sous la licence CC0 1.0 (domaine public), d'après la page du jeu de données. Il n'est pas redistribué dans ce dépôt. Détails dans [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md).
