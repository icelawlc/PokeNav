"""
File: trainers_view.py
Owner: Enrique Mateo A. Cruz
Purpose: 
"""

from datetime import date
from tkinter import ttk, messagebox

import customtkinter as ctk

from models import user_dao

TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT = "#EC4899"          
ACCENT_HOVER = "#DB2777"
DANGER = "#EF4444"
FIELD_BG = "#0F172A"
ALL_TOWNS = "All hometowns"

COLUMNS = [  # (dict key from the DAO, heading, width)
    ("user_id", "ID", 50),
    ("last_name", "LAST NAME", 140),
    ("first_name", "FIRST NAME", 140),
    ("hometown", "HOMETOWN", 150),
    ("registration_date", "REGISTERED", 110),
]


def parse_date(text, field_name):
    """'' -> None, 'YYYY-MM-DD' -> date. Raises ValueError with a readable message."""
    text = text.strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"{field_name} must be YYYY-MM-DD (e.g. 2026-11-23).")


class TrainersView(ctk.CTkFrame):
    def __init__(self, master, font_md, font_sm, status_callback=None):
        super().__init__(master, fg_color="transparent")
        self.font_md = font_md
        self.font_sm = font_sm
        self.status = status_callback or (lambda msg: None)
        self.selected_id = None  # user_id of the row picked in the table

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_filter_bar()
        self._build_table()
        self._build_form()

        self.refresh_hometowns()
        self.run_search()

    # ------------------------------------------------------------------ 
    # Layout
    # ------------------------------------------------------------------ 


    def _entry(self, parent, placeholder, width):
        return ctk.CTkEntry(parent, placeholder_text=placeholder, width=width,
                            font=self.font_sm, fg_color=FIELD_BG, corner_radius=0)

    def _button(self, parent, text, command, color=ACCENT, hover=ACCENT_HOVER, width=90):
        return ctk.CTkButton(parent, text=text, command=command, width=width,
                             font=self.font_sm, corner_radius=0,
                             fg_color=color, hover_color=hover, text_color=FIELD_BG)

    def _build_filter_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        # widths kept small enough to fit the window at min size
        self.f_name = self._entry(bar, "Name", 110)
        self.f_town = ctk.CTkComboBox(bar, values=[ALL_TOWNS], width=140, font=self.font_sm,
                                      corner_radius=0, fg_color=FIELD_BG, state="readonly")
        self.f_from = self._entry(bar, "From YYYY-MM-DD", 115)
        self.f_to = self._entry(bar, "To YYYY-MM-DD", 115)

        for widget in (self.f_name, self.f_town, self.f_from, self.f_to):
            widget.pack(side="left", padx=(0, 6))

        self._button(bar, "SEARCH", self.run_search, width=75).pack(side="left", padx=(0, 6))
        self._button(bar, "CLEAR", self.clear_filters, color=TEXT_MUTED,
                     hover="#64748B", width=70).pack(side="left")

        # pressing Enter in a filter box searches too
        for entry in (self.f_name, self.f_from, self.f_to):
            entry.bind("<Return>", lambda e: self.run_search())

    def _build_table(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Trainers.Treeview", background="#162238", fieldbackground="#162238",
                        foreground=TEXT_LIGHT, rowheight=24, borderwidth=0)
        style.configure("Trainers.Treeview.Heading", background=FIELD_BG,
                        foreground=ACCENT, relief="flat")
        style.map("Trainers.Treeview", background=[("selected", ACCENT)],
                  foreground=[("selected", FIELD_BG)])

        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=1, column=0, sticky="nsew")
        holder.grid_columnconfigure(0, weight=1)
        holder.grid_rowconfigure(0, weight=1)

        self.table = ttk.Treeview(holder, columns=[c[0] for c in COLUMNS],
                                  show="headings", style="Trainers.Treeview",
                                  selectmode="browse")
        for key, heading, width in COLUMNS:
            self.table.heading(key, text=heading, command=lambda k=key: self.sort_by(k))
            self.table.column(key, width=width, anchor="w")
        self.table.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.table.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scroll.set)

        self.table.bind("<<TreeviewSelect>>", self.on_row_selected)
        self.sort_column, self.sort_desc = "user_id", False

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", pady=(8, 0))

        ctk.CTkLabel(form, text="TRAINER", font=self.font_sm,
                     text_color=TEXT_MUTED).pack(side="left", padx=(0, 8))
        self.e_last = self._entry(form, "Last name", 120)
        self.e_first = self._entry(form, "First name", 120)
        self.e_town = self._entry(form, "Hometown", 120)
        self.e_date = self._entry(form, "Reg. date (blank = today)", 170)
        for widget in (self.e_last, self.e_first, self.e_town, self.e_date):
            widget.pack(side="left", padx=(0, 6))

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.grid(row=3, column=0, sticky="w", pady=(6, 0))
        self._button(buttons, "ADD", self.add_trainer).pack(side="left", padx=(0, 6))
        self._button(buttons, "UPDATE", self.update_trainer).pack(side="left", padx=(0, 6))
        self._button(buttons, "DELETE", self.delete_trainer, color=DANGER,
                     hover="#B91C1C").pack(side="left", padx=(0, 6))
        self._button(buttons, "NEW / CLEAR", self.clear_form, color=TEXT_MUTED,
                     hover="#64748B", width=110).pack(side="left")

    # ------------------------------------------------------------------ 
    # read/filter
    # ------------------------------------------------------------------ 

    def run_search(self):
        """Read the filter bar, ask the DAO for matching users, show them."""
        try:
            date_from = parse_date(self.f_from.get(), "From date")
            date_to = parse_date(self.f_to.get(), "To date")
            town = self.f_town.get()
            rows = user_dao.filter_users(
                name=self.f_name.get().strip() or None,
                hometown=None if town == ALL_TOWNS else town,
                registered_from=date_from,
                registered_to=date_to,
                sort_by=self.sort_column,
                descending=self.sort_desc,
            )
        except ValueError as e:
            self.status(str(e))
            return
        except Exception as e:  
            self.status(f"Database error: {e}")
            return

        self.show_rows(rows)
        self.status(f"{len(rows)} trainer(s) found.")

    def show_rows(self, rows):
        self.table.delete(*self.table.get_children())
        for row in rows:
            values = [row[key] if row[key] is not None else "" for key, _, _ in COLUMNS]
            self.table.insert("", "end", iid=str(row["user_id"]), values=values)

        # refreshing the table drops the highlight, puts it back on the trainer
        if self.selected_id is not None and self.table.exists(str(self.selected_id)):
            self.table.selection_set(str(self.selected_id))
            self.table.see(str(self.selected_id))

    def sort_by(self, column):
        """Clicking a heading sorts by it; clicking again flips the order."""
        if self.sort_column == column:
            self.sort_desc = not self.sort_desc
        else:
            self.sort_column, self.sort_desc = column, False
        self.run_search()

    def clear_filters(self):
        for entry in (self.f_name, self.f_from, self.f_to):
            entry.delete(0, "end")
        self.f_town.set(ALL_TOWNS)
        self.run_search()

    def refresh_hometowns(self):
        try:
            towns = user_dao.get_all_hometowns()
        except Exception:
            towns = []
        self.f_town.configure(values=[ALL_TOWNS] + towns)
        if self.f_town.get() not in [ALL_TOWNS] + towns:
            self.f_town.set(ALL_TOWNS)

    # ------------------------------------------------------------------ 
    # form helpers
    # ------------------------------------------------------------------ 

    def on_row_selected(self, _event=None):
        """Copy the clicked row into the form so it can be edited or deleted."""
        picked = self.table.selection()
        if not picked or int(picked[0]) == self.selected_id:
            return  
            # if nothing picked or same trainer, keep any unsaved typing
        self.selected_id = int(picked[0])
        try:
            user = user_dao.get_user_by_id(self.selected_id)
        except Exception as e:
            self.status(f"Database error: {e}")
            return
        if user is None:
            self.status(f"Trainer #{self.selected_id} no longer exists.")
            return
        for entry, key in ((self.e_last, "last_name"), (self.e_first, "first_name"),
                           (self.e_town, "hometown"), (self.e_date, "registration_date")):
            entry.delete(0, "end")
            if user[key] is not None:
                entry.insert(0, str(user[key]))
        self.status(f"Selected trainer #{self.selected_id}.")

    def read_form(self):
        """Return the form's values, or raise ValueError if something's wrong."""
        last = self.e_last.get().strip()
        first = self.e_first.get().strip()
        if not last or not first:
            raise ValueError("First and last name are required.")
        return {
            "last_name": last,
            "first_name": first,
            "hometown": self.e_town.get().strip() or None,
            "registration_date": parse_date(self.e_date.get(), "Registration date"),
        }

    def clear_form(self):
        for entry in (self.e_last, self.e_first, self.e_town, self.e_date):
            entry.delete(0, "end")
        self.selected_id = None
        self.table.selection_remove(*self.table.selection())
        self.status("Form cleared. Fill it in and press ADD for a new trainer.")

    def after_change(self, message):
        self.refresh_hometowns()
        self.run_search()
        self.status(message)

    # ------------------------------------------------------------------ 
    # add/update/delete
    # ------------------------------------------------------------------ 


    def add_trainer(self):
        try:
            data = self.read_form()
            new_id = user_dao.add_user(**data)
        except ValueError as e:
            self.status(str(e))
            return
        except Exception as e:
            self.status(f"Could not add trainer: {e}")
            return
        self.clear_form()
        self.after_change(f"Added {data['first_name']} {data['last_name']} as trainer #{new_id}.")

    def update_trainer(self):
        if self.selected_id is None:
            self.status("Select a trainer in the table first.")
            return
        try:
            data = self.read_form()
            # blank date box on UPDATE = keep the current date (this is so it doesn't wipe)
            if data["registration_date"] is None:
                del data["registration_date"]
            changed = user_dao.update_user(self.selected_id, **data)
        except ValueError as e:
            self.status(str(e))
            return
        except Exception as e:
            self.status(f"Could not update trainer: {e}")
            return
        self.after_change(f"Trainer #{self.selected_id} updated." if changed
                          else "Nothing changed.")

    def delete_trainer(self):
        if self.selected_id is None:
            self.status("Select a trainer in the table first.")
            return
        name = f"{self.e_first.get()} {self.e_last.get()}".strip()
        if not messagebox.askyesno(
            "Delete trainer",
            f"Delete trainer #{self.selected_id} ({name})?\n\n"
            "Their target and caught Pokémon records will be deleted too.",
        ):
            return
        try:
            user_dao.delete_user(self.selected_id)
        except Exception as e:
            self.status(f"Could not delete trainer: {e}")
            return
        deleted = self.selected_id
        self.clear_form()
        self.after_change(f"Trainer #{deleted} deleted.")

    #PLS CHECK FOR ERRORS