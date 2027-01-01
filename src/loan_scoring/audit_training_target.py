"""Statuts et taux de perte sur la période d'apprentissage uniquement.

Période d'apprentissage (docs/TARGET_DEFINITION.md, section 9) : prêts à 36 mois émis de janvier 2013
à janvier 2015 inclus. Le script ne lit aucun prêt de la validation ni du test.

La correspondance entre les statuts et la cible est fixée ici, avant la première exécution.

Usage : python src/loan_scoring/audit_training_target.py [chemin_du_fichier.csv.gz]
"""
import sys

import duckdb

CHEMIN_PAR_DEFAUT = "data/raw/accepted_2007_to_2018Q4.csv.gz"
DEBUT = "2013-01-01"
FIN = "2015-02-01"  # exclu : l'apprentissage s'arrête en janvier 2015

STATUTS_PERTE = (
    "Charged Off",
    "Default",
    "Does not meet the credit policy. Status:Charged Off",
)
STATUTS_REMBOURSE = (
    "Fully Paid",
    "Does not meet the credit policy. Status:Fully Paid",
)
STATUTS_EXCLUS = (
    "Current",
    "In Grace Period",
    "Late (16-30 days)",
    "Late (31-120 days)",
)


def main(chemin):
    con = duckdb.connect()
    chemin_sql = chemin.replace("'", "''")
    con.execute(
        f"""
        CREATE VIEW apprentissage AS
        SELECT *, CAST(strptime(issue_d, '%b-%Y') AS DATE) AS date_emission
        FROM read_csv('{chemin_sql}', header=true, all_varchar=true,
                      null_padding=true, strict_mode=false)
        WHERE regexp_matches(id, '^[0-9]+$')
          AND trim(term) = '36 months'
          AND CAST(strptime(issue_d, '%b-%Y') AS DATE) >= DATE '{DEBUT}'
          AND CAST(strptime(issue_d, '%b-%Y') AS DATE) < DATE '{FIN}'
        """
    )

    def q(sql):
        return con.sql(sql).fetchall()

    total = q("SELECT count(*) FROM apprentissage")[0][0]
    print("Prêts à 36 mois de la période d'apprentissage :", total)
    print("\nEffectifs par statut :")
    effectifs = dict(q("SELECT loan_status, count(*) FROM apprentissage GROUP BY 1"))
    for statut in STATUTS_PERTE + STATUTS_REMBOURSE + STATUTS_EXCLUS:
        print(f"  {statut:55s} {effectifs.pop(statut, 0):9d}")
    if effectifs:
        print("  Statuts non prévus :", effectifs)

    def compter(statuts, extra=""):
        liste = ", ".join("'" + s.replace("'", "''") + "'" for s in statuts)
        return q(f"SELECT count(*) FROM apprentissage WHERE loan_status IN ({liste}) {extra}")[0][0]

    pertes = compter(STATUTS_PERTE)
    rembourses = compter(STATUTS_REMBOURSE)
    exclus = compter(STATUTS_EXCLUS)
    print("\nCible = 1 (perte) :", pertes)
    print("Cible = 0 (remboursé) :", rembourses)
    print("Exclus (statut non final) :", exclus)
    print(f"Taux de perte = {pertes} / {pertes + rembourses} = {pertes / (pertes + rembourses):.2%}")

    print("\nTaux de perte par année d'émission (apprentissage seulement) :")
    for an in (2013, 2014, 2015):
        p = compter(STATUTS_PERTE, f"AND year(date_emission) = {an}")
        r = compter(STATUTS_REMBOURSE, f"AND year(date_emission) = {an}")
        print(f"  {an} : {p} / {p + r} = {p / (p + r):.2%}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else CHEMIN_PAR_DEFAUT)
