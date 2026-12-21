from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Any, Optional
from dao.ev_network_service import IEVNetworkService
from entity.models import Station, Charger, Driver, Vehicle, Reservation, Invoice
from exception.ev_exceptions import (
    EntityNotFoundException,
    ReservationOverlapException,
    IncompatibleConnectorException,
    ChargerUnderMaintenanceException,
    InsufficientBalanceException,
)
from util.db_conn_util import DBConnUtil


class EVNetworkServiceImpl(IEVNetworkService):
    """SQL Server + MongoDB implementation of IEVNetworkService."""

    def __init__(self, conn=None, activity_log=None):
        self._conn = conn if conn is not None else DBConnUtil.get_connection()
        self._log = activity_log

    def _safe_log(self, operation: str, record_id: Any, actor: str, details: Dict[str, Any]):
        if self._log is not None:
            self._log.log_operation(operation, record_id, actor, details)

    # FR1
    def add_station(self, station: Station) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO dbo.stations (station_name, city, address, total_bays)
                   OUTPUT INSERTED.station_id VALUES (?, ?, ?, ?)""",
                (station.station_name, station.city, station.address, station.total_bays),
            )
            station_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._safe_log("ADD_STATION", station_id, "Operator", {"city": station.city})
            return station_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def add_charger(self, charger: Charger) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO dbo.chargers (station_id, connector_type_id, charger_code,
                   power_rating_kw, tariff_per_kwh, status)
                   OUTPUT INSERTED.charger_id VALUES (?, ?, ?, ?, ?, ?)""",
                (charger.station_id, charger.connector_type_id, charger.charger_code,
                 charger.power_rating_kw, charger.tariff_per_kwh, charger.status),
            )
            charger_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._safe_log("ADD_CHARGER", charger_id, "Operator", {"code": charger.charger_code})
            return charger_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def update_charger_status(self, charger_id: int, status: str) -> bool:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "UPDATE dbo.chargers SET status = ? WHERE charger_id = ?",
                (status, charger_id),
            )
            if cursor.rowcount == 0:
                raise EntityNotFoundException(f"Charger ID {charger_id} not found.")
            self._conn.commit()
            self._safe_log("UPDATE_CHARGER_STATUS", charger_id, "Operator", {"status": status})
            return True
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def search_stations(self, city: str) -> List[Station]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT station_id, station_name, city, address, total_bays FROM dbo.stations WHERE city = ?",
                (city,),
            )
            rows = cursor.fetchall()
            return [Station(r[0], r[1], r[2], r[3], r[4]) for r in rows]
        finally:
            cursor.close()

    # FR2
    def register_driver(self, driver: Driver) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO dbo.drivers (full_name, email, phone, wallet_balance)
                   OUTPUT INSERTED.driver_id VALUES (?, ?, ?, ?)""",
                (driver.full_name, driver.email, driver.phone, driver.wallet_balance),
            )
            driver_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._safe_log("REGISTER_DRIVER", driver_id, driver.email, {"name": driver.full_name})
            return driver_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def register_vehicle(self, vehicle: Vehicle, connector_type_ids: List[int]) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO dbo.vehicles (driver_id, registration_number, make, model, battery_capacity_kwh)
                   OUTPUT INSERTED.vehicle_id VALUES (?, ?, ?, ?, ?)""",
                (vehicle.driver_id, vehicle.registration_number, vehicle.make,
                 vehicle.model, vehicle.battery_capacity_kwh),
            )
            vehicle_id = int(cursor.fetchone()[0])
            for c_id in connector_type_ids:
                cursor.execute(
                    "INSERT INTO dbo.vehicle_connector (vehicle_id, connector_type_id) VALUES (?, ?)",
                    (vehicle_id, c_id),
                )
            self._conn.commit()
            self._safe_log("REGISTER_VEHICLE", vehicle_id, f"driver:{vehicle.driver_id}",
                           {"reg": vehicle.registration_number, "connectors": connector_type_ids})
            return vehicle_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    # FR3
    def search_chargers(self, city: str, connector_type: str) -> List[Dict[str, Any]]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """SELECT c.charger_id, c.charger_code, s.station_name, s.city,
                          ct.type_name, c.power_rating_kw, c.tariff_per_kwh, c.status
                   FROM dbo.chargers c
                   JOIN dbo.stations s ON c.station_id = s.station_id
                   JOIN dbo.connector_types ct ON c.connector_type_id = ct.connector_type_id
                   WHERE s.city = ? AND ct.type_name = ?""",
                (city, connector_type),
            )
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, r)) for r in cursor.fetchall()]
        finally:
            cursor.close()

    # FR4 (Enforces BR1, BR2, BR3)
    def create_reservation(self, reservation: Reservation) -> int:
        cursor = self._conn.cursor()
        try:
            # Check charger exists & status (BR3)
            cursor.execute(
                "SELECT connector_type_id, status FROM dbo.chargers WHERE charger_id = ?",
                (reservation.charger_id,),
            )
            charger_row = cursor.fetchone()
            if not charger_row:
                raise EntityNotFoundException(f"Charger ID {reservation.charger_id} not found.")
            charger_connector_id, charger_status = charger_row[0], charger_row[1]
            if charger_status == "Maintenance":
                raise ChargerUnderMaintenanceException(
                    f"BR3 Violation: Charger {reservation.charger_id} is under maintenance."
                )

            # Check vehicle connector compatibility (BR2)
            cursor.execute(
                "SELECT 1 FROM dbo.vehicle_connector WHERE vehicle_id = ? AND connector_type_id = ?",
                (reservation.vehicle_id, charger_connector_id),
            )
            if not cursor.fetchone():
                raise IncompatibleConnectorException(
                    f"BR2 Violation: Vehicle {reservation.vehicle_id} is incompatible with charger {reservation.charger_id}."
                )

            # Check overlapping reservations (BR1)
            cursor.execute(
                """SELECT COUNT(1) FROM dbo.reservations
                   WHERE charger_id = ?
                     AND status IN ('Requested', 'Confirmed')
                     AND start_time < ? AND end_time > ?""",
                (reservation.charger_id, reservation.end_time, reservation.start_time),
            )
            if cursor.fetchone()[0] > 0:
                raise ReservationOverlapException(
                    f"BR1 Violation: Charger {reservation.charger_id} already has an overlapping reservation."
                )

            cursor.execute(
                """INSERT INTO dbo.reservations (driver_id, vehicle_id, charger_id, start_time, end_time, status)
                   OUTPUT INSERTED.reservation_id VALUES (?, ?, ?, ?, ?, 'Confirmed')""",
                (reservation.driver_id, reservation.vehicle_id, reservation.charger_id,
                 reservation.start_time, reservation.end_time),
            )
            res_id = int(cursor.fetchone()[0])
            self._conn.commit()
            self._safe_log("CREATE_RESERVATION", res_id, f"driver:{reservation.driver_id}",
                           {"charger_id": reservation.charger_id})
            return res_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def cancel_reservation(self, reservation_id: int) -> bool:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "UPDATE dbo.reservations SET status = 'Cancelled' WHERE reservation_id = ?",
                (reservation_id,),
            )
            if cursor.rowcount == 0:
                raise EntityNotFoundException(f"Reservation ID {reservation_id} not found.")
            self._conn.commit()
            self._safe_log("CANCEL_RESERVATION", reservation_id, "Driver", {})
            return True
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    # FR5 (Enforces BR4 & multi-table atomic transaction)
    def start_session(self, reservation_id: int) -> int:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                "SELECT charger_id, vehicle_id, status FROM dbo.reservations WHERE reservation_id = ?",
                (reservation_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise EntityNotFoundException(f"Reservation ID {reservation_id} not found.")
            charger_id, vehicle_id = row[0], row[1]

            cursor.execute(
                """INSERT INTO dbo.charging_sessions (reservation_id, charger_id, vehicle_id, actual_start, session_status)
                   OUTPUT INSERTED.session_id VALUES (?, ?, ?, SYSDATETIME(), 'Active')""",
                (reservation_id, charger_id, vehicle_id),
            )
            session_id = int(cursor.fetchone()[0])
            cursor.execute("UPDATE dbo.chargers SET status = 'Occupied' WHERE charger_id = ?", (charger_id,))
            self._conn.commit()
            self._safe_log("START_SESSION", session_id, "System", {"reservation_id": reservation_id})
            return session_id
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    def end_session_and_bill(self, session_id: int, energy_kwh: Decimal) -> Invoice:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """SELECT cs.reservation_id, cs.charger_id, r.driver_id, c.tariff_per_kwh, d.wallet_balance
                   FROM dbo.charging_sessions cs
                   JOIN dbo.reservations r ON cs.reservation_id = r.reservation_id
                   JOIN dbo.chargers c ON cs.charger_id = c.charger_id
                   JOIN dbo.drivers d ON r.driver_id = d.driver_id
                   WHERE cs.session_id = ?""",
                (session_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise EntityNotFoundException(f"Session ID {session_id} not found.")

            res_id, charger_id, driver_id = row[0], row[1], row[2]
            tariff = Decimal(str(row[3]))
            balance = Decimal(str(row[4]))
            total_amount = (energy_kwh * tariff).quantize(Decimal("0.01"))

            # BR4: Wallet balance check
            if balance < total_amount:
                raise InsufficientBalanceException(
                    f"BR4 Violation: Wallet balance {balance} is less than invoice amount {total_amount}."
                )

            # Atomic multi-table updates
            cursor.execute(
                """UPDATE dbo.charging_sessions
                   SET actual_end = SYSDATETIME(), energy_delivered_kwh = ?, session_status = 'Completed'
                   WHERE session_id = ?""",
                (energy_kwh, session_id),
            )
            cursor.execute("UPDATE dbo.reservations SET status = 'Completed' WHERE reservation_id = ?", (res_id,))
            cursor.execute("UPDATE dbo.chargers SET status = 'Available' WHERE charger_id = ?", (charger_id,))
            cursor.execute(
                "UPDATE dbo.drivers SET wallet_balance = wallet_balance - ? WHERE driver_id = ?",
                (total_amount, driver_id),
            )
            cursor.execute(
                """INSERT INTO dbo.invoices (session_id, driver_id, energy_kwh, tariff_rate, total_amount, payment_status)
                   OUTPUT INSERTED.invoice_id VALUES (?, ?, ?, ?, ?, 'Paid')""",
                (session_id, driver_id, energy_kwh, tariff, total_amount),
            )
            invoice_id = int(cursor.fetchone()[0])
            self._conn.commit()

            self._safe_log("END_SESSION_BILL", invoice_id, f"driver:{driver_id}",
                           {"session_id": session_id, "amount": str(total_amount)})
            return Invoice(invoice_id, session_id, driver_id, energy_kwh, tariff, total_amount, "Paid")
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cursor.close()

    # Reports R1 - R3
    def report_station_utilization(self) -> List[Dict[str, Any]]:
        cursor = self._conn.cursor()
        try:
            cursor.execute("SELECT * FROM dbo.vw_station_utilization ORDER BY utilization_pct DESC")
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, r)) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def report_revenue_per_city(self) -> List[Dict[str, Any]]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """SELECT s.city, COUNT(i.invoice_id) AS total_invoices,
                          CAST(COALESCE(SUM(i.total_amount), 0) AS DECIMAL(12,2)) AS total_revenue
                   FROM dbo.stations s
                   LEFT JOIN dbo.chargers c ON s.station_id = c.station_id
                   LEFT JOIN dbo.charging_sessions cs ON c.charger_id = cs.charger_id
                   LEFT JOIN dbo.invoices i ON cs.session_id = i.session_id AND i.payment_status = 'Paid'
                   GROUP BY s.city ORDER BY total_revenue DESC"""
            )
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, r)) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def report_driver_energy_ranking(self) -> List[Dict[str, Any]]:
        cursor = self._conn.cursor()
        try:
            cursor.execute(
                """SELECT d.driver_id, d.full_name,
                          CAST(COALESCE(SUM(cs.energy_delivered_kwh), 0) AS DECIMAL(10,2)) AS total_energy_kwh,
                          RANK() OVER (ORDER BY COALESCE(SUM(cs.energy_delivered_kwh), 0) DESC) AS energy_rank
                   FROM dbo.drivers d
                   LEFT JOIN dbo.reservations r ON d.driver_id = r.driver_id
                   LEFT JOIN dbo.charging_sessions cs ON r.reservation_id = cs.reservation_id AND cs.session_status = 'Completed'
                   GROUP BY d.driver_id, d.full_name ORDER BY total_energy_kwh DESC"""
            )
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, r)) for r in cursor.fetchall()]
        finally:
            cursor.close()
