"""
File: encounters_view.py
Author: Robin Luis D. Dela Cruz
Purpose: Provides the graphical interface for managing
Pokémon encounter records.
"""
from decimal import Decimal, InvalidOperation
from tkinter import ttk, messagebox
import customtkinter as ctk
from models import encounter_dao
ACCENT = '#EF4444'
BG = '#0F172A'
METHODS = ['Walking', 'Cave', 'Surfing', 'Fishing (Old Rod)', 'Fishing (Good Rod)', 'Fishing (Super Rod)', 'Headbutt', 'Rock Smash', 'Gift', 'Static']
TIMES = ['Any', 'Morning', 'Day', 'Night', 'Morning/Day']

class EncountersView(ctk.CTkFrame):
    COLUMNS = [('encounter_code', 'CODE', 55), ('pokemon_name', 'POKÉMON', 110), ('location_name', 'LOCATION', 140), ('encounter_method', 'METHOD', 125), ('time_of_day', 'TIME', 85), ('spawn_rate', 'RATE %', 65), ('min_level', 'MIN', 45), ('max_level', 'MAX', 45)]

    def __init__(self, master, font_md, font_sm, status_callback=None):
        super().__init__(master, fg_color='transparent')
        self.font = font_sm
        self.status = status_callback or (lambda msg: None)
        self.selected = None
        self.sort_by, self.descending = ('encounter_code', False)
        self.pokemon = {f"{r['pokedex_num']} - {r['pokemon_name']}": r['pokedex_num'] for r in encounter_dao.get_pokemon()}
        self.locations = {f"{r['location_code']} - {r['location_name']}": r['location_code'] for r in encounter_dao.get_locations()}
        existing = encounter_dao.get_all_encounters()
        self.methods = sorted(set(METHODS + [r['encounter_method'] for r in existing if r['encounter_method']]))
        self.times = sorted(set(TIMES + [r['time_of_day'] for r in existing if r['time_of_day']]))
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.build_filters()
        self.build_table()
        self.build_form()
        self.build_buttons()
        self.clear_form()
        self.search()

    def build_filters(self):
        filters = ctk.CTkFrame(self, fg_color='transparent')
        filters.grid(row=0, column=0, sticky='ew', padx=10, pady=6)
        self.filters = []
        for i, (label, values) in enumerate([('All Pokémon', list(self.pokemon)), ('All Locations', list(self.locations)), ('All Methods', self.methods), ('All Times', self.times)]):
            filters.grid_columnconfigure(i, weight=1)
            combo = self.combo(filters, [label] + values)
            combo.grid(row=0, column=i, sticky='ew', padx=2)
            combo.set(label)
            self.filters.append((combo, label))
        self.button(filters, 'SEARCH', self.search).grid(row=1, column=2, sticky='ew', padx=2, pady=4)
        self.button(filters, 'CLEAR', self.clear_filters).grid(row=1, column=3, sticky='ew', padx=2, pady=4)

    def build_table(self):
        table_frame = ctk.CTkFrame(self, fg_color='transparent')
        table_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=4)
        style = ttk.Style(self)
        style.theme_use('default')
        style.configure('Encounter.Treeview', background='#162238', fieldbackground='#162238', foreground='#F8FAFC', rowheight=23, borderwidth=0)
        style.configure('Encounter.Treeview.Heading', background=BG, foreground=ACCENT)
        style.map('Encounter.Treeview', background=[('selected', '#45647B')])
        self.table = ttk.Treeview(table_frame, columns=[c[0] for c in self.COLUMNS], show='headings', style='Encounter.Treeview', selectmode='browse')
        for key, title, width in self.COLUMNS:
            self.table.heading(key, text=title, command=lambda k=key: self.sort(k))
            self.table.column(key, width=width, minwidth=40, anchor='center')
        scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        horizontal = ttk.Scrollbar(table_frame, orient='horizontal', command=self.table.xview)
        self.table.configure(xscrollcommand=horizontal.set)
        horizontal.pack(side='bottom', fill='x')
        self.table.pack(fill='both', expand=True)
        self.table.bind('<<TreeviewSelect>>', self.select)

    def build_form(self):
        form = ctk.CTkFrame(self, fg_color='transparent')
        form.grid(row=2, column=0, sticky='ew', padx=10, pady=4)
        self.inputs = []
        for i, (label, values) in enumerate([('POKÉMON', list(self.pokemon)), ('LOCATION', list(self.locations)), ('METHOD', self.methods), ('TIME OF DAY', self.times), ('SPAWN RATE (%)', None), ('MIN LEVEL', None), ('MAX LEVEL', None)]):
            row, col = divmod(i, 4)
            form.grid_columnconfigure(col, weight=1)
            ctk.CTkLabel(form, text=label, font=self.font, text_color='#94A3B8').grid(row=row * 2, column=col, sticky='w', padx=3)
            widget = self.combo(form, values) if values is not None else ctk.CTkEntry(form, font=self.font, fg_color=BG, corner_radius=0, width=100)
            widget.grid(row=row * 2 + 1, column=col, sticky='ew', padx=3, pady=(0, 4))
            self.inputs.append(widget)

    def build_buttons(self):
        buttons = ctk.CTkFrame(self, fg_color='transparent')
        buttons.grid(row=3, column=0, sticky='ew', padx=10, pady=5)
        for i, (label, fn) in enumerate([('ADD', self.add), ('UPDATE', self.update_record), ('DELETE', self.delete), ('NEW / CLEAR', self.clear_form)]):
            buttons.grid_columnconfigure(i, weight=1)
            self.button(buttons, label, fn).grid(row=0, column=i, sticky='ew', padx=3)

    def combo(self, parent, values):
        return ctk.CTkComboBox(parent, values=values or [''], state='readonly', font=self.font, fg_color=BG, button_color=ACCENT, corner_radius=0, width=100)

    def button(self, parent, label, fn):
        return ctk.CTkButton(parent, text=label, command=fn, font=self.font, fg_color=ACCENT, hover_color='#B91C1C', corner_radius=0, width=90)

    def search(self):
        try:
            p, l, m, t = [None if w.get() == default else w.get() for w, default in self.filters]
            rows = encounter_dao.filter_encounters(self.pokemon.get(p), self.locations.get(l), m, t, self.sort_by, self.descending)
            self.table.delete(*self.table.get_children())
            for r in rows:
                self.table.insert('', 'end', iid=str(r['encounter_code']), values=[r[k] for k, _, _ in self.COLUMNS])
            self.clear_form()
            self.status(f'{len(rows)} encounter record(s) found.')
        except Exception as e:
            self.status(f'Could not load encounters: {e}')

    def sort(self, key):
        self.descending = not self.descending if self.sort_by == key else False
        self.sort_by = key
        self.search()

    def clear_filters(self):
        for w, default in self.filters:
            w.set(default)
        self.search()

    def clear_form(self):
        self.selected = None
        self.table.selection_remove(*self.table.selection())
        for w, value in zip(self.inputs, ['Select Pokémon', 'Select Location', 'Walking', 'Any', '', '', '']):
            if isinstance(w, ctk.CTkComboBox):
                w.set(value)
            else:
                w.delete(0, 'end')

    def select(self, event=None):
        selection = self.table.selection()
        if not selection:
            return
        try:
            r = encounter_dao.get_encounter(int(selection[0]))
            if not r:
                return
            self.selected = r['encounter_code']
            p = next((k for k, v in self.pokemon.items() if v == r['pokedex_num']), 'Select Pokémon')
            l = next((k for k, v in self.locations.items() if v == r['location_code']), 'Select Location')
            for w, value in zip(self.inputs, [p, l, r['encounter_method'], r['time_of_day'], r['spawn_rate'], r['min_level'], r['max_level']]):
                if isinstance(w, ctk.CTkComboBox):
                    w.set(str(value))
                else:
                    w.delete(0, 'end')
                    w.insert(0, str(value))
            self.status(f'Selected encounter #{self.selected}.')
        except Exception as e:
            self.status(f'Could not select encounter: {e}')

    def values(self):
        p, l, m, t, rate, low, high = [w.get().strip() for w in self.inputs]
        if p not in self.pokemon or l not in self.locations or m not in self.methods or (t not in self.times):
            raise ValueError('Select a valid Pokémon, location, method and time.')
        try:
            rate = Decimal(rate)
            low, high = (int(low), int(high))
        except (InvalidOperation, ValueError):
            raise ValueError('Enter a numeric spawn rate and whole-number levels.')
        if not rate.is_finite() or not 0 <= rate <= 100 or rate != rate.quantize(Decimal('0.01')):
            raise ValueError('Spawn rate must be 0–100 with at most two decimal places.')
        if not 1 <= low <= high <= 100:
            raise ValueError('Levels must be 1–100 and minimum cannot exceed maximum.')
        return (self.pokemon[p], self.locations[l], m, t, rate, low, high)

    def add(self):
        try:
            code = encounter_dao.add_encounter(*self.values())
            self.clear_filters()
            self.status(f'Encounter #{code} added.')
        except Exception as e:
            self.status(f'Could not add: {e}')

    def update_record(self):
        if self.selected is None:
            self.status('Select an encounter first.')
            return
        try:
            code = self.selected
            encounter_dao.update_encounter(code, *self.values())
            self.search()
            self.status(f'Encounter #{code} saved.')
        except Exception as e:
            self.status(f'Could not update: {e}')

    def delete(self):
        if self.selected is None:
            self.status('Select an encounter first.')
            return
        code = self.selected
        if messagebox.askyesno('Delete encounter', f'Delete encounter #{code}?', parent=self):
            try:
                encounter_dao.delete_encounter(code)
                self.search()
                self.status(f'Encounter #{code} deleted.')
            except Exception as e:
                self.status(f'Could not delete: {e}')
