import unittest
from datetime import datetime
from decimal import Decimal
from unittest.mock import MagicMock

from dao.ev_network_service_impl import EVNetworkServiceImpl
from entity.models import Reservation
from exception.ev_exceptions import (
    EntityNotFoundException,
    ReservationOverlapException,
    IncompatibleConnectorException,
    ChargerUnderMaintenanceException,
    InsufficientBalanceException,
    InvalidInputException,
)
from main.main_module import read_decimal


class TestEVNetworkService(unittest.TestCase):
    def setUp(self):
        self.mock_conn = MagicMock()
        self.mock_cursor = MagicMock()
        self.mock_conn.cursor.return_value = self.mock_cursor
        self.mock_log = MagicMock()
        self.service = EVNetworkServiceImpl(conn=self.mock_conn, activity_log=self.mock_log)

    # TC01: BR1 overlap allowed vs rejected
    def test_br1_reservation_allowed_when_no_overlap(self):
        self.mock_cursor.fetchone.side_effect = [(1, "Available"), (1,), (0,), (101,)]
        res = Reservation(driver_id=1, vehicle_id=1, charger_id=1,
                          start_time=datetime(2026, 12, 22, 10, 0), end_time=datetime(2026, 12, 22, 11, 0))
        res_id = self.service.create_reservation(res)
        self.assertEqual(res_id, 101)

    def test_br1_reservation_rejected_when_overlapping(self):
        self.mock_cursor.fetchone.side_effect = [(1, "Available"), (1,), (1,)]
        res = Reservation(driver_id=1, vehicle_id=1, charger_id=1,
                          start_time=datetime(2026, 12, 20, 9, 30), end_time=datetime(2026, 12, 20, 10, 30))
        with self.assertRaises(ReservationOverlapException):
            self.service.create_reservation(res)

    # TC02: BR2 connector compatibility
    def test_br2_incompatible_connector_rejected(self):
        self.mock_cursor.fetchone.side_effect = [(4, "Available"), None]
        res = Reservation(driver_id=1, vehicle_id=1, charger_id=8,
                          start_time=datetime(2026, 12, 22, 10, 0), end_time=datetime(2026, 12, 22, 11, 0))
        with self.assertRaises(IncompatibleConnectorException):
            self.service.create_reservation(res)

    def test_br2_compatible_connector_allowed(self):
        self.mock_cursor.fetchone.side_effect = [(1, "Available"), (1,), (0,), (102,)]
        res = Reservation(driver_id=1, vehicle_id=1, charger_id=1,
                          start_time=datetime(2026, 12, 23, 10, 0), end_time=datetime(2026, 12, 23, 11, 0))
        self.assertEqual(self.service.create_reservation(res), 102)

    # TC03: BR3 charger under maintenance
    def test_br3_maintenance_charger_rejected(self):
        self.mock_cursor.fetchone.side_effect = [(2, "Maintenance")]
        res = Reservation(driver_id=1, vehicle_id=1, charger_id=4,
                          start_time=datetime(2026, 12, 22, 10, 0), end_time=datetime(2026, 12, 22, 11, 0))
        with self.assertRaises(ChargerUnderMaintenanceException):
            self.service.create_reservation(res)

    def test_br3_available_charger_allowed(self):
        self.mock_cursor.fetchone.side_effect = [(1, "Available"), (1,), (0,), (103,)]
        res = Reservation(driver_id=2, vehicle_id=2, charger_id=3,
                          start_time=datetime(2026, 12, 24, 10, 0), end_time=datetime(2026, 12, 24, 11, 0))
        self.assertEqual(self.service.create_reservation(res), 103)

    # TC04: BR4 wallet balance check
    def test_br4_sufficient_balance_succeeds(self):
        self.mock_cursor.fetchone.side_effect = [(1, 1, 1, Decimal("20.00"), Decimal("1000.00")), (501,)]
        inv = self.service.end_session_and_bill(1, Decimal("25.00"))
        self.assertEqual(inv.total_amount, Decimal("500.00"))
        self.assertEqual(inv.payment_status, "Paid")

    def test_br4_insufficient_balance_rejected(self):
        self.mock_cursor.fetchone.side_effect = [(1, 1, 3, Decimal("20.00"), Decimal("150.00"))]
        with self.assertRaises(InsufficientBalanceException):
            self.service.end_session_and_bill(1, Decimal("10.00"))

    # TC05: Core logic calculation with two sets of Decimal values
    def test_tc05_invoice_calculation_set_1(self):
        self.mock_cursor.fetchone.side_effect = [(2, 1, 1, Decimal("18.50"), Decimal("500.00")), (502,)]
        inv = self.service.end_session_and_bill(2, Decimal("12.40"))
        self.assertEqual(inv.total_amount, Decimal("229.40"))

    def test_tc05_invoice_calculation_set_2(self):
        self.mock_cursor.fetchone.side_effect = [(3, 2, 2, Decimal("22.00"), Decimal("1500.00")), (503,)]
        inv = self.service.end_session_and_bill(3, Decimal("45.25"))
        self.assertEqual(inv.total_amount, Decimal("995.50"))

    # TC06: Reports R1, R2, R3
    def test_tc06_report_r1_utilization(self):
        self.mock_cursor.description = [("station_id",), ("station_name",), ("utilization_pct",)]
        self.mock_cursor.fetchall.return_value = [(1, "Chennai Central Hub", Decimal("30.00"))]
        res = self.service.report_station_utilization()
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["station_name"], "Chennai Central Hub")

    def test_tc06_report_r2_revenue_per_city(self):
        self.mock_cursor.description = [("city",), ("total_invoices",), ("total_revenue",)]
        self.mock_cursor.fetchall.return_value = [("Chennai", 4, Decimal("1741.00"))]
        res = self.service.report_revenue_per_city()
        self.assertEqual(res[0]["city"], "Chennai")

    def test_tc06_report_r3_driver_ranking(self):
        self.mock_cursor.description = [("driver_id",), ("full_name",), ("total_energy_kwh",), ("energy_rank",)]
        self.mock_cursor.fetchall.return_value = [(4, "Sneha Reddy", Decimal("92.00"), 1)]
        res = self.service.report_driver_energy_ranking()
        self.assertEqual(res[0]["energy_rank"], 1)

    # TC07: Not-found exception
    def test_tc07_update_nonexistent_charger_raises_not_found(self):
        self.mock_cursor.rowcount = 0
        with self.assertRaises(EntityNotFoundException):
            self.service.update_charger_status(9999, "Maintenance")

    def test_tc07_cancel_nonexistent_reservation_raises_not_found(self):
        self.mock_cursor.rowcount = 0
        with self.assertRaises(EntityNotFoundException):
            self.service.cancel_reservation(9999)

    # TC08: Validation
    def test_tc08_invalid_decimal_input_rejected(self):
        with unittest.mock.patch("builtins.input", return_value="abc"):
            with self.assertRaises(InvalidInputException):
                read_decimal("Enter amount: ")


if __name__ == "__main__":
    unittest.main()
