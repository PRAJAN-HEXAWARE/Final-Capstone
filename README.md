# Smart EV Charging Network Manager

## Project Overview

Smart EV Charging Network Manager is a Python-based, console-driven charging network management application developed as an incremental capstone project.

The application connects to Microsoft SQL Server and supports persistent management of charging stations, chargers, drivers, vehicles, reservations, charging sessions, and invoices.

## Technology Stack

- Python 3.13
- Microsoft SQL Server (`.\SQLEXPRESS`)
- SQL Server Management Studio (SSMS)
- pyodbc
- ODBC Driver 17 for SQL Server
- Visual Studio Code
- Git and GitHub

## Main Features

- Station management
- Charger management
- Driver registration and wallet management
- Vehicle and connector-type management
- Reservation management
- Charging session management
- Automated invoice generation and optional CSV export
- Database-backed CRUD operations
- Input validation and business-rule checks (BR1–BR4)
- Custom exceptions
- Reporting functions (R1–R3)
- Atomic commit/rollback transactions
- Automated unit testing

## Database

Database name: `SmartEVChargingDB`

Tables:

1. stations
2. connector_types
3. chargers
4. drivers
5. vehicles
6. vehicle_connector
7. reservations
8. charging_sessions
9. invoices

The database includes the `vw_station_utilization` view and was initially populated with sample data across all master tables, 15 reservations, 10 charging sessions, and 10 paid invoices.

## Project Structure

- `entity/` — Domain model classes
- `dao/` — Service interfaces and implementations
- `exception/` — Custom exception classes
- `util/` — Database configuration and connection utilities
- `config/` — Database connection settings
- `sql/` — SQL scripts for schema, sample data, and reports
- `main/` — Application entry point and input validation
- `tests/` — Automated unit tests

## Sprint-Wise Plan

### Sprint 1 — Database and Domain Model
**Goal:** Establish the project structure, SQL Server schema, reporting queries, and encapsulated entity layer.
- Created the layered folder structure (`config/`, `sql/`, `entity/`, `dao/`, `exception/`, `util/`, `main/`, `tests/`).
- Designed 9 related tables including the `vehicle_connector` many-to-many junction table.
- Created `sql/01_schema.sql`, `sql/02_sample_data.sql`, and `sql/03_reports.sql` (including the `vw_station_utilization` view).
- Built 8 pure entity classes in `entity/models.py` using `_`-prefixed attributes and `@property` getters/setters.
- Milestone tag: `sprint-1`

### Sprint 2 — Data Access and Business Logic
**Goal:** Connect Python to SQL Server, enforce business rules with custom exceptions, and implement parameterised CRUD and billing transactions.
- Configured `config/db.properties`, `util/db_property_util.py`, and `util/db_conn_util.py` for SQL Server connectivity (`.\SQLEXPRESS`, `ODBC Driver 17`).
- Defined the abstract service contract `IEVNetworkService(ABC)` in `dao/ev_network_service.py`.
- Created the custom exception hierarchy in `exception/ev_exceptions.py` (base exception plus 6 specific exceptions).
- Implemented `EVNetworkServiceImpl` with parameterised SQL queries, `decimal.Decimal` precision, atomic commit/rollback transactions, and business rules BR1–BR4.
- Removed unused MongoDB dependencies so the project runs exclusively on Microsoft SQL Server.
- Milestone tag: `sprint-2`

### Sprint 3 — Application, Testing and Delivery
**Goal:** Build the console menu, verify all requirements with unit tests, finalize documentation, and deliver the project.
- Built the loop-driven console menu in `main/main_module.py` covering FR1–FR5, R1–R3, optional CSV invoice export, and Exit.
- Added strict input validation helpers (`read_non_empty`, `read_int`, `read_decimal`, `read_datetime`) and friendly exception handling.
- Added 16 automated unit tests in `tests/test_ev_network.py` covering TC01–TC08.
- Finalized `README.md`, GitHub repository upload, and project review presentation.
- Milestone tag: `sprint-3`

## Running the Application

Install the required Python package:
python -m pip install pyodbc

Run `sql/01_schema.sql` and `sql/02_sample_data.sql` in SSMS to initialize the database.

Configure `config/db.properties` with the local SQL Server instance and database name.

Start the application:
python -m main.main_module

## Testing

Run the unit test suite:
python -m unittest discover -s tests -v

## Known Limitations

- MongoDB activity logging was omitted in this deployment to run exclusively on Microsoft SQL Server.
- The application does not yet provide an authenticated role-based login separating Driver and Station Operator workflows.
- Station utilization percentage is normalized against a fixed baseline of 10 reservation slots per charger.
- Report and search methods return dictionaries rather than domain entity objects.

## Conclusion

Smart EV Charging Network Manager demonstrates object-oriented Python development, SQL Server integration, CRUD operations, atomic transactions, validation, exception handling, and automated testing in a modular EV charging management application.
