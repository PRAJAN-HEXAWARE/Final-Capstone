-- =====================================================================
-- Smart EV Charging Network Manager - Report Queries (T-SQL)
-- =====================================================================
USE SmartEVChargingDB;
GO

-- R1: Utilisation percentage per station (uses the SQL View)
SELECT station_id, station_name, city, total_chargers, used_reservations, utilization_pct
FROM dbo.vw_station_utilization
ORDER BY utilization_pct DESC;

-- R2: Revenue per city
SELECT
    s.city,
    COUNT(i.invoice_id) AS total_invoices,
    CAST(COALESCE(SUM(i.total_amount), 0) AS DECIMAL(12,2)) AS total_revenue
FROM dbo.stations s
LEFT JOIN dbo.chargers c ON s.station_id = c.station_id
LEFT JOIN dbo.charging_sessions cs ON c.charger_id = cs.charger_id
LEFT JOIN dbo.invoices i ON cs.session_id = i.session_id AND i.payment_status = 'Paid'
GROUP BY s.city
ORDER BY total_revenue DESC;

-- R3: Drivers ranked by energy consumed
SELECT
    d.driver_id,
    d.full_name,
    CAST(COALESCE(SUM(cs.energy_delivered_kwh), 0) AS DECIMAL(10,2)) AS total_energy_kwh,
    RANK() OVER (ORDER BY COALESCE(SUM(cs.energy_delivered_kwh), 0) DESC) AS energy_rank
FROM dbo.drivers d
LEFT JOIN dbo.reservations r ON d.driver_id = r.driver_id
LEFT JOIN dbo.charging_sessions cs ON r.reservation_id = cs.reservation_id AND cs.session_status = 'Completed'
GROUP BY d.driver_id, d.full_name
ORDER BY total_energy_kwh DESC;
GO
