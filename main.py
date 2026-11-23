"""
File: main.py
Owner: 
Purpose: Entry point that launches the PokéNav database application.
"""

from ui.main_window import PokeNavApp

if __name__ == "__main__":
    app = PokeNavApp()
    app.mainloop()
