"""
File: pixel_widgets.py
Owner: Keith Isaac C. Kua
Purpose: Draws GBA-style stepped pixel-corner frames using tk.Canvas.
"""

import tkinter as tk
import customtkinter as ctk


class PixelBox(ctk.CTkFrame):
    """A container with stepped GBA-style pixelated corners instead of smooth curves."""
    def __init__(self, master, bg_color="#0F172A", border_color="#10B981", step=4, border_px=3, **kwargs):
        super().__init__(master, corner_radius=0, fg_color="transparent", **kwargs)
        self.bg_color = bg_color
        self.border_color = border_color
        self.step = step
        self.border_px = border_px

        # Match parent background so outer corners blend seamlessly
        parent_bg = master.cget("fg_color")
        if isinstance(parent_bg, tuple):
            parent_bg = parent_bg[1]
        if not parent_bg or parent_bg == "transparent":
            parent_bg = "#162238"

        self.canvas = tk.Canvas(self, bg=parent_bg, highlightthickness=0, bd=0)
        self.canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Inner frame where your actual labels/buttons go
        self.inner = ctk.CTkFrame(self, corner_radius=0, fg_color=bg_color)
        self.inner.pack(fill="both", expand=True, padx=step + border_px, pady=step + border_px)

        self.bind("<Configure>", self._redraw)

    def _stepped_points(self, x1, y1, x2, y2, s):
        """Generates coordinates for a 2-step pixel-art notched rectangle."""
        return [
            x1 + s*2, y1,       x2 - s*2, y1,
            x2 - s*2, y1 + s,   x2 - s,   y1 + s,
            x2 - s,   y1 + s*2, x2,       y1 + s*2,
            x2,       y2 - s*2, x2 - s,   y2 - s*2,
            x2 - s,   y2 - s,   x2 - s*2, y2 - s,
            x2 - s*2, y2,       x1 + s*2, y2,
            x1 + s*2, y2 - s,   x1 + s,   y2 - s,
            x1 + s,   y2 - s*2, x1,       y2 - s*2,
            x1,       y1 + s*2, x1 + s,   y1 + s*2,
            x1 + s,   y1 + s,   x1 + s*2, y1 + s,
        ]

    def _redraw(self, event=None):
        self.canvas.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 20:
            return
        s = self.step
        b = self.border_px

        # Outer border polygon
        outer_pts = self._stepped_points(0, 0, w, h, s)
        self.canvas.create_polygon(outer_pts, fill=self.border_color, outline="")

        # Inner fill polygon
        inner_pts = self._stepped_points(b, b, w - b, h - b, max(2, s - 1))
        self.canvas.create_polygon(inner_pts, fill=self.bg_color, outline="")
