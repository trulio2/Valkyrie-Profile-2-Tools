# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The page every tool is built on, and the pieces it is made of."""

from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Any, NamedTuple

from ..app_meta import VERSION
from . import theme as look
from .i18n import mark, message, tr
from .theme import DARK
from .tk import (
    BooleanVar, Canvas, DISABLED, END, NORMAL, StringVar, Text, messagebox,
    ttk,
)


class _QueueStream:
    def __init__(self, target):
        self.target = target

    def write(self, value):
        if value:
            self.target.put(("line", value))
        return len(value) if value else 0

    def flush(self):
        pass


class TaskRunner:
    """Run a job off the Tk thread and stream its output back."""
    BATCH = 200

    def __init__(self, root, on_line, on_done):
        self.root = root
        self.on_line = on_line
        self.on_done = on_done
        self.events = queue.Queue()
        self.thread = None
        self.after_id = None

    @property
    def busy(self):
        return bool(self.thread and self.thread.is_alive())

    def start(self, kind, function, *args, **kwargs):
        if self.busy:
            return False
        self.thread = threading.Thread(
            target=self._run, args=(kind, function, args, kwargs), daemon=True)
        self.thread.start()
        self._poll()
        return True

    def _run(self, kind, function, args, kwargs):
        saved = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = _QueueStream(self.events)
        try:
            result = function(*args, **kwargs)
        except BaseException as exc:
            self.events.put(("line", traceback.format_exc()))
            self.events.put(("done", kind, None, exc))
        else:
            self.events.put(("done", kind, result, None))
        finally:
            sys.stdout, sys.stderr = saved

    def _poll(self):
        backlog = self._drain()
        if self.busy or not self.events.empty():
            self.after_id = self.root.after(1 if backlog else 60, self._poll)
        else:
            self.after_id = None

    def _drain(self):
        for _ in range(self.BATCH):
            try:
                item = self.events.get_nowait()
            except queue.Empty:
                return False
            if item[0] == "line":
                self.on_line(item[1])
            else:
                self.on_done(*item[1:])
        return True


WHEEL_EVENTS = ("<MouseWheel>", "<Button-4>", "<Button-5>")


class ScrollArea(ttk.Frame if ttk else object):
    """A column of widgets that scrolls once it no longer fits."""

    def __init__(self, parent, theme, surface="bg"):
        prefix = "Page" if surface == "bg" else "Surface"
        super().__init__(parent, style=f"{prefix}.TFrame")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.canvas = Canvas(self, highlightthickness=0, bd=0,
                             background=DARK[surface], takefocus=0,
                             yscrollincrement=theme.px(8))
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.bar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview,
            style=("" if surface == "bg" else "Card.") + "TScrollbar")
        self.bar.grid(row=0, column=1, sticky="ns", padx=(theme.px(6), 0))
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.content = ttk.Frame(self.canvas, style=f"{prefix}.TFrame")
        self.content.columnconfigure(0, weight=1)
        self.window = self.canvas.create_window(
            0, 0, anchor="nw", window=self.content,
            width=self.canvas.winfo_reqwidth())
        self.content.bind("<Configure>", self._measure)
        self.canvas.bind("<Configure>", self._fit)
        top = self.winfo_toplevel()
        for event in WHEEL_EVENTS:
            top.bind(event, self.wheel, add="+")

    def _measure(self, _event=None):
        self.canvas.configure(scrollregion=(
            0, 0, 1, self.content.winfo_reqheight()))

    def _fit(self, event):
        self.canvas.itemconfigure(self.window, width=max(1, event.width))

    def owns(self, widget):
        while widget is not None:
            if widget is self:
                return True
            widget = getattr(widget, "master", None)
        return False

    def wheel(self, event):
        if not self.owns(event.widget) or self.canvas.yview() == (0.0, 1.0):
            return
        if getattr(event, "num", None) == 4:
            units = -6
        elif getattr(event, "num", None) == 5:
            units = 6
        else:
            units = -round(getattr(event, "delta", 0) / 20)
        if units:
            self.canvas.yview_scroll(units, "units")


class Field(NamedTuple):
    frame: Any
    entry: Any
    button: Any
    hint: Any


def open_folder(path):
    try:
        if sys.platform == "win32":
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except OSError as exc:
        messagebox.showerror(tr("Could not open folder"), str(exc))


