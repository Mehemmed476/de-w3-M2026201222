SELECT i.item_id, i.title, i.category
FROM dim_item AS i
WHERE NOT EXISTS (
    SELECT 1
    FROM fact_event AS f
    WHERE f.item_id = i.item_id
)
ORDER BY i.item_id;
