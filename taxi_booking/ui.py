"""Tkinter screens for customers, drivers, and administrators."""

from __future__ import annotations

import tkinter as tk
import sqlite3
from math import ceil
from pathlib import Path
from tkinter import messagebox, ttk

from taxi_booking.database import Database
from taxi_booking.services import AuthService, BookingService


class TaxiBookingApp(tk.Tk):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.auth = AuthService(database)
        self.bookings = BookingService(database)
        self.current_user: dict | None = None

        self.title("CityRide | Taxi Booking System")
        self.geometry("1160x760")
        self.minsize(980, 660)
        self.configure(bg="#f2f6f3")
        self._configure_styles()
        self.show_initial_screen()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f2f6f3")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#f2f6f3", foreground="#183330")
        style.configure("Card.TLabel", background="#ffffff", foreground="#183330")
        style.configure(
            "Title.TLabel",
            background="#f2f6f3",
            foreground="#163634",
            font=("TkDefaultFont", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f2f6f3",
            foreground="#647773",
            font=("TkDefaultFont", 10),
        )
        style.configure("TButton", padding=(12, 8))
        style.configure("Accent.TButton", padding=(12, 8), font=("TkDefaultFont", 10, "bold"))
        style.configure("Hero.TFrame", background="#123d39")
        style.configure("Hero.TLabel", background="#123d39", foreground="#f4f7ef")
        style.configure(
            "HeroTitle.TLabel",
            background="#123d39",
            foreground="#f7f8f1",
            font=("TkDefaultFont", 29, "bold"),
            wraplength=430,
        )
        style.configure(
            "HeroCopy.TLabel",
            background="#123d39",
            foreground="#c4d8d1",
            font=("TkDefaultFont", 11),
            wraplength=390,
        )
        style.configure(
            "HeroEyebrow.TLabel",
            background="#123d39",
            foreground="#dcf277",
            font=("TkDefaultFont", 9, "bold"),
        )
        style.configure("BrandMark.TLabel", background="#dcf277", foreground="#123d39",
                        font=("TkDefaultFont", 10, "bold"), padding=(9, 7))
        style.configure("ImagePanel.TFrame", background="#dce9da")
        style.configure("ImagePhoto.TLabel", background="#dce9da")
        style.configure(
            "ImageCaption.TLabel",
            background="#dce9da",
            foreground="#30504a",
            font=("TkDefaultFont", 9, "bold"),
        )
        style.configure("Auth.TFrame", background="#ffffff")
        style.configure("AuthEyebrow.TLabel", background="#ffffff", foreground="#688078",
                        font=("TkDefaultFont", 9, "bold"))
        style.configure("AuthTitle.TLabel", background="#ffffff", foreground="#173733",
                        font=("TkDefaultFont", 25, "bold"))
        style.configure("AuthCopy.TLabel", background="#ffffff", foreground="#71817c",
                        font=("TkDefaultFont", 10), wraplength=350)
        style.configure("AuthFoot.TLabel", background="#ffffff", foreground="#82918d",
                        font=("TkDefaultFont", 9))
        style.configure("Primary.TButton", background="#d9f078", foreground="#173733",
                        font=("TkDefaultFont", 10, "bold"), padding=(14, 12), borderwidth=0)
        style.map(
            "Primary.TButton",
            background=[("active", "#c9e45e"), ("pressed", "#b5d04e")],
            foreground=[("disabled", "#71817c")],
        )
        style.configure("Secondary.TButton", background="#eef3ef", foreground="#21423d",
                        padding=(12, 10), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#e2ebe4")])
        style.configure("Auth.TCombobox", padding=(10, 10), fieldbackground="#f6f8f6",
                        background="#f6f8f6", foreground="#183330", arrowcolor="#31544b")
        style.map("Auth.TCombobox", fieldbackground=[("readonly", "#f6f8f6")])
        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            rowheight=30,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#e9eff7",
            foreground="#29405e",
            padding=8,
            font=("TkDefaultFont", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", "#d8e9ff")])

    def report_callback_exception(self, _exception: type, error: Exception, _traceback: object) -> None:
        messagebox.showerror(
            "Action could not be completed",
            str(error) or "An unexpected error occurred.",
            parent=self,
        )

    def _clear(self) -> None:
        for child in self.winfo_children():
            child.destroy()

    def _base_page(self, title: str, subtitle: str) -> ttk.Frame:
        self._clear()
        page = ttk.Frame(self, padding=28)
        page.pack(fill="both", expand=True)
        ttk.Label(page, text=title, style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text=subtitle, style="Subtitle.TLabel").pack(anchor="w", pady=(4, 20))
        return page

    @staticmethod
    def _entry(
        parent: ttk.Frame,
        label: str,
        *,
        show: str | None = None,
        default: str = "",
        width: int = 36,
    ) -> ttk.Entry:
        ttk.Label(parent, text=label, style="Card.TLabel").pack(anchor="w", pady=(9, 4))
        entry = ttk.Entry(parent, show=show, width=width)
        entry.pack(fill="x")
        if default:
            entry.insert(0, default)
        return entry

    @staticmethod
    def _make_table(
        parent: ttk.Frame,
        columns: list[tuple[str, str, int]],
        height: int = 12,
    ) -> ttk.Treeview:
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=(8, 0))
        keys = [column[0] for column in columns]
        table = ttk.Treeview(frame, columns=keys, show="headings", height=height)
        for key, heading, width in columns:
            table.heading(key, text=heading)
            table.column(key, width=width, minwidth=70, anchor="w")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return table

    @staticmethod
    def _selected_id(table: ttk.Treeview) -> int | None:
        selection = table.selection()
        return int(selection[0]) if selection else None

    def show_initial_screen(self) -> None:
        if self.database.administrator_exists():
            self.show_login()
        else:
            self.show_admin_setup()

    def show_admin_setup(self) -> None:
        page = self._base_page(
            "Set up CityRide",
            "Create the first administrator account to get the booking system started.",
        )
        card = ttk.Frame(page, style="Card.TFrame", padding=22)
        card.pack(anchor="n", fill="x", padx=100)

        name = self._entry(card, "Administrator name")
        username = self._entry(card, "Username")
        phone = self._entry(card, "Phone")
        password = self._entry(card, "Password (at least 8 characters)", show="●")

        def create_admin() -> None:
            try:
                self.auth.create_first_administrator(
                    username.get(), name.get(), phone.get(), password.get()
                )
            except (ValueError, OSError, sqlite3.Error) as error:
                messagebox.showerror("Could not create administrator", str(error), parent=self)
                return
            messagebox.showinfo(
                "Administrator created",
                "Your administrator account is ready. Sign in to manage the system.",
                parent=self,
            )
            self.show_login()

        ttk.Button(
            card, text="Create administrator account", style="Accent.TButton", command=create_admin
        ).pack(fill="x", pady=(18, 0))

    def show_login(self) -> None:
        self._clear()
        page = ttk.Frame(self, padding=22)
        page.pack(fill="both", expand=True)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)

        layout = ttk.Frame(page)
        layout.grid(row=0, column=0, sticky="nsew")
        layout.columnconfigure(0, weight=1, uniform="login-columns")
        layout.columnconfigure(1, weight=1, uniform="login-columns")
        layout.rowconfigure(0, weight=1)

        hero = ttk.Frame(layout, style="Hero.TFrame", padding=(34, 30))
        hero.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        auth_panel = ttk.Frame(layout, style="Auth.TFrame", padding=(44, 38))
        auth_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        brand_row = ttk.Frame(hero, style="Hero.TFrame")
        brand_row.pack(fill="x")
        ttk.Label(brand_row, text="CR", style="BrandMark.TLabel").pack(side="left")
        ttk.Label(
            brand_row,
            text="CITYRIDE",
            style="Hero.TLabel",
            font=("TkDefaultFont", 13, "bold"),
        ).pack(side="left", padx=(10, 0))
        ttk.Label(
            hero,
            text="YOUR CITY. YOUR RIDE.",
            style="HeroEyebrow.TLabel",
        ).pack(anchor="w", pady=(34, 10))
        ttk.Label(
            hero,
            text="A better way\nto get there.",
            style="HeroTitle.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            hero,
            text="Book a ride, meet your driver, and move through the day with less waiting.",
            style="HeroCopy.TLabel",
        ).pack(anchor="w", pady=(12, 20))

        image_panel = ttk.Frame(hero, style="ImagePanel.TFrame", padding=(12, 10))
        image_panel.pack(fill="both", expand=True, pady=(0, 18))
        image_path = Path(__file__).resolve().parent / "assets" / "cityride_taxi.png"
        try:
            taxi_image = tk.PhotoImage(file=str(image_path))
            scale = max(1, ceil(max(taxi_image.width() / 450, taxi_image.height() / 300)))
            if scale > 1:
                taxi_image = taxi_image.subsample(scale, scale)
            self._taxi_hero_image = taxi_image
            ttk.Label(
                image_panel,
                image=self._taxi_hero_image,
                style="ImagePhoto.TLabel",
            ).pack(
                fill="both", expand=True
            )
        except (tk.TclError, OSError):
            ttk.Label(
                image_panel,
                text="Taxi image could not be loaded.",
                style="ImageCaption.TLabel",
            ).pack(fill="both", expand=True)

        ttk.Label(
            image_panel,
            text="CITYRIDE  /  READY WHEN YOU ARE",
            style="ImageCaption.TLabel",
        ).pack(anchor="center", pady=(0, 5))
        ttk.Label(
            hero,
            text="CUSTOMER BOOKINGS     •     DRIVER TRIPS     •     ADMIN TOOLS",
            style="HeroEyebrow.TLabel",
            wraplength=430,
        ).pack(anchor="w")

        ttk.Label(
            auth_panel,
            text="CITYRIDE ACCOUNT",
            style="AuthEyebrow.TLabel",
        ).pack(anchor="w", pady=(12, 10))
        ttk.Label(auth_panel, text="Welcome back", style="AuthTitle.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            auth_panel,
            text="Sign in to continue to your CityRide workspace.",
            style="AuthCopy.TLabel",
        ).pack(anchor="w", pady=(8, 28))

        ttk.Label(
            auth_panel,
            text="I am signing in as",
            style="Card.TLabel",
        ).pack(anchor="w", pady=(0, 6))
        role = ttk.Combobox(
            auth_panel,
            values=("Customer", "Driver", "Administrator"),
            state="readonly",
            style="Auth.TCombobox",
        )
        role.current(0)
        role.pack(fill="x", pady=(0, 8))
        username = self._entry(auth_panel, "Username")
        password = self._entry(auth_panel, "Password", show="●")
        password.bind("<Return>", lambda _event: sign_in())

        def sign_in() -> None:
            role_value = role.get().lower()
            try:
                self.current_user = self.auth.login(username.get(), password.get(), role_value)
            except (ValueError, sqlite3.Error, OSError) as error:
                messagebox.showerror("Sign in failed", str(error), parent=self)
                return
            self.show_dashboard()

        ttk.Button(
            auth_panel,
            text="Sign in",
            style="Primary.TButton",
            command=sign_in,
        ).pack(fill="x", pady=(22, 10))
        ttk.Button(
            auth_panel,
            text="Create a customer account",
            style="Secondary.TButton",
            command=self.show_customer_registration,
        ).pack(fill="x")
        ttk.Separator(auth_panel).pack(fill="x", pady=(24, 16))
        ttk.Label(
            auth_panel,
            text="Your account type controls the trips and tools you can access.",
            style="AuthFoot.TLabel",
            wraplength=350,
        ).pack(anchor="w")

        username.focus_set()

    def show_customer_registration(self) -> None:
        page = self._base_page(
            "Create a customer account",
            "Register with your contact details to book and manage taxi trips.",
        )
        card = ttk.Frame(page, style="Card.TFrame", padding=22)
        card.pack(anchor="n", fill="x", padx=100)

        name = self._entry(card, "Full name")
        username = self._entry(card, "Username")
        phone = self._entry(card, "Phone")
        password = self._entry(card, "Password (at least 8 characters)", show="●")

        def register() -> None:
            try:
                self.auth.register_customer(
                    username.get(), name.get(), phone.get(), password.get()
                )
            except (ValueError, OSError, sqlite3.Error) as error:
                messagebox.showerror("Registration failed", str(error), parent=self)
                return
            messagebox.showinfo(
                "Account created", "You can now sign in as a customer.", parent=self
            )
            self.show_login()

        ttk.Button(card, text="Create account", style="Accent.TButton", command=register).pack(
            fill="x", pady=(18, 8)
        )
        ttk.Button(card, text="Back to sign in", command=self.show_login).pack(fill="x")

    def show_dashboard(self) -> None:
        if self.current_user is None:
            self.show_login()
            return
        role = self.current_user["role"]
        if role == "customer":
            self.show_customer_dashboard()
        elif role == "driver":
            self.show_driver_dashboard()
        else:
            self.show_admin_dashboard()

    def _dashboard_page(self, description: str) -> ttk.Frame:
        user = self.current_user
        page = self._base_page(
            f"Hello, {user['full_name']}",
            description,
        )
        toolbar = ttk.Frame(page)
        toolbar.pack(fill="x", pady=(0, 12))
        ttk.Label(toolbar, text=f"Signed in as {user['role'].title()}").pack(side="left")
        ttk.Button(toolbar, text="Sign out", command=self.sign_out).pack(side="right")
        return page

    def show_customer_dashboard(self) -> None:
        page = self._dashboard_page("Manage your upcoming and past taxi bookings.")
        actions = ttk.Frame(page)
        actions.pack(fill="x", pady=(0, 4))
        table = self._make_table(
            page,
            [
                ("id", "Booking", 80),
                ("pickup_at", "Pickup time", 150),
                ("pickup", "Pickup", 180),
                ("destination", "Destination", 180),
                ("duration", "Minutes", 90),
                ("driver", "Driver", 150),
                ("status", "Status", 110),
            ],
        )

        def refresh() -> None:
            table.delete(*table.get_children())
            for booking in self.database.list_customer_bookings(self.current_user["id"]):
                table.insert(
                    "",
                    "end",
                    iid=str(booking["id"]),
                    values=(
                        booking["id"],
                        booking["pickup_at"],
                        booking["pickup"],
                        booking["destination"],
                        booking["duration_minutes"],
                        booking["driver_name"] or "Not assigned",
                        booking["status"].title(),
                    ),
                )

        def save_booking(booking_id: int | None = None) -> None:
            existing = (
                self.database.get_booking(booking_id) if booking_id is not None else None
            )
            if booking_id is not None and (
                existing is None or existing["customer_id"] != self.current_user["id"]
            ):
                messagebox.showerror("Booking unavailable", "Select one of your bookings.", parent=self)
                return
            if existing and existing["status"] == "cancelled":
                messagebox.showerror("Booking unavailable", "Cancelled bookings cannot be updated.", parent=self)
                return
            values = BookingDialog(self, self.bookings.default_pickup_time(), existing).result
            if values is None:
                return
            try:
                if booking_id is None:
                    self.bookings.create_booking(self.current_user["id"], **values)
                else:
                    self.bookings.update_booking(
                        booking_id, self.current_user["id"], **values
                    )
            except (ValueError, OSError, sqlite3.Error) as error:
                messagebox.showerror("Could not save booking", str(error), parent=self)
                return
            refresh()

        def cancel_selected() -> None:
            booking_id = self._selected_id(table)
            if booking_id is None:
                messagebox.showinfo("Select a booking", "Choose a booking to cancel.", parent=self)
                return
            if not messagebox.askyesno(
                "Cancel booking", "Cancel the selected booking?", parent=self
            ):
                return
            try:
                self.bookings.cancel_booking(booking_id, self.current_user["id"])
            except (ValueError, OSError, sqlite3.Error) as error:
                messagebox.showerror("Could not cancel booking", str(error), parent=self)
                return
            refresh()

        def update_selected() -> None:
            booking_id = self._selected_id(table)
            if booking_id is None:
                messagebox.showinfo("Select a booking", "Choose a booking to update.", parent=self)
                return
            save_booking(booking_id)

        ttk.Button(
            actions,
            text="New booking",
            style="Accent.TButton",
            command=lambda: save_booking(),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            actions,
            text="Update selected",
            command=update_selected,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Cancel selected", command=cancel_selected).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(actions, text="Refresh", command=refresh).pack(side="left")
        table.bind("<Double-1>", lambda _event: save_booking(self._selected_id(table)))
        refresh()

    def show_driver_dashboard(self) -> None:
        page = self._dashboard_page("Your assigned trips are listed below.")
        actions = ttk.Frame(page)
        actions.pack(fill="x")
        table = self._make_table(
            page,
            [
                ("id", "Booking", 80),
                ("pickup_at", "Pickup time", 155),
                ("customer", "Customer", 170),
                ("phone", "Customer phone", 140),
                ("pickup", "Pickup", 180),
                ("destination", "Destination", 180),
                ("duration", "Minutes", 90),
            ],
        )

        def refresh() -> None:
            table.delete(*table.get_children())
            for booking in self.database.list_driver_bookings(self.current_user["id"]):
                table.insert(
                    "",
                    "end",
                    iid=str(booking["id"]),
                    values=(
                        booking["id"],
                        booking["pickup_at"],
                        booking["customer_name"],
                        booking["customer_phone"],
                        booking["pickup"],
                        booking["destination"],
                        booking["duration_minutes"],
                    ),
                )

        ttk.Button(actions, text="Refresh trips", command=refresh).pack(side="left")
        refresh()

    def show_admin_dashboard(self) -> None:
        page = self._dashboard_page("View bookings and assign available drivers.")
        actions = ttk.Frame(page)
        actions.pack(fill="x", pady=(0, 4))
        table = self._make_table(
            page,
            [
                ("id", "Booking", 75),
                ("pickup_at", "Pickup time", 150),
                ("customer", "Customer", 140),
                ("pickup", "Pickup", 150),
                ("destination", "Destination", 150),
                ("driver", "Driver", 140),
                ("status", "Status", 100),
            ],
        )

        driver_selection: dict[str, int] = {}
        driver_choice = ttk.Combobox(actions, state="readonly", width=34)
        driver_choice.pack(side="left", padx=(10, 8))

        def refresh() -> None:
            table.delete(*table.get_children())
            for booking in self.database.list_all_bookings():
                table.insert(
                    "",
                    "end",
                    iid=str(booking["id"]),
                    values=(
                        booking["id"],
                        booking["pickup_at"],
                        booking["customer_name"],
                        booking["pickup"],
                        booking["destination"],
                        booking["driver_name"] or "Not assigned",
                        booking["status"].title(),
                    ),
                )
            drivers = self.database.list_drivers()
            driver_selection.clear()
            labels = []
            for driver in drivers:
                label = f"{driver['full_name']} ({driver['username']})"
                labels.append(label)
                driver_selection[label] = driver["id"]
            driver_choice["values"] = labels
            if labels and driver_choice.get() not in driver_selection:
                driver_choice.current(0)
            elif not labels:
                driver_choice.set("")

        def assign_selected() -> None:
            booking_id = self._selected_id(table)
            driver_id = driver_selection.get(driver_choice.get())
            if booking_id is None:
                messagebox.showinfo("Select a booking", "Choose a booking to assign.", parent=self)
                return
            if driver_id is None:
                messagebox.showinfo(
                    "Select a driver", "Choose a driver or add one first.", parent=self
                )
                return
            try:
                self.bookings.assign_driver(booking_id, driver_id)
            except (ValueError, OSError, sqlite3.Error) as error:
                messagebox.showerror("Could not assign driver", str(error), parent=self)
                return
            refresh()

        def add_driver() -> None:
            values = DriverDialog(self).result
            if values is None:
                return
            try:
                self.auth.create_driver(**values)
            except (ValueError, OSError) as error:
                messagebox.showerror("Could not add driver", str(error), parent=self)
                return
            refresh()

        ttk.Button(
            actions,
            text="Assign driver",
            style="Accent.TButton",
            command=assign_selected,
        ).pack(side="left")
        ttk.Button(actions, text="Add driver", command=add_driver).pack(side="left", padx=(8, 0))
        ttk.Button(actions, text="Refresh", command=refresh).pack(side="right")
        refresh()

    def sign_out(self) -> None:
        self.current_user = None
        self.show_login()


class BookingDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Misc,
        default_time: str,
        booking: dict | None = None,
    ) -> None:
        super().__init__(parent)
        self.title("Update booking" if booking else "New booking")
        self.transient(parent)
        self.result: dict | None = None
        self.resizable(False, False)
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Pickup location").pack(anchor="w", pady=(0, 4))
        self.pickup = ttk.Entry(frame, width=45)
        self.pickup.pack(fill="x", pady=(0, 10))
        ttk.Label(frame, text="Destination").pack(anchor="w", pady=(0, 4))
        self.destination = ttk.Entry(frame, width=45)
        self.destination.pack(fill="x", pady=(0, 10))
        ttk.Label(frame, text="Pickup date and time (YYYY-MM-DD HH:MM)").pack(
            anchor="w", pady=(0, 4)
        )
        self.pickup_at = ttk.Entry(frame, width=45)
        self.pickup_at.pack(fill="x", pady=(0, 10))
        ttk.Label(frame, text="Estimated trip duration in minutes").pack(
            anchor="w", pady=(0, 4)
        )
        self.duration = ttk.Entry(frame, width=45)
        self.duration.pack(fill="x", pady=(0, 14))

        if booking:
            self.pickup.insert(0, booking["pickup"])
            self.destination.insert(0, booking["destination"])
            self.pickup_at.insert(0, booking["pickup_at"])
            self.duration.insert(0, str(booking["duration_minutes"]))
        else:
            self.pickup_at.insert(0, default_time)
            self.duration.insert(0, "60")

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Save", command=self._save).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))
        self.grab_set()
        self.pickup.focus_set()
        parent.wait_window(self)

    def _save(self) -> None:
        self.result = {
            "pickup": self.pickup.get(),
            "destination": self.destination.get(),
            "pickup_at": self.pickup_at.get(),
            "duration_minutes": self.duration.get(),
        }
        self.destroy()


class DriverDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.title("Add driver")
        self.transient(parent)
        self.result: dict | None = None
        self.resizable(False, False)
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        self.name = self._field(frame, "Full name")
        self.username = self._field(frame, "Username")
        self.phone = self._field(frame, "Phone")
        self.password = self._field(frame, "Password (at least 8 characters)", show="●")
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(16, 0))
        ttk.Button(buttons, text="Save driver", command=self._save).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))
        self.grab_set()
        self.name.focus_set()
        parent.wait_window(self)

    @staticmethod
    def _field(
        parent: ttk.Frame, label: str, show: str | None = None
    ) -> ttk.Entry:
        ttk.Label(parent, text=label, style="Card.TLabel").pack(anchor="w", pady=(8, 4))
        field = ttk.Entry(parent, width=42, show=show)
        field.pack(fill="x")
        return field

    def _save(self) -> None:
        self.result = {
            "full_name": self.name.get(),
            "username": self.username.get(),
            "phone": self.phone.get(),
            "password": self.password.get(),
        }
        self.destroy()

