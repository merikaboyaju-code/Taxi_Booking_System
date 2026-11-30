"""Persistence layer for the taxi booking application."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError:
    mysql = None
    MySQLError = sqlite3.Error

DatabaseError = MySQLError


class Database:
    """MySQL data-access layer, with SQLite kept only for existing test compatibility."""

    def __init__(
        self,
        path: str | Path | None = None,
        *,
        host: str | None = None,
        port: int | None = None,
        database: str | None = None,
        user: str | None = None,
        password: str | None = None,
    ) -> None:
        self.path = Path(path) if path is not None else None
        self._mysql = path is None

        if not self._mysql:
            if self.path is None:
                raise ValueError("A SQLite test path is required.")
            self.path.parent.mkdir(parents=True, exist_ok=True)
        else:
            if mysql is None:
                raise RuntimeError(
                    "MySQL support is unavailable. Install dependencies with "
                    "'py -m pip install -r requirements.txt'."
                )
            self.host = host or os.getenv("MYSQL_HOST", "localhost")
            self.port = port or int(os.getenv("MYSQL_PORT", "3306"))
            self.database = database or os.getenv("MYSQL_DATABASE", "taxi_booking")
            self.user = user or os.getenv("MYSQL_USER", "root")
            self.password = password if password is not None else os.getenv("MYSQL_PASSWORD", "")

        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[object]:
        if not self._mysql:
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
            return

        connection = mysql.connector.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password,
            autocommit=False,
        )
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        if not self._mysql:
            self._initialize_sqlite()
            return

        if mysql is None:
            raise RuntimeError("MySQL Connector/Python is not installed.")

        server = mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            autocommit=True,
        )
        try:
            cursor = server.cursor()
            if not self.database.replace("_", "").replace("-", "").isalnum():
                raise ValueError("MYSQL_DATABASE contains invalid characters.")
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.close()
        finally:
            server.close()

        with self.connection() as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                    username VARCHAR(32) NOT NULL,
                    full_name VARCHAR(80) NOT NULL,
                    phone VARCHAR(25) NOT NULL,
                    role VARCHAR(13) NOT NULL,
                    password_salt VARBINARY(16) NOT NULL,
                    password_hash VARBINARY(32) NOT NULL,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (id),
                    UNIQUE KEY uq_users_username (username),
                    CONSTRAINT chk_users_role CHECK (
                        role IN ('customer', 'driver', 'administrator')
                    )
                ) ENGINE=InnoDB
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS bookings (
                    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                    customer_id BIGINT UNSIGNED NOT NULL,
                    driver_id BIGINT UNSIGNED NULL,
                    pickup VARCHAR(255) NOT NULL,
                    destination VARCHAR(255) NOT NULL,
                    pickup_at DATETIME NOT NULL,
                    duration_minutes INT NOT NULL,
                    status VARCHAR(9) NOT NULL DEFAULT 'pending',
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                        ON UPDATE CURRENT_TIMESTAMP,
                    PRIMARY KEY (id),
                    CONSTRAINT chk_booking_duration CHECK (
                        duration_minutes BETWEEN 1 AND 1440
                    ),
                    CONSTRAINT chk_booking_status CHECK (
                        status IN ('pending', 'assigned', 'cancelled')
                    ),
                    CONSTRAINT fk_booking_customer FOREIGN KEY (customer_id)
                        REFERENCES users(id),
                    CONSTRAINT fk_booking_driver FOREIGN KEY (driver_id)
                        REFERENCES users(id),
                    INDEX idx_bookings_customer (customer_id, pickup_at),
                    INDEX idx_bookings_driver_schedule (driver_id, status, pickup_at)
                ) ENGINE=InnoDB
                """
            )
            cursor.close()

    def _initialize_sqlite(self) -> None:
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

    @staticmethod
    def _cursor(connection: object):
        if getattr(connection, "row_factory", None) is not None:
            return connection.cursor()
        return connection.cursor(dictionary=True)

    def administrator_exists(self) -> bool:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            cursor.execute(
                "SELECT 1 FROM users WHERE role = 'administrator' LIMIT 1"
            )
            row = cursor.fetchone()
            cursor.close()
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
                if self._mysql:
                    connection.start_transaction()
                return self._insert_user(
                    connection, username, full_name, phone, role,
                    password_salt, password_hash,
                )
        except (sqlite3.IntegrityError, MySQLError) as error:
            if "Duplicate entry" in str(error) or "users.username" in str(error):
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
                if self._mysql:
                    connection.start_transaction()
                cursor = self._cursor(connection)
                cursor.execute(
                    "SELECT 1 FROM users WHERE role = 'administrator' LIMIT 1"
                    + (" FOR UPDATE" if self._mysql else "")
                )
                exists = cursor.fetchone()
                cursor.close()
                if exists:
                    raise ValueError("An administrator account has already been created.")
                return self._insert_user(
                    connection, username, full_name, phone, "administrator",
                    password_salt, password_hash,
                )
        except (sqlite3.IntegrityError, MySQLError) as error:
            if "Duplicate entry" in str(error) or "users.username" in str(error):
                raise ValueError("That username is already in use.") from error
            raise

    @staticmethod
    def _insert_user(connection: object, username: str, full_name: str,
                     phone: str, role: str, password_salt: bytes,
                     password_hash: bytes) -> int:
        cursor = Database._cursor(connection)
        sql = """
            INSERT INTO users (username, full_name, phone, role, password_salt, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
            """
        if getattr(connection, "database", None):
            sql = sql.replace("?", "%s")
        cursor.execute(sql, (username, full_name, phone, role, password_salt, password_hash))
        inserted_id = cursor.lastrowid
        cursor.close()
        return int(inserted_id)

    @staticmethod
    def _execute(cursor: object, connection: object, sql: str, params: tuple = ()) -> None:
        if getattr(connection, "database", None):
            sql = sql.replace("?", "%s")
        cursor.execute(sql, params)

    def find_user(self, username: str, role: str) -> dict | None:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            self._execute(
                cursor,
                connection,
                "SELECT * FROM users WHERE username = ? AND role = ?",
                (username, role),
            )
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def get_user(self, user_id: int) -> dict | None:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            self._execute(
                cursor,
                connection,
                "SELECT id, username, full_name, phone, role FROM users WHERE id = ?",
                (user_id,),
            )
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def list_drivers(self) -> list[dict]:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            sql = (
                "SELECT id, username, full_name, phone FROM users "
                "WHERE role = 'driver' ORDER BY full_name"
            )
            if self._mysql:
                sql += " COLLATE utf8mb4_unicode_ci"
            else:
                sql += " COLLATE NOCASE"
            cursor.execute(sql)
            rows = cursor.fetchall()
            cursor.close()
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
            cursor = self._cursor(connection)
            sql = """
                INSERT INTO bookings
                    (customer_id, pickup, destination, pickup_at, duration_minutes)
                VALUES (?, ?, ?, ?, ?)
            """
            self._execute(
                cursor, connection, sql,
                (customer_id, pickup, destination, pickup_at, duration_minutes),
            )
            inserted_id = cursor.lastrowid
            cursor.close()
            return int(inserted_id)

    def get_booking(self, booking_id: int) -> dict | None:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            self._execute(cursor, connection, "SELECT * FROM bookings WHERE id = ?", (booking_id,))
            row = cursor.fetchone()
            cursor.close()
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
            cursor = self._cursor(connection)
            if self._mysql:
                connection.start_transaction()
            self._execute(
                cursor,
                connection,
                "SELECT driver_id, status FROM bookings WHERE id = ? AND customer_id = ?",
                (booking_id, customer_id),
            )
            booking = cursor.fetchone()
            if booking is None:
                raise ValueError("This booking could not be found.")
            if booking["status"] == "cancelled":
                raise ValueError("Cancelled bookings cannot be updated.")
            if booking["driver_id"] is not None:
                self._ensure_driver_available(
                    connection, int(booking["driver_id"]), pickup_at,
                    duration_minutes, exclude_booking_id=booking_id,
                )
            self._execute(
                cursor,
                connection,
                """
                UPDATE bookings
                SET pickup = ?, destination = ?, pickup_at = ?, duration_minutes = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND customer_id = ?
                """,
                (pickup, destination, pickup_at, duration_minutes, booking_id, customer_id),
            )
            cursor.close()

    def cancel_booking(self, booking_id: int, customer_id: int) -> None:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            self._execute(
                cursor,
                connection,
                """
                UPDATE bookings
                SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND customer_id = ? AND status != 'cancelled'
                """,
                (booking_id, customer_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("This booking could not be found or is already cancelled.")
            cursor.close()

    def assign_driver(self, booking_id: int, driver_id: int) -> None:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            if self._mysql:
                connection.start_transaction()
            self._execute(cursor, connection, "SELECT * FROM bookings WHERE id = ?", (booking_id,))
            booking = cursor.fetchone()
            if booking is None:
                raise ValueError("This booking could not be found.")
            if booking["status"] == "cancelled":
                raise ValueError("A driver cannot be assigned to a cancelled booking.")

            self._execute(
                cursor, connection,
                "SELECT id FROM users WHERE id = ? AND role = 'driver'",
                (driver_id,),
            )
            driver = cursor.fetchone()
            if driver is None:
                raise ValueError("Select a valid driver.")

            self._ensure_driver_available(
                connection, driver_id, booking["pickup_at"],
                int(booking["duration_minutes"]), exclude_booking_id=booking_id,
            )
            self._execute(
                cursor,
                connection,
                """
                UPDATE bookings
                SET driver_id = ?, status = 'assigned', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (driver_id, booking_id),
            )
            cursor.close()

    def _ensure_driver_available(
        self,
        connection: object,
        driver_id: int,
        pickup_at: str,
        duration_minutes: int,
        exclude_booking_id: int,
    ) -> None:
        cursor = self._cursor(connection)
        if self._mysql:
            sql = """
                SELECT id
                FROM bookings
                WHERE driver_id = ?
                  AND status = 'assigned'
                  AND id != ?
                  AND pickup_at < TIMESTAMPADD(MINUTE, ?, ?)
                  AND pickup_at + INTERVAL duration_minutes MINUTE > ?
                LIMIT 1
            """
            params = (driver_id, exclude_booking_id, duration_minutes, pickup_at, pickup_at)
        else:
            sql = """
                SELECT id
                FROM bookings
                WHERE driver_id = ?
                  AND status = 'assigned'
                  AND id != ?
                  AND julianday(pickup_at) < julianday(?, '+' || ? || ' minutes')
                  AND julianday(pickup_at) + duration_minutes / 1440.0 > julianday(?)
                LIMIT 1
            """
            params = (driver_id, exclude_booking_id, pickup_at, duration_minutes, pickup_at)
        self._execute(cursor, connection, sql, params)
        conflict = cursor.fetchone()
        cursor.close()
        if conflict:
            raise ValueError("This assignment overlaps another assigned trip for this driver.")

    def list_customer_bookings(self, customer_id: int) -> list[dict]:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            sql = """
                SELECT b.id, b.pickup, b.destination, b.pickup_at,
                       b.duration_minutes, b.status, d.full_name AS driver_name
                FROM bookings AS b
                LEFT JOIN users AS d ON d.id = b.driver_id
                WHERE b.customer_id = ?
                ORDER BY b.pickup_at DESC, b.id DESC
            """
            self._execute(cursor, connection, sql, (customer_id,))
            rows = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in rows]

    def list_driver_bookings(self, driver_id: int) -> list[dict]:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            sql = """
                SELECT b.id, b.pickup, b.destination, b.pickup_at,
                       b.duration_minutes, b.status, c.full_name AS customer_name,
                       c.phone AS customer_phone
                FROM bookings AS b
                JOIN users AS c ON c.id = b.customer_id
                WHERE b.driver_id = ? AND b.status = 'assigned'
                ORDER BY b.pickup_at, b.id
            """
            self._execute(cursor, connection, sql, (driver_id,))
            rows = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in rows]

    def list_all_bookings(self) -> list[dict]:
        with self.connection() as connection:
            cursor = self._cursor(connection)
            cursor.execute(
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
            )
            rows = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in rows]

