"""Tkinter screens for customers, drivers, and administrators."""

from __future__ import annotations

import calendar
import tkinter as tk
from datetime import date, datetime, timedelta
from math import ceil
from pathlib import Path
from tkinter import messagebox, ttk

from taxi_booking.database import Database, DatabaseError
from taxi_booking.services import AuthService, BookingService


# General choices help first-time customers; personal trip locations are added per dialog.
COMMON_LOCATION_SUGGESTIONS = (
    "Airport",
    "Bus station",
    "City centre",
    "Hospital",
    "Hotel",
    "Shopping mall",
    "Train station",
    "University",
)


# OOP: this class owns the Tk window, UI state, and navigation between screens.
class TaxiBookingApp(tk.Tk):
    """Build the app screens and connect user actions to the service layer."""

    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.auth = AuthService(database)
        self.bookings = BookingService(database)
        self.current_user: dict | None = None

        self.title("CityRide | Taxi Booking System")
        self.geometry("1240x820")
        self.minsize(1020, 700)
        self.configure(bg="#f4f6f3")
        self._configure_styles()
        self.show_initial_screen()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f6f3")
        style.configure("App.TFrame", background="#f4f6f3")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#f4f6f3", foreground="#183330",
                        font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#ffffff", foreground="#183330",
                        font=("Segoe UI", 10))
        style.configure("CardMuted.TLabel", background="#ffffff", foreground="#71817b",
                        font=("Segoe UI", 9))
        style.configure(
            "Title.TLabel",
            background="#f4f6f3",
            foreground="#163634",
            font=("Segoe UI", 25, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f4f6f3",
            foreground="#71817b",
            font=("Segoe UI", 10),
        )
        style.configure("BrandBar.TFrame", background="#ffffff")
        style.configure("BrandName.TLabel", background="#ffffff", foreground="#173733",
                        font=("Segoe UI", 13, "bold"))
        style.configure("BrandTag.TLabel", background="#ffffff", foreground="#82918b",
                        font=("Segoe UI", 8, "bold"))
        style.configure("BrandBadge.TLabel", background="#d9f078", foreground="#173733",
                        font=("Segoe UI", 10, "bold"), padding=(9, 7))
        style.configure("Section.TLabel", background="#f4f6f3", foreground="#173733",
                        font=("Segoe UI", 11, "bold"))
        style.configure("MetricValue.TLabel", background="#ffffff", foreground="#173733",
                        font=("Segoe UI", 21, "bold"))
        style.configure("MetricLabel.TLabel", background="#ffffff", foreground="#75847e",
                        font=("Segoe UI", 8, "bold"))
        style.configure("TButton", padding=(13, 9), font=("Segoe UI", 9, "bold"),
                        background="#ffffff", foreground="#29423b", borderwidth=0)
        style.map(
            "TButton",
            background=[("active", "#e4ece6")],
            foreground=[("disabled", "#93a09a")],
        )
        style.configure("Accent.TButton", padding=(13, 9),
                        font=("Segoe UI", 9, "bold"), background="#d9f078",
                        foreground="#173733", borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#c9e45e")])
        style.configure("Hero.TFrame", background="#123d39")
        style.configure("Hero.TLabel", background="#123d39", foreground="#f4f7ef",
                        font=("Segoe UI", 10))
        style.configure(
            "HeroTitle.TLabel",
            background="#123d39",
            foreground="#f7f8f1",
            font=("Segoe UI", 29, "bold"),
            wraplength=430,
        )
        style.configure(
            "HeroCopy.TLabel",
            background="#123d39",
            foreground="#c4d8d1",
            font=("Segoe UI", 10),
            wraplength=390,
        )
        style.configure(
            "HeroEyebrow.TLabel",
            background="#123d39",
            foreground="#dcf277",
            font=("Segoe UI", 8, "bold"),
        )
        style.configure("BrandMark.TLabel", background="#dcf277", foreground="#123d39",
                        font=("Segoe UI", 10, "bold"), padding=(9, 7))
        style.configure("ImagePanel.TFrame", background="#dce9da")
        style.configure("ImagePhoto.TLabel", background="#dce9da")
        style.configure(
            "ImageCaption.TLabel",
            background="#dce9da",
            foreground="#30504a",
            font=("Segoe UI", 8, "bold"),
        )
        style.configure("Auth.TFrame", background="#ffffff")
        style.configure("AuthEyebrow.TLabel", background="#ffffff", foreground="#688078",
                        font=("Segoe UI", 8, "bold"))
        style.configure("AuthTitle.TLabel", background="#ffffff", foreground="#173733",
                        font=("Segoe UI", 25, "bold"))
        style.configure("AuthCopy.TLabel", background="#ffffff", foreground="#71817c",
                        font=("Segoe UI", 9), wraplength=350)
        style.configure("AuthFoot.TLabel", background="#ffffff", foreground="#82918d",
                        font=("Segoe UI", 8))
        style.configure("Primary.TButton", background="#d9f078", foreground="#173733",
                        font=("Segoe UI", 10, "bold"), padding=(14, 12), borderwidth=0)
        style.map(
            "Primary.TButton",
            background=[("active", "#c9e45e"), ("pressed", "#b5d04e")],
            foreground=[("disabled", "#71817c")],
        )
        style.configure("Secondary.TButton", background="#eef3ef", foreground="#21423d",
                        font=("Segoe UI", 9, "bold"), padding=(12, 10), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#e2ebe4")])
        style.configure("Auth.TCombobox", padding=(10, 10), fieldbackground="#f6f8f6",
                        background="#f6f8f6", foreground="#183330", arrowcolor="#31544b")
        style.map("Auth.TCombobox", fieldbackground=[("readonly", "#f6f8f6")])
        style.configure("TEntry", padding=(10, 9), fieldbackground="#f7f9f7",
                        foreground="#183330", bordercolor="#e2e9e3",
                        lightcolor="#e2e9e3", darkcolor="#e2e9e3")
        style.configure("TRadiobutton", background="#ffffff", foreground="#52665f",
                        font=("Segoe UI", 9), padding=(5, 7))
        style.map("TRadiobutton", foreground=[("selected", "#173733")])
        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#29423b",
            rowheight=36,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#f0f4f0",
            foreground="#71817b",
            padding=(10, 11),
            font=("Segoe UI", 8, "bold"),
        )
        style.map("Treeview.Heading", background=[("active", "#e8efe9")])
        style.map("Treeview", background=[("selected", "#dcebd5")],
                  foreground=[("selected", "#173733")])
        style.configure("Vertical.TScrollbar", background="#f0f4f0",
                        troughcolor="#ffffff", borderwidth=0, arrowsize=12)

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
        page = ttk.Frame(self, style="App.TFrame", padding=(34, 22))
        page.pack(fill="both", expand=True)
        brand = ttk.Frame(page, style="BrandBar.TFrame", padding=(16, 12))
        brand.pack(fill="x", pady=(0, 28))
        ttk.Label(brand, text="CR", style="BrandBadge.TLabel").pack(side="left")
        brand_text = ttk.Frame(brand, style="BrandBar.TFrame")
        brand_text.pack(side="left", padx=(11, 0))
        ttk.Label(brand_text, text="CITYRIDE", style="BrandName.TLabel").pack(anchor="w")
        ttk.Label(brand_text, text="YOUR CITY. YOUR RIDE.", style="BrandTag.TLabel").pack(
            anchor="w", pady=(1, 0)
        )
        ttk.Label(page, text=title, style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text=subtitle, style="Subtitle.TLabel").pack(anchor="w", pady=(5, 22))
        return page

    @staticmethod
    def _metric_cards(
        parent: ttk.Frame, metrics: list[tuple[str, str, str]]
    ) -> list[ttk.Label]:
        row = ttk.Frame(parent, style="App.TFrame")
        row.pack(fill="x", pady=(0, 20))
        values = []
        for index, (label, value, note) in enumerate(metrics):
            card = ttk.Frame(row, style="Card.TFrame", padding=(17, 14))
            card.pack(side="left", fill="both", expand=True, padx=(0 if index == 0 else 10, 0))
            ttk.Label(card, text=label.upper(), style="MetricLabel.TLabel").pack(anchor="w")
            value_label = ttk.Label(card, text=value, style="MetricValue.TLabel")
            value_label.pack(anchor="w", pady=(6, 2))
            values.append(value_label)
            ttk.Label(card, text=note, style="CardMuted.TLabel").pack(anchor="w")
        return values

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
        frame.configure(style="Card.TFrame", padding=(12, 12, 12, 8))
        keys = [column[0] for column in columns]
        table = ttk.Treeview(frame, columns=keys, show="headings", height=height)
        table.tag_configure("pending", background="#fff8e6")
        table.tag_configure("assigned", background="#eef7eb")
        table.tag_configure("cancelled", background="#f7eeee", foreground="#866d6d")
        for key, heading, width in columns:
            table.heading(key, text=heading)
            table.column(key, width=width, minwidth=70, anchor="w")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y", padx=(5, 0))
        return table

    @staticmethod
    def _selected_id(table: ttk.Treeview) -> int | None:
        selection = table.selection()
        return int(selection[0]) if selection else None

    def show_initial_screen(self) -> None:
        self.show_login()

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
            text="Choose account section",
            style="Card.TLabel",
        ).pack(anchor="w", pady=(0, 6))

        role = tk.StringVar(value="Customer")
        role_row = ttk.Frame(auth_panel, style="Auth.TFrame")
        role_row.pack(fill="x", pady=(0, 8))

        role_action = ttk.Frame(auth_panel, style="Auth.TFrame")
        role_action.pack(fill="x")

        def update_role_section() -> None:
            for child in role_action.winfo_children():
                child.destroy()

            selected_role = role.get()
            if selected_role == "Customer":
                ttk.Button(
                    role_action,
                    text="Create a customer account",
                    style="Secondary.TButton",
                    command=self.show_customer_registration,
                ).pack(fill="x")
            elif selected_role == "Driver":
                ttk.Button(
                    role_action,
                    text="Create a driver account",
                    style="Secondary.TButton",
                    command=self.show_driver_registration,
                ).pack(fill="x")
            else:
                ttk.Button(
                    role_action,
                    text="Create an administrator account",
                    style="Secondary.TButton",
                    command=self.show_administrator_registration,
                ).pack(fill="x")

        for role_name in ("Customer", "Driver", "Administrator"):
            ttk.Radiobutton(
                role_row,
                text=role_name,
                value=role_name,
                variable=role,
                command=update_role_section,
            ).pack(side="left", expand=True, fill="x")

        username = self._entry(auth_panel, "Username")
        password = self._entry(auth_panel, "Password", show="●")
        password.bind("<Return>", lambda _event: sign_in())

        def sign_in() -> None:
            role_value = role.get().lower()
            try:
                self.current_user = self.auth.login(username.get(), password.get(), role_value)
            except (ValueError, DatabaseError, OSError) as error:
                messagebox.showerror("Sign in failed", str(error), parent=self)
                return
            self.show_dashboard()

        ttk.Button(
            auth_panel,
            text="Sign in",
            style="Primary.TButton",
            command=sign_in,
        ).pack(fill="x", pady=(22, 10))
        update_role_section()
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
        card.pack(anchor="n", fill="x", padx=220)

        name = self._entry(card, "Full name")
        username = self._entry(card, "Username")
        phone = self._entry(card, "Phone")
        password = self._entry(card, "Password (at least 8 characters)", show="●")

        def register() -> None:
            try:
                self.auth.register_customer(
                    username.get(), name.get(), phone.get(), password.get()
                )
            except (ValueError, OSError, DatabaseError) as error:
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

    def show_driver_registration(self) -> None:
        page = self._base_page(
            "Create a driver account",
            "Register to access trips assigned to you.",
        )
        card = ttk.Frame(page, style="Card.TFrame", padding=22)
        card.pack(anchor="n", fill="x", padx=220)

        name = self._entry(card, "Full name")
        username = self._entry(card, "Username")
        phone = self._entry(card, "Phone")
        password = self._entry(card, "Password (at least 8 characters)", show="●")

        def register() -> None:
            try:
                self.auth.create_driver(
                    username.get(), name.get(), phone.get(), password.get()
                )
            except (ValueError, OSError, DatabaseError) as error:
                messagebox.showerror("Registration failed", str(error), parent=self)
                return
            messagebox.showinfo(
                "Account created", "You can now sign in as a driver.", parent=self
            )
            self.show_login()

        ttk.Button(card, text="Create account", style="Accent.TButton", command=register).pack(
            fill="x", pady=(18, 8)
        )
        ttk.Button(card, text="Back to sign in", command=self.show_login).pack(fill="x")

    def show_administrator_registration(self) -> None:
        page = self._base_page(
            "Create an administrator account",
            "Register an account to manage bookings and drivers.",
        )
        card = ttk.Frame(page, style="Card.TFrame", padding=22)
        card.pack(anchor="n", fill="x", padx=220)

        name = self._entry(card, "Full name")
        username = self._entry(card, "Username")
        phone = self._entry(card, "Phone")
        password = self._entry(card, "Password (at least 8 characters)", show="●")

        def register() -> None:
            try:
                self.auth.register_administrator(
                    username.get(), name.get(), phone.get(), password.get()
                )
            except (ValueError, OSError, DatabaseError) as error:
                messagebox.showerror("Registration failed", str(error), parent=self)
                return
            messagebox.showinfo(
                "Account created",
                "You can now sign in as an administrator.",
                parent=self,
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
        toolbar = ttk.Frame(page, style="Card.TFrame", padding=(14, 10))
        toolbar.pack(fill="x", pady=(0, 18))
        initials = "".join(
            part[0] for part in user["full_name"].split()[:2] if part
        ).upper()
        ttk.Label(toolbar, text=initials or "CR", style="BrandBadge.TLabel").pack(
            side="left"
        )
        identity = ttk.Frame(toolbar, style="Card.TFrame")
        identity.pack(side="left", padx=(10, 0))
        ttk.Label(identity, text=user["full_name"], style="Card.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            identity, text=f"{user['role'].title()} account", style="CardMuted.TLabel"
        ).pack(anchor="w", pady=(2, 0))
        ttk.Button(toolbar, text="Sign out", command=self.sign_out).pack(side="right")
        return page

    def show_customer_dashboard(self) -> None:
        page = self._dashboard_page("Manage your upcoming and past taxi bookings.")
        metrics = self._metric_cards(
            page,
            [
                ("All bookings", "0", "Trips on your account"),
                ("Assigned", "0", "Your driver is confirmed"),
                ("Awaiting driver", "0", "Bookings still being matched"),
            ],
        )
        ttk.Label(page, text="YOUR BOOKINGS", style="Section.TLabel").pack(
            anchor="w", pady=(0, 3)
        )
        actions = ttk.Frame(page, style="Card.TFrame", padding=(10, 9))
        actions.pack(fill="x", pady=(9, 0))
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
            customer_bookings = self.database.list_customer_bookings(
                self.current_user["id"]
            )
            assigned = sum(
                booking["status"] == "assigned" for booking in customer_bookings
            )
            pending = sum(
                booking["status"] == "pending" for booking in customer_bookings
            )
            metrics[0].configure(text=str(len(customer_bookings)))
            metrics[1].configure(text=str(assigned))
            metrics[2].configure(text=str(pending))
            for booking in customer_bookings:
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
                    tags=(booking["status"],),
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
            previous_locations = [
                location
                for previous_booking in self.database.list_customer_bookings(
                    self.current_user["id"]
                )
                for location in (
                    previous_booking["pickup"],
                    previous_booking["destination"],
                )
            ]
            values = BookingDialog(
                self,
                self.bookings.default_pickup_time(),
                existing,
                previous_locations,
            ).result
            if values is None:
                return
            try:
                if booking_id is None:
                    self.bookings.create_booking(self.current_user["id"], **values)
                else:
                    self.bookings.update_booking(
                        booking_id, self.current_user["id"], **values
                    )
            except (ValueError, OSError, DatabaseError) as error:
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
            except (ValueError, OSError, DatabaseError) as error:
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
        metrics = self._metric_cards(
            page,
            [
                ("Assigned trips", "0", "Trips on your schedule"),
                ("Scheduled time", "0 min", "Estimated driving time"),
            ],
        )
        ttk.Label(page, text="YOUR SCHEDULE", style="Section.TLabel").pack(
            anchor="w", pady=(0, 3)
        )
        actions = ttk.Frame(page, style="Card.TFrame", padding=(10, 9))
        actions.pack(fill="x", pady=(9, 0))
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
            trips = self.database.list_driver_bookings(self.current_user["id"])
            metrics[0].configure(text=str(len(trips)))
            total_minutes = sum(trip["duration_minutes"] for trip in trips)
            metrics[1].configure(text=f"{total_minutes} min")
            for booking in trips:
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
        metrics = self._metric_cards(
            page,
            [
                ("Total bookings", "0", "Across all customers"),
                ("Awaiting driver", "0", "Bookings that need assigning"),
                ("Drivers", "0", "Drivers in your team"),
            ],
        )
        ttk.Label(page, text="BOOKING OPERATIONS", style="Section.TLabel").pack(
            anchor="w", pady=(0, 3)
        )
        actions = ttk.Frame(page, style="Card.TFrame", padding=(10, 9))
        actions.pack(fill="x", pady=(9, 0))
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
        ttk.Label(actions, text="Assign to", style="CardMuted.TLabel").pack(
            side="left", padx=(4, 8)
        )
        driver_choice = ttk.Combobox(
            actions, state="readonly", width=30, style="Auth.TCombobox"
        )
        driver_choice.pack(side="left", padx=(0, 8))

        def refresh() -> None:
            table.delete(*table.get_children())
            all_bookings = self.database.list_all_bookings()
            metrics[0].configure(text=str(len(all_bookings)))
            metrics[1].configure(
                text=str(sum(booking["status"] == "pending" for booking in all_bookings))
            )
            for booking in all_bookings:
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
                    tags=(booking["status"],),
                )
            drivers = self.database.list_drivers()
            metrics[2].configure(text=str(len(drivers)))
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
            except (ValueError, OSError, DatabaseError) as error:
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
    """Collect and return booking details without performing database work."""

    def __init__(
        self,
        parent: tk.Misc,
        default_time: str,
        booking: dict | None = None,
        locations: list[str] | None = None,
    ) -> None:
        super().__init__(parent)
        self.title("Update booking" if booking else "New booking")
        self.transient(parent)
        self.result: dict | None = None
        self.resizable(False, False)
        frame = ttk.Frame(self, style="Card.TFrame", padding=24)
        frame.pack(fill="both", expand=True)

        self.location_options = list(
            dict.fromkeys(
                [
                    *COMMON_LOCATION_SUGGESTIONS,
                    *(location for location in locations or [] if location.strip()),
                ]
            )
        )
        if booking:
            self.location_options = list(
                dict.fromkeys(
                    [booking["pickup"], booking["destination"], *self.location_options]
                )
            )
        self.pickup = self._location_field(frame, "Pickup location")
        self.destination = self._location_field(frame, "Destination")
        ttk.Label(
            frame,
            text="Type to autocomplete common places and your previous stops, or enter any full address.",
            style="CardMuted.TLabel",
            wraplength=420,
        ).pack(anchor="w", pady=(6, 12))

        ttk.Label(
            frame, text="Pickup date and time", style="Card.TLabel"
        ).pack(anchor="w", pady=(0, 4))
        date_row = ttk.Frame(frame, style="Card.TFrame")
        date_row.pack(fill="x", pady=(0, 10))
        self.pickup_at = ttk.Entry(date_row, width=28, state="readonly")
        self.pickup_at.pack(side="left", fill="x", expand=True)

        def choose_date_time() -> None:
            selected = DateTimeDialog(self, self.pickup_at.get()).result
            if selected is None:
                return
            self.pickup_at.configure(state="normal")
            self.pickup_at.delete(0, "end")
            self.pickup_at.insert(0, selected)
            self.pickup_at.configure(state="readonly")

        ttk.Button(
            date_row,
            text="Choose date & time",
            style="Secondary.TButton",
            command=choose_date_time,
        ).pack(side="left", padx=(8, 0))
        ttk.Label(
            frame,
            text="Estimated trip duration in minutes",
            style="Card.TLabel",
        ).pack(
            anchor="w", pady=(0, 4)
        )
        self.duration = ttk.Entry(frame, width=45)
        self.duration.pack(fill="x", pady=(0, 14))
        ttk.Label(
            frame,
            text="Times use your local timezone. Enter a future pickup time.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        if booking:
            self.pickup.insert(0, booking["pickup"])
            self.destination.insert(0, booking["destination"])
            self.pickup_at.configure(state="normal")
            self.pickup_at.insert(0, booking["pickup_at"])
            self.pickup_at.configure(state="readonly")
            self.duration.insert(0, str(booking["duration_minutes"]))
        else:
            self.pickup_at.configure(state="normal")
            self.pickup_at.insert(0, default_time)
            self.pickup_at.configure(state="readonly")
            self.duration.insert(0, "60")

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Save", command=self._save).pack(side="right")
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))
        self.grab_set()
        self.pickup.focus_set()
        parent.wait_window(self)

    def _location_field(self, parent: ttk.Frame, label: str) -> ttk.Combobox:
        ttk.Label(parent, text=label, style="Card.TLabel").pack(
            anchor="w", pady=(0, 4)
        )
        field = ttk.Combobox(
            parent,
            values=self.location_options,
            state="normal",
            style="Auth.TCombobox",
        )
        field.pack(fill="x", pady=(0, 10))
        field.bind("<KeyRelease>", lambda event: self._filter_locations(field, event))
        return field

    def _filter_locations(
        self, field: ttk.Combobox, event: tk.Event
    ) -> None:
        if event.keysym in {
            "Up",
            "Down",
            "Left",
            "Right",
            "Return",
            "Escape",
            "Tab",
        }:
            return
        query = field.get().casefold()
        matches = [
            location
            for location in self.location_options
            if query in location.casefold()
        ]
        field.configure(values=matches)
        # Complete matching prefixes while keeping unmatched custom locations editable.
        prefix_match = next(
            (
                location
                for location in self.location_options
                if location.casefold().startswith(query)
            ),
            None,
        )
        if query and prefix_match and event.keysym not in {"BackSpace", "Delete"}:
            field.set(prefix_match)
            field.icursor(len(query))
            field.selection_range(len(query), "end")

    def _save(self) -> None:
        self.result = {
            "pickup": self.pickup.get(),
            "destination": self.destination.get(),
            "pickup_at": self.pickup_at.get(),
            "duration_minutes": self.duration.get(),
        }
        self.destroy()


