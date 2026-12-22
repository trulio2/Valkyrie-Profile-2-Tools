# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Colours, fonts and widget styles shared by every tool window."""

from __future__ import annotations

import ctypes
import sys

from ..scripts.paths import PROJECT_ROOT
from . import art
from .tk import PhotoImage, tkfont, ttk

ICON_ICO = "images/vp2_release.ico"
ICON_PNG = "images/vp2_release.png"
HERO_PNGS = {
    1.0: "images/vp2_release_hero.png",
    1.5: "images/vp2_release_hero@1.5x.png",
    2.0: "images/vp2_release_hero@2x.png",
}

DARK = {
    "bg": "#0d1119",
    "sidebar": "#0a0d14",
    "surface": "#151b27",
    "surface_hi": "#202838",
    "field": "#0f141e",
    "border": "#2b3547",
    "text": "#eaeef6",
    "muted": "#96a2b8",
    "faint": "#7c879d",
    "disabled": "#586377",
    "accent": "#e6c281",
    "accent_hi": "#f3d59b",
    "accent_dim": "#594c33",
    "on_accent": "#1a150b",
    "ok": "#8fd3a4",
    "warn": "#f2a467",
    "error": "#f5838f",
}


def asset_path(name):
    path = PROJECT_ROOT / name
    return path if path.is_file() else None


def ui_font_family():
    if sys.platform == "win32":
        return "Segoe UI"
    if sys.platform == "darwin":
        return "SF Pro Text"
    return "DejaVu Sans"


def mono_font_family():
    if sys.platform == "win32":
        return "Consolas"
    if sys.platform == "darwin":
        return "Menlo"
    return "DejaVu Sans Mono"


def display_font_family(root):
    installed = set(tkfont.families(root))
    for name in ("Palatino Linotype", "Palatino", "Georgia", "DejaVu Serif"):
        if name in installed:
            return name
    return ui_font_family()


def enable_dpi_awareness():
    if sys.platform != "win32":
        return
    try:
        if ctypes.windll.user32.SetProcessDpiAwarenessContext(
                ctypes.c_void_p(-4)):
            return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def apply_dpi_scaling(root) -> float:
    try:
        dpi = float(root.winfo_fpixels("1i"))
    except Exception:
        dpi = 96.0
    if dpi <= 0:
        dpi = 96.0
    root.tk.call("tk", "scaling", dpi / 72.0)
    return dpi / 96.0


