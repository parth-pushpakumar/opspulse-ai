SELECT
    year,
    month,
    month_name,
    region,
    plant_type,
    ROUND(SUM(energy_generated_mwh), 2) AS total_energy_generated_mwh,
    ROUND(SUM(energy_consumed_mwh), 2) AS total_energy_consumed_mwh,
    ROUND(SUM(total_operating_cost_eur), 2) AS total_operating_cost_eur,
    ROUND(SUM(gross_revenue_eur), 2) AS total_gross_revenue_eur,
    ROUND(SUM(net_revenue_eur), 2) AS total_net_revenue_eur,
    ROUND(AVG(efficiency_percent), 2) AS avg_efficiency_percent,
    ROUND(AVG(cost_per_mwh), 2) AS avg_cost_per_mwh,
    ROUND(SUM(downtime_hours), 2) AS total_downtime_hours
FROM master_operations
GROUP BY
    year,
    month,
    month_name,
    region,
    plant_type
ORDER BY
    year,
    month,
    region,
    plant_type;