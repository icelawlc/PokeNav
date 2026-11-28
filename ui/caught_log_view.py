
"""
File: caught_log_view.py
Owner: Robin Dela Cruz
Purpose: Provides the graphical interface for managing
User Caught Pokémon records.
"""

from datetime import date
from tkinter import ttk, messagebox

import customtkinter as ctk

from models import caught_dao


TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT = "#8B5CF6"
ACCENT_HOVER = "#7C3AED"
DANGER = "#EF4444"
FIELD_BG = "#0F172A"


class CaughtLogView(ctk.CTkFrame):

    COLUMNS = (
        ("user_id", "TRAINER ID", 90),
        ("trainer_name", "TRAINER NAME", 180),
        ("pokedex_num", "DEX #", 80),
        ("pokemon_name", "POKÉMON", 150),
        ("date_caught", "DATE CAUGHT", 130)
    )

    def __init__(self, master, font_md, font_sm,
                 status_callback=None):

        super().__init__(
            master,
            fg_color="transparent",
            corner_radius=0
        )

        self.font_md = font_md
        self.font_sm = font_sm
        self.status = status_callback or (lambda msg: None)

        self.selected_caught = None
        self.sort_by = "user_id"
        self.descending = False

        self.trainers = {}
        self.pokemon = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.build_filters()
        self.build_table()
        self.build_form()
        self.build_buttons()

        self.refresh_dropdowns()
        self.clear_form()
        self.run_search()

    # --------------------------------------------------
    # Widget Helpers
    # --------------------------------------------------

    def _button(self, parent, text, command,
                color=ACCENT, hover=ACCENT_HOVER):

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            font=self.font_sm,
            fg_color=color,
            hover_color=hover,
            text_color=FIELD_BG,
            corner_radius=0,
            width=100
        )

    def _combo(self, parent, values):

        return ctk.CTkComboBox(
            parent,
            values=values,
            font=self.font_sm,
            dropdown_font=self.font_sm,
            fg_color=FIELD_BG,
            border_color=TEXT_MUTED,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            corner_radius=0,
            state="readonly"
        )

    # --------------------------------------------------
    # Filter Bar
    # --------------------------------------------------

    def build_filters(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        frame.grid(
            row=0, column=0,
            sticky="ew", padx=10, pady=10
        )

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)

        self.filter_trainer = self._combo(
            frame, ["All Trainers"]
        )

        self.filter_trainer.grid(
            row=0, column=0,
            sticky="ew", padx=4
        )

        self.filter_pokemon = self._combo(
            frame, ["All Pokémon"]
        )

        self.filter_pokemon.grid(
            row=0, column=1,
            sticky="ew", padx=4
        )

        self.filter_date = ctk.CTkEntry(frame, font=self.font_sm,
                                        placeholder_text="YYYY-MM-DD",
                                        fg_color=FIELD_BG, width=125)
        self.filter_date.grid(row=0, column=2, padx=4, sticky="ew")

        self._button(
            frame, "SEARCH", self.run_search
        ).grid(row=0, column=3, padx=4)

        self._button(
            frame, "CLEAR", self.clear_filters,
            TEXT_MUTED, "#64748B"
        ).grid(row=0, column=4, padx=4)

    # --------------------------------------------------
    # Records Table
    # --------------------------------------------------

    def build_table(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        frame.grid(
            row=1, column=0,
            sticky="nsew", padx=10, pady=5
        )

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")

        style.configure(
            "Caughts.Treeview",
            background="#162238",
            foreground=TEXT_LIGHT,
            fieldbackground="#162238",
            rowheight=24,
            borderwidth=0
        )

        style.configure(
            "Caughts.Treeview.Heading",
            background=FIELD_BG,
            foreground=ACCENT,
            relief="flat"
        )

        style.map(
            "Caughts.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", FIELD_BG)]
        )

        column_names = [
            column[0] for column in self.COLUMNS
        ]

        self.table = ttk.Treeview(
            frame,
            columns=column_names,
            show="headings",
            selectmode="browse",
            style="Caughts.Treeview"
        )

        for key, heading, width in self.COLUMNS:

            self.table.heading(
                key,
                text=heading,
                command=lambda col=key: self.sort_table(col)
            )

            self.table.column(
                key,
                width=width,
                minwidth=60,
                anchor="center"
            )

        self.table.grid(
            row=0, column=0,
            sticky="nsew"
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.table.yview
        )

        scrollbar.grid(
            row=0, column=1,
            sticky="ns"
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.on_row_selected
        )

    # --------------------------------------------------
    # Input Form
    # --------------------------------------------------

    def build_form(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        frame.grid(
            row=2, column=0,
            sticky="ew", padx=10, pady=10
        )

        for column in range(3):
            frame.grid_columnconfigure(column, weight=1)

        labels = (
            "TRAINER",
            "POKÉMON",
            "DATE CAUGHT (YYYY-MM-DD)"
        )

        for column, label in enumerate(labels):

            ctk.CTkLabel(
                frame,
                text=label,
                font=self.font_sm,
                text_color=TEXT_MUTED
            ).grid(
                row=0, column=column,
                sticky="w", padx=4
            )

        self.form_trainer = self._combo(
            frame, ["Select Trainer"]
        )

        self.form_trainer.grid(
            row=1, column=0,
            sticky="ew", padx=4
        )

        self.form_pokemon = self._combo(
            frame, ["Select Pokémon"]
        )

        self.form_pokemon.grid(
            row=1, column=1,
            sticky="ew", padx=4
        )

        self.form_date = ctk.CTkEntry(
            frame,
            font=self.font_sm,
            fg_color=FIELD_BG,
            corner_radius=0,
            placeholder_text="YYYY-MM-DD"
        )

        self.form_date.grid(
            row=1, column=2,
            sticky="ew", padx=4
        )

    # --------------------------------------------------
    # Action Buttons
    # --------------------------------------------------

    def build_buttons(self):

        frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        frame.grid(
            row=3, column=0,
            sticky="ew", padx=10, pady=(0, 10)
        )

        for column in range(4):
            frame.grid_columnconfigure(column, weight=1)

        self._button(
            frame, "ADD", self.add_record
        ).grid(
            row=0, column=0,
            sticky="ew", padx=4
        )

        self._button(
            frame, "UPDATE", self.update_record
        ).grid(
            row=0, column=1,
            sticky="ew", padx=4
        )

        self._button(
            frame, "DELETE", self.delete_record,
            DANGER, "#DC2626"
        ).grid(
            row=0, column=2,
            sticky="ew", padx=4
        )

        self._button(
            frame, "NEW / CLEAR", self.clear_form,
            TEXT_MUTED, "#64748B"
        ).grid(
            row=0, column=3,
            sticky="ew", padx=4
        )

    # --------------------------------------------------
    # Dropdown Data
    # --------------------------------------------------

    def refresh_dropdowns(self):

        trainer_rows = caught_dao.get_trainers_for_caught_records()
        pokemon_rows = caught_dao.get_pokemon_for_caught_records()

        self.trainers = {}
        self.pokemon = {}

        for row in trainer_rows:

            label = (
                f"{row['user_id']} - "
                f"{row['first_name']} {row['last_name']}"
            )

            self.trainers[label] = row["user_id"]

        for row in pokemon_rows:

            label = (
                f"#{row['pokedex_num']:03d} - "
                f"{row['pokemon_name']}"
            )

            self.pokemon[label] = row["pokedex_num"]

        trainer_options = list(self.trainers.keys())
        pokemon_options = list(self.pokemon.keys())

        self.filter_trainer.configure(
            values=["All Trainers"] + trainer_options
        )

        self.filter_pokemon.configure(
            values=["All Pokémon"] + pokemon_options
        )

        self.form_trainer.configure(
            values=["Select Trainer"] + trainer_options
        )

        self.form_pokemon.configure(
            values=["Select Pokémon"] + pokemon_options
        )

        self.filter_trainer.set("All Trainers")
        self.filter_pokemon.set("All Pokémon")

    # --------------------------------------------------
    # Search and Filtering
    # --------------------------------------------------

    def run_search(self):

        try:

            user_id = self.trainers.get(
                self.filter_trainer.get()
            )

            pokedex_num = self.pokemon.get(
                self.filter_pokemon.get()
            )

            date_text = self.filter_date.get().strip()
            if date_text:
                try:
                    if date.fromisoformat(date_text).isoformat() != date_text:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Invalid Date", "Enter YYYY-MM-DD.")
                    return

            rows = caught_dao.filter_caught_records(
                date_caught=date_text or None,
                user_id=user_id,
                pokedex_num=pokedex_num,
                sort_by=self.sort_by,
                descending=self.descending
            )

            self.show_rows(rows)

            self.status(
                f"{len(rows)} caught record(s) found."
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error", str(error)
            )

    def show_rows(self, rows):

        self.clear_form()

        for item in self.table.get_children():
            self.table.delete(item)

        for row in rows:

            trainer_name = (
                f"{row['first_name']} {row['last_name']}"
            )

            item_id = (
                f"{row['user_id']}:{row['pokedex_num']}"
            )

            self.table.insert(
                "",
                "end",
                iid=item_id,
                values=(
                    row["user_id"],
                    trainer_name,
                    row["pokedex_num"],
                    row["pokemon_name"],
                    row["date_caught"]
                )
            )

    def clear_filters(self):

        self.filter_date.delete(0, "end")

        self.filter_trainer.set("All Trainers")
        self.filter_pokemon.set("All Pokémon")

        self.sort_by = "user_id"
        self.descending = False

        self.run_search()

    # --------------------------------------------------
    # Column Sorting
    # --------------------------------------------------

    def sort_table(self, column):

        if column == "trainer_name":
            column = "first_name"

        if self.sort_by == column:
            self.descending = not self.descending
        else:
            self.sort_by = column
            self.descending = False

        self.run_search()

    # --------------------------------------------------
    # Row Selection
    # --------------------------------------------------

    def on_row_selected(self, event=None):

        selection = self.table.selection()

        if not selection:
            return

        try:

            item_id = selection[0]

            user_id, pokedex_num = map(
                int, item_id.split(":")
            )

            record = caught_dao.get_caught(
                user_id, pokedex_num
            )

            if record is None:
                self.clear_form()
                return

            self.selected_caught = (
                user_id, pokedex_num
            )

            for label, value in self.trainers.items():

                if value == user_id:
                    self.form_trainer.set(label)

            for label, value in self.pokemon.items():

                if value == pokedex_num:
                    self.form_pokemon.set(label)

            self.form_date.delete(0, "end")

            if record["date_caught"] is not None:

                self.form_date.insert(
                    0, str(record["date_caught"])
                )

            self.form_trainer.configure(
                state="disabled"
            )

            self.form_pokemon.configure(
                state="disabled"
            )

            self.status(
                f"Selected caught: {record['pokemon_name']}"
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error", str(error)
            )

    # --------------------------------------------------
    # Input Validation
    # --------------------------------------------------

    def read_form(self):

        user_id = self.trainers.get(
            self.form_trainer.get()
        )

        pokedex_num = self.pokemon.get(
            self.form_pokemon.get()
        )

        date_text = self.form_date.get().strip()

        if user_id is None:

            messagebox.showwarning(
                "Invalid Input",
                "Please select a trainer."
            )

            return None

        if pokedex_num is None:

            messagebox.showwarning(
                "Invalid Input",
                "Please select a Pokémon."
            )

            return None

        try:

            date_caught = date.fromisoformat(date_text)

            if date_caught.isoformat() != date_text:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Date",
                "Enter a valid date in YYYY-MM-DD format."
            )

            return None

        return user_id, pokedex_num, date_caught

    # --------------------------------------------------
    # Clear Input Form
    # --------------------------------------------------

    def clear_form(self):

        self.selected_caught = None

        selection = self.table.selection()

        if selection:
            self.table.selection_remove(*selection)

        self.form_trainer.configure(
            state="readonly"
        )

        self.form_pokemon.configure(
            state="readonly"
        )

        self.form_trainer.set("Select Trainer")
        self.form_pokemon.set("Select Pokémon")

        self.form_date.delete(0, "end")

        self.form_date.insert(
            0, date.today().isoformat()
        )

    # --------------------------------------------------
    # CREATE
    # --------------------------------------------------

    def add_record(self):

        if self.selected_caught is not None:

            messagebox.showwarning(
                "Invalid Action",
                "Click NEW / CLEAR before adding a caught."
            )

            return

        data = self.read_form()

        if data is None:
            return

        user_id, pokedex_num, date_caught = data

        try:

            existing = caught_dao.get_caught(
                user_id, pokedex_num
            )

            if existing is not None:

                messagebox.showwarning(
                    "Duplicate Caught",
                    "This trainer is already caughting "
                    "this Pokémon."
                )

                return

            success = caught_dao.add_caught(
                user_id,
                pokedex_num,
                date_caught
            )

            if success:

                self.clear_filters()
                self.status("Caught successfully added.")

        except Exception as error:

            messagebox.showerror(
                "Database Error", str(error)
            )

    # --------------------------------------------------
    # UPDATE
    # --------------------------------------------------

    def update_record(self):

        if self.selected_caught is None:

            messagebox.showwarning(
                "No Selection",
                "Select a caught record to update."
            )

            return

        data = self.read_form()

        if data is None:
            return

        _, _, date_caught = data

        user_id, pokedex_num = self.selected_caught

        try:

            success = caught_dao.update_caught(
                user_id,
                pokedex_num,
                date_caught
            )

            if success:

                self.run_search()
                self.status("Caught successfully updated.")

            else:

                self.status("No changes were made.")

        except Exception as error:

            messagebox.showerror(
                "Database Error", str(error)
            )

    # --------------------------------------------------
    # DELETE
    # --------------------------------------------------

    def delete_record(self):

        if self.selected_caught is None:

            messagebox.showwarning(
                "No Selection",
                "Select a caught record to delete."
            )

            return

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            "Remove this Pokémon from the trainer's "
            "caught list?"
        )

        if not confirmed:
            return

        user_id, pokedex_num = self.selected_caught

        try:

            success = caught_dao.delete_caught(
                user_id, pokedex_num
            )

            if success:

                self.run_search()
                self.status("Caught successfully deleted.")

            else:

                self.run_search()
                self.status("Caught record no longer exists.")

        except Exception as error:

            messagebox.showerror(
                "Database Error", str(error)
            )
