WITH plant_summary AS (
    SELECT
        plant_id,
        plant_name,
        region,
        plant_type,
        ROUND(AVG(efficiency_percent), 2) AS avg_efficiency_percent,
        ROUND(AVG(cost_per_mwh), 2) AS avg_cost_per_mwh,
        ROUND(SUM(downtime_hours), 2) AS total_downtime_hours,
        ROUND(SUM(net_revenue_eur), 2) AS total_net_revenue_eur
    FROM master_operations
    GROUP BY
        plant_id,
        plant_name,
        region,
        plant_type
)

SELECT
    *,
    CASE
        WHEN avg_efficiency_percent < 80
             OR avg_cost_per_mwh > 2.0
             OR total_downtime_hours > 100
        THEN 'High Risk'
        WHEN avg_efficiency_percent < 85
             OR avg_cost_per_mwh > 1.5
             OR total_downtime_hours > 60
        THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS risk_category
FROM plant_summary
ORDER BY
    risk_category,
    avg_cost_per_mwh DESC;