class DateTimeDialog(tk.Toplevel):
    """Return a future local pickup date and time selected from a calendar."""

    def __init__(self, parent: tk.Misc, current_value: str) -> None:
        super().__init__(parent)
        self.title("Choose pickup date and time")
        self.transient(parent)
        self.resizable(False, False)
        self.result: str | None = None
        try:
            selected = datetime.strptime(current_value, "%Y-%m-%d %H:%M")
        except ValueError:
            selected = datetime.now().replace(second=0, microsecond=0) + timedelta(hours=1)
        if selected <= datetime.now():
            selected = datetime.now().replace(second=0, microsecond=0) + timedelta(hours=1)
        self.selected_date = selected.date()
        self.displayed_month = self.selected_date.replace(day=1)

        frame = ttk.Frame(self, style="Card.TFrame", padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Select a pickup date", style="AuthTitle.TLabel").pack(
            anchor="w", pady=(0, 14)
        )

        month_row = ttk.Frame(frame, style="Card.TFrame")
        month_row.pack(fill="x", pady=(0, 8))
        self.previous_button = ttk.Button(
            month_row, text="<", width=4, command=lambda: self._change_month(-1)
        )
        self.previous_button.pack(side="left")
        self.month_label = ttk.Label(
            month_row, style="Card.TLabel", font=("Segoe UI", 11, "bold")
        )
        self.month_label.pack(side="left", expand=True)
        ttk.Button(
            month_row, text=">", width=4, command=lambda: self._change_month(1)
        ).pack(side="right")

        self.calendar_frame = ttk.Frame(frame, style="Card.TFrame")
        self.calendar_frame.pack(fill="x")
        self._render_calendar()

        time_row = ttk.Frame(frame, style="Card.TFrame")
        time_row.pack(fill="x", pady=(16, 8))
        ttk.Label(time_row, text="Time (24-hour)", style="Card.TLabel").pack(
            side="left", padx=(0, 10)
        )
        self.hour = tk.StringVar(value=f"{selected.hour:02}")
        self.minute = tk.StringVar(value=f"{selected.minute:02}")
        ttk.Combobox(
            time_row,
            textvariable=self.hour,
            values=[f"{hour:02}" for hour in range(24)],
            state="readonly",
            width=4,
            style="Auth.TCombobox",
        ).pack(side="left")
        ttk.Label(time_row, text=":", style="Card.TLabel").pack(side="left", padx=3)
        minutes = list(range(0, 60, 5))
        if selected.minute not in minutes:
            minutes.append(selected.minute)
            minutes.sort()
        ttk.Combobox(
            time_row,
            textvariable=self.minute,
            values=[f"{minute:02}" for minute in minutes],
            state="readonly",
            width=4,
            style="Auth.TCombobox",
        ).pack(side="left")
        for child in time_row.winfo_children():
            if isinstance(child, ttk.Combobox):
                child.bind("<<ComboboxSelected>>", self._update_confirm_state)

        self.time_hint = ttk.Label(
            frame, style="CardMuted.TLabel", wraplength=330
        )
        self.time_hint.pack(anchor="w", pady=(2, 12))
        buttons = ttk.Frame(frame, style="Card.TFrame")
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right")
        self.confirm_button = ttk.Button(
            buttons,
            text="Use this time",
            style="Primary.TButton",
            command=self._confirm,
        )
        self.confirm_button.pack(side="right", padx=(0, 8))
        self._update_confirm_state()
        self.grab_set()
        parent.wait_window(self)

    def _change_month(self, offset: int) -> None:
        month = self.displayed_month.month + offset
        year = self.displayed_month.year
        if month < 1:
            month, year = 12, year - 1
        elif month > 12:
            month, year = 1, year + 1
        self.displayed_month = date(year, month, 1)
        self._render_calendar()

    def _render_calendar(self) -> None:
        for child in self.calendar_frame.winfo_children():
            child.destroy()
        self.month_label.configure(
            text=f"{calendar.month_name[self.displayed_month.month]} "
            f"{self.displayed_month.year}"
        )
        current_month = date.today().replace(day=1)
        self.previous_button.configure(
            state="disabled" if self.displayed_month <= current_month else "normal"
        )
        for column, weekday in enumerate(calendar.day_abbr):
            ttk.Label(
                self.calendar_frame,
                text=weekday,
                style="CardMuted.TLabel",
                anchor="center",
            ).grid(row=0, column=column, sticky="nsew", padx=2, pady=(0, 5))
            self.calendar_frame.columnconfigure(column, weight=1)
        month_weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(
            self.displayed_month.year, self.displayed_month.month
        )
        for row, week in enumerate(month_weeks, start=1):
            for column, day_number in enumerate(week):
                if day_number == 0:
                    continue
                day = date(
                    self.displayed_month.year,
                    self.displayed_month.month,
                    day_number,
                )
                button = ttk.Button(
                    self.calendar_frame,
                    text=str(day_number),
                    width=3,
                    style=(
                        "Primary.TButton"
                        if day == self.selected_date
                        else "TButton"
                    ),
                    command=lambda selected_day=day: self._select_day(selected_day),
                )
                # Past dates cannot satisfy the booking service's future-time rule.
                if day < date.today():
                    button.configure(state="disabled")
                button.grid(row=row, column=column, sticky="nsew", padx=2, pady=2)

    def _select_day(self, selected_day: date) -> None:
        self.selected_date = selected_day
        self._render_calendar()
        self._update_confirm_state()

    def _update_confirm_state(self, _event: tk.Event | None = None) -> None:
        selected_time = datetime.strptime(
            f"{self.hour.get()}:{self.minute.get()}", "%H:%M"
        ).time()
        pickup_at = datetime.combine(self.selected_date, selected_time)
        # Mirror BookingService validation so the user cannot confirm a past pickup.
        is_future = pickup_at > datetime.now()
        self.confirm_button.configure(state="normal" if is_future else "disabled")
        self.time_hint.configure(
            text=(
                "Pickup time is shown in your local timezone."
                if is_future
                else "Choose a future date and time."
            )
        )

    def _confirm(self) -> None:
        self._update_confirm_state()
        if str(self.confirm_button["state"]) == "disabled":
            return
        self.result = (
            f"{self.selected_date:%Y-%m-%d} {self.hour.get()}:{self.minute.get()}"
        )
        self.destroy()


class DriverDialog(tk.Toplevel):
    """Collect driver account details for the administrator dashboard."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.title("Add driver")
        self.transient(parent)
        self.result: dict | None = None
        self.resizable(False, False)
        frame = ttk.Frame(self, style="Card.TFrame", padding=24)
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

