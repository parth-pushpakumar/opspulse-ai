SELECT
    plant_id,
    plant_name,
    region,
    plant_type,
    capacity_mw,
    ROUND(SUM(energy_generated_mwh), 2) AS total_energy_generated_mwh,
    ROUND(AVG(efficiency_percent), 2) AS avg_efficiency_percent,
    ROUND(AVG(utilization_percent), 2) AS avg_utilization_percent,
    ROUND(SUM(downtime_hours), 2) AS total_downtime_hours,
    ROUND(SUM(total_operating_cost_eur), 2) AS total_operating_cost_eur,
    ROUND(AVG(cost_per_mwh), 2) AS avg_cost_per_mwh,
    ROUND(SUM(net_revenue_eur), 2) AS total_net_revenue_eur
FROM master_operations
GROUP BY
    plant_id,
    plant_name,
    region,
    plant_type,
    capacity_mw
ORDER BY
    total_net_revenue_eur DESC;