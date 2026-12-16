DROP INDEX IF EXISTS idx_fact_event_benchmark;

EXPLAIN ANALYZE
WITH totals AS (
    SELECT d.month_start, f.item_id, SUM(f.quantity) AS units
    FROM fact_event AS f
    JOIN dim_date AS d ON d.date_day = f.event_date
    GROUP BY d.month_start, f.item_id
)
SELECT t.month_start, t.item_id, i.title, t.units,
       DENSE_RANK() OVER (PARTITION BY t.month_start ORDER BY t.units DESC) AS item_rank
FROM totals AS t
JOIN dim_item AS i ON i.item_id = t.item_id
QUALIFY item_rank <= 3
ORDER BY t.month_start, item_rank, t.item_id;

CREATE INDEX idx_fact_event_benchmark ON fact_event (item_id);

EXPLAIN ANALYZE
WITH totals AS (
    SELECT d.month_start, f.item_id, SUM(f.quantity) AS units
    FROM fact_event AS f
    JOIN dim_date AS d ON d.date_day = f.event_date
    GROUP BY d.month_start, f.item_id
)
SELECT t.month_start, t.item_id, i.title, t.units,
       DENSE_RANK() OVER (PARTITION BY t.month_start ORDER BY t.units DESC) AS item_rank
FROM totals AS t
JOIN dim_item AS i ON i.item_id = t.item_id
QUALIFY item_rank <= 3
ORDER BY t.month_start, item_rank, t.item_id;
