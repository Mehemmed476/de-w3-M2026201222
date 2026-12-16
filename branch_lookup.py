import argparse
from pathlib import Path

from sqlalchemy import text

from load import ROOT, open_database


def search_branch(conn, branch_name):
    sql = (ROOT / "queries/06_branch_lookup.sql").read_text(encoding="utf-8")
    return conn.execute(text(sql), {"branch_name": branch_name}).all()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("branch_name")
    parser.add_argument("--db", type=Path, default=Path("data/w3.duckdb"))
    args = parser.parse_args()
    engine = open_database(args.db)
    try:
        with engine.connect() as conn:
            rows = search_branch(conn, args.branch_name)
            for name, count in rows:
                print(f"{name}: {count} ziyarət")
            if not rows:
                print("0 uyğun filial")
    finally:
        engine.dispose()
