"""
File: reports_view.py
Owner: Enrique Mateo A. Cruz
Purpose: 
"""

#BTW THIS NEEDS OTHER REPORTS SO PLZ LINK


from datetime import date
from tkinter import ttk

import customtkinter as ctk

from models import user_dao, pokemon_dao, target_dao, encounter_dao

TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT = "#14B8A6"           
ACCENT_HOVER = "#0D9488"
FIELD_BG = "#0F172A"

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


class ReportsView(ctk.CTkFrame):
    def __init__(self, master, font_md, font_sm, status_callback=None):
        super().__init__(master, fg_color="transparent")
        self.font_md = font_md
        self.font_sm = font_sm
        self.status = status_callback or (lambda msg: None)

        # report name = method that runs it, owner, if None = not built yet
        self.reports = {
            "Trainer Registration Report": (self.run_trainer_registration, "Cruz"),
            "Target Pokémon Report": (self.run_target_pokemon, "Dela Cruz"),
            "Pokémon Class Report": (self.run_pokemon_class, "Kua"),
            "Region Report": (self.run_region, "Manoos"),
        }

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build_controls()
        self._build_output()

    def _build_controls(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        today = date.today()
        self.c_report = ctk.CTkComboBox(bar, values=list(self.reports), width=230,
                                     font=self.font_sm, corner_radius=0,
                                     fg_color=FIELD_BG, state="readonly",
                                     command=self._on_report_change)
        self.c_report.set("Trainer Registration Report")
        self.c_month = ctk.CTkComboBox(bar, values=MONTHS, width=120, font=self.font_sm,
                                       corner_radius=0, fg_color=FIELD_BG, state="readonly")
        self.c_month.set(MONTHS[today.month - 1])
        years = [str(y) for y in range(today.year - 5, today.year + 2)]
        self.c_year = ctk.CTkComboBox(bar, values=years, width=80, font=self.font_sm,
                                      corner_radius=0, fg_color=FIELD_BG, state="readonly")
        self.c_year.set(str(today.year))

        for widget in (self.c_report, self.c_month, self.c_year):
            widget.pack(side="left", padx=(0, 6))
        ctk.CTkButton(bar, text="GENERATE", command=self.generate, width=100,
                      font=self.font_sm, corner_radius=0, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, text_color=FIELD_BG).pack(side="left")

        self.summary = ctk.CTkLabel(self, text="Pick a report, month and year, then GENERATE.",
                                    font=self.font_sm, text_color=TEXT_MUTED, anchor="w",
                                    justify="left")
        self.summary.grid(row=1, column=0, sticky="ew", pady=(0, 6))

    def _on_report_change(self, selected_report):
     if selected_report == "Pokémon Class Report":
         self.c_month.configure(state="disabled")
     else:
         self.c_month.configure(state="readonly")


    def _build_output(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Reports.Treeview", background="#162238", fieldbackground="#162238",
                        foreground=TEXT_LIGHT, rowheight=24, borderwidth=0)
        style.configure("Reports.Treeview.Heading", background=FIELD_BG,
                        foreground=ACCENT, relief="flat")

        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=2, column=0, sticky="nsew")
        holder.grid_columnconfigure(0, weight=1)
        holder.grid_rowconfigure(0, weight=1)

        self.table = ttk.Treeview(holder, show="headings", style="Reports.Treeview")
        self.table.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(holder, orient="vertical", command=self.table.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scroll.set)

    def generate(self):
        name = self.c_report.get()
        runner, owner = self.reports[name]
        if runner is None:
            self.status(f"{name} isn't built yet ({owner}).")
            return

        year = int(self.c_year.get())
        month = MONTHS.index(self.c_month.get()) + 1
        try:
            columns, rows, summary = runner(year, month)
        except Exception as e:
            self.status(f"Could not generate report: {e}")
            return

        self.show_table(columns, rows)
        self.summary.configure(text=summary)
        self.status(f"{name} for {self.c_month.get()} {year} generated.")

   
    def show_table(self, columns, rows):
        self.table.delete(*self.table.get_children())
        self.table.configure(columns=[c[0] for c in columns])

        for key, heading, width in columns:
            self.table.heading(key, text=heading)

            if key in ("trainers", "pokemon_name"):
                self.table.column(key, width=width, anchor="w")
            else:
                self.table.column(key, width=width, anchor="center")

        for row in rows:
            self.table.insert("", "end", values=[row[c[0]] for c in columns])


    # ------------------------------------------------------------- 
    # reports
    # -------------------------------------------------------------

    def run_trainer_registration(self, year, month):
        rows = user_dao.trainer_registration_report(year, month)
        total = user_dao.count_registrations(year, month)
        columns = [
            ("primary_type", "TARGET TYPE", 120),
            ("trainer_count", "TRAINERS", 90),
            ("trainers", "NAMES", 480),
        ]
        period = f"{MONTHS[month - 1]} {year}"
        if total == 0:
            summary = f"No trainers registered in {period}."
        elif not rows:
            summary = f"{total} trainer(s) registered in {period}; none have target Pokémon."
        else:
            summary = (f"{total} trainer(s) registered in {period}. A trainer with targets "
                       f"of different types is counted under each type.")
        return columns, rows, summary

    def run_pokemon_class(self, year, month):
        rows = pokemon_dao.pokemon_class_report(year)
        columns = [
            ("month_name", "MONTH", 110),
            ("pokemon_class", "POKÉMON CLASS", 150),
            ("total_caught", "TOTAL CAUGHT", 110),
            ("unique_trainers", "TRAINERS", 90),
            ("trainers", "CAUGHT BY", 320),
        ]
        if not rows:
            summary = f"No Pokémon catches recorded in {year}."
        else:
            total_catches = sum(r["total_caught"] for r in rows)
            summary = (f"{total_catches} total Pokémon caught across {len(rows)} month/class "
                        f"breakdown(s) in {year}.")
        return columns, rows, summary


    def run_target_pokemon(self, year, month):

        rows = target_dao.target_pokemon_report(year, month)

        columns = [
            ("pokemon_name", "POKÉMON", 220),
            ("target_count", "TARGETED BY", 160),
            ("caught_count", "CAUGHT BY", 160),
        ]

        period = f"{MONTHS[month - 1]} {year}"

        if not rows:
            summary = f"No target Pokémon recorded in {period}."

        else:
            summary = (
                f"{len(rows)} different Pokémon targeted "
                f"in {period}."
            )

        return columns, rows, summary

    def run_region(self, year, month):
        rows = encounter_dao.region_report(year, month)

        columns = [
            ("region", "REGION", 220),
            ("trainer_count", "TOTAL TRAINERS", 200),
        ]

        period = f"{MONTHS[month - 1]} {year}"

        if not rows:
            summary = f"No region records found for {period}."
        else:
            summary = (
                f"{len(rows)} region(s) found in {period}. "
                "Each trainer is counted once per region."
            )

        return columns, rows, summary