def initial_window_geometry(root, width, height) -> str:
    """Centred, and never larger than the screen it opens on."""
    width, height = max(1, int(width)), max(1, int(height))
    try:
        screen_width = max(1, int(root.winfo_screenwidth()))
        screen_height = max(1, int(root.winfo_screenheight()))
    except Exception:
        screen_width, screen_height = width, height + 80
    width = min(width, screen_width)
    height = min(height, max(1, screen_height - 80))
    x = max(0, (screen_width - width) // 2)
    y = max(0, (screen_height - height) // 2)
    return f"{width}x{height}+{x}+{y}"


def apply_window_icon(root):
    ico = asset_path(ICON_ICO)
    if ico and sys.platform == "win32":
        try:
            root.iconbitmap(default=str(ico))
            return
        except Exception:
            pass
    png = asset_path(ICON_PNG)
    if png:
        try:
            root._vp2_icon = PhotoImage(master=root, file=str(png))
            root.iconphoto(True, root._vp2_icon)
        except Exception:
            pass


def use_dark_titlebar(root):
    if sys.platform != "win32":
        return
    try:
        root.update_idletasks()
        handle = (ctypes.windll.user32.GetParent(root.winfo_id())
                  or root.winfo_id())

        def attribute(number, value):
            value = ctypes.c_int(value)
            return ctypes.windll.dwmapi.DwmSetWindowAttribute(
                handle, number, ctypes.byref(value), ctypes.sizeof(value))

        if attribute(20, 1) != 0:
            attribute(19, 1)
        red, green, blue = art.rgb(DARK["sidebar"])
        attribute(35, red | green << 8 | blue << 16)
        ctypes.windll.user32.SetWindowPos(handle, 0, 0, 0, 0, 0, 0x0027)
    except Exception:
        pass


class Theme:
    """The styles of one Tk interpreter, and the images they use."""

    def __init__(self, root, scale):
        self.root = root
        self.scale = scale
        self.images = {}
        ui = ui_font_family()
        heading = "Segoe UI Semibold" if ui == "Segoe UI" else ui
        weight = () if heading != ui else ("bold",)
        self.fonts = {
            "title": (heading, 18, *weight),
            "heading": (heading, 11, *weight),
            "body": (ui, 10),
            "small": (ui, 9),
            "button": (heading, 10, *weight),
            "action": (heading, 12, *weight),
            "nav": (ui, 10),
            "section": (heading, 8, *weight),
            "mono": (mono_font_family(), 9),
        }
        self.style = ttk.Style(root)
        self._install()

    def px(self, value):
        return max(1, int(round(value * self.scale))) if value else 0

    def line_height(self, name):
        return tkfont.Font(
            root=self.root, font=self.fonts[name]).metrics("linespace")

    def _image(self, key, data):
        if key not in self.images:
            self.images[key] = PhotoImage(master=self.root, data=data())
        return self.images[key]

    def icon(self, name, colour="muted", size=18):
        """An icon in a palette colour, at the display's scale."""
        size = self.px(size)
        value = DARK.get(colour, colour)
        return self._image(("icon", name, value, size),
                           lambda: art.icon_png(name, size, value))

    def _box(self, element, default, states=(), radius=6, size=(120, 24),
             line=1, under=None):
        """Register a stretchable rounded box; each look is (fill, border)."""
        radius = self.px(radius)
        width = 2 * radius + self.px(size[0])
        height = 2 * radius + self.px(size[1])

        def look(fill, border):
            return self._image(
                ("box", fill, border, radius, width, height, line, under),
                lambda: art.rounded_png(width, height, radius, fill, border,
                                        self.px(line), under))

        self.style.element_create(
            element, "image", look(*default),
            *((state, look(*colours)) for state, colours in states),
            border=radius, padding=0, width=2 * radius, height=2 * radius,
            sticky="nswe")

    def _install(self):
        style, fonts, px = self.style, self.fonts, self.px
        style.theme_use("clam")
        root = self.root
        root.configure(background=DARK["bg"])
        for option, value in {
            "background": DARK["surface_hi"],
            "foreground": DARK["text"],
            "selectBackground": DARK["accent_dim"],
            "selectForeground": DARK["text"],
            "borderWidth": 0,
            "relief": "flat",
            "font": fonts["body"],
        }.items():
            root.option_add(f"*TCombobox*Listbox.{option}", value)
        for name in ("TCombobox", "TSpinbox"):
            for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                root.unbind_class(name, event)

        style.configure(
            ".", background=DARK["bg"], foreground=DARK["text"],
            fieldbackground=DARK["field"], font=fonts["body"], borderwidth=0,
            focuscolor=DARK["accent"], troughcolor=DARK["bg"],
            selectbackground=DARK["accent_dim"],
            selectforeground=DARK["text"], insertcolor=DARK["text"])
        self._labels()
        self._buttons()
        self._fields()
        self._checkboxes()
        self._tabs()
        self._bars()

    def _labels(self):
        style, fonts = self.style, self.fonts
        for prefix, colour in (("Page", "bg"), ("Card", "surface"),
                               ("Bar", "sidebar"), ("Side", "sidebar"),
                               ("Hover", "surface_hi")):
            background = DARK[colour]
            style.configure(f"{prefix}.TFrame", background=background)
            for name, foreground, font in (
                    ("", "text", "body"), ("Muted", "muted", "small"),
                    ("Heading", "text", "heading"),
                    ("Title", "text", "title"),
                    ("Section", "accent", "section"),
                    ("Faint", "faint", "small"),
                    ("Ok", "ok", "body"), ("Error", "error", "body")):
                style.configure(f"{prefix}{name}.TLabel",
                                background=background, font=fonts[font],
                                foreground=DARK[foreground])
        for name in ("ok", "warn", "error"):
            style.configure(f"{name.capitalize()}.TLabel",
                            background=DARK["surface"],
                            foreground=DARK[name], font=fonts["small"])
        style.configure("Line.TFrame", background=DARK["border"])
        style.configure("Surface.TFrame", background=DARK["surface"])
        self._box("Card.box", (DARK["surface"], DARK["border"]), (
            ("active", (DARK["surface_hi"], DARK["faint"])),
        ), radius=9, size=(260, 90), under=DARK["bg"])
        style.layout("Card.TFrame", [("Card.box", {"sticky": "nswe"})])
        style.configure("Card.TFrame", background=DARK["bg"])

    def _button(self, name, box, **options):
        self.style.layout(f"{name}.TButton", [(box, {
            "sticky": "nswe", "children": [("Button.padding", {
                "sticky": "nswe", "children": [
                    ("Button.label", {"sticky": "nswe"})]})]})])
        self.style.configure(f"{name}.TButton", **options)

    def _buttons(self):
        style, fonts, px = self.style, self.fonts, self.px
        surface_hi, border = DARK["surface_hi"], DARK["border"]
        self._box("Button.box", (surface_hi, border), (
            ("disabled", (DARK["surface"], surface_hi)),
            ("pressed", (DARK["surface"], border)),
            ("focus", (surface_hi, DARK["accent"])),
            ("active", (border, DARK["faint"]))))
        self.style.layout("TButton", [("Button.box", {
            "sticky": "nswe", "children": [("Button.padding", {
                "sticky": "nswe", "children": [
                    ("Button.label", {"sticky": "nswe"})]})]})])
        style.configure("TButton", foreground=DARK["text"], anchor="center",
                        background=DARK["surface"],
                        padding=(px(16), px(7)))
        style.map("TButton", foreground=[("disabled", DARK["disabled"])],
                  background=[])
        self._button("Bar", "Button.box", background=DARK["sidebar"])

        accent = DARK["accent"]
        self._box("Accent.box", (accent, accent), (
            ("disabled", (surface_hi, surface_hi)),
            ("pressed", ("#cda968", "#cda968")),
            ("focus", (accent, DARK["text"])),
            ("active", (DARK["accent_hi"], DARK["accent_hi"]))), radius=7)
        for name, background, font, padding in (
                ("Accent", "sidebar", "button", (px(22), px(8))),
                ("CardAccent", "surface", "button", (px(22), px(8))),
                ("Hero", "bg", "action", (px(32), px(13)))):
            self._button(name, "Accent.box", background=DARK[background],
                         foreground=DARK["on_accent"], font=fonts[font],
                         padding=padding)
            style.map(f"{name}.TButton",
                      foreground=[("disabled", DARK["disabled"])],
                      background=[])

        side = DARK["sidebar"]
        self._box("Nav.box", (side, side), (
            ("disabled", (side, side)),
            ("focus", (side, DARK["accent_dim"])),
            ("active", (DARK["surface"], DARK["surface"]))),
            under=side)
        self._box("NavSelected.box", (surface_hi, surface_hi), (
            ("focus", (surface_hi, DARK["accent_dim"])),), under=side)
        for name, colour, box in (("Nav", "muted", "Nav.box"),
                                  ("NavSelected", "text", "NavSelected.box")):
            self._button(name, box, background=side, anchor="w",
                         foreground=DARK[colour], font=fonts["nav"],
                         padding=(px(12), px(8)))
            style.map(f"{name}.TButton", background=[], foreground=[
                ("disabled", DARK["disabled"] if name == "Nav"
                 else DARK["text"]), ("active", DARK["text"])])

        for name, background in (("CardLink", "surface"),
                                 ("HoverLink", "surface_hi"),
                                 ("SideLink", "sidebar"),
                                 ("PageLink", "bg")):
            style.layout(f"{name}.TButton", [
                ("Button.label", {"sticky": "nswe"})])
            style.configure(f"{name}.TButton", background=DARK[background],
                            foreground=accent, font=fonts["body"],
                            anchor="w", padding=0)
            style.map(f"{name}.TButton", background=[], foreground=[
                ("focus", DARK["accent_hi"]), ("active", DARK["accent_hi"])])

    def _fields(self):
        style, px = self.style, self.px
        self._box("Field.box", (DARK["field"], DARK["border"]), (
            ("disabled", (DARK["surface"], DARK["border"])),
            ("focus", (DARK["field"], DARK["accent"])),
            ("active", (DARK["field"], DARK["faint"]))),
            under=DARK["surface"])
        arrow = px(14)
        for name, icon in (("Combo.downarrow", "down"),
                           ("Spin.downarrow", "down"),
                           ("Spin.uparrow", "up")):
            style.element_create(name, "image", self.icon(icon, "muted", 14),
                                 ("disabled", self.icon(icon, "disabled", 14)),
                                 ("active", self.icon(icon, "text", 14)),
                                 width=arrow + px(10), sticky="")
        text = ("Entry.padding", {"expand": 1, "sticky": "nswe", "children": [
            ("Entry.textarea", {"sticky": "nswe"})]})
        style.layout("TEntry", [
            ("Field.box", {"sticky": "nswe", "children": [text]})])
        style.layout("TCombobox", [("Field.box", {
            "sticky": "nswe", "children": [
                ("Combo.downarrow", {"side": "right", "sticky": "ns"}),
                ("Combobox.padding", {
                    "expand": 1, "sticky": "nswe", "children": [
                        ("Combobox.textarea", {"sticky": "nswe"})]})]})])
        style.layout("TSpinbox", [("Field.box", {
            "sticky": "nswe", "children": [
                ("Spin.uparrow", {"side": "right", "sticky": "ns"}),
                ("Spin.downarrow", {"side": "right", "sticky": "ns"}),
                ("Spinbox.padding", {
                    "expand": 1, "sticky": "nswe", "children": [
                        ("Spinbox.textarea", {"sticky": "nswe"})]})]})])
        for name in ("TEntry", "TCombobox", "TSpinbox"):
            style.configure(name, foreground=DARK["text"],
                            background=DARK["surface"],
                            fieldbackground=DARK["field"],
                            padding=(px(10), px(7)))
            style.map(name, foreground=[("disabled", DARK["muted"])],
                      fieldbackground=[], background=[])
        side = DARK["sidebar"]
        self._box("SideField.box", (side, DARK["border"]), (
            ("disabled", (side, DARK["surface"])),
            ("focus", (side, DARK["accent_dim"])),
            ("active", (DARK["surface"], DARK["faint"]))), under=side)
        style.layout("Side.TCombobox", [("SideField.box", {
            "sticky": "nswe", "children": [
                ("Combo.downarrow", {"side": "right", "sticky": "ns"}),
                ("Combobox.padding", {
                    "expand": 1, "sticky": "nswe", "children": [
                        ("Combobox.textarea", {"sticky": "nswe"})]})]})])
        style.configure("Side.TCombobox", foreground=DARK["muted"],
                        background=side, fieldbackground=side)
        style.map("Side.TCombobox",
                  foreground=[("disabled", DARK["disabled"]),
                              ("active", DARK["text"])],
                  selectbackground=[("readonly", side)],
                  selectforeground=[("disabled", DARK["disabled"]),
                                    ("active", DARK["text"]),
                                    ("readonly", DARK["muted"])])
        style.map("TCombobox", fieldbackground=[],
                  selectbackground=[("readonly", DARK["field"])],
                  selectforeground=[("disabled", DARK["muted"]),
                                    ("readonly", DARK["text"])])

    def _checkboxes(self):
        style, px = self.style, self.px
        size, radius, line, gap = px(18), px(5), px(1.4), px(10)

        def box(fill, border, mark=None):
            return self._image(("check", fill, border, mark), lambda:
                               art.checkbox_png(size, radius, fill, border,
                                                line, mark, gap))

        accent, dim = DARK["accent"], DARK["accent_dim"]
        style.element_create(
            "Check.indicator", "image", box(DARK["field"], DARK["disabled"]),
            ("disabled selected", box(dim, dim, DARK["text"])),
            ("disabled", box(DARK["surface"], DARK["border"])),
            ("focus selected", box(accent, DARK["text"], DARK["on_accent"])),
            ("active selected", box(DARK["accent_hi"], DARK["accent_hi"],
                                    DARK["on_accent"])),
            ("selected", box(accent, accent, DARK["on_accent"])),
            ("focus", box(DARK["field"], DARK["accent"])),
            ("active", box(DARK["surface_hi"], DARK["muted"])), sticky="w")
        for name in ("TCheckbutton", "Chip.TCheckbutton",
                     "Cheat.TCheckbutton"):
            style.layout(name, [("Checkbutton.padding", {
                "sticky": "nswe", "children": [
                    ("Check.indicator", {"side": "left", "sticky": ""}),
                    ("Checkbutton.label", {
                        "side": "left", "sticky": "nswe"})]})])
            style.configure(name, background=DARK["surface"],
                            foreground=DARK["text"], font=self.fonts["body"],
                            padding=(0, px(3)))
            style.map(name, background=[
                ("disabled", DARK["surface"]), ("pressed", DARK["surface"]),
                ("active", DARK["surface"])],
                foreground=[("disabled", DARK["muted"])])

    def _tabs(self):
        style, px = self.style, self.px
        background = DARK["bg"]
        style.configure(
            "TNotebook", background=background, borderwidth=0, relief="flat",
            padding=0, bordercolor=background, lightcolor=background,
            darkcolor=background, tabmargins=(0, 0, 0, px(12)))
        blank = self._image(("blank", background), lambda: art.png(
            px(160), [bytes(art.rgb(background) + (255,)) * px(160)]
            * px(80)))
        style.element_create("Tabs.client", "image", blank, border=0,
                             padding=0, sticky="nswe")
        style.layout("TNotebook", [("Tabs.client", {"sticky": "nswe"})])
        self._box("Tab.box", (background, background), (
            ("selected", (DARK["surface_hi"], DARK["border"])),
            ("active", (DARK["surface"], DARK["surface"]))),
            under=background)
        style.layout("TNotebook.Tab", [("Tab.box", {
            "sticky": "nswe", "children": [("Notebook.padding", {
                "sticky": "nswe", "children": [
                    ("Notebook.label", {"sticky": ""})]})]})])
        style.configure("TNotebook.Tab", background=background,
                        foreground=DARK["muted"], font=self.fonts["button"],
                        padding=(px(17), px(8)), borderwidth=0)
        style.map("TNotebook.Tab", background=[], padding=[], expand=[],
                  lightcolor=[], bordercolor=[], foreground=[
                      ("selected", DARK["accent"]), ("active", DARK["text"])])

    def _bars(self):
        style, px = self.style, self.px
        height = px(3)

        def flat(colour):
            return self._image(("flat", colour), lambda: art.png(
                px(160), [bytes(art.rgb(colour) + (255,)) * px(160)] * height))

        style.element_create("Line.trough", "image", flat(DARK["border"]),
                             width=1, height=height, sticky="we")
        style.element_create("Line.pbar", "image", flat(DARK["accent"]),
                             width=1, height=height, sticky="we")
        style.layout("Horizontal.TProgressbar", [("Line.trough", {
            "sticky": "nswe", "children": [
                ("Line.pbar", {"side": "left", "sticky": "ns"})]})])
        style.configure("Horizontal.TProgressbar", background=DARK["accent"],
                        thickness=height, borderwidth=0)

        thumb, radius = px(8), px(4)
        for name, page in (("Vertical", "bg"), ("Vertical.Card", "surface")):
            def grip(colour, page=page):
                return self._image(("thumb", colour, page), lambda:
                                   art.rounded_png(
                                       thumb, px(48), radius, DARK[colour],
                                       under=DARK[page]))

            style.element_create(
                f"{name}.thumb", "image", grip("border"),
                ("disabled", grip(page)),
                ("pressed", grip("muted")), ("active", grip("faint")),
                border=(0, radius), width=thumb, height=px(32),
                sticky="ns")
            style.layout(f"{name}.TScrollbar", [("Vertical.Scrollbar.trough", {
                "sticky": "ns", "children": [
                    (f"{name}.thumb", {"expand": 1, "sticky": "nswe"})]})])
            style.configure(f"{name}.TScrollbar", troughcolor=DARK[page],
                            background=DARK[page], bordercolor=DARK[page],
                            lightcolor=DARK[page], darkcolor=DARK[page],
                            borderwidth=0, width=thumb, arrowsize=thumb)


def theme(root, scale=None) -> Theme:
    """This interpreter's theme, installed on first use."""
    current = getattr(root, "_vp2_theme", None)
    if current is None:
        current = root._vp2_theme = Theme(
            root, apply_dpi_scaling(root) if scale is None else scale)
    return current


def apply_dark_theme(root, scale=1.0):
    return theme(root, scale).fonts
