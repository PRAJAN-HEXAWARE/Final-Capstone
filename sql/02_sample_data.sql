-- =====================================================================
-- Smart EV Charging Network Manager - Sample Data (T-SQL)
-- At least 5 rows per master table, 15+ rows in reservations (transaction)
-- =====================================================================
USE SmartEVChargingDB;
GO

-- 1. Stations (5 rows)
INSERT INTO dbo.stations (station_name, city, address, total_bays) VALUES
('Chennai Central Hub', 'Chennai', '100 Anna Salai, Chennai', 6),
('OMR Tech Park Station', 'Chennai', '45 Rajiv Gandhi Salai, Sholinganallur', 8),
('Indiranagar Green Charge', 'Bengaluru', '12th Main Rd, Indiranagar', 5),
('Bandra West EV Point', 'Mumbai', 'Linking Road, Bandra West', 6),
('Hitech City FastCharge', 'Hyderabad', 'Cyber Towers Rd, Madhapur', 7);

-- 2. Connector Types (5 rows)
INSERT INTO dbo.connector_types (type_name, max_power_kw) VALUES
('CCS2', 150.00),
('CHAdeMO', 50.00),
('Type 2 AC', 22.00),
('GB/T', 60.00),
('Bharat AC-001', 3.30);

-- 3. Chargers (8 rows, including 1 under Maintenance for BR3 testing)
INSERT INTO dbo.chargers (station_id, connector_type_id, charger_code, power_rating_kw, tariff_per_kwh, status) VALUES
(1, 1, 'CHN-C01', 120.00, 18.00, 'Available'),
(1, 3, 'CHN-C02',  22.00, 12.00, 'Available'),
(2, 1, 'OMR-C01', 150.00, 20.00, 'Available'),
(2, 2, 'OMR-C02',  50.00, 16.00, 'Maintenance'),
(3, 1, 'BLR-C01', 120.00, 19.00, 'Available'),
(3, 3, 'BLR-C02',  22.00, 13.00, 'Available'),
(4, 1, 'MUM-C01', 150.00, 22.00, 'Available'),
(5, 4, 'HYD-C01',  60.00, 15.00, 'Available');

-- 4. Drivers (5 rows)
INSERT INTO dbo.drivers (full_name, email, phone, wallet_balance) VALUES
('Arjun Karthik',   'arjun@evmail.com',   '9840011101', 2500.00),
('Priya Sharma',    'priya@evmail.com',   '9840011102', 1800.00),
('Rohan Deshmukh',  'rohan@evmail.com',   '9840011103',  150.00),
('Sneha Reddy',     'sneha@evmail.com',   '9840011104', 3200.00),
('Vikram Nair',     'vikram@evmail.com',  '9840011105',  900.00);

-- 5. Vehicles (5 rows)
INSERT INTO dbo.vehicles (driver_id, registration_number, make, model, battery_capacity_kwh) VALUES
(1, 'TN01EV1001', 'Tata',    'Nexon EV Max', 40.50),
(2, 'TN09EV2002', 'MG',      'ZS EV',        50.30),
(3, 'KA03EV3003', 'Hyundai', 'Ioniq 5',      72.60),
(4, 'MH02EV4004', 'Kia',     'EV6',          77.40),
(5, 'TS07EV5005', 'BYD',     'Atto 3',       60.48);

-- 6. Vehicle <-> Connector compatibility (Many-to-Many)
INSERT INTO dbo.vehicle_connector (vehicle_id, connector_type_id) VALUES
(1, 1), (1, 3),         -- Nexon EV: CCS2, Type 2 AC
(2, 1), (2, 3),         -- ZS EV: CCS2, Type 2 AC
(3, 1), (3, 2),         -- Ioniq 5: CCS2, CHAdeMO
(4, 1), (4, 3),         -- Kia EV6: CCS2, Type 2 AC
(5, 1), (5, 4);         -- BYD Atto 3: CCS2, GB/T

