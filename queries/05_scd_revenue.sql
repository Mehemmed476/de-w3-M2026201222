WITH history AS (
    SELECT p.branch_id, SUM(f.revenue) AS total
    FROM fact_event AS f
    JOIN dim_person AS p ON p.person_sk = f.person_sk
    GROUP BY p.branch_id
), current_branch AS (
    SELECT curr.branch_id, SUM(f.revenue) AS total
    FROM fact_event AS f
    JOIN dim_person AS p ON p.person_sk = f.person_sk
    JOIN dim_person AS curr ON curr.person_id = p.person_id AND curr.is_current
    GROUP BY curr.branch_id
)
SELECT b.branch_name, COALESCE(h.total, 0) AS scd2_revenue,
       COALESCE(c.total, 0) AS scd1_revenue,
       COALESCE(c.total, 0) - COALESCE(h.total, 0) AS scd1_minus_scd2
FROM dim_branch AS b
LEFT JOIN history AS h ON h.branch_id = b.branch_id
LEFT JOIN current_branch AS c ON c.branch_id = b.branch_id
ORDER BY b.branch_name;
