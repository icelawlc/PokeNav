
"""
File: locations_view.py
Owner: Robin Luis D. Dela Cruz
Purpose: GUI for managing and filtering Location records.
"""

from tkinter import ttk, messagebox

import customtkinter as ctk

from models import location_dao


TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT = "#3B82F6"
ACCENT_HOVER = "#2563EB"
DANGER = "#EF4444"
FIELD_BG = "#0F172A"

ALL_TYPES = "All types"
ALL_REGIONS = "All regions"

COLUMNS = [
    ("location_code", "CODE", 100),
    ("location_name", "LOCATION NAME", 220),
    ("location_type", "TYPE", 130),
    ("region", "REGION", 130),
]


class LocationsView(ctk.CTkFrame):

    def __init__(self, master, font_md, font_sm, status_callback=None):
        super().__init__(master, fg_color="transparent")

        self.font_md = font_md
        self.font_sm = font_sm
        self.status = status_callback or (lambda msg: None)

        self.selected_code = None
        self.sort_column = "location_code"
        self.sort_desc = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_filter_bar()
        self._build_table()
        self._build_form()

        self.refresh_dropdowns()
        self.run_search()

    # ------------------------------------------------------------------
    # Layout helpers
    # ------------------------------------------------------------------

    def _entry(self, parent, placeholder, width):
        return ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            width=width,
            font=self.font_sm,
            fg_color=FIELD_BG,
            corner_radius=0
        )

    def _button(self, parent, text, command,
                color=ACCENT, hover=ACCENT_HOVER, width=90):

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=width,
            font=self.font_sm,
            corner_radius=0,
            fg_color=color,
            hover_color=hover,
            text_color=FIELD_BG
        )

    # ------------------------------------------------------------------
    # Filter bar
    # ------------------------------------------------------------------

    def _build_filter_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        self.f_code = self._entry(bar, "Code", 85)
        self.f_name = self._entry(bar, "Location name", 125)

        self.f_type = ctk.CTkComboBox(
            bar,
            values=[ALL_TYPES],
            width=110,
            font=self.font_sm,
            corner_radius=0,
            fg_color=FIELD_BG,
            state="readonly"
        )

        self.f_region = ctk.CTkComboBox(
            bar,
            values=[ALL_REGIONS],
            width=110,
            font=self.font_sm,
            corner_radius=0,
            fg_color=FIELD_BG,
            state="readonly"
        )

        for widget in (
            self.f_code,
            self.f_name,
            self.f_type,
            self.f_region
        ):
            widget.pack(side="left", padx=(0, 6))

        self._button(
            bar, "SEARCH", self.run_search, width=75
        ).pack(side="left", padx=(0, 6))

        self._button(
            bar, "CLEAR", self.clear_filters,
            color=TEXT_MUTED, hover="#64748B", width=70
        ).pack(side="left")

        self.f_code.bind("<Return>", lambda e: self.run_search())
        self.f_name.bind("<Return>", lambda e: self.run_search())

    # ------------------------------------------------------------------
    # Location table
    # ------------------------------------------------------------------

    def _build_table(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure(
            "Locations.Treeview",
            background="#162238",
            fieldbackground="#162238",
            foreground=TEXT_LIGHT,
            rowheight=24,
            borderwidth=0
        )

        style.configure(
            "Locations.Treeview.Heading",
            background=FIELD_BG,
            foreground=ACCENT,
            relief="flat"
        )

        style.map(
            "Locations.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", FIELD_BG)]
        )

        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=1, column=0, sticky="nsew")

        holder.grid_columnconfigure(0, weight=1)
        holder.grid_rowconfigure(0, weight=1)

        self.table = ttk.Treeview(
            holder,
            columns=[c[0] for c in COLUMNS],
            show="headings",
            style="Locations.Treeview",
            selectmode="browse"
        )

        for key, heading, width in COLUMNS:
            self.table.heading(
                key,
                text=heading,
                command=lambda k=key: self.sort_by(k)
            )

            self.table.column(key, width=width, anchor="w")

        self.table.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(
            holder,
            orient="vertical",
            command=self.table.yview
        )

        scroll.grid(row=0, column=1, sticky="ns")

        self.table.configure(yscrollcommand=scroll.set)

        self.table.bind(
            "<<TreeviewSelect>>",
            self.on_row_selected
        )

    # ------------------------------------------------------------------
    # Input form and CRUD buttons
    # ------------------------------------------------------------------

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", pady=(8, 0))

        ctk.CTkLabel(
            form,
            text="LOCATION",
            font=self.font_sm,
            text_color=TEXT_MUTED
        ).pack(side="left", padx=(0, 8))

        self.e_code = self._entry(form, "Code", 90)
        self.e_name = self._entry(form, "Location name", 170)
        self.e_type = self._entry(form, "Type", 110)
        self.e_region = self._entry(form, "Region", 110)

        for widget in (
            self.e_code,
            self.e_name,
            self.e_type,
            self.e_region
        ):
            widget.pack(side="left", padx=(0, 6))

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.grid(row=3, column=0, sticky="w", pady=(6, 0))

        self._button(
            buttons, "ADD", self.add_location
        ).pack(side="left", padx=(0, 6))

        self._button(
            buttons, "UPDATE", self.update_location
        ).pack(side="left", padx=(0, 6))

        self._button(
            buttons, "DELETE", self.delete_location,
            color=DANGER, hover="#B91C1C"
        ).pack(side="left", padx=(0, 6))

        self._button(
            buttons, "NEW / CLEAR", self.clear_form,
            color=TEXT_MUTED, hover="#64748B", width=110
        ).pack(side="left")

    # ------------------------------------------------------------------
    # Read and filter records
    # ------------------------------------------------------------------

    def run_search(self):
        try:
            location_type = self.f_type.get()
            region = self.f_region.get()

            rows = location_dao.filter_locations(
                location_code=self.f_code.get().strip() or None,
                name=self.f_name.get().strip() or None,
                location_type=None if location_type == ALL_TYPES
                else location_type,
                region=None if region == ALL_REGIONS else region,
                sort_by=self.sort_column,
                descending=self.sort_desc
            )

        except Exception as e:
            self.status(f"Database error: {e}")
            return

        self.show_rows(rows)
        self.status(f"{len(rows)} location(s) found.")

    def show_rows(self, rows):
        self.table.delete(*self.table.get_children())

        for row in rows:
            values = [
                row[key] if row[key] is not None else ""
                for key, _, _ in COLUMNS
            ]

            self.table.insert(
                "",
                "end",
                iid=str(row["location_code"]),
                values=values
            )

        if self.selected_code is not None:
            if self.table.exists(self.selected_code):
                self.table.selection_set(self.selected_code)
                self.table.see(self.selected_code)
            else:
                self.clear_form()

    def sort_by(self, column):
        if self.sort_column == column:
            self.sort_desc = not self.sort_desc
        else:
            self.sort_column = column
            self.sort_desc = False

        self.run_search()

    def clear_filters(self):
        self.f_code.delete(0, "end")
        self.f_name.delete(0, "end")

        self.f_type.set(ALL_TYPES)
        self.f_region.set(ALL_REGIONS)

        self.run_search()

    def refresh_dropdowns(self):
        try:
            types = location_dao.get_all_location_types()
            regions = location_dao.get_all_regions()

        except Exception as e:
            self.status(f"Database error: {e}")
            return

        self.f_type.configure(values=[ALL_TYPES] + types)
        self.f_region.configure(values=[ALL_REGIONS] + regions)

        if self.f_type.get() not in [ALL_TYPES] + types:
            self.f_type.set(ALL_TYPES)

        if self.f_region.get() not in [ALL_REGIONS] + regions:
            self.f_region.set(ALL_REGIONS)

    # ------------------------------------------------------------------
    # Form helpers
    # ------------------------------------------------------------------

    def on_row_selected(self, _event=None):
        picked = self.table.selection()

        if not picked or picked[0] == self.selected_code:
            return

        code = picked[0]

        try:
            location = location_dao.get_location_by_code(code)

        except Exception as e:
            self.status(f"Database error: {e}")
            return

        if location is None:
            self.status("Location no longer exists.")
            return

        self.selected_code = code

        self.e_code.configure(state="normal")

        for entry, key in (
            (self.e_code, "location_code"),
            (self.e_name, "location_name"),
            (self.e_type, "location_type"),
            (self.e_region, "region")
        ):
            entry.delete(0, "end")

            if location[key] is not None:
                entry.insert(0, str(location[key]))

        # Primary key cannot be edited.
        self.e_code.configure(state="disabled")

        self.status(f"Selected location {self.selected_code}.")

    def read_form(self):
        code = self.e_code.get().strip()
        name = self.e_name.get().strip()
        location_type = self.e_type.get().strip()
        region = self.e_region.get().strip()

        if not code or not name:
            raise ValueError("Location code and name are required.")

        if len(code) > 10:
            raise ValueError("Location code must not exceed 10 characters.")

        if len(name) > 50:
            raise ValueError("Location name must not exceed 50 characters.")

        if len(location_type) > 20:
            raise ValueError("Location type must not exceed 20 characters.")

        if len(region) > 20:
            raise ValueError("Region must not exceed 20 characters.")

        return {
            "location_code": code,
            "location_name": name,
            "location_type": location_type or None,
            "region": region or None
        }

    def clear_form(self):
        self.selected_code = None

        self.e_code.configure(state="normal")

        for entry in (
            self.e_code,
            self.e_name,
            self.e_type,
            self.e_region
        ):
            entry.delete(0, "end")

        for item in self.table.selection():
            self.table.selection_remove(item)

        self.status("Ready for a new location.")

    def after_change(self, message):
        self.refresh_dropdowns()
        self.run_search()
        self.status(message)

    # ------------------------------------------------------------------
    # Create location
    # ------------------------------------------------------------------

    def add_location(self):
        if self.selected_code is not None:
            self.status("Click NEW / CLEAR before adding a location.")
            return

        try:
            data = self.read_form()

            if location_dao.get_location_by_code(data["location_code"]):
                self.status("Location code already exists.")
                return

            added = location_dao.add_location(**data)

        except ValueError as e:
            self.status(str(e))
            return

        except Exception as e:
            self.status(f"Could not add location: {e}")
            return

        if added:
            self.clear_form()
            self.after_change(
                f"Location {data['location_code']} added."
            )
        else:
            self.status("No location was added.")

    # ------------------------------------------------------------------
    # Update location
    # ------------------------------------------------------------------

    def update_location(self):
        if self.selected_code is None:
            self.status("Select a location in the table first.")
            return

        try:
            data = self.read_form()

            changed = location_dao.update_location(
                self.selected_code,
                location_name=data["location_name"],
                location_type=data["location_type"],
                region=data["region"]
            )

        except ValueError as e:
            self.status(str(e))
            return

        except Exception as e:
            self.status(f"Could not update location: {e}")
            return

        if changed:
            self.after_change(
                f"Location {self.selected_code} updated."
            )
        else:
            self.status("Nothing changed.")

    # ------------------------------------------------------------------
    # Delete location
    # ------------------------------------------------------------------

    def delete_location(self):
        if self.selected_code is None:
            self.status("Select a location in the table first.")
            return

        code = self.selected_code
        name = self.e_name.get()

        confirmed = messagebox.askyesno(
            "Delete location",
            f"Delete location {code} ({name})?\n\n"
            "Locations with existing encounter records cannot be deleted."
        )

        if not confirmed:
            return

        try:
            deleted = location_dao.delete_location(code)

        except Exception as e:
            if getattr(e, "errno", None) == 1451:
                self.status("Cannot delete: location has encounter records.")
            else:
                self.status(f"Could not delete location: {e}")
            return

        if deleted:
            self.clear_form()
            self.after_change(f"Location {code} deleted.")
        else:
            self.status("No location was deleted.")
