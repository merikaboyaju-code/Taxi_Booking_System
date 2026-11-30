"""Tests for application startup configuration."""

import unittest
from unittest.mock import patch

import main


class MainStartupTests(unittest.TestCase):
    def test_startup_does_not_prompt_when_password_is_unset(self) -> None:
        with (
            patch("main.os.getenv", return_value=""),
            patch("main.Database") as database_class,
            patch("main.TaxiBookingApp") as app_class,
        ):
            main.main()

        database_class.assert_called_once_with(password="")
        app_class.assert_called_once_with(database_class.return_value)
        app_class.return_value.mainloop.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
