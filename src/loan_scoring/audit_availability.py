"""Audit de la disponibilité des colonnes selon l'année d'émission des prêts.

Pour chaque colonne dont le taux de valeurs vides varie de plus de 20 points d'une année
d'émission à l'autre, le script affiche ce taux par année. Il ne regarde ni le statut des
prêts (loan_status) ni aucun taux de défaut.

Usage : python src/loan_scoring/audit_availability.py [chemin_du_fichier.csv.gz]
"""
import sys

import duckdb

CHEMIN_PAR_DEFAUT = "data/raw/accepted_2007_to_2018Q4.csv.gz"
SEUIL = 0.2


def main(chemin):
    con = duckdb.connect()
    chemin_sql = chemin.replace("'", "''")
    con.execute(
        f"""
        CREATE VIEW loans AS
        SELECT *, year(strptime(issue_d, '%b-%Y')) AS an
        FROM read_csv('{chemin_sql}', header=true, all_varchar=true,
                      null_padding=true, strict_mode=false)
        WHERE regexp_matches(id, '^[0-9]+$')
        """
    )
    cols = [c for c in con.sql("SELECT * FROM loans LIMIT 0").columns if c != "an"]
    sql = (
        "SELECT an, count(*), "
        + ", ".join(f'count(*) - count("{c}")' for c in cols)
        + " FROM loans GROUP BY an ORDER BY an"
    )
    lignes = con.sql(sql).fetchall()
    annees = " ".join(f"{r[0] % 100:3d}" for r in lignes)
    print(f"{'colonne':44s}", annees, "  (années 20xx, % de valeurs vides)")
    for i, c in enumerate(cols):
        taux = [r[2 + i] / r[1] for r in lignes]
        if max(taux) - min(taux) > SEUIL:
            print(f"{c:44s}", " ".join(f"{t * 100:3.0f}" for t in taux))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else CHEMIN_PAR_DEFAUT)
