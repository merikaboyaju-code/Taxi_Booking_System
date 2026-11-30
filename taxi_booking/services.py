"""Application rules and validation for taxi bookings."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta

from taxi_booking.database import Database


ROLES = ("customer", "driver", "administrator")
PASSWORD_ITERATIONS = 260_000
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9 -]{3,23}[0-9]$")


# OOP: authentication rules are encapsulated in a service that uses Database by composition.
class AuthService:
    """Validate account data and authenticate users using the database layer."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def register_customer(
        self, username: str, full_name: str, phone: str, password: str
    ) -> int:
        self._validate_user_fields(username, full_name, phone, password)
        salt, password_hash = self._hash_password(password)
        return self.database.create_user(
            username.strip(),
            full_name.strip(),
            phone.strip(),
            "customer",
            salt,
            password_hash,
        )

    def register_administrator(
        self, username: str, full_name: str, phone: str, password: str
    ) -> int:
        self._validate_user_fields(username, full_name, phone, password)
        salt, password_hash = self._hash_password(password)
        return self.database.create_user(
            username.strip(),
            full_name.strip(),
            phone.strip(),
            "administrator",
            salt,
            password_hash,
        )

    def create_first_administrator(
        self, username: str, full_name: str, phone: str, password: str
    ) -> int:
        self._validate_user_fields(username, full_name, phone, password)
        salt, password_hash = self._hash_password(password)
        return self.database.create_first_administrator(
            username.strip(),
            full_name.strip(),
            phone.strip(),
            salt,
            password_hash,
        )

    def create_driver(
        self, username: str, full_name: str, phone: str, password: str
    ) -> int:
        self._validate_user_fields(username, full_name, phone, password)
        salt, password_hash = self._hash_password(password)
        return self.database.create_user(
            username.strip(),
            full_name.strip(),
            phone.strip(),
            "driver",
            salt,
            password_hash,
        )

    def login(self, username: str, password: str, role: str) -> dict:
        if role not in ROLES:
            raise ValueError("Choose a valid user role.")
        user = self.database.find_user(username.strip(), role)
        if not user or not self._password_matches(
            password, user["password_salt"], user["password_hash"]
        ):
            raise ValueError("The username, password, or role is incorrect.")
        return {
            "id": user["id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "phone": user["phone"],
            "role": user["role"],
        }

    @staticmethod
    def _validate_user_fields(
        username: str, full_name: str, phone: str, password: str
    ) -> None:
        if not USERNAME_PATTERN.fullmatch(username.strip()):
            raise ValueError(
                "Username must be 3–32 characters and use letters, numbers, dot, "
                "underscore, or hyphen."
            )
        if not 2 <= len(full_name.strip()) <= 80:
            raise ValueError("Enter a name between 2 and 80 characters.")
        if not 5 <= len(phone.strip()) <= 25:
            raise ValueError("Enter a phone number between 5 and 25 characters.")
        if not PHONE_PATTERN.fullmatch(phone.strip()):
            raise ValueError("Phone number may contain digits, spaces, hyphens, and a leading +.")
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")

    @staticmethod
    def _hash_password(password: str) -> tuple[bytes, bytes]:
        # A unique salt prevents matching passwords from producing matching hashes.
        salt = secrets.token_bytes(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS,
        )
        return salt, password_hash

    @staticmethod
    def _password_matches(password: str, salt: bytes, expected_hash: bytes) -> bool:
        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS,
        )
        # Constant-time comparison avoids leaking how much of the hash matched.
        return hmac.compare_digest(actual_hash, expected_hash)


# OOP: booking rules stay separate from both the UI and the persistence implementation.
class BookingService:
    """Apply booking rules before delegating persistence to Database."""

    def __init__(self, database: Database, now_provider=datetime.now) -> None:
        self.database = database
        # Injectable time keeps future-pickup validation deterministic in tests.
        self.now_provider = now_provider

    def create_booking(
        self,
        customer_id: int,
        pickup: str,
        destination: str,
        pickup_at: str,
        duration_minutes: str | int,
    ) -> int:
        clean_pickup, clean_destination, normalized_time, duration = self._validate_booking(
            pickup, destination, pickup_at, duration_minutes
        )
        return self.database.create_booking(
            customer_id,
            clean_pickup,
            clean_destination,
            normalized_time,
            duration,
        )

    def update_booking(
        self,
        booking_id: int,
        customer_id: int,
        pickup: str,
        destination: str,
        pickup_at: str,
        duration_minutes: str | int,
    ) -> None:
        clean_pickup, clean_destination, normalized_time, duration = self._validate_booking(
            pickup, destination, pickup_at, duration_minutes
        )
        self.database.update_booking(
            booking_id,
            customer_id,
            clean_pickup,
            clean_destination,
            normalized_time,
            duration,
        )

    def cancel_booking(self, booking_id: int, customer_id: int) -> None:
        self.database.cancel_booking(booking_id, customer_id)

    def assign_driver(self, booking_id: int, driver_id: int) -> None:
        self.database.assign_driver(booking_id, driver_id)

    def _validate_booking(
        self,
        pickup: str,
        destination: str,
        pickup_at: str,
        duration_minutes: str | int,
    ) -> tuple[str, str, str, int]:
        clean_pickup = pickup.strip()
        clean_destination = destination.strip()
        if not clean_pickup or not clean_destination:
            raise ValueError("Enter both a pickup location and a destination.")
        if len(clean_pickup) > 200 or len(clean_destination) > 200:
            raise ValueError("Locations must be 200 characters or fewer.")
        try:
            parsed_time = datetime.strptime(pickup_at.strip(), "%Y-%m-%d %H:%M")
        except ValueError as error:
            raise ValueError("Use the date and time format YYYY-MM-DD HH:MM.") from error
        if parsed_time <= self.now_provider():
            raise ValueError("Pickup time must be in the future.")
        try:
            duration = int(duration_minutes)
        except (TypeError, ValueError) as error:
            raise ValueError("Trip duration must be a whole number of minutes.") from error
        if not 1 <= duration <= 1440:
            raise ValueError("Trip duration must be between 1 and 1440 minutes.")
        # Store a normalized timestamp so database comparisons use one format.
        return (
            clean_pickup,
            clean_destination,
            parsed_time.strftime("%Y-%m-%d %H:%M"),
            duration,
        )

    def default_pickup_time(self) -> str:
        rounded_time = self.now_provider().replace(second=0, microsecond=0) + timedelta(hours=1)
        return rounded_time.strftime("%Y-%m-%d %H:%M")

