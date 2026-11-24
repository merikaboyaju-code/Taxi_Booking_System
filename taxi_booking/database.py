"""SQLite persistence for the taxi booking application."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Database:
    """Small SQLite data-access layer used by the application services."""

    def __init__(self, path: str | Path = "data/taxi_booking.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    full_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('customer', 'driver', 'administrator')),
                    password_salt BLOB NOT NULL,
                    password_hash BLOB NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL REFERENCES users(id),
                    driver_id INTEGER REFERENCES users(id),
                    pickup TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    pickup_at TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL CHECK (duration_minutes BETWEEN 1 AND 1440),
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'assigned', 'cancelled')),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_bookings_customer
                    ON bookings(customer_id, pickup_at);
                CREATE INDEX IF NOT EXISTS idx_bookings_driver_schedule
                    ON bookings(driver_id, status, pickup_at);
                """
            )

    def administrator_exists(self) -> bool:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT 1 FROM users WHERE role = 'administrator' LIMIT 1"
            ).fetchone()
            return row is not None

    def create_user(
        self,
        username: str,
        full_name: str,
        phone: str,
        role: str,
        password_salt: bytes,
        password_hash: bytes,
    ) -> int:
        try:
            with self.connection() as connection:
                connection.execute("BEGIN IMMEDIATE")
                return self._insert_user(
                    connection,
                    username,
                    full_name,
                    phone,
                    role,
                    password_salt,
                    password_hash,
                )
        except sqlite3.IntegrityError as error:
            if "users.username" in str(error):
                raise ValueError("That username is already in use.") from error
            raise

    def create_first_administrator(
        self,
        username: str,
        full_name: str,
        phone: str,
        password_salt: bytes,
        password_hash: bytes,
    ) -> int:
        try:
            with self.connection() as connection:
                connection.execute("BEGIN IMMEDIATE")
                exists = connection.execute(
                    "SELECT 1 FROM users WHERE role = 'administrator' LIMIT 1"
                ).fetchone()
                if exists:
                    raise ValueError("An administrator account has already been created.")
                return self._insert_user(
                    connection,
                    username,
                    full_name,
                    phone,
                    "administrator",
                    password_salt,
                    password_hash,
                )
        except sqlite3.IntegrityError as error:
            if "users.username" in str(error):
                raise ValueError("That username is already in use.") from error
            raise

    @staticmethod
    def _insert_user(
        connection: sqlite3.Connection,
        username: str,
        full_name: str,
        phone: str,
        role: str,
        password_salt: bytes,
        password_hash: bytes,
    ) -> int:
        cursor = connection.execute(
            """
            INSERT INTO users (username, full_name, phone, role, password_salt, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username, full_name, phone, role, password_salt, password_hash),
        )
        return int(cursor.lastrowid)

    def find_user(self, username: str, role: str) -> dict | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM users WHERE username = ? AND role = ?",
                (username, role),
            ).fetchone()
            return dict(row) if row else None

    def get_user(self, user_id: int) -> dict | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT id, username, full_name, phone, role FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            return dict(row) if row else None

    def list_drivers(self) -> list[dict]:
        with self.connection() as connection:
            rows = connection.execute(
                """
                SELECT id, username, full_name, phone
                FROM users
                WHERE role = 'driver'
                ORDER BY full_name COLLATE NOCASE
                """
            ).fetchall()
            return [dict(row) for row in rows]

    def create_booking(
        self,
        customer_id: int,
        pickup: str,
        destination: str,
        pickup_at: str,
        duration_minutes: int,
    ) -> int:
        with self.connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO bookings
                    (customer_id, pickup, destination, pickup_at, duration_minutes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (customer_id, pickup, destination, pickup_at, duration_minutes),
            )
            return int(cursor.lastrowid)

    def get_booking(self, booking_id: int) -> dict | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM bookings WHERE id = ?",
                (booking_id,),
            ).fetchone()
            return dict(row) if row else None

    def update_booking(
        self,
        booking_id: int,
        customer_id: int,
        pickup: str,
        destination: str,
        pickup_at: str,
        duration_minutes: int,
    ) -> None:
        with self.connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            booking = connection.execute(
                """
                SELECT driver_id, status FROM bookings
                WHERE id = ? AND customer_id = ?
                """,
                (booking_id, customer_id),
            ).fetchone()
            if booking is None:
                raise ValueError("This booking could not be found.")
            if booking["status"] == "cancelled":
                raise ValueError("Cancelled bookings cannot be updated.")
            if booking["driver_id"] is not None:
                self._ensure_driver_available(
                    connection,
                    int(booking["driver_id"]),
                    pickup_at,
                    duration_minutes,
                    exclude_booking_id=booking_id,
                )
            connection.execute(
                """
                UPDATE bookings
                SET pickup = ?, destination = ?, pickup_at = ?, duration_minutes = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND customer_id = ?
                """,
                (
                    pickup,
                    destination,
                    pickup_at,
                    duration_minutes,
                    booking_id,
                    customer_id,
                ),
            )

    def cancel_booking(self, booking_id: int, customer_id: int) -> None:
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE bookings
                SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND customer_id = ? AND status != 'cancelled'
                """,
                (booking_id, customer_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("This booking could not be found or is already cancelled.")

    def assign_driver(self, booking_id: int, driver_id: int) -> None:
        with self.connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            booking = connection.execute(
                "SELECT * FROM bookings WHERE id = ?",
                (booking_id,),
            ).fetchone()
            if booking is None:
                raise ValueError("This booking could not be found.")
            if booking["status"] == "cancelled":
                raise ValueError("A driver cannot be assigned to a cancelled booking.")

            driver = connection.execute(
                "SELECT id FROM users WHERE id = ? AND role = 'driver'",
                (driver_id,),
            ).fetchone()
            if driver is None:
                raise ValueError("Select a valid driver.")

            self._ensure_driver_available(
                connection,
                driver_id,
                booking["pickup_at"],
                int(booking["duration_minutes"]),
                exclude_booking_id=booking_id,
            )
            connection.execute(
                """
                UPDATE bookings
                SET driver_id = ?, status = 'assigned', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (driver_id, booking_id),
            )

    @staticmethod
    def _ensure_driver_available(
        connection: sqlite3.Connection,
        driver_id: int,
        pickup_at: str,
        duration_minutes: int,
        exclude_booking_id: int,
    ) -> None:
        conflict = connection.execute(
            """
            SELECT id
            FROM bookings
            WHERE driver_id = ?
              AND status = 'assigned'
              AND id != ?
              AND julianday(pickup_at) < julianday(?, '+' || ? || ' minutes')
              AND julianday(pickup_at) + duration_minutes / 1440.0 > julianday(?)
            LIMIT 1
            """,
            (driver_id, exclude_booking_id, pickup_at, duration_minutes, pickup_at),
        ).fetchone()
        if conflict:
            raise ValueError("This assignment overlaps another assigned trip for this driver.")

    def list_customer_bookings(self, customer_id: int) -> list[dict]:
        with self.connection() as connection:
            rows = connection.execute(
                """
                SELECT b.id, b.pickup, b.destination, b.pickup_at,
                       b.duration_minutes, b.status, d.full_name AS driver_name
                FROM bookings AS b
                LEFT JOIN users AS d ON d.id = b.driver_id
                WHERE b.customer_id = ?
                ORDER BY b.pickup_at DESC, b.id DESC
                """,
                (customer_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def list_driver_bookings(self, driver_id: int) -> list[dict]:
        with self.connection() as connection:
            rows = connection.execute(
                """
                SELECT b.id, b.pickup, b.destination, b.pickup_at,
                       b.duration_minutes, b.status, c.full_name AS customer_name,
                       c.phone AS customer_phone
                FROM bookings AS b
                JOIN users AS c ON c.id = b.customer_id
                WHERE b.driver_id = ? AND b.status = 'assigned'
                ORDER BY b.pickup_at, b.id
                """,
                (driver_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def list_all_bookings(self) -> list[dict]:
        with self.connection() as connection:
            rows = connection.execute(
                """
                SELECT b.id, b.pickup, b.destination, b.pickup_at,
                       b.duration_minutes, b.status,
                       c.full_name AS customer_name,
                       d.full_name AS driver_name
                FROM bookings AS b
                JOIN users AS c ON c.id = b.customer_id
                LEFT JOIN users AS d ON d.id = b.driver_id
                ORDER BY b.pickup_at DESC, b.id DESC
                """
            ).fetchall()
            return [dict(row) for row in rows]

