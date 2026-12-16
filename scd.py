from collections import defaultdict
from datetime import date


def person_versions(people, changes, branches, first_day):
    people_ids = {int(row["person_id"]) for row in people}
    by_person = defaultdict(dict)
    for row in changes:
        person_id = int(row["person_id"])
        if person_id not in people_ids:
            raise ValueError(f"Dəyişiklikdə tanınmayan şəxs ID-si: {person_id}")
        # Bir gün üçün CSV-də axırıncı sətir həmin günün yekun vəziyyətidir.
        by_person[person_id][date.fromisoformat(row["changed_at"])] = (
            row["new_branch"], row["new_plan"]
        )

    versions = []
    for row in sorted(people, key=lambda row: int(row["person_id"])):
        person_id = int(row["person_id"])
        changes_by_day = by_person[person_id]
        initial_state = row["branch"], row["plan"]
        began = min(first_day, *changes_by_day) if changes_by_day else first_day

        history = {began: initial_state, **changes_by_day}
        previous_state = None
        for day, state in sorted(history.items()):
            if state == previous_state:
                continue
            if previous_state is not None:
                versions[-1].update(valid_to=day, is_current=False)
            branch_name, plan = state
            versions.append(dict(person_sk=len(versions) + 1, person_id=person_id, name=row["name"],
                                 branch_id=branches[branch_name], plan=plan, valid_from=day,
                                 valid_to=None, is_current=True))
            previous_state = state
    return versions
