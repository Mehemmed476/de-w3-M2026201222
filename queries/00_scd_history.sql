WITH most_changed AS (
    SELECT person_id, COUNT(*) - 1 AS change_count
    FROM dim_person
    GROUP BY person_id
    ORDER BY change_count DESC, person_id
    LIMIT 1
)
SELECT p.person_id, p.person_sk, p.name, b.branch_name, p.plan,
       p.valid_from, p.valid_to, p.is_current, m.change_count
FROM most_changed AS m
JOIN dim_person AS p ON p.person_id = m.person_id
JOIN dim_branch AS b ON b.branch_id = p.branch_id
ORDER BY p.valid_from;
