-- =====================================================================
-- Smart EV Charging Network Manager - Schema (T-SQL / SQL Server)
-- Normalised to Third Normal Form (3NF)
-- 9 Tables including 1 Mandatory Junction Table (vehicle_connector)
-- =====================================================================

IF DB_ID('SmartEVChargingDB') IS NULL
BEGIN
    CREATE DATABASE SmartEVChargingDB;
END
GO

USE SmartEVChargingDB;
GO

-- Drop in reverse dependency order for clean re-run
IF OBJECT_ID('dbo.vw_station_utilization', 'V') IS NOT NULL DROP VIEW dbo.vw_station_utilization;
IF OBJECT_ID('dbo.invoices', 'U') IS NOT NULL DROP TABLE dbo.invoices;
IF OBJECT_ID('dbo.charging_sessions', 'U') IS NOT NULL DROP TABLE dbo.charging_sessions;
IF OBJECT_ID('dbo.reservations', 'U') IS NOT NULL DROP TABLE dbo.reservations;
IF OBJECT_ID('dbo.vehicle_connector', 'U') IS NOT NULL DROP TABLE dbo.vehicle_connector;
IF OBJECT_ID('dbo.vehicles', 'U') IS NOT NULL DROP TABLE dbo.vehicles;
IF OBJECT_ID('dbo.drivers', 'U') IS NOT NULL DROP TABLE dbo.drivers;
IF OBJECT_ID('dbo.chargers', 'U') IS NOT NULL DROP TABLE dbo.chargers;
IF OBJECT_ID('dbo.connector_types', 'U') IS NOT NULL DROP TABLE dbo.connector_types;
IF OBJECT_ID('dbo.stations', 'U') IS NOT NULL DROP TABLE dbo.stations;
GO

-- 1. Stations
CREATE TABLE dbo.stations (
    station_id      INT IDENTITY(1,1) PRIMARY KEY,
    station_name    NVARCHAR(100) NOT NULL,
    city            NVARCHAR(60)  NOT NULL,
    address         NVARCHAR(200) NOT NULL,
    total_bays      INT           NOT NULL CHECK (total_bays > 0),
    created_at      DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);

-- 2. Connector Types (Master table)
CREATE TABLE dbo.connector_types (
    connector_type_id INT IDENTITY(1,1) PRIMARY KEY,
    type_name         NVARCHAR(40) NOT NULL UNIQUE,
    max_power_kw      DECIMAL(8,2) NOT NULL CHECK (max_power_kw > 0)
);

-- 3. Chargers (1-to-Many with Stations & Connector Types)
CREATE TABLE dbo.chargers (
    charger_id        INT IDENTITY(1,1) PRIMARY KEY,
    station_id        INT           NOT NULL,
    connector_type_id INT           NOT NULL,
    charger_code      NVARCHAR(30)  NOT NULL UNIQUE,
    power_rating_kw   DECIMAL(8,2)  NOT NULL CHECK (power_rating_kw > 0),
    tariff_per_kwh    DECIMAL(10,2) NOT NULL CHECK (tariff_per_kwh >= 0),
    status            NVARCHAR(20)  NOT NULL DEFAULT 'Available'
        CHECK (status IN ('Available', 'Occupied', 'Maintenance')),
    CONSTRAINT FK_chargers_station FOREIGN KEY (station_id) REFERENCES dbo.stations(station_id),
    CONSTRAINT FK_chargers_connector FOREIGN KEY (connector_type_id) REFERENCES dbo.connector_types(connector_type_id)
);

-- 4. Drivers
CREATE TABLE dbo.drivers (
    driver_id       INT IDENTITY(1,1) PRIMARY KEY,
    full_name       NVARCHAR(100) NOT NULL,
    email           NVARCHAR(120) NOT NULL UNIQUE,
    phone           NVARCHAR(20)  NOT NULL,
    wallet_balance  DECIMAL(12,2) NOT NULL DEFAULT 0.00 CHECK (wallet_balance >= 0),
    created_at      DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);

-- 5. Vehicles (1-to-Many with Drivers)
CREATE TABLE dbo.vehicles (
    vehicle_id          INT IDENTITY(1,1) PRIMARY KEY,
    driver_id           INT          NOT NULL,
    registration_number NVARCHAR(30) NOT NULL UNIQUE,
    make                NVARCHAR(50) NOT NULL,
    model               NVARCHAR(50) NOT NULL,
    battery_capacity_kwh DECIMAL(8,2) NOT NULL CHECK (battery_capacity_kwh > 0),
    CONSTRAINT FK_vehicles_driver FOREIGN KEY (driver_id) REFERENCES dbo.drivers(driver_id)
);

