from datetime import datetime
from decimal import Decimal
from typing import Optional


class Station:
    def __init__(self, station_id: int = 0, station_name: str = "", city: str = "",
                 address: str = "", total_bays: int = 1):
        self._station_id = station_id
        self._station_name = station_name
        self._city = city
        self._address = address
        self._total_bays = total_bays

    @property
    def station_id(self) -> int: return self._station_id
    @station_id.setter
    def station_id(self, v: int): self._station_id = v

    @property
    def station_name(self) -> str: return self._station_name
    @station_name.setter
    def station_name(self, v: str): self._station_name = v

    @property
    def city(self) -> str: return self._city
    @city.setter
    def city(self, v: str): self._city = v

    @property
    def address(self) -> str: return self._address
    @address.setter
    def address(self, v: str): self._address = v

    @property
    def total_bays(self) -> int: return self._total_bays
    @total_bays.setter
    def total_bays(self, v: int): self._total_bays = v


class ConnectorType:
    def __init__(self, connector_type_id: int = 0, type_name: str = "",
                 max_power_kw: Decimal = Decimal("0.00")):
        self._connector_type_id = connector_type_id
        self._type_name = type_name
        self._max_power_kw = max_power_kw

    @property
    def connector_type_id(self) -> int: return self._connector_type_id
    @connector_type_id.setter
    def connector_type_id(self, v: int): self._connector_type_id = v

    @property
    def type_name(self) -> str: return self._type_name
    @type_name.setter
    def type_name(self, v: str): self._type_name = v

    @property
    def max_power_kw(self) -> Decimal: return self._max_power_kw
    @max_power_kw.setter
    def max_power_kw(self, v: Decimal): self._max_power_kw = v


class Charger:
    def __init__(self, charger_id: int = 0, station_id: int = 0, connector_type_id: int = 0,
                 charger_code: str = "", power_rating_kw: Decimal = Decimal("0.00"),
                 tariff_per_kwh: Decimal = Decimal("0.00"), status: str = "Available"):
        self._charger_id = charger_id
        self._station_id = station_id
        self._connector_type_id = connector_type_id
        self._charger_code = charger_code
        self._power_rating_kw = power_rating_kw
        self._tariff_per_kwh = tariff_per_kwh
        self._status = status

    @property
    def charger_id(self) -> int: return self._charger_id
    @charger_id.setter
    def charger_id(self, v: int): self._charger_id = v

    @property
    def station_id(self) -> int: return self._station_id
    @station_id.setter
    def station_id(self, v: int): self._station_id = v

    @property
    def connector_type_id(self) -> int: return self._connector_type_id
    @connector_type_id.setter
    def connector_type_id(self, v: int): self._connector_type_id = v

    @property
    def charger_code(self) -> str: return self._charger_code
    @charger_code.setter
    def charger_code(self, v: str): self._charger_code = v

    @property
    def power_rating_kw(self) -> Decimal: return self._power_rating_kw
    @power_rating_kw.setter
    def power_rating_kw(self, v: Decimal): self._power_rating_kw = v

    @property
    def tariff_per_kwh(self) -> Decimal: return self._tariff_per_kwh
    @tariff_per_kwh.setter
    def tariff_per_kwh(self, v: Decimal): self._tariff_per_kwh = v

    @property
    def status(self) -> str: return self._status
    @status.setter
    def status(self, v: str): self._status = v


class Driver:
    def __init__(self, driver_id: int = 0, full_name: str = "", email: str = "",
                 phone: str = "", wallet_balance: Decimal = Decimal("0.00")):
        self._driver_id = driver_id
        self._full_name = full_name
        self._email = email
        self._phone = phone
        self._wallet_balance = wallet_balance

    @property
    def driver_id(self) -> int: return self._driver_id
    @driver_id.setter
    def driver_id(self, v: int): self._driver_id = v

    @property
    def full_name(self) -> str: return self._full_name
    @full_name.setter
    def full_name(self, v: str): self._full_name = v

    @property
    def email(self) -> str: return self._email
    @email.setter
    def email(self, v: str): self._email = v

    @property
    def phone(self) -> str: return self._phone
    @phone.setter
    def phone(self, v: str): self._phone = v

    @property
    def wallet_balance(self) -> Decimal: return self._wallet_balance
    @wallet_balance.setter
    def wallet_balance(self, v: Decimal): self._wallet_balance = v


class Vehicle:
    def __init__(self, vehicle_id: int = 0, driver_id: int = 0, registration_number: str = "",
                 make: str = "", model: str = "", battery_capacity_kwh: Decimal = Decimal("0.00")):
        self._vehicle_id = vehicle_id
        self._driver_id = driver_id
        self._registration_number = registration_number
        self._make = make
        self._model = model
        self._battery_capacity_kwh = battery_capacity_kwh

    @property
    def vehicle_id(self) -> int: return self._vehicle_id
    @vehicle_id.setter
    def vehicle_id(self, v: int): self._vehicle_id = v

    @property
    def driver_id(self) -> int: return self._driver_id
    @driver_id.setter
    def driver_id(self, v: int): self._driver_id = v

    @property
    def registration_number(self) -> str: return self._registration_number
    @registration_number.setter
    def registration_number(self, v: str): self._registration_number = v

    @property
    def make(self) -> str: return self._make
    @make.setter
    def make(self, v: str): self._make = v

    @property
    def model(self) -> str: return self._model
    @model.setter
    def model(self, v: str): self._model = v

    @property
    def battery_capacity_kwh(self) -> Decimal: return self._battery_capacity_kwh
    @battery_capacity_kwh.setter
    def battery_capacity_kwh(self, v: Decimal): self._battery_capacity_kwh = v


