# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The first page: what is ready, and a way into each tool."""

from __future__ import annotations

from .i18n import mark, number, tr
from .theme import DARK, HERO_PNGS, asset_path, display_font_family
from .tk import Canvas, PhotoImage, TclError, ttk

HERO_HEIGHT = 460
HERO_CLEAR = 900
CARDS = (
    ("cheats", "cheats", mark("Cheats"), mark("Add cheats to the ISO"),
     mark("Write cheats into a copy of the disc."), mark("Choose cheats")),
    ("voices", "voices", mark("Voices"), mark("Extract, replace, undub"),
     mark("Swap voice lines or restore the Japanese audio."),
     mark("Open voices")),
    ("glyphs", "glyphs", mark("Glyphs"), mark("PCSX2 Text texture replacement"),
     mark("Turn the game's letters into HD textures."),
     mark("Open glyphs")),
)


class HomeCard:
    """One tool, clickable anywhere."""

    def __init__(self, parent, theme, icon, name, headline, text, action,
                 command):
        px = theme.px
        self.frame = ttk.Frame(parent, style="Card.TFrame", cursor="hand2",
                               padding=(px(18), px(14), px(18), px(15)))
        self.frame.columnconfigure(1, weight=1)
        self.frame.rowconfigure(3, weight=1)
        self.parts = (
            (ttk.Label(self.frame, image=theme.icon(icon, "accent", 17)),
             "Muted.TLabel", dict(row=0, column=0, padx=(0, px(8)))),
            (ttk.Label(self.frame, text=tr(name)), "Muted.TLabel",
             dict(row=0, column=1, sticky="w")),
            (ttk.Label(self.frame, text=tr(headline), justify="left"),
             "Heading.TLabel",
             dict(row=1, column=0, columnspan=2, sticky="w",
                  pady=(px(6), 0))),
            (ttk.Label(self.frame, text=tr(text), justify="left"),
             "Muted.TLabel",
             dict(row=2, column=0, columnspan=2, sticky="new",
                  pady=(px(2), px(10)))),
        )
        for widget, _style, place in self.parts:
            widget.grid(**place)
        self.wrapped = [part[0] for part in self.parts[2:]]
        self._wrap(px(200))
        self.frame.bind("<Configure>", lambda event: self._wrap(
            max(1, event.width - px(36))))
        self.link = ttk.Button(self.frame, text=tr(action), command=command,
                               cursor="hand2")
        self.link.grid(row=4, column=0, columnspan=2, sticky="w")
        for widget in (self.frame, *(part[0] for part in self.parts)):
            widget.bind("<Button-1>", lambda _event: command())
        self.frame.bind("<Enter>", lambda _event: self._hover(True))
        self.frame.bind("<Leave>", self._left)
        self._hover(False)

    def _wrap(self, width):
        for label in self.wrapped:
            label.configure(wraplength=width)

    def _left(self, event):
        if not self._contains(event.x_root, event.y_root):
            self._hover(False)

    def _contains(self, x, y):
        try:
            widget = self.frame.winfo_containing(x, y)
        except (KeyError, TclError):
            return False
        while widget is not None:
            if widget is self.frame:
                return True
            widget = widget.master
        return False

    def _hover(self, inside):
        self.frame.state(["active" if inside else "!active"])
        prefix = "Hover" if inside else "Card"
        for widget, style, _place in self.parts:
            widget.configure(style=prefix + style)
        self.link.configure(style=f"{prefix}Link.TButton")