-- 6. Junction Table: Vehicle <-> Connector Type (Many-to-Many)
CREATE TABLE dbo.vehicle_connector (
    vehicle_id        INT NOT NULL,
    connector_type_id INT NOT NULL,
    PRIMARY KEY (vehicle_id, connector_type_id),
    CONSTRAINT FK_vc_vehicle FOREIGN KEY (vehicle_id) REFERENCES dbo.vehicles(vehicle_id) ON DELETE CASCADE,
    CONSTRAINT FK_vc_connector FOREIGN KEY (connector_type_id) REFERENCES dbo.connector_types(connector_type_id)
);

-- 7. Reservations (Lifecycle: Requested -> Confirmed -> Completed / Cancelled)
CREATE TABLE dbo.reservations (
    reservation_id  INT IDENTITY(1,1) PRIMARY KEY,
    driver_id       INT          NOT NULL,
    vehicle_id      INT          NOT NULL,
    charger_id      INT          NOT NULL,
    start_time      DATETIME2    NOT NULL,
    end_time        DATETIME2    NOT NULL,
    status          NVARCHAR(20) NOT NULL DEFAULT 'Requested'
        CHECK (status IN ('Requested', 'Confirmed', 'Completed', 'Cancelled')),
    created_at      DATETIME2    NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT CHK_res_time CHECK (end_time > start_time),
    CONSTRAINT FK_res_driver FOREIGN KEY (driver_id) REFERENCES dbo.drivers(driver_id),
    CONSTRAINT FK_res_vehicle FOREIGN KEY (vehicle_id) REFERENCES dbo.vehicles(vehicle_id),
    CONSTRAINT FK_res_charger FOREIGN KEY (charger_id) REFERENCES dbo.chargers(charger_id)
);

-- 8. Charging Sessions
CREATE TABLE dbo.charging_sessions (
    session_id          INT IDENTITY(1,1) PRIMARY KEY,
    reservation_id      INT           NOT NULL UNIQUE,
    charger_id          INT           NOT NULL,
    vehicle_id          INT           NOT NULL,
    actual_start        DATETIME2     NOT NULL,
    actual_end          DATETIME2     NULL,
    energy_delivered_kwh DECIMAL(10,2) NULL CHECK (energy_delivered_kwh >= 0),
    session_status      NVARCHAR(20)  NOT NULL DEFAULT 'Active'
        CHECK (session_status IN ('Active', 'Completed')),
    CONSTRAINT FK_sess_res FOREIGN KEY (reservation_id) REFERENCES dbo.reservations(reservation_id),
    CONSTRAINT FK_sess_charger FOREIGN KEY (charger_id) REFERENCES dbo.chargers(charger_id),
    CONSTRAINT FK_sess_vehicle FOREIGN KEY (vehicle_id) REFERENCES dbo.vehicles(vehicle_id)
);

-- 9. Invoices (Monetary values strictly DECIMAL)
CREATE TABLE dbo.invoices (
    invoice_id      INT IDENTITY(1,1) PRIMARY KEY,
    session_id      INT           NOT NULL UNIQUE,
    driver_id       INT           NOT NULL,
    energy_kwh      DECIMAL(10,2) NOT NULL CHECK (energy_kwh >= 0),
    tariff_rate     DECIMAL(10,2) NOT NULL CHECK (tariff_rate >= 0),
    total_amount    DECIMAL(12,2) NOT NULL CHECK (total_amount >= 0),
    payment_status  NVARCHAR(20)  NOT NULL DEFAULT 'Pending'
        CHECK (payment_status IN ('Pending', 'Paid', 'Failed')),
    issued_at       DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT FK_inv_session FOREIGN KEY (session_id) REFERENCES dbo.charging_sessions(session_id),
    CONSTRAINT FK_inv_driver FOREIGN KEY (driver_id) REFERENCES dbo.drivers(driver_id)
);
GO

-- Mandatory SQL View supporting Report R1 (Utilisation percentage per station)
CREATE VIEW dbo.vw_station_utilization AS
SELECT
    s.station_id,
    s.station_name,
    s.city,
    COUNT(DISTINCT c.charger_id) AS total_chargers,
    COUNT(DISTINCT CASE WHEN r.status IN ('Confirmed', 'Completed') THEN r.reservation_id END) AS used_reservations,
    CAST(
        CASE
            WHEN COUNT(DISTINCT c.charger_id) = 0 THEN 0
            ELSE (COUNT(DISTINCT CASE WHEN r.status IN ('Confirmed', 'Completed') THEN r.reservation_id END) * 100.0)
                 / (COUNT(DISTINCT c.charger_id) * 10.0) -- Normalized against 10 target slots per charger
        END
    AS DECIMAL(5,2)) AS utilization_pct
FROM dbo.stations s
LEFT JOIN dbo.chargers c ON s.station_id = c.station_id
LEFT JOIN dbo.reservations r ON c.charger_id = r.charger_id
GROUP BY s.station_id, s.station_name, s.city;
GO
