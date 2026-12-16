WITH monthly AS (
    SELECT f.event_branch_id, d.month_start, COUNT(*) AS event_count, SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_date AS d ON d.date_day = f.event_date
    GROUP BY f.event_branch_id, d.month_start
)
SELECT b.branch_name, m.month_start, m.event_count, m.revenue
FROM monthly AS m
JOIN dim_branch AS b ON b.branch_id = m.event_branch_id
ORDER BY m.month_start, b.branch_name;
