# CityRide Taxi Booking System

A desktop taxi booking application built with Python, Tkinter, and SQLite. It has
separate customer, driver, and administrator accounts.

## Open and run in VS Code

1. Extract the project ZIP and open the extracted folder in VS Code.
2. Select a Python 3.10+ interpreter in VS Code.
3. Make sure Tkinter is available. Windows and macOS installers from
   python.org normally include it. On Linux, install the Tk support package for
   your Python version (for example, `python3-tk` on Ubuntu).
4. Open the VS Code terminal and run:

```text
Windows:      py main.py
macOS/Linux:  python3 main.py
```

No `pip install` step is needed. The app uses only Python's standard library.

On the first launch, create the administrator account. SQLite creates
`data/taxi_booking.db` automatically beside the app.

## Accounts and roles

- **Customer:** Register, sign in, create bookings, view them, update details,
  and cancel bookings.
- **Driver:** Sign in and see trips assigned to that driver.
- **Administrator:** Create driver accounts, view all bookings, and assign
  drivers.

## Booking rules

Enter pickup times as `YYYY-MM-DD HH:MM` and provide an estimated duration in
minutes. The administrator cannot assign a driver to overlapping assigned
trips. A customer's assigned booking is checked again if the customer changes
its time or duration.

Passwords are salted and hashed using Python's standard library. Cancelled
bookings remain in the database for record keeping.

## Tests

```sh
python -m unittest discover -s tests -v
```
