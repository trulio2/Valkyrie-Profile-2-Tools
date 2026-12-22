# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Tk names used by the windows, or ``None`` when Python has no Tk."""

try:
    from tkinter import (
        BooleanVar, Canvas, DISABLED, END, Listbox, NORMAL, PhotoImage,
        StringVar, TclError, Text, Tk, Toplevel, filedialog, messagebox,
    )
    from tkinter import font as tkfont
    from tkinter import ttk
except ImportError as exc:  # pragma: no cover - depends on the Python build
    TK_IMPORT_ERROR = exc
    BooleanVar = Canvas = Listbox = PhotoImage = StringVar = Text = None
    Tk = Toplevel = filedialog = messagebox = tkfont = ttk = None
    TclError = RuntimeError
    DISABLED = END = NORMAL = None
else:
    TK_IMPORT_ERROR = None
