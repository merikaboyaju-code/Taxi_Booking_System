# CityRide Taxi Booking System

A desktop taxi booking application built with Python, Tkinter, and SQLite. It has
separate customer, driver, and administrator accounts.

## Run

Use Python with Tkinter installed, then run:

```sh
python main.py
```

The first launch asks you to create the administrator account. The SQLite
database is created automatically at `data/taxi_booking.db`.

If your default Python installation does not include Tkinter, the project
workflow runs the app with Python 3.11 and Tkinter through Nix.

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
python -m unittest discover -s tests
```
