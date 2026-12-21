class EVNetworkException(Exception):
    """Base exception for the Smart EV Charging Network Manager."""


class EntityNotFoundException(EVNetworkException):
    """Raised when a requested record is not found in the database."""


class ReservationOverlapException(EVNetworkException):
    """BR1: Two reservations on the same charger must not overlap."""


class IncompatibleConnectorException(EVNetworkException):
    """BR2: Vehicle does not support the charger's connector type."""


class ChargerUnderMaintenanceException(EVNetworkException):
    """BR3: A charger under maintenance cannot be reserved."""


class InsufficientBalanceException(EVNetworkException):
    """BR4: Wallet balance is lower than the invoice amount."""


class InvalidInputException(EVNetworkException):
    """Raised when user input fails validation rules."""