class ToolPage:
    APP_NAME = TITLE = SUBTITLE = READY = ""
    SCROLLS = True
    CLOSE_WARNING = mark("A job is still running. Close anyway?")
    TRANSIENT = {"status_var", "detail_var", "log_shown"}

    def __init__(self, root, parent=None, on_busy_change=None):
        self.root = root
        self.host = parent or root
        self.embedded = parent is not None
        self.on_busy_change = on_busy_change or (lambda _busy: None)
        self.theme = look.theme(root)
        self.scale = self.theme.scale
        self.fonts = self.theme.fonts
        self.locked = []
        self.wrapping = []
        self.started_at = None
        self.last_output = None
        self.log_shown = BooleanVar(master=root, value=False)
        self.status_var = StringVar(master=root, value=tr(self.READY))
        self.detail_var = StringVar(master=root)
        self.runner = TaskRunner(root, self._on_line, self._on_done)
        if not self.embedded:
            root.title(tr(self.TITLE))
            root.minsize(self._px(760), self._px(560))
            root.geometry(look.initial_window_geometry(
                root, self._px(940), self._px(720)))
            look.apply_window_icon(root)
            root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._build_page()
        self._append_log(f"{self.APP_NAME} {VERSION}\n")

    def _px(self, value):
        return self.theme.px(value)

    # -- the page ---------------------------------------------------------

    def _build_page(self):
        px = self._px
        self.page = ttk.Frame(self.host, style="Page.TFrame")
        self.page.pack(fill="both", expand=True)
        self.page.columnconfigure(0, weight=1)
        self.page.rowconfigure(1, weight=1)

        header = ttk.Frame(self.page, style="Page.TFrame",
                           padding=(px(28), px(24), px(28), px(16)))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        self.title_label = ttk.Label(
            header, text=tr(self.TITLE), style="PageTitle.TLabel")
        self.title_label.grid(row=0, column=0, sticky="w")
        self.wrap(ttk.Label(header, text=tr(self.SUBTITLE),
                            style="PageMuted.TLabel")).grid(
            row=1, column=0, sticky="ew", pady=(px(3), 0))

        holder = ttk.Frame(self.page, style="Page.TFrame",
                           padding=(px(28), 0, px(14), px(12)))
        holder.grid(row=1, column=0, sticky="nsew")
        holder.columnconfigure(0, weight=1)
        holder.rowconfigure(0, weight=1)
        if self.SCROLLS:
            self.scroll = ScrollArea(holder, self.theme)
            self.scroll.grid(row=0, column=0, sticky="nsew")
            self.body = self.scroll.content
        else:
            self.body = ttk.Frame(holder, style="Page.TFrame")
            self.body.grid(row=0, column=0, sticky="nsew",
                           padx=(0, px(14)))
        self.body.columnconfigure(0, weight=1)
        self._build_log()
        self._build_bar()
        self.build_body(self.body)
        self.build_actions(self.actions)

    def _build_log(self):
        px = self._px
        self.log_frame = ttk.Frame(self.page, style="Bar.TFrame",
                                   padding=(px(18), px(8), px(8), px(8)))
        self.log_frame.grid(row=2, column=0, sticky="ew")
        self.log_frame.columnconfigure(0, weight=1)
        self.log = Text(
            self.log_frame, wrap="none", height=11, font=self.fonts["mono"],
            relief="flat", background=DARK["sidebar"],
            foreground=DARK["muted"], insertbackground=DARK["text"],
            selectbackground=DARK["accent_dim"], highlightthickness=0,
            padx=px(10), pady=px(4), borderwidth=0)
        scroll = ttk.Scrollbar(
            self.log_frame, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set, state=DISABLED)
        self.log.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        self.log_frame.grid_remove()

    def _build_bar(self):
        px = self._px
        self.progress = ttk.Progressbar(
            self.page, mode="determinate", maximum=100)
        self.progress.grid(row=3, column=0, sticky="ew")
        bar = ttk.Frame(self.page, style="Bar.TFrame",
                        padding=(px(28), px(12), px(28), px(14)))
        bar.grid(row=4, column=0, sticky="ew")
        bar.columnconfigure(0, weight=1)
        text = ttk.Frame(bar, style="Bar.TFrame")
        text.grid(row=0, column=0, sticky="ew", padx=(0, px(16)))
        text.columnconfigure(0, weight=1)
        self.status_label = self.wrap(ttk.Label(
            text, textvariable=self.status_var, style="Bar.TLabel"))
        self.status_label.grid(row=0, column=0, sticky="ew")
        self.status_var.trace_add(
            "write", lambda *_args: self.set_status_style("Bar"))
        self.detail_label = self.wrap(ttk.Label(
            text, textvariable=self.detail_var, style="BarMuted.TLabel"))
        self.detail_label.grid(row=1, column=0, sticky="ew")
        self.detail_var.trace_add("write", self._show_detail)
        self._show_detail()
        self.folder_btn = ttk.Button(
            bar, text=tr("Open folder"), style="Bar.TButton",
            image=self.theme.icon("folder", "text", 16), compound="left",
            command=self._open_output)
        self.folder_btn.grid(row=0, column=1, padx=(0, px(8)))
        self.folder_btn.grid_remove()
        self.log_btn = ttk.Button(
            bar, text=tr("Show details"), style="Bar.TButton",
            command=self._toggle_log)
        self.log_btn.grid(row=0, column=2, padx=(0, px(8)))
        self.actions = ttk.Frame(bar, style="Bar.TFrame")
        self.actions.grid(row=0, column=3)

    def _show_detail(self, *_args):
        if self.detail_var.get():
            self.detail_label.grid()
        else:
            self.detail_label.grid_remove()

    def build_body(self, body):
        raise NotImplementedError

    def build_actions(self, bar):
        raise NotImplementedError

    # -- pieces -----------------------------------------------------------

    def wrap(self, label):
        """Let a label use the width it is given instead of asking for more."""
        label.configure(wraplength=self._px(300))
        label.bind("<Configure>", lambda event: (
            label.configure(wraplength=max(1, event.width))
            if int(str(label.cget("wraplength"))) != event.width else None))
        return label

    def lockable(self, widget):
        """Register a control that a running job takes away."""
        self.locked.append((widget, str(widget.cget("state")) or NORMAL))
        return widget

    def card(self, parent, title, note=""):
        px = self._px
        frame = ttk.Frame(parent, style="Card.TFrame",
                          padding=(px(20), px(15), px(20), px(18)))
        frame.columnconfigure(0, weight=1)
        ttk.Label(frame, text=title, style="CardHeading.TLabel").grid(
            row=0, column=0, sticky="w")
        if note:
            self.note(frame, note).grid(row=1, column=0, sticky="ew",
                                        pady=(px(2), 0))
        return frame

    def note(self, parent, text="", style="CardMuted.TLabel"):
        return self.wrap(ttk.Label(parent, text=text, style=style,
                                   justify="left"))

    def caption(self, parent, text):
        return ttk.Label(parent, text=text, style="CardMuted.TLabel")

    def path_field(self, parent, label, variable, command, hint=None,
                   button=None):
        """A path with its picker; ``hint=""`` keeps room for a later note."""
        px = self._px
        frame = ttk.Frame(parent, style="Surface.TFrame")
        frame.columnconfigure(0, weight=1)
        self.caption(frame, label).grid(row=0, column=0, sticky="w",
                                        pady=(0, px(4)))
        entry = self.lockable(ttk.Entry(
            frame, textvariable=variable, font=self.fonts["body"], width=10))
        entry.grid(row=1, column=0, sticky="nsew", padx=(0, px(8)))
        pick = self.lockable(ttk.Button(
            frame, text=button or tr("Browse…"), command=command))
        pick.grid(row=1, column=1, sticky="ns")

        def show_end(*_args):
            entry.after_idle(lambda: entry.winfo_exists()
                             and entry.xview_moveto(1))

        variable.trace_add("write", show_end)
        entry.bind("<Configure>", show_end)
        note = None
        if hint is not None:
            note = self.note(frame, hint, "CardFaint.TLabel")
            note.grid(row=2, column=0, columnspan=2, sticky="ew",
                      pady=(px(4), 0))
        return Field(frame, entry, pick, note)

    def option(self, parent, text, variable, note=""):
        """A checkbox with its explanation underneath."""
        box = self.lockable(ttk.Checkbutton(
            parent, text=text, style="Chip.TCheckbutton", variable=variable))
        label = self.note(parent, note) if note else None
        return box, label

    def tabs(self, body, *names):
        """One frame per name; the page is as tall as the open one."""
        self.notebook = ttk.Notebook(body)
        self.notebook.grid(row=0, column=0, sticky="ew")
        frames = []
        for name in names:
            frame = ttk.Frame(self.notebook, style="Page.TFrame")
            frame.columnconfigure(0, weight=1)
            frame.bind("<Configure>", self._fit_tab)
            self.notebook.add(frame, text=name)
            frames.append(frame)
        self.notebook.bind("<<NotebookTabChanged>>", self._tab_changed)
        return frames

    def tab_actions(self, bar, *actions):
        """The main button of each tab, in tab order."""
        self.tab_buttons = []
        for text, command in actions:
            button = self.lockable(ttk.Button(
                bar, text=text, style="Accent.TButton", command=command))
            button.grid(row=0, column=0)
            self.tab_buttons.append(button)
        self._tab_changed()
        return self.tab_buttons

    def _open_tab(self):
        return self.notebook.index("current")

    def _tab_changed(self, _event=None):
        for index, button in enumerate(self.tab_buttons):
            if index == self._open_tab():
                button.grid()
            else:
                button.grid_remove()
        self._fit_tab()

    def _fit_tab(self, _event=None):
        frame = self.notebook.nametowidget(self.notebook.select())
        height = frame.winfo_reqheight()
        if int(str(self.notebook.cget("height") or 0)) != height:
            self.notebook.configure(height=height)

    @property
    def indent(self):
        """Where text lines up under a checkbox's label."""
        return self._px(18) + self._px(10)

    # -- opening again in another language --------------------------------

    def _kept_vars(self):
        return {name: value for name, value in vars(self).items()
                if isinstance(value, (StringVar, BooleanVar, dict))
                and name not in self.TRANSIENT}

    def state(self):
        """What the user chose here, for a page built again."""
        kept = {}
        for name, value in self._kept_vars().items():
            if isinstance(value, dict):
                kept[name] = {key: item.get() for key, item in value.items()
                              if isinstance(item, (StringVar, BooleanVar))}
            else:
                kept[name] = value.get()
        return {"vars": kept, "log": self.log.get("1.0", "end-1c"),
                "output": self.last_output,
                "tab": self._open_tab() if hasattr(self, "notebook") else None}

    def restore(self, state):
        for name, value in self._kept_vars().items():
            kept = state["vars"].get(name)
            if isinstance(value, dict):
                for key, item in (kept or {}).items():
                    value[key].set(item)
            elif kept is not None:
                value.set(kept)
        self.log.configure(state=NORMAL)
        self.log.delete("1.0", END)
        self.log.configure(state=DISABLED)
        self._append_log(state["log"])
        if state["tab"] is not None:
            self.notebook.select(state["tab"])
        if state["output"] is not None:
            self.last_output = state["output"]
            self.folder_btn.grid()

    # -- running a job ----------------------------------------------------

    def begin(self, kind, function, *args, **kwargs):
        self.started_at = time.time()
        self.last_output = None
        self.folder_btn.grid_remove()
        self.set_busy(True)
        self.runner.start(kind, function, *args, **kwargs)

    def set_status_style(self, name):
        self.status_label.configure(style=f"{name}.TLabel")

    def set_busy(self, busy):
        for widget, idle in self.locked:
            widget.configure(state=DISABLED if busy else idle)
        self.on_busy_change(bool(busy))

    def finish(self, status, output):
        self.progress.configure(value=100)
        self.status_var.set(status)
        self.set_status_style("BarOk")
        self.detail_var.set(str(output))
        self.last_output = Path(output)
        self.folder_btn.grid()
        self.root.bell()

    def fail(self, title, error):
        reason = message(error)
        self.progress.configure(value=0)
        self.status_var.set(f"{title}.")
        self.set_status_style("BarError")
        self.detail_var.set(reason)
        if not self.log_shown.get():
            self._toggle_log()
        messagebox.showerror(title, reason)

    def elapsed(self):
        seconds = int(time.time() - (self.started_at or time.time()))
        return (f"{seconds}s" if seconds < 60
                else f"{seconds // 60}m {seconds % 60:02d}s")

    def _on_line(self, text):
        self._append_log(text)
        for line in text.splitlines():
            self._track_progress(line.strip())

    def _track_progress(self, line):
        pass

    def _on_done(self, kind, result, error):
        raise NotImplementedError

    def _append_log(self, text):
        self.log.configure(state=NORMAL)
        self.log.insert(END, text)
        self.log.see(END)
        self.log.configure(state=DISABLED)

    def _toggle_log(self):
        showing = not self.log_shown.get()
        self.log_shown.set(showing)
        if showing:
            self.log_frame.grid()
        else:
            self.log_frame.grid_remove()
        self.log_btn.configure(
            text=tr("Hide details") if showing else tr("Show details"))

    def _open_output(self):
        if self.last_output is not None:
            path = self.last_output
            open_folder(path if path.is_dir() else path.parent)

    def request_close(self):
        return not self.runner.busy or messagebox.askyesno(
            tr("Still working"), tr(self.CLOSE_WARNING))

    def _on_close(self):
        if self.request_close():
            self.root.destroy()
