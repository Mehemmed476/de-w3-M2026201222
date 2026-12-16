import argparse
import csv
from pathlib import Path
from statistics import median
from time import perf_counter

from sqlalchemy import text

from branch_lookup import search_branch
from load import ROOT, open_database


INDEX_COLUMNS = {
    "01_monthly_branch": "event_date",
    "02_monthly_top3": "item_id",
    "03_monthly_growth": "event_date",
    "04_unused_items": "item_id",
    "05_scd_revenue": "person_sk",
}


def save_csv(destination, columns, rows):
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def median_ms(conn, sql):
    statement = text(sql)
    conn.execute(statement).all()
    times = []
    for _ in range(11):
        start = perf_counter()
        conn.execute(statement).all()
        times.append((perf_counter() - start) * 1000)
    return median(times)


def save_plan(conn, destination, sql):
    rows = conn.execute(text("EXPLAIN ANALYZE " + sql)).all()
    destination.write_text("\n".join(str(row[-1]) for row in rows) + "\n", encoding="utf-8")


def analyze(database, output):
    output.mkdir(parents=True, exist_ok=True)
    engine = open_database(database)
    try:
        with engine.begin() as conn:
            conn.execute(text("SET threads = 1"))
            conn.execute(text("DROP INDEX IF EXISTS idx_fact_event_benchmark"))
            statements = {file.stem: file.read_text(encoding="utf-8")
                          for file in sorted((ROOT / "queries").glob("0[0-5]_*.sql"))}
            for name, sql in statements.items():
                result = conn.execute(text(sql))
                rows = result.all()
                save_csv(output / (name + ".csv"), result.keys(), rows)
                print(f"{name:<25} {len(rows):>3} sətir")

            before = {name: median_ms(conn, statements[name]) for name in INDEX_COLUMNS}
            chosen = max(before, key=before.get)
            sql = statements[chosen]
            save_plan(conn, output / "explain_before.txt", sql)
            index_sql = f"CREATE INDEX idx_fact_event_benchmark ON fact_event ({INDEX_COLUMNS[chosen]})"
            conn.execute(text(index_sql))
            after = median_ms(conn, sql)
            save_plan(conn, output / "explain_after.txt", sql)
            (output / "benchmark.sql").write_text(
                f"DROP INDEX IF EXISTS idx_fact_event_benchmark;\n\nEXPLAIN ANALYZE\n{sql}\n"
                f"{index_sql};\n\nEXPLAIN ANALYZE\n{sql}", encoding="utf-8"
            )
            save_csv(output / "benchmark.csv", ("query", "median_before_ms", "median_after_ms"), [
                (name, f"{elapsed:.3f}", f"{after:.3f}" if name == chosen else "")
                for name, elapsed in before.items()
            ])
            print(f"EXPLAIN ANALYZE  {chosen}  əvvəl {before[chosen]:.3f} ms  sonra {after:.3f} ms")

            cases = [(name, search_branch(conn, name)) for name in ("Nəsimi", "Nəsimi'nin", "")]
            if len(cases[0][1]) != 1 or any(rows for _, rows in cases[1:]):
                raise ValueError("Parametrli filial axtarışının nəticəsi gözlənilənə uyğun deyil.")
            save_csv(output / "branch_lookup.csv", ("input", "matched_branches", "event_count"), [
                (name, len(rows), rows[0].event_count if rows else 0) for name, rows in cases
            ])
            for name, rows in cases:
                print(f"Filial axtarışı {name!r:<18} {len(rows)} uyğun sətir")
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=Path("data/w3.duckdb"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    analyze(args.db, args.output)
