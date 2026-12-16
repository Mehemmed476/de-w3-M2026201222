import argparse
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import URL, create_engine, text


ROOT = Path(__file__).resolve().parent
TABLES = ("dim_branch", "dim_person", "dim_item", "dim_date", "fact_event")


def open_database(path):
    return create_engine(URL.create("duckdb", database=str(path.resolve())))


def read_rows(source, kind, sid):
    domain = ("kitabxana", "kinoteatr", "fitnes", "onlayn_kurs")[sid % 4]
    with (source / f"{domain}_{kind}_{sid}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def insert_rows(conn, statement, rows):
    if rows:
        conn.execute(text(statement), rows)


def load_database(sid, source, target):
    people = read_rows(source, "people", sid)
    items = read_rows(source, "items", sid)
    events = read_rows(source, "events", sid)
    event_dates = [date.fromisoformat(row["event_date"]) for row in events]
    first_day, last_day = min(event_dates), max(event_dates)
    names = sorted({row["branch"] for row in people + events})
    branches = {name: key for key, name in enumerate(names, 1)}
    versions = [dict(person_sk=key, person_id=int(row["person_id"]), name=row["name"],
                     branch_id=branches[row["branch"]], plan=row["plan"], valid_from=first_day,
                     valid_to=None, is_current=True) for key, row in enumerate(people, 1)]

    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        built = Path(staging) / target.name
        engine = open_database(built)
        try:
            with engine.begin() as conn:
                for statement in (ROOT / "schema.sql").read_text(encoding="utf-8").split(";"):
                    if statement.strip():
                        conn.execute(text(statement))
                insert_rows(conn, "INSERT INTO dim_branch VALUES (:branch_id, :name)", [
                    dict(branch_id=key, name=name) for name, key in branches.items()
                ])
                insert_rows(conn, "INSERT INTO dim_item VALUES (:item_id, :title, :category, :price)", [
                    dict(item_id=int(row["item_id"]), title=row["title"], category=row["category"],
                         price=Decimal(row["price"])) for row in items
                ])
                conn.execute(text("""
                    INSERT INTO dim_date
                    SELECT CAST(day AS DATE), CAST(date_trunc('month', day) AS DATE),
                           year(day), month(day)
                    FROM generate_series(CAST(:first_day AS DATE), CAST(:last_day AS DATE),
                                         INTERVAL '1 day') AS dates(day)
                """), dict(first_day=first_day, last_day=last_day))
                insert_rows(conn, """
                    INSERT INTO dim_person VALUES
                    (:person_sk, :person_id, :name, :branch_id, :plan, :valid_from, :valid_to, :is_current)
                """, versions)
                conn.execute(text("""
                    INSERT INTO fact_event
                    WITH source AS (
                        SELECT unnest(:event_ids) AS event_id, unnest(:person_ids) AS person_id,
                               unnest(:item_ids) AS item_id, unnest(:branches) AS branch_id,
                               unnest(:event_dates) AS event_date, unnest(:quantities) AS quantity
                    )
                    SELECT s.event_id, p.person_sk, i.item_id, s.branch_id, s.event_date,
                           s.quantity, i.price, s.quantity * i.price
                    FROM source AS s
                    JOIN dim_person AS p ON p.person_id = s.person_id
                        AND s.event_date >= p.valid_from
                        AND (s.event_date < p.valid_to OR p.valid_to IS NULL)
                    JOIN dim_item AS i ON i.item_id = s.item_id
                """), dict(event_ids=[int(row["event_id"]) for row in events],
                           person_ids=[int(row["person_id"]) for row in events],
                           item_ids=[int(row["item_id"]) for row in events],
                           branches=[branches[row["branch"]] for row in events],
                           event_dates=event_dates,
                           quantities=[int(row["quantity"]) for row in events]))
                counts = {table: conn.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()
                          for table in TABLES}
                if counts["fact_event"] != len(events):
                    raise ValueError("Fakt sətirlərinin sayı mənbə hadisələrinin sayına uyğun deyil.")
        finally:
            engine.dispose()
        built.replace(target)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sid", type=int)
    parser.add_argument("--source", type=Path, default=Path("data/raw"))
    parser.add_argument("--db", type=Path, default=Path("data/w3.duckdb"))
    args = parser.parse_args()
    for name, count in load_database(args.sid, args.source, args.db).items():
        print(f"{name:14} {count:>6}")
