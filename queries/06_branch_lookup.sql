SELECT b.branch_name, COUNT(f.event_id) AS event_count
FROM dim_branch AS b
LEFT JOIN fact_event AS f ON f.event_branch_id = b.branch_id
WHERE b.branch_name = :branch_name
GROUP BY b.branch_id, b.branch_name;
