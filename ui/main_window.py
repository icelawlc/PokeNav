"""
File: main_window.py
Owner: Keith Isaac C. Kua
Purpose: Main PokéNav-styled application shell with stepped PixelBox containers.
"""

import os
import customtkinter as ctk
# from ui.pokemon_view import PokemonDexView
from ui.pixel_widgets import PixelBox
from ui.trainers_view import TrainersView
from ui.locations_view import LocationsView
from ui.target_list_view import TargetListView
from ui.reports_view import ReportsView

POKENAV_BG = "#1E293B"           
POKENAV_SIDEBAR = "#0F172A"     
POKENAV_ACCENT = "#10B981"       
POKENAV_ACCENT_HOVER = "#059669"
POKENAV_SCREEN = "#162238"      
BORDER_DARK = "#334155"        
TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

PIXEL_FONT_FAMILY = "PKMN RBYGSC"


class PokeNavApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("POKENAV // Hoenn-Kanto-Johto Field Terminal")
        self.geometry("1120x700")
        self.minsize(980, 620)
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=POKENAV_BG)

        # Load custom pixel font if available in assets/fonts/pixel.ttf
        font_path = os.path.join("assets", "fonts", "pixel.ttf")
        if os.path.exists(font_path):
            ctk.FontManager.load_font(font_path)
            self.font_lg = (PIXEL_FONT_FAMILY, 15)
            self.font_md = (PIXEL_FONT_FAMILY, 11)
            self.font_sm = (PIXEL_FONT_FAMILY, 9)
        else:
            self.font_lg = ("Courier New", 20, "bold")
            self.font_md = ("Courier New", 13, "bold")
            self.font_sm = ("Courier New", 11, "bold")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_screen()

        # Load default Pokedex screen COMMENTED OUT KASI IM NOT DONE
        """ self.load_module("POKEDEX", "Browse, add, update & filter Gen I–II Pokemon.")"""

    def _build_sidebar(self):
        """Creates the left-hand PokeNav control bezel with stepped PixelBox buttons."""
        self.sidebar = ctk.CTkFrame(
            self,
            width=265,
            corner_radius=0,
            fg_color=POKENAV_SIDEBAR,
            border_width=2,
            border_color=BORDER_DARK
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(9, weight=1)

        # Top Device Header / LED Indicator
        header_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=18, pady=(20, 12), sticky="ew")

        led = ctk.CTkLabel(header_frame, text="●", text_color=POKENAV_ACCENT, font=("Courier New", 20, "bold"))
        led.pack(side="left", padx=(0, 8))

        title = ctk.CTkLabel(
            header_frame,
            text="POKENAV v1.0",
            text_color=TEXT_LIGHT,
            font=self.font_lg
        )
        title.pack(side="left")

        subtitle = ctk.CTkLabel(
            self.sidebar,
            text="RECORDS MANAGEMENT",
            text_color=TEXT_MUTED,
            font=self.font_sm
        )
        subtitle.grid(row=1, column=0, padx=18, pady=(0, 6), sticky="w")

        # Navigation Buttons wrapped in stepped PixelBox frames
        nav_items = [
            ("POKEDEX", "#10B981", "Browse, add, update & filter Gen I–II Pokémon."),
            ("LOCATIONS", "#3B82F6", "Manage Kanto & Johto routes, cities & caves."),
            ("ENCOUNTERS", "#EF4444", "Check wild spawn rates, times & methods."),
            ("TRAINERS", "#EC4899", "View & register PokéNav trainer profiles."),
            ("TARGET LIST", "#F59E0B", "Track target Pokémon goals per trainer."),
            ("CAUGHT LOG", "#8B5CF6", "Record caught Pokémon & completion dates."),
            ("REPORTS", "#14B8A6", "Generate monthly & yearly PokéNav analytics."),
        ]

        for idx, (label, tag_color, hint) in enumerate(nav_items, start=2):
            row_box = PixelBox(
                self.sidebar,
                bg_color=POKENAV_BG,
                border_color=BORDER_DARK,
                step=3,
                border_px=2,
                height=46
            )
            row_box.grid(row=idx, column=0, padx=14, pady=3, sticky="ew")

            led_tag = ctk.CTkFrame(row_box.inner, width=10, height=18, corner_radius=0, fg_color=tag_color)
            led_tag.pack(side="left", padx=(8, 8))

            btn = ctk.CTkButton(
                row_box.inner,
                text=label,
                command=lambda l=label, h=hint: self.load_module(l, h),
                anchor="w",
                corner_radius=0,
                fg_color="transparent",
                hover_color=POKENAV_ACCENT_HOVER,
                text_color=TEXT_LIGHT,
                font=self.font_md
            )
            btn.pack(side="left", fill="both", expand=True)

        # Footer Status inside a stepped PixelBox
        status_box = PixelBox(
            self.sidebar,
            bg_color=POKENAV_BG,
            border_color=POKENAV_ACCENT,
            step=3,
            border_px=2,
            height=62
        )
        status_box.grid(row=10, column=0, padx=14, pady=16, sticky="sew")

        status = ctk.CTkLabel(
            status_box.inner,
            text="GEN I–II DATABASE\nSTATUS: ONLINE",
            text_color=POKENAV_ACCENT,
            font=self.font_sm,
            justify="left"
        )
        status.pack(anchor="w", padx=8, pady=4)

    def _build_main_screen(self):
        """Creates the main PokeNav LCD display container + bottom PixelBox dialogue bar."""
        self.screen_container = PixelBox(
            self,
            bg_color=POKENAV_SCREEN,
            border_color=POKENAV_ACCENT,
            step=5,
            border_px=3
        )
        self.screen_container.grid(row=0, column=1, padx=16, pady=16, sticky="nsew")
        self.screen_container.inner.grid_columnconfigure(0, weight=1)
        self.screen_container.inner.grid_rowconfigure(1, weight=1)

        # Top LCD Status Bar
        self.header_bar = ctk.CTkFrame(
            self.screen_container.inner,
            height=42,
            corner_radius=0,
            fg_color=POKENAV_ACCENT
        )
        self.header_bar.grid(row=0, column=0, padx=8, pady=(8, 6), sticky="ew")
        self.header_bar.grid_propagate(False)

        self.screen_title = ctk.CTkLabel(
            self.header_bar,
            text="// POKENAV SYSTEM",
            text_color="#0F172A",
            font=self.font_md
        )
        self.screen_title.pack(side="left", padx=14, pady=8)

        # Dynamic Content Frame
        self.content_frame = ctk.CTkFrame(
            self.screen_container.inner,
            corner_radius=0,
            fg_color="transparent"
        )
        self.content_frame.grid(row=1, column=0, padx=8, pady=4, sticky="nsew")

        # Bottom Stepped PixelBox Dialogue / Status Bar
        self.dialog_box = PixelBox(
            self.screen_container.inner,
            bg_color=POKENAV_SIDEBAR,
            border_color=POKENAV_ACCENT,
            step=4,
            border_px=2,
            height=62
        )
        self.dialog_box.grid(row=2, column=0, padx=8, pady=(4, 8), sticky="ew")

        self.dialog_label = ctk.CTkLabel(
            self.dialog_box.inner,
            text="Ready.",
            text_color=TEXT_LIGHT,
            font=self.font_sm,
            anchor="w"
        )
        self.dialog_label.pack(fill="both", expand=True, padx=10, pady=4)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def load_module(self, title, hint_text):
        self.clear_content()
        self.screen_title.configure(text=f"// {title}")
        self.dialog_label.configure(text=hint_text)
        """
        # commented out bc im not done yettt
        if title == "POKEDEX":
            view = PokemonDexView(
                self.content_frame,
                self.font_md,
                self.font_sm,
                status_callback=lambda msg: self.dialog_label.configure(text=msg)
            )
            view.pack(fill="both", expand=True)
            return
        """

        # for screens that are built, sidebar label -> view class
        views = {
            "TRAINERS": TrainersView,
            "LOCATIONS": LocationsView,
            "TARGET LIST": TargetListView,
            "REPORTS": ReportsView,
        }
        if title in views:
            view = views[title](
                self.content_frame,
                self.font_md,
                self.font_sm,
                status_callback=lambda msg: self.dialog_label.configure(text=msg)
            )
            view.pack(fill="both", expand=True)
            return

        label = ctk.CTkLabel(
            self.content_frame,
            text=f"[{title} VIEW]\n{hint_text}",
            text_color=TEXT_LIGHT,
            font=self.font_md
        )
        label.pack(expand=True)

