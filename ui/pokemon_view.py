"""
File: pokemon_view.py
Owner: Keith Isaac C. Kua
Purpose: Dark PokeNav-styled Pokedex UI connected directly to live MySQL (pokenav_db).
"""

import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
from mysql.connector import Error
from ui.pixel_widgets import PixelBox
from models.pokemon_dao import add_pokemon, update_pokemon, delete_pokemon, filter_pokemon, get_next_pokedex_num


POKENAV_BG = "#1E293B"
POKENAV_SIDEBAR = "#0F172A"
POKENAV_ACCENT = "#10B981"
POKENAV_ACCENT_HOVER = "#059669"
GRID_BG = "#0F172A"
GRID_LINE = "#1E293B"
BORDER_DARK = "#334155"
TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

TYPE_COLORS = {
    "Normal": "#A8A878", "Fire": "#F08030", "Water": "#6890F0",
    "Electric": "#F8D030", "Grass": "#78C850", "Ice": "#98D8D8",
    "Fighting": "#C03028", "Poison": "#A040A0", "Ground": "#E0C068",
    "Flying": "#A890F0", "Psychic": "#F85888", "Bug": "#A8B820",
    "Rock": "#B8A038", "Ghost": "#705898", "Dragon": "#7038F8",
    "Dark": "#705848", "Steel": "#B8B8D0"
}

GEN12_TYPES = ["All"] + list(TYPE_COLORS.keys())
POKEMON_CLASSES = ["All", "Regular", "Starter", "Pseudo-Legendary", "Legendary", "Mythical", "Ultra Beast"]