class Reservation:
    def __init__(self, reservation_id: int = 0, driver_id: int = 0, vehicle_id: int = 0,
                 charger_id: int = 0, start_time: Optional[datetime] = None,
                 end_time: Optional[datetime] = None, status: str = "Requested"):
        self._reservation_id = reservation_id
        self._driver_id = driver_id
        self._vehicle_id = vehicle_id
        self._charger_id = charger_id
        self._start_time = start_time
        self._end_time = end_time
        self._status = status

    @property
    def reservation_id(self) -> int: return self._reservation_id
    @reservation_id.setter
    def reservation_id(self, v: int): self._reservation_id = v

    @property
    def driver_id(self) -> int: return self._driver_id
    @driver_id.setter
    def driver_id(self, v: int): self._driver_id = v

    @property
    def vehicle_id(self) -> int: return self._vehicle_id
    @vehicle_id.setter
    def vehicle_id(self, v: int): self._vehicle_id = v

    @property
    def charger_id(self) -> int: return self._charger_id
    @charger_id.setter
    def charger_id(self, v: int): self._charger_id = v

    @property
    def start_time(self) -> Optional[datetime]: return self._start_time
    @start_time.setter
    def start_time(self, v: Optional[datetime]): self._start_time = v

    @property
    def end_time(self) -> Optional[datetime]: return self._end_time
    @end_time.setter
    def end_time(self, v: Optional[datetime]): self._end_time = v

    @property
    def status(self) -> str: return self._status
    @status.setter
    def status(self, v: str): self._status = v


class ChargingSession:
    def __init__(self, session_id: int = 0, reservation_id: int = 0, charger_id: int = 0,
                 vehicle_id: int = 0, actual_start: Optional[datetime] = None,
                 actual_end: Optional[datetime] = None,
                 energy_delivered_kwh: Decimal = Decimal("0.00"),
                 session_status: str = "Active"):
        self._session_id = session_id
        self._reservation_id = reservation_id
        self._charger_id = charger_id
        self._vehicle_id = vehicle_id
        self._actual_start = actual_start
        self._actual_end = actual_end
        self._energy_delivered_kwh = energy_delivered_kwh
        self._session_status = session_status

    @property
    def session_id(self) -> int: return self._session_id
    @session_id.setter
    def session_id(self, v: int): self._session_id = v

    @property
    def reservation_id(self) -> int: return self._reservation_id
    @reservation_id.setter
    def reservation_id(self, v: int): self._reservation_id = v

    @property
    def charger_id(self) -> int: return self._charger_id
    @charger_id.setter
    def charger_id(self, v: int): self._charger_id = v

    @property
    def vehicle_id(self) -> int: return self._vehicle_id
    @vehicle_id.setter
    def vehicle_id(self, v: int): self._vehicle_id = v

    @property
    def actual_start(self) -> Optional[datetime]: return self._actual_start
    @actual_start.setter
    def actual_start(self, v: Optional[datetime]): self._actual_start = v

    @property
    def actual_end(self) -> Optional[datetime]: return self._actual_end
    @actual_end.setter
    def actual_end(self, v: Optional[datetime]): self._actual_end = v

    @property
    def energy_delivered_kwh(self) -> Decimal: return self._energy_delivered_kwh
    @energy_delivered_kwh.setter
    def energy_delivered_kwh(self, v: Decimal): self._energy_delivered_kwh = v

    @property
    def session_status(self) -> str: return self._session_status
    @session_status.setter
    def session_status(self, v: str): self._session_status = v


class Invoice:
    def __init__(self, invoice_id: int = 0, session_id: int = 0, driver_id: int = 0,
                 energy_kwh: Decimal = Decimal("0.00"), tariff_rate: Decimal = Decimal("0.00"),
                 total_amount: Decimal = Decimal("0.00"), payment_status: str = "Pending",
                 issued_at: Optional[datetime] = None):
        self._invoice_id = invoice_id
        self._session_id = session_id
        self._driver_id = driver_id
        self._energy_kwh = energy_kwh
        self._tariff_rate = tariff_rate
        self._total_amount = total_amount
        self._payment_status = payment_status
        self._issued_at = issued_at

    @property
    def invoice_id(self) -> int: return self._invoice_id
    @invoice_id.setter
    def invoice_id(self, v: int): self._invoice_id = v

    @property
    def session_id(self) -> int: return self._session_id
    @session_id.setter
    def session_id(self, v: int): self._session_id = v

    @property
    def driver_id(self) -> int: return self._driver_id
    @driver_id.setter
    def driver_id(self, v: int): self._driver_id = v

    @property
    def energy_kwh(self) -> Decimal: return self._energy_kwh
    @energy_kwh.setter
    def energy_kwh(self, v: Decimal): self._energy_kwh = v

    @property
    def tariff_rate(self) -> Decimal: return self._tariff_rate
    @tariff_rate.setter
    def tariff_rate(self, v: Decimal): self._tariff_rate = v

    @property
    def total_amount(self) -> Decimal: return self._total_amount
    @total_amount.setter
    def total_amount(self, v: Decimal): self._total_amount = v

    @property
    def payment_status(self) -> str: return self._payment_status
    @payment_status.setter
    def payment_status(self, v: str): self._payment_status = v

    @property
    def issued_at(self) -> Optional[datetime]: return self._issued_at
    @issued_at.setter
    def issued_at(self, v: Optional[datetime]): self._issued_at = v
