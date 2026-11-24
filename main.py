"""Launch the CityRide taxi booking desktop application."""

import tkinter as tk
import sqlite3
from tkinter import messagebox

from taxi_booking.database import Database
from taxi_booking.ui import TaxiBookingApp


def main() -> None:
    try:
        database = Database()
        app = TaxiBookingApp(database)
        app.mainloop()
    except (OSError, sqlite3.Error, tk.TclError) as error:
        messagebox.showerror(
            "CityRide could not start",
            f"The application could not open its database or desktop window.\n\n{error}",
        )
        raise


if __name__ == "__main__":
    main()

