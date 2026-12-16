WITH months AS (
    SELECT DISTINCT month_start FROM dim_date
), totals AS (
    SELECT f.event_branch_id, d.month_start, COUNT(*) AS event_count
    FROM fact_event AS f
    JOIN dim_date AS d ON d.date_day = f.event_date
    GROUP BY f.event_branch_id, d.month_start
), series AS (
    SELECT b.branch_id, b.branch_name, m.month_start, COALESCE(t.event_count, 0) AS event_count
    FROM dim_branch AS b
    CROSS JOIN months AS m
    LEFT JOIN totals AS t ON t.event_branch_id = b.branch_id AND t.month_start = m.month_start
), with_previous AS (
    SELECT branch_name, month_start, event_count,
           LAG(event_count) OVER (PARTITION BY branch_id ORDER BY month_start) AS previous_count
    FROM series
)
SELECT branch_name, month_start, event_count, previous_count,
       ROUND(100.0 * (event_count - previous_count) / NULLIF(previous_count, 0), 2) AS growth_pct
FROM with_previous
ORDER BY branch_name, month_start;
