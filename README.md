# Smart EV Charging Network Manager (Python 3.13 + SQL Server + MongoDB)

## 1. Overview
Complete layered, database-backed console application fulfilling all functional requirements (FR1–FR5), business rules (BR1–BR4), reports (R1–R3), MongoDB activity log, SQL view, atomic transactions, and 16 unit tests.

## 2. Project Structure
- `sql/01_schema.sql` — 9 normalised (3NF) T-SQL tables + `vw_station_utilization` view
- `sql/02_sample_data.sql` — 5+ master rows, 15 reservations, 10 sessions & invoices
- `sql/03_reports.sql` — Reports R1, R2, R3
- `config/db.properties` — SQL Server & MongoDB connection settings (no hard-coded credentials)
- `entity/` — Entity classes using `_attr` and `@property`
- `exception/` — Base + 6 custom exceptions
- `util/` — Property reader, SQL Server connection, MongoDB connection
- `dao/` — `IEVNetworkService` (ABC), `EVNetworkServiceImpl`, `ActivityLogDAO`
- `main/` — Menu-driven `main_module.py`
- `tests/` — 16 `unittest` cases covering TC01–TC08

## 3. Setup & Run
1. Install dependencies: `pip install -r requirements.txt`
2. Run `sql/01_schema.sql`, `sql/02_sample_data.sql` in SQL Server Management Studio (SSMS).
3. Update `config/db.properties` with your SQL Server & MongoDB credentials.
4. Run the application: `python -m main.main_module`
5. Run unit tests: `python -m unittest discover -s tests -v`
