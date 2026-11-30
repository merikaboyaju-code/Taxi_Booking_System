"""Focused tests for authentication and driver scheduling rules."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

from taxi_booking.database import Database
from taxi_booking.services import AuthService, BookingService
from taxi_booking.ui import TaxiBookingApp


class TaxiBookingServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(Path(self.temp_dir.name) / "test.db")
        self.auth = AuthService(self.database)
        self.booking_service = BookingService(
            self.database, now_provider=lambda: datetime(2035, 1, 1, 8, 0)
        )
        self.admin_id = self.auth.create_first_administrator(
            "admin", "System Admin", "12345678", "adminpass1"
        )
        self.customer_id = self.auth.register_customer(
            "rider01", "Test Rider", "12345678", "riderpass1"
        )
        self.driver_a_id = self.auth.create_driver(
            "driver01", "Driver One", "12345678", "driverpass1"
        )
        self.driver_b_id = self.auth.create_driver(
            "driver02", "Driver Two", "12345678", "driverpass2"
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _create_booking(
        self,
        pickup_at: str,
        duration: int = 60,
    ) -> int:
        return self.booking_service.create_booking(
            self.customer_id,
            "North Station",
            "City Hospital",
            pickup_at,
            duration,
        )

    def test_initial_screen_shows_login_without_requiring_existing_admin(self) -> None:
        screen = Mock()
        TaxiBookingApp.show_initial_screen(screen)

        screen.show_login.assert_called_once_with()
        screen.database.administrator_exists.assert_not_called()

    def test_login_requires_matching_role_and_password(self) -> None:
        user = self.auth.login("rider01", "riderpass1", "customer")
        self.assertEqual(user["id"], self.customer_id)
        with self.assertRaisesRegex(ValueError, "incorrect"):
            self.auth.login("rider01", "wrongpass", "customer")
        with self.assertRaisesRegex(ValueError, "incorrect"):
            self.auth.login("rider01", "riderpass1", "driver")

    def test_multiple_administrators_and_drivers_can_be_registered(self) -> None:
        second_admin_id = self.auth.register_administrator(
            "admin02", "Second Admin", "12345678", "adminpass2"
        )
        second_driver_id = self.auth.create_driver(
            "driver03", "Driver Three", "12345678", "driverpass3"
        )

        admin = self.auth.login("admin02", "adminpass2", "administrator")
        driver = self.auth.login("driver03", "driverpass3", "driver")
        self.assertEqual(admin["id"], second_admin_id)
        self.assertEqual(driver["id"], second_driver_id)

    def test_overlapping_driver_assignments_are_rejected(self) -> None:
        first = self._create_booking("2035-01-02 10:00", 60)
        second = self._create_booking("2035-01-02 10:30", 60)
        self.booking_service.assign_driver(first, self.driver_a_id)

        with self.assertRaisesRegex(ValueError, "overlaps"):
            self.booking_service.assign_driver(second, self.driver_a_id)

        self.booking_service.assign_driver(second, self.driver_b_id)
        self.assertEqual(self.database.get_booking(second)["driver_id"], self.driver_b_id)

    def test_driver_can_be_assigned_to_back_to_back_bookings(self) -> None:
        first = self._create_booking("2035-01-02 10:00", 60)
        second = self._create_booking("2035-01-02 11:00", 60)
        self.booking_service.assign_driver(first, self.driver_a_id)
        self.booking_service.assign_driver(second, self.driver_a_id)

        self.assertEqual(
            [row["id"] for row in self.database.list_driver_bookings(self.driver_a_id)],
            [first, second],
        )

    def test_updating_an_assigned_trip_cannot_create_an_overlap(self) -> None:
        first = self._create_booking("2035-01-02 10:00", 60)
        second = self._create_booking("2035-01-02 11:00", 60)
        self.booking_service.assign_driver(first, self.driver_a_id)
        self.booking_service.assign_driver(second, self.driver_a_id)

        with self.assertRaisesRegex(ValueError, "overlaps"):
            self.booking_service.update_booking(
                second,
                self.customer_id,
                "North Station",
                "City Hospital",
                "2035-01-02 10:30",
                60,
            )
        self.assertEqual(
            self.database.get_booking(second)["pickup_at"], "2035-01-02 11:00"
        )

    def test_bookings_remain_after_reopening_the_database(self) -> None:
        booking_id = self._create_booking("2035-01-02 10:00")
        reopened = Database(self.database.path)

        self.assertEqual(reopened.get_booking(booking_id)["customer_id"], self.customer_id)

    def test_customer_cannot_cancel_another_users_booking(self) -> None:
        booking_id = self._create_booking("2035-01-02 10:00")
        with self.assertRaisesRegex(ValueError, "not be found"):
            self.booking_service.cancel_booking(booking_id, self.admin_id)


if __name__ == "__main__":
    unittest.main()