-- 7. Reservations (15 rows - meets minimum transaction table requirement)
INSERT INTO dbo.reservations (driver_id, vehicle_id, charger_id, start_time, end_time, status) VALUES
(1, 1, 1, '2026-12-10 09:00', '2026-12-10 10:00', 'Completed'),
(1, 1, 2, '2026-12-11 10:00', '2026-12-11 11:30', 'Completed'),
(2, 2, 1, '2026-12-11 12:00', '2026-12-11 13:00', 'Completed'),
(2, 2, 3, '2026-12-12 08:00', '2026-12-12 09:00', 'Completed'),
(3, 3, 5, '2026-12-12 10:00', '2026-12-12 11:00', 'Completed'),
(4, 4, 7, '2026-12-12 14:00', '2026-12-12 15:00', 'Completed'),
(5, 5, 8, '2026-12-13 09:00', '2026-12-13 10:00', 'Completed'),
(1, 1, 3, '2026-12-14 10:00', '2026-12-14 11:00', 'Completed'),
(2, 2, 6, '2026-12-14 15:00', '2026-12-14 16:00', 'Completed'),
(4, 4, 5, '2026-12-15 11:00', '2026-12-15 12:00', 'Completed'),
(5, 5, 1, '2026-12-16 09:00', '2026-12-16 10:00', 'Cancelled'),
(1, 1, 1, '2026-12-20 09:00', '2026-12-20 10:00', 'Confirmed'),
(2, 2, 3, '2026-12-20 11:00', '2026-12-20 12:00', 'Confirmed'),
(4, 4, 7, '2026-12-20 14:00', '2026-12-20 15:00', 'Confirmed'),
(5, 5, 8, '2026-12-21 09:00', '2026-12-21 10:00', 'Requested');

-- 8. Charging Sessions (10 completed sessions)
INSERT INTO dbo.charging_sessions (reservation_id, charger_id, vehicle_id, actual_start, actual_end, energy_delivered_kwh, session_status) VALUES
(1,  1, 1, '2026-12-10 09:02', '2026-12-10 09:58', 32.50, 'Completed'),
(2,  2, 1, '2026-12-11 10:05', '2026-12-11 11:25', 18.00, 'Completed'),
(3,  1, 2, '2026-12-11 12:00', '2026-12-11 12:55', 38.00, 'Completed'),
(4,  3, 2, '2026-12-12 08:05', '2026-12-12 08:50', 25.00, 'Completed'),
(5,  5, 3, '2026-12-12 10:00', '2026-12-12 10:55', 45.00, 'Completed'),
(6,  7, 4, '2026-12-12 14:00', '2026-12-12 14:55', 52.00, 'Completed'),
(7,  8, 5, '2026-12-13 09:05', '2026-12-13 09:55', 30.00, 'Completed'),
(8,  3, 1, '2026-12-14 10:00', '2026-12-14 10:45', 22.00, 'Completed'),
(9,  6, 2, '2026-12-14 15:00', '2026-12-14 15:50', 14.50, 'Completed'),
(10, 5, 4, '2026-12-15 11:00', '2026-12-15 11:50', 40.00, 'Completed');

-- 9. Invoices (10 paid invoices)
INSERT INTO dbo.invoices (session_id, driver_id, energy_kwh, tariff_rate, total_amount, payment_status) VALUES
(1,  1, 32.50, 18.00,  585.00, 'Paid'),
(2,  1, 18.00, 12.00,  216.00, 'Paid'),
(3,  2, 38.00, 18.00,  684.00, 'Paid'),
(4,  2, 25.00, 20.00,  500.00, 'Paid'),
(5,  3, 45.00, 19.00,  855.00, 'Paid'),
(6,  4, 52.00, 22.00, 1144.00, 'Paid'),
(7,  5, 30.00, 15.00,  450.00, 'Paid'),
(8,  1, 22.00, 20.00,  440.00, 'Paid'),
(9,  2, 14.50, 13.00,  188.50, 'Paid'),
(10, 4, 40.00, 19.00,  760.00, 'Paid');
GO
