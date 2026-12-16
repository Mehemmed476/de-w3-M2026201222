import argparse
import csv
import random
from pathlib import Path


def generate(sid, output):
    rnd = random.Random(sid)
    domains = [
        ("kitabxana", "oxucu", "kitab", "götürmə"),
        ("kinoteatr", "tamaşaçı", "film", "bilet"),
        ("fitnes", "üzv", "məşq", "ziyarət"),
        ("onlayn_kurs", "tələbə", "kurs", "qeydiyyat"),
    ]
    dom, person, item, event = domains[sid % 4]
    branches = rnd.sample(["Nərimanov", "Yasamal", "Xətai", "Binəqədi", "Nəsimi", "Səbail"], 3)
    output.mkdir(parents=True, exist_ok=True)

    def write(name, header, rows):
        with (output / f"{dom}_{name}_{sid}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(rows)

    people = [(i, f"{person}_{i}", rnd.choice(branches), rnd.choice(["standart", "premium"]))
              for i in range(1, 801)]
    items = [(i, f"{item}_{i}", rnd.choice(["A", "B", "C", "D"]), round(rnd.uniform(2, 40), 2))
             for i in range(1, 301)]
    events = [(e, rnd.randint(1, 800), rnd.randint(1, 300), rnd.choice(branches),
               f"2026-{rnd.randint(1, 11):02d}-{rnd.randint(1, 28):02d}", rnd.randint(1, 4))
              for e in range(1, 25_001)]
    changes = [(rnd.randint(1, 800), rnd.choice(branches), rnd.choice(["standart", "premium"]),
                f"2026-{rnd.randint(6, 11):02d}-01") for _ in range(40 + sid % 30)]
    write("people", ["person_id", "name", "branch", "plan"], people)
    write("items", ["item_id", "title", "category", "price"], items)
    write("events", ["event_id", "person_id", "item_id", "branch", "event_date", "quantity"], events)
    write("changes", ["person_id", "new_branch", "new_plan", "changed_at"], changes)
    print(f"Domen: {dom} ({person}, {item}, {event}); filiallar: {branches}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sid", type=int)
    parser.add_argument("output", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    generate(args.sid, args.output)
