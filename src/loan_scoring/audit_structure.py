"""Audit de la structure du fichier brut Lending Club (prêts acceptés).

Ce script ne regarde ni le statut des prêts (loan_status) ni aucun taux de défaut :
il décrit seulement la structure du fichier, les dates, les durées et les valeurs manquantes.

Usage : python src/loan_scoring/audit_structure.py [chemin_du_fichier.csv.gz]
"""
import sys

import duckdb

CHEMIN_PAR_DEFAUT = "data/raw/accepted_2007_to_2018Q4.csv.gz"


def main(chemin):
    con = duckdb.connect()
    chemin_sql = chemin.replace("'", "''")
    con.execute(
        f"""
        CREATE VIEW raw AS
        SELECT * FROM read_csv('{chemin_sql}', header=true, all_varchar=true,
                               null_padding=true, strict_mode=false)
        """
    )
    con.execute("CREATE VIEW loans AS SELECT * FROM raw WHERE regexp_matches(id, '^[0-9]+$')")

    def q(sql):
        return con.sql(sql).fetchall()

    print("== Structure ==")
    print("colonnes :", len(con.sql("SELECT * FROM raw LIMIT 0").columns))
    print("lignes de données :", q("SELECT count(*) FROM raw")[0][0])
    print("identifiants distincts :", q("SELECT count(DISTINCT id) FROM raw")[0][0])

    print("\n== Lignes qui ne sont pas des prêts ==")
    parasites = "id IS NULL OR NOT regexp_matches(id, '^[0-9]+$')"
    print("total :", q(f"SELECT count(*) FROM raw WHERE {parasites}")[0][0])
    print("lignes 'Total amount funded' :", q("SELECT count(*) FROM raw WHERE id LIKE 'Total amount funded%'")[0][0])
    print("autres :", q(f"SELECT id FROM raw WHERE ({parasites}) AND coalesce(id, '') NOT LIKE 'Total amount funded%'"))

    print("\n== Prêts ==")
    print("nombre de prêts :", q("SELECT count(*) FROM loans")[0][0])
    print("issue_d vide :", q("SELECT count(*) FROM loans WHERE issue_d IS NULL")[0][0])
    print("issue_d min/max :", q("SELECT min(strptime(issue_d, '%b-%Y')), max(strptime(issue_d, '%b-%Y')) FROM loans")[0])
    print("durées :", q("SELECT trim(term), count(*) FROM loans GROUP BY 1 ORDER BY 1"))
    print("prêts par année d'émission et durée :")
    for ligne in q(
        "SELECT year(strptime(issue_d, '%b-%Y')), trim(term), count(*) FROM loans GROUP BY 1, 2 ORDER BY 1, 2"
    ):
        print(" ", ligne)

    print("\n== Date de photographie des données ==")
    for col in ["last_pymnt_d", "next_pymnt_d", "last_credit_pull_d"]:
        r = q(
            f"SELECT min(strptime({col}, '%b-%Y')), max(strptime({col}, '%b-%Y')), count(*) - count({col}) FROM loans"
        )[0]
        print(col, "min:", r[0], "max:", r[1], "vides:", r[2])

    print("\n== Valeurs manquantes ==")
    cols = con.sql("SELECT * FROM loans LIMIT 0").columns
    n = q("SELECT count(*) FROM loans")[0][0]
    ligne = q("SELECT " + ", ".join(f'count(*) - count("{c}")' for c in cols) + " FROM loans")[0]
    taux = sorted(zip(cols, [v / n for v in ligne]), key=lambda x: -x[1])
    print("colonnes sans aucune valeur manquante :", sum(1 for _, t in taux if t == 0), "sur", len(cols))
    print("colonnes vides à plus de 50 % :")
    for c, t in taux:
        if t > 0.5:
            print(f"  {c}: {t:.1%}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else CHEMIN_PAR_DEFAUT)
