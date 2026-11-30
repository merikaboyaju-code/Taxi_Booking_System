"""Launch the CityRide taxi booking desktop application."""

import os
import tkinter as tk
from tkinter import messagebox

from taxi_booking.database import Database, DatabaseError
from taxi_booking.ui import TaxiBookingApp


def main() -> None:
    try:
        password = os.getenv("MYSQL_PASSWORD", "")
        database = Database(password=password)
        app = TaxiBookingApp(database)
        app.mainloop()
    except (OSError, DatabaseError, tk.TclError) as error:
        if getattr(error, "errno", None) == 1045:
            detail = (
                "MySQL rejected the username or password. Check MYSQL_USER and "
                "MYSQL_PASSWORD, and confirm the account can connect from localhost."
            )
        else:
            detail = str(error)
        messagebox.showerror(
            "CityRide could not start",
            f"The application could not open its database or desktop window.\n\n{detail}",
        )
        raise


if __name__ == "__main__":
    main()

