import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from dao.ev_network_service_impl import EVNetworkServiceImpl
from entity.models import Station, Charger, Driver, Vehicle, Reservation
from exception.ev_exceptions import EVNetworkException, InvalidInputException


def read_non_empty(prompt: str) -> str:
    val = input(prompt).strip()
    if not val:
        raise InvalidInputException("Input cannot be empty.")
    return val


def read_int(prompt: str) -> int:
    try:
        return int(read_non_empty(prompt))
    except ValueError:
        raise InvalidInputException("Please enter a valid integer.")


def read_decimal(prompt: str) -> Decimal:
    try:
        val = Decimal(read_non_empty(prompt))
        if val < 0:
            raise InvalidInputException("Value cannot be negative.")
        return val
    except InvalidOperation:
        raise InvalidInputException("Please enter a valid decimal number.")


def read_datetime(prompt: str) -> datetime:
    try:
        return datetime.strptime(read_non_empty(prompt), "%Y-%m-%d %H:%M")
    except ValueError:
        raise InvalidInputException("Use format YYYY-MM-DD HH:MM.")


def export_invoice_csv(invoice, path="invoices_export.csv"):
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([invoice.invoice_id, invoice.session_id, invoice.driver_id,
                         str(invoice.energy_kwh), str(invoice.tariff_rate),
                         str(invoice.total_amount), invoice.payment_status])


def main():
    service = EVNetworkServiceImpl()

    while True:
        print("\n=== Smart EV Charging Network Manager ===")
        print("1.Add Station")
        print("2.Add Charger")
        print("3.Update Charger Status")
        print("4.Register Driver")
        print("5.Register Vehicle with Connectors")
        print("6.Search Chargers by City & Connector")
        print("7.Reserve a Charger")
        print("8.Cancel a Reservation")
        print("9.Start Charging Session")
        print("10.End Session & Generate Invoice")
        print("11.Report: Utilisation % per Station")
        print("12.Report: Revenue per City")
        print("13.Report: Drivers Ranked by Energy Consumed")
        print("0.Exit")

        choice = input("Select option: ").strip()
        try:
            if choice == "1":
                s = Station(station_name=read_non_empty("Name: "), city=read_non_empty("City: "),
                            address=read_non_empty("Address: "), total_bays=read_int("Total bays: "))
                print("Station created with ID:", service.add_station(s))
            elif choice == "2":
                c = Charger(station_id=read_int("Station ID: "), connector_type_id=read_int("Connector Type ID: "),
                            charger_code=read_non_empty("Charger code: "), power_rating_kw=read_decimal("Power kW: "),
                            tariff_per_kwh=read_decimal("Tariff/kWh: "), status="Available")
                print("Charger created with ID:", service.add_charger(c))
            elif choice == "3":
                cid = read_int("Charger ID: ")
                st = read_non_empty("New status (Available/Occupied/Maintenance): ")
                service.update_charger_status(cid, st)
                print("Status updated.")
            elif choice == "4":
                d = Driver(full_name=read_non_empty("Full name: "), email=read_non_empty("Email: "),
                           phone=read_non_empty("Phone: "), wallet_balance=read_decimal("Initial wallet balance: "))
                print("Driver registered with ID:", service.register_driver(d))
            elif choice == "5":
                v = Vehicle(driver_id=read_int("Driver ID: "), registration_number=read_non_empty("Reg No: "),
                            make=read_non_empty("Make: "), model=read_non_empty("Model: "),
                            battery_capacity_kwh=read_decimal("Battery kWh: "))
                conns = [int(x.strip()) for x in read_non_empty("Connector Type IDs (comma-separated): ").split(",")]
                print("Vehicle registered with ID:", service.register_vehicle(v, conns))
            elif choice == "6":
                rows = service.search_chargers(read_non_empty("City: "), read_non_empty("Connector Type: "))
                for r in rows:
                    print(r)
            elif choice == "7":
                res = Reservation(driver_id=read_int("Driver ID: "), vehicle_id=read_int("Vehicle ID: "),
                                  charger_id=read_int("Charger ID: "), start_time=read_datetime("Start (YYYY-MM-DD HH:MM): "),
                                  end_time=read_datetime("End (YYYY-MM-DD HH:MM): "))
                print("Reservation confirmed with ID:", service.create_reservation(res))
            elif choice == "8":
                service.cancel_reservation(read_int("Reservation ID: "))
                print("Reservation cancelled.")
            elif choice == "9":
                print("Session started with ID:", service.start_session(read_int("Reservation ID: ")))
            elif choice == "10":
                inv = service.end_session_and_bill(read_int("Session ID: "), read_decimal("Energy delivered kWh: "))
                print(f"Invoice #{inv.invoice_id} Paid! Amount: {inv.total_amount}")
                if input("Export invoice to CSV? (y/n): ").strip().lower() == "y":
                    export_invoice_csv(inv)
                    print("Exported to invoices_export.csv")
            elif choice == "11":
                for r in service.report_station_utilization(): print(r)
            elif choice == "12":
                for r in service.report_revenue_per_city(): print(r)
            elif choice == "13":
                for r in service.report_driver_energy_ranking(): print(r)
            
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Invalid option. Please choose 0-14.")
        except EVNetworkException as ex:
            print(f"[ERROR] {ex}")
        except Exception as ex:
            print(f"[UNEXPECTED ERROR] {ex}")


if __name__ == "__main__":
    main()
