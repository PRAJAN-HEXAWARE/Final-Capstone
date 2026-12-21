from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Any
from entity.models import Station, Charger, Driver, Vehicle, Reservation, ChargingSession, Invoice


class IEVNetworkService(ABC):
    # FR1: Stations & Chargers
    @abstractmethod
    def add_station(self, station: Station) -> int: pass

    @abstractmethod
    def update_charger_status(self, charger_id: int, status: str) -> bool: pass

    @abstractmethod
    def add_charger(self, charger: Charger) -> int: pass

    @abstractmethod
    def search_stations(self, city: str) -> List[Station]: pass

    # FR2: Drivers & Vehicles
    @abstractmethod
    def register_driver(self, driver: Driver) -> int: pass

    @abstractmethod
    def register_vehicle(self, vehicle: Vehicle, connector_type_ids: List[int]) -> int: pass

    # FR3: Search chargers by city and connector type
    @abstractmethod
    def search_chargers(self, city: str, connector_type: str) -> List[Dict[str, Any]]: pass

    # FR4: Reservations
    @abstractmethod
    def create_reservation(self, reservation: Reservation) -> int: pass

    @abstractmethod
    def cancel_reservation(self, reservation_id: int) -> bool: pass

    # FR5: Charging sessions & Invoices
    @abstractmethod
    def start_session(self, reservation_id: int) -> int: pass

    @abstractmethod
    def end_session_and_bill(self, session_id: int, energy_kwh: Decimal) -> Invoice: pass

    # Reports R1 - R3
    @abstractmethod
    def report_station_utilization(self) -> List[Dict[str, Any]]: pass

    @abstractmethod
    def report_revenue_per_city(self) -> List[Dict[str, Any]]: pass

    @abstractmethod
    def report_driver_energy_ranking(self) -> List[Dict[str, Any]]: pass
