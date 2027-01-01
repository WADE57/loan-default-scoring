"""Contrôle de maturité des prêts à 36 mois, par mois d'émission.

Règle fixée dans docs/TARGET_DEFINITION.md avant tout calcul : un mois d'émission est mûr si au
moins 99 % de ses prêts ont un statut final. Le script compte seulement les statuts finaux et non
finaux ensemble : il ne sépare jamais les prêts remboursés des prêts passés en perte et ne calcule
donc aucun taux de défaut.

Usage : python src/loan_scoring/audit_maturity.py [chemin_du_fichier.csv.gz]
"""
import sys

import duckdb

CHEMIN_PAR_DEFAUT = "data/raw/accepted_2007_to_2018Q4.csv.gz"
SEUIL = 0.99
DEBUT = "2013-01-01"
FIN_AFFICHAGE = "2017-01-01"  # exclu : le tableau s'arrête à décembre 2016
STATUTS_FINAUX = (
    "Fully Paid",
    "Charged Off",
    "Default",
    "Does not meet the credit policy. Status:Fully Paid",
    "Does not meet the credit policy. Status:Charged Off",
)


def main(chemin):
    con = duckdb.connect()
    chemin_sql = chemin.replace("'", "''")
    con.execute(
        f"""
        CREATE VIEW loans AS
        SELECT * FROM read_csv('{chemin_sql}', header=true, all_varchar=true,
                               null_padding=true, strict_mode=false)
        WHERE regexp_matches(id, '^[0-9]+$')
        """
    )
    finaux = ", ".join("'" + s.replace("'", "''") + "'" for s in STATUTS_FINAUX)
    lignes = con.sql(
        f"""
        SELECT strftime(strptime(issue_d, '%b-%Y'), '%Y-%m') AS mois,
               count(*) AS n,
               sum(CASE WHEN loan_status IN ({finaux}) THEN 1 ELSE 0 END) AS finaux
        FROM loans
        WHERE trim(term) = '36 months'
          AND CAST(strptime(issue_d, '%b-%Y') AS DATE) >= DATE '{DEBUT}'
          AND CAST(strptime(issue_d, '%b-%Y') AS DATE) < DATE '{FIN_AFFICHAGE}'
        GROUP BY 1 ORDER BY 1
        """
    ).fetchall()

    print(f"{'mois':8s} {'prêts':>8s} {'statut final':>13s}  mûr (seuil {SEUIL:.0%})")
    dernier_mur = None
    continu = True
    for mois, n, nb_finaux in lignes:
        part = nb_finaux / n
        mur = part >= SEUIL
        if continu and mur:
            dernier_mur = mois
        else:
            continu = False
        print(f"{mois:8s} {n:8d} {part:12.2%}  {'oui' if mur else 'non'}")
    print("\nDernier mois de la fenêtre (tous les mois depuis le début sont mûrs) :", dernier_mur)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else CHEMIN_PAR_DEFAUT)