class PokemonDexView(ctk.CTkFrame):
    def __init__(self, master, font_md, font_sm, status_callback=None):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        self.font_md = font_md
        self.font_sm = font_sm
        self.status_callback = status_callback

        self.pokemon_list = []
        self.selected_pokemon = None
        self.image_cache = {}

        self._build_top_bar()
        self._build_main_split()
        self.refresh_list()

    def _set_status(self, msg):
        if self.status_callback:
            self.status_callback(msg)

    def _load_pixel_image(self, path, max_size, keep_aspect=False):
        key = (path, max_size, keep_aspect)
        if key in self.image_cache:
            return self.image_cache[key]
        if os.path.exists(path):
            pil_img = Image.open(path).convert("RGBA")
            if keep_aspect:
                pil_img.thumbnail(max_size, Image.Resampling.NEAREST)
            else:
                pil_img = pil_img.resize(max_size, Image.Resampling.NEAREST)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
            self.image_cache[key] = ctk_img
            return ctk_img
        return None

    def _build_top_bar(self):
        top_bar = ctk.CTkFrame(
            self, height=40, corner_radius=0, fg_color=POKENAV_SIDEBAR,
            border_width=2, border_color=BORDER_DARK
        )
        top_bar.pack(fill="x", pady=(0, 6))
        top_bar.pack_propagate(False)

        ctk.CTkLabel(
            top_bar,
            text="NATIONAL POKEDEX [GEN I-II]",
            text_color=POKENAV_ACCENT,
            font=self.font_sm
        ).pack(side="left", padx=12)

        btn_style = {
            "height": 28,
            "corner_radius": 0,
            "border_width": 2,
            "border_color": BORDER_DARK,
            "font": self.font_sm
        }

        ctk.CTkButton(
            top_bar, text="DEL", width=55, fg_color="#7F1D1D", hover_color="#991B1B",
            text_color=TEXT_LIGHT, command=self.delete_selected, **btn_style
        ).pack(side="right", padx=(4, 8))

        ctk.CTkButton(
            top_bar, text="EDIT", width=62, fg_color="#D97706", hover_color="#B45309",
            text_color=TEXT_LIGHT, command=lambda: self.open_form_modal(edit=True), **btn_style
        ).pack(side="right", padx=4)

        ctk.CTkButton(
            top_bar, text="+ ADD", width=68, fg_color=POKENAV_ACCENT, hover_color=POKENAV_ACCENT_HOVER,
            text_color="#0F172A", command=lambda: self.open_form_modal(edit=False), **btn_style
        ).pack(side="right", padx=4)

    def _build_main_split(self):
        body = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=3)
        body.grid_rowconfigure(0, weight=1)

        # Left Panel (BW Sprite & Stats)
        left_panel = ctk.CTkFrame(body, corner_radius=0, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        name_box = PixelBox(
            left_panel, bg_color=POKENAV_SIDEBAR, border_color=POKENAV_ACCENT,
            step=3, border_px=2, height=44
        )
        name_box.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        self.name_label = ctk.CTkLabel(name_box.inner, text="---", text_color=TEXT_LIGHT, font=self.font_md)
        self.name_label.pack(expand=True)

        sprite_box = PixelBox(left_panel, bg_color=GRID_BG, border_color=BORDER_DARK, step=4, border_px=2)
        sprite_box.grid(row=1, column=0, sticky="nsew", pady=(0, 6))
        sprite_box.inner.grid_rowconfigure(0, weight=1)
        sprite_box.inner.grid_columnconfigure(0, weight=1)

        self.grid_canvas = tk.Canvas(sprite_box.inner, bg=GRID_BG, highlightthickness=0)
        self.grid_canvas.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.grid_canvas.bind("<Configure>", self._draw_pokedex_grid)

        self.sprite_label = ctk.CTkLabel(
            sprite_box.inner, text="NO SPRITE", text_color=TEXT_MUTED,
            font=self.font_sm, fg_color=GRID_BG
        )
        self.sprite_label.grid(row=0, column=0)

        info_bar = ctk.CTkFrame(
            left_panel, height=42, corner_radius=0, fg_color=POKENAV_SIDEBAR,
            border_width=2, border_color=BORDER_DARK
        )
        info_bar.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        info_bar.pack_propagate(False)

        self.type_badge_label = ctk.CTkLabel(
         info_bar, text="TYPE", width=68, height=28, corner_radius=0,
         fg_color="#78C850", text_color=TEXT_LIGHT, font=self.font_sm
         )
        self.type_badge_label.pack(side="left", padx=(8, 4), pady=6)

        self.secondary_badge_label = ctk.CTkLabel(
         info_bar, text="", width=0, height=28, corner_radius=0,
         fg_color="transparent", text_color=TEXT_LIGHT, font=self.font_sm
        )
        self.secondary_badge_label.pack(side="left", padx=(0, 6), pady=6)


        self.meta_label = ctk.CTkLabel(
            info_bar, text="HT:-- WT:--", text_color=TEXT_LIGHT, font=self.font_sm
        )
        self.meta_label.pack(side="right", padx=8)

        counter_box = PixelBox(
            left_panel, bg_color=POKENAV_SIDEBAR, border_color=POKENAV_ACCENT,
            step=3, border_px=2, height=62
        )
        counter_box.grid(row=3, column=0, sticky="ew")

        self.counter_label = ctk.CTkLabel(
            counter_box.inner,
            text="GEN I-II CAP: 251\nMATCHING:     000",
            text_color=POKENAV_ACCENT,
            font=self.font_sm,
            justify="left"
        )
        self.counter_label.pack(anchor="w", padx=10, pady=4)

        # Right Panel (Filters + Scrollable List)
        right_panel = PixelBox(body, bg_color=POKENAV_SIDEBAR, border_color=BORDER_DARK, step=4, border_px=2)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.inner.grid_rowconfigure(1, weight=1)
        right_panel.inner.grid_columnconfigure(0, weight=1)

        filter_bar = ctk.CTkFrame(
            right_panel.inner, corner_radius=0, fg_color=POKENAV_BG,
            border_width=2, border_color=BORDER_DARK
        )
        filter_bar.grid(row=0, column=0, sticky="ew", padx=6, pady=6)

        self.type_filter = ctk.CTkOptionMenu(
            filter_bar, values=GEN12_TYPES, width=105, height=28, corner_radius=0,
            fg_color=POKENAV_SIDEBAR, button_color=POKENAV_ACCENT, button_hover_color=POKENAV_ACCENT_HOVER,
            text_color=TEXT_LIGHT, font=self.font_sm
        )
        self.type_filter.set("All")
        self.type_filter.pack(side="left", padx=4, pady=4)

        self.class_filter = ctk.CTkOptionMenu(
            filter_bar, values=POKEMON_CLASSES, width=125, height=28, corner_radius=0,
            fg_color=POKENAV_SIDEBAR, button_color=POKENAV_ACCENT, button_hover_color=POKENAV_ACCENT_HOVER,
            text_color=TEXT_LIGHT, font=self.font_sm
        )
        self.class_filter.set("All")
        self.class_filter.pack(side="left", padx=4, pady=4)

        self.weight_entry = ctk.CTkEntry(
            filter_bar, placeholder_text="Min kg", width=72, height=28, corner_radius=0,
            fg_color=POKENAV_SIDEBAR, border_color=BORDER_DARK, text_color=TEXT_LIGHT, font=self.font_sm
        )
        self.weight_entry.pack(side="left", padx=4, pady=4)

        ctk.CTkButton(
            filter_bar, text="FILTER", width=68, height=28, corner_radius=0,
            fg_color=POKENAV_ACCENT, hover_color=POKENAV_ACCENT_HOVER, text_color="#0F172A",
            border_width=2, border_color=BORDER_DARK, font=self.font_sm,
            command=self.refresh_list
        ).pack(side="right", padx=4, pady=4)

        self.list_scroll = ctk.CTkScrollableFrame(
            right_panel.inner, corner_radius=0, fg_color=POKENAV_SIDEBAR,
            scrollbar_button_color=POKENAV_ACCENT, scrollbar_button_hover_color=POKENAV_ACCENT_HOVER
        )
        self.list_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))

    def _draw_pokedex_grid(self, event):
        self.grid_canvas.delete("all")
        w, h = event.width, event.height
        step = 24
        for x in range(0, w, step):
            self.grid_canvas.create_line(x, 0, x, h, fill=GRID_LINE)
        for y in range(0, h, step):
            self.grid_canvas.create_line(0, y, w, y, fill=GRID_LINE)
        r = min(w, h) // 3
        self.grid_canvas.create_oval(
            w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r,
            fill="#132A2E", outline=POKENAV_ACCENT, width=1
        )

    def refresh_list(self):
        p_type = self.type_filter.get()
        p_class = self.class_filter.get()
        min_wt = self.weight_entry.get().strip()

        try:
            self.pokemon_list = filter_pokemon(p_type, p_class, min_wt if min_wt else None)
        except ValueError:
            messagebox.showerror("Invalid Filter", "Minimum weight must be a valid number.")
            return
        except Error as e:
            messagebox.showerror("Database Error", f"Could not load Pokemon from MySQL:\n{e}")
            return

        for w in self.list_scroll.winfo_children():
            w.destroy()

        self.counter_label.configure(
            text=f"GEN I-II CAP: 251\nMATCHING:     {len(self.pokemon_list):03d}"
        )

        for poke in self.pokemon_list:
            num = poke["pokedex_num"]
            name = poke["pokemon_name"]

            row = ctk.CTkFrame(self.list_scroll, height=44, corner_radius=0, fg_color=POKENAV_BG)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            spine = ctk.CTkFrame(row, width=44, corner_radius=0, fg_color="#134E4A")
            spine.pack(side="left", fill="y")
            spine.pack_propagate(False)

            md_icon = self._load_pixel_image(
                os.path.join("assets", "icons", f"{num}.png"), (38, 38), keep_aspect=True
            )
            if md_icon:
                ctk.CTkLabel(spine, text="", image=md_icon).pack(expand=True)
            else:
                ctk.CTkLabel(spine, text="◉", text_color=POKENAV_ACCENT, font=self.font_md).pack(expand=True)

            entry_btn = ctk.CTkButton(
                row,
                text=f" {num:03d}  {name}",
                anchor="w",
                corner_radius=0,
                fg_color=POKENAV_BG,
                hover_color="#1E3A5F",
                text_color=TEXT_LIGHT,
                border_width=1,
                border_color=BORDER_DARK,
                font=self.font_md,
                command=lambda p=poke: self.select_pokemon(p)
            )
            entry_btn.pack(side="left", fill="both", expand=True)

        if self.pokemon_list:
            self.select_pokemon(self.pokemon_list[0])
        else:
            self.selected_pokemon = None
            self.name_label.configure(text="NO MATCH")
            self.sprite_label.configure(image="", text="NONE")

    def select_pokemon(self, poke):
        self.selected_pokemon = poke
        num = poke["pokedex_num"]
        ptype = poke["primary_type"]
        stype = poke.get("secondary_type")
        if stype:
            sec_img = self._load_pixel_image(os.path.join("assets", "types", f"{stype.lower()}.png"), (64, 28))
            if sec_img:
                self.secondary_badge_label.configure(image=sec_img, text="", width=64, fg_color="transparent")
            else:
                self.secondary_badge_label.configure(
                    image="", text=stype.upper(), width=68, fg_color=TYPE_COLORS.get(stype, "#64748B")
                )
        else:
            self.secondary_badge_label.configure(image="", text="", width=0, fg_color="transparent")


        self.name_label.configure(text=f"#{num:03d} {poke['pokemon_name']}")
        self.meta_label.configure(text=f"{poke['class']} | {poke['height_m']}m | {poke['weight_kg']}kg")

        sprite_img = self._load_pixel_image(os.path.join("assets", "sprites", f"{num}.png"), (144, 144))
        if sprite_img:
            self.sprite_label.configure(image=sprite_img, text="")
        else:
            self.sprite_label.configure(image="", text=f"[sprites/{num}.png]")

        type_img = self._load_pixel_image(os.path.join("assets", "types", f"{ptype.lower()}.png"), (64, 28))
        if type_img:
            self.type_badge_label.configure(image=type_img, text="", fg_color="transparent")
        else:
            self.type_badge_label.configure(
                image="",
                text=ptype.upper(),
                fg_color=TYPE_COLORS.get(ptype, "#64748B")
            )

        self._set_status(f"#{num:03d} {poke['pokemon_name']}: {poke.get('description', '')}")

    def open_form_modal(self, edit=False):
        if edit and not self.selected_pokemon:
            messagebox.showwarning("PokeNav", "Select a Pokemon first to edit.")
            return

        modal = ctk.CTkToplevel(self)
        modal.title("Edit Pokemon" if edit else "Register New Pokemon")
        modal.geometry("420x620")
        modal.configure(fg_color=POKENAV_BG)
        modal.grab_set()

        fields = {}
        specs = [
            ("pokedex_num", "Pokedex # (1-251):"),
            ("pokemon_name", "Pokemon Name:"),
            ("primary_type", "Primary Type:"),
            ("secondary_type", "Secondary Type (Optional):"),
            ("class", "Rarity Class:"),
            ("height_m", "Height (m):"),
            ("weight_kg", "Weight (kg):"),
            ("description", "Pokedex Entry:")
        ]

        for key, label in specs:
            ctk.CTkLabel(modal, text=label, text_color=TEXT_LIGHT, font=self.font_sm).pack(anchor="w", padx=20, pady=(8, 0))
            if key == "primary_type":
                widget = ctk.CTkOptionMenu(
                    modal, values=list(TYPE_COLORS.keys()), corner_radius=0,
                    fg_color=POKENAV_SIDEBAR, button_color=POKENAV_ACCENT
                )
            elif key == "secondary_type":
                widget = ctk.CTkOptionMenu(
                    modal, values=["None"] + list(TYPE_COLORS.keys()), corner_radius=0,
                    fg_color=POKENAV_SIDEBAR, button_color=POKENAV_ACCENT
                )
                widget.set("None")
            elif key == "class":
                widget = ctk.CTkOptionMenu(
                    modal, values=POKEMON_CLASSES[1:], corner_radius=0,
                    fg_color=POKENAV_SIDEBAR, button_color=POKENAV_ACCENT
                )
            else:
                widget = ctk.CTkEntry(modal, corner_radius=0, fg_color=POKENAV_SIDEBAR, text_color=TEXT_LIGHT)
            widget.pack(fill="x", padx=20, pady=2)

            if edit:
                raw_val = self.selected_pokemon.get(key)
                val = "None" if (key == "secondary_type" and not raw_val) else str(raw_val or "")
                if isinstance(widget, ctk.CTkOptionMenu):
                    widget.set(val)
                else:
                    widget.insert(0, val)
                    if key == "pokedex_num":
                        widget.configure(state="disabled")
            elif key == "pokedex_num":
                widget.insert(0, str(get_next_pokedex_num()))

            fields[key] = widget

        def save():
            try:
                num = int(fields["pokedex_num"].get())
                name = fields["pokemon_name"].get().strip()
                ptype = fields["primary_type"].get()
                stype = fields["secondary_type"].get()
                pclass = fields["class"].get()
                ht = float(fields["height_m"].get())
                wt = float(fields["weight_kg"].get())
                desc = fields["description"].get().strip()

                if num < 1 or not name or ht <= 0 or wt <= 0:
                    messagebox.showerror("Invalid Input", "Pokedex # must be >= 1, Name is required, and Height/Weight must be > 0.")
                    return

                if stype == ptype:
                    messagebox.showerror("Invalid Typing", "Secondary Type cannot be the same as Primary Type.")
                    return

                if edit:
                    update_pokemon(num, name, ptype, stype, pclass, ht, wt, desc)
                else:
                    add_pokemon(num, name, ptype, stype, pclass, ht, wt, desc)

                modal.destroy()
                self.refresh_list()
            except ValueError:
                messagebox.showerror("Invalid Number", "Pokedex #, Height, and Weight must be valid numbers.")
            except Error as e:
                if e.errno == 1062:
                    messagebox.showerror("Duplicate Pokedex #", f"Pokedex #{num} already exists! Please use a unique number.")
                else:
                    messagebox.showerror("Database Error", f"Could not save Pokemon:\n{e}")


        ctk.CTkButton(
            modal, text="SAVE RECORD", height=36, corner_radius=0,
            fg_color=POKENAV_ACCENT, text_color="#0F172A", font=self.font_md, command=save
        ).pack(fill="x", padx=20, pady=16)


    def delete_selected(self):
        if not self.selected_pokemon:
            return
        num = self.selected_pokemon["pokedex_num"]
        name = self.selected_pokemon["pokemon_name"]
        if not messagebox.askyesno("Confirm Delete", f"Delete #{num:03d} {name}?"):
            return

        try:
            delete_pokemon(num)
            self.refresh_list()
        except Error:
            messagebox.showerror(
                "Blocked by Foreign Key",
                f"Cannot delete {name} because it is referenced in Encounters, Targets, or Caught logs!"
            )

