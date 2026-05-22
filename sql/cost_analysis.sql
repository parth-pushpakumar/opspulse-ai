SELECT
    m.region,
    m.plant_type,
    f.plant_id,
    f.cost_type,
    ROUND(SUM(f.total_cost_eur), 2) AS total_cost_eur,
    ROUND(AVG(f.total_cost_eur), 2) AS avg_daily_cost_eur,
    COUNT(*) AS number_of_records
FROM finance_cost_type f
LEFT JOIN master_operations m
    ON f.plant_id = m.plant_id
    AND f.date = m.date
GROUP BY
    m.region,
    m.plant_type,
    f.plant_id,
    f.cost_type
ORDER BY
    total_cost_eur DESC;