class HomePage:
    def __init__(self, parent, theme, open_tool, workspace_summary,
                 check_updates=None, clear_cache=None):
        self.theme = theme
        self.workspace_summary = workspace_summary
        px, fonts = theme.px, theme.fonts
        self.canvas = Canvas(parent, highlightthickness=0, bd=0,
                             background=DARK["bg"], takefocus=0)
        self.canvas.pack(fill="both", expand=True)
        self.heroes = {}
        self.hero_item = self.canvas.create_image(0, 0, anchor="ne")
        serif = display_font_family(theme.root)

        def text(value="", colour="text", font=fonts["body"]):
            return self.canvas.create_text(
                0, 0, anchor="nw", text=value, fill=DARK[colour], font=font)

        self.series_item = text("V A L K Y R I E   P R O F I L E   2",
                                "accent", (serif, 11))
        self.name_item = text("Silmeria Tools", "text", (serif, 33))
        self.rule_item = self.canvas.create_line(
            0, 0, 1, 0, fill=DARK["accent"], width=px(1))
        self.gem_item = self.canvas.create_polygon(
            0, 0, 0, 0, 0, 0, fill=DARK["accent"])
        self.dot_item = self.canvas.create_oval(0, 0, 1, 1, width=0)
        self.state_item = text()
        self.start_btn = ttk.Button(
            self.canvas, text=tr("Build a translated ISO"), style="Hero.TButton",
            command=lambda: open_tool("translate"))
        self.start_item = self.canvas.create_window(
            0, 0, anchor="nw", window=self.start_btn)
        self.update_btn = ttk.Button(
            self.canvas, text=" " + tr("Check for updates"), style="PageLink.TButton",
            image=theme.icon("update", "accent", 15), compound="left",
            cursor="hand2", command=check_updates or (lambda: None))
        self.update_btn_item = self.canvas.create_window(
            0, 0, anchor="nw", window=self.update_btn,
            state="normal" if check_updates else "hidden")
        self.update_item = text("", "muted", fonts["small"])
        self.cache_btn = ttk.Button(
            self.canvas, text=" " + tr("Clear build cache"), style="PageLink.TButton",
            image=theme.icon("clear", "accent", 15), compound="left",
            cursor="hand2", command=clear_cache or (lambda: None))
        self.cache_btn_item = self.canvas.create_window(
            0, 0, anchor="nw", window=self.cache_btn, state="hidden")
        self.cache_item = text("", "muted", fonts["small"])

        row = ttk.Frame(self.canvas, style="Page.TFrame")
        row.rowconfigure(0, weight=1)
        self.cards = {}
        for column, (key, *details) in enumerate(CARDS):
            row.columnconfigure(column * 2, weight=1, uniform="cards")
            if column:
                row.columnconfigure(column * 2 - 1, minsize=px(12))
            card = HomeCard(row, theme, *details,
                            command=lambda chosen=key: open_tool(chosen))
            card.frame.grid(row=0, column=column * 2, sticky="nsew")
            self.cards[key] = card
        self.row = row
        self.row_item = self.canvas.create_window(0, 0, anchor="nw",
                                                  window=row)
        self.canvas.bind("<Configure>", self._place)
        row.bind("<Configure>", self._place)
        self.refresh()

    def _show_hero(self, width, room):
        """Use the largest artwork that fits; returns its drawn scale."""
        sizes = sorted(HERO_PNGS)
        fitting = [size for size in sizes if size >= self.theme.scale - 0.1
                   and HERO_HEIGHT * size <= room
                   and HERO_CLEAR * size <= width]
        size = (fitting[-1] if fitting else min(
            sizes, key=lambda each: abs(each - self.theme.scale)))
        if size not in self.heroes:
            path = asset_path(HERO_PNGS[size])
            try:
                self.heroes[size] = PhotoImage(
                    master=self.theme.root, file=str(path)) if path else ""
            except Exception:
                self.heroes[size] = ""
        self.canvas.itemconfigure(self.hero_item, image=self.heroes[size])
        return size

    def set_update_status(self, text, tone="muted", checking=False):
        """Show what the last update check found next to its button."""
        self.canvas.itemconfigure(self.update_item, text=text,
                                  fill=DARK[tone])
        self.update_btn.state(["disabled" if checking else "!disabled"])

    def set_cache_status(self, size):
        """Offer to clear the kept build cache when it holds anything."""
        shown = "normal" if size else "hidden"
        self.canvas.itemconfigure(self.cache_btn_item, state=shown)
        self.canvas.itemconfigure(
            self.cache_item, state=shown,
            text=tr("{size} MB kept to speed up builds",
                    size=number(size / 1e6)))
        self._place()

    def refresh(self):
        ready, note = self.workspace_summary()
        self.canvas.itemconfigure(
            self.state_item, text=tr("Ready") if ready else note)
        self.canvas.itemconfigure(
            self.dot_item, fill=DARK["ok" if ready else "warn"])

    def _place(self, _event=None):
        canvas, px = self.canvas, self.theme.px
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width <= 1 or height <= 1:
            return
        pad = px(32)
        cards = self.row.winfo_reqheight()
        room = height - cards - pad
        hero = self._show_hero(width, room)
        canvas.coords(self.hero_item, max(width, px(HERO_CLEAR)), 0)
        bottom = min(room, int((HERO_HEIGHT + 60) * hero))
        canvas.coords(self.row_item, pad, bottom)
        canvas.itemconfigure(self.row_item, width=max(1, width - 2 * pad))

        def tall(item):
            box = canvas.bbox(item)
            return box[3] - box[1] if box else 0

        canvas.itemconfigure(self.state_item, width=px(330))
        button = self.start_btn.winfo_reqheight()
        block = (tall(self.series_item) + tall(self.name_item) + px(20)
                 + tall(self.state_item) + px(18) + button + px(10)
                 + self.update_btn.winfo_reqheight()
                 + self._cache_height())
        y = max(px(24), (bottom - block) // 2)
        canvas.coords(self.series_item, pad + px(2), y)
        y += tall(self.series_item) + px(2)
        canvas.coords(self.name_item, pad, y)
        y += tall(self.name_item) + px(8)
        gem = px(4)
        canvas.coords(self.gem_item, pad, y, pad + gem, y - gem,
                      pad + 2 * gem, y, pad + gem, y + gem)
        canvas.coords(self.rule_item, pad + 2 * gem, y, pad + px(64), y)
        y += px(14)
        dot, line = px(7), self.theme.line_height("body")
        top = y + (line - dot) // 2 + 1
        canvas.coords(self.dot_item, pad, top, pad + dot, top + dot)
        canvas.coords(self.state_item, pad + px(16), y)
        y += tall(self.state_item) + px(18)
        canvas.coords(self.start_item, pad, y)
        y += button + px(10)
        canvas.coords(self.update_btn_item, pad, y)
        link = self.update_btn.winfo_reqheight()
        canvas.coords(self.update_item,
                      pad + self.update_btn.winfo_reqwidth() + px(14),
                      y + (link - self.theme.line_height("small")) // 2)
        y += link + px(4)
        canvas.coords(self.cache_btn_item, pad, y)
        canvas.coords(self.cache_item,
                      pad + self.cache_btn.winfo_reqwidth() + px(14),
                      y + (self.cache_btn.winfo_reqheight()
                           - self.theme.line_height("small")) // 2)

    def _cache_height(self):
        if self.canvas.itemcget(self.cache_btn_item, "state") == "hidden":
            return 0
        return self.cache_btn.winfo_reqheight() + self.theme.px(4)
