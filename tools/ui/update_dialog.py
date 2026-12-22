# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The window that offers a newer release and installs it."""

from __future__ import annotations

import queue
import threading
import webbrowser

from .. import app_meta
from .i18n import message, number, tr
from .theme import DARK
from .tk import StringVar, Toplevel, ttk


def _megabytes(size):
    return number(size / (1 << 20)) + " MB" if size else ""


class UpdateDialog:
    POLL_MS = 100

    def __init__(self, root, theme, release, reason, on_ready, on_close):
        from .. import updater

        self.updater = updater
        self.release = release
        self.on_ready = on_ready
        self.on_close = on_close
        self.cancel = threading.Event()
        self.events = queue.Queue()
        self.thread = None
        px = theme.px

        self.window = Toplevel(root)
        self.window.withdraw()
        self.window.title(tr("Update available"))
        self.window.configure(background=DARK["bg"])
        self.window.transient(root)
        self.window.resizable(False, False)
        self.window.protocol("WM_DELETE_WINDOW", self.later)
        self.window.bind("<Escape>", lambda _event: self.later())

        frame = ttk.Frame(self.window, style="Card.TFrame",
                          padding=(px(24), px(20), px(24), px(20)))
        frame.pack(fill="both", expand=True, padx=px(14), pady=px(14))
        frame.columnconfigure(0, weight=1)
        width = px(380)
        ttk.Label(frame, text=tr("Version {version} is available",
                                version=release.version),
                  style="CardHeading.TLabel").grid(row=0, column=0,
                                                   sticky="w")
        size = _megabytes(release.asset_size)
        details = [tr("You have version {version}.",
                      version=app_meta.VERSION)]
        if reason:
            details.append(message(reason))
        else:
            details.append(tr("The tools restart to finish. Your builds and "
                              "workspace are kept."))
            if size:
                details.append(tr("Download: {size}", size=size))
        detail = " ".join(details)
        ttk.Label(frame, text=detail, style="CardMuted.TLabel",
                  wraplength=width, justify="left").grid(
            row=1, column=0, sticky="w", pady=(px(6), px(4)))
        self.notes = ttk.Button(
            frame, text=tr("What's new"), style="CardLink.TButton",
            cursor="hand2", command=lambda: webbrowser.open(release.html_url))
        self.notes.grid(row=2, column=0, sticky="w", pady=(0, px(12)))

        self.status_var = StringVar(master=root)
        self.status = ttk.Label(frame, textvariable=self.status_var,
                                style="Card.TLabel", wraplength=width,
                                justify="left")
        self.status.grid(row=3, column=0, sticky="w", pady=(0, px(12)))
        self.status.grid_remove()
        self.progress = ttk.Progressbar(frame, maximum=1000,
                                        mode="determinate")
        self.progress.grid(row=4, column=0, sticky="ew", pady=(0, px(14)))
        self.progress.grid_remove()

        buttons = ttk.Frame(frame, style="Surface.TFrame")
        buttons.grid(row=5, column=0, sticky="e")
        self.later_btn = ttk.Button(buttons, text=tr("Later"), command=self.later)
        self.later_btn.pack(side="left", padx=(0, px(8)))
        if reason:
            self.main_btn = ttk.Button(
                buttons, text=tr("Open release page"), style="CardAccent.TButton",
                command=self._open_page)
        else:
            self.main_btn = ttk.Button(
                buttons, text=tr("Update now"), style="CardAccent.TButton",
                command=self.start)
        self.main_btn.pack(side="left")

        self.window.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width()
                                  - self.window.winfo_reqwidth()) // 2
        y = root.winfo_rooty() + (root.winfo_height()
                                  - self.window.winfo_reqheight()) // 3
        self.window.geometry("+%d+%d" % (max(0, x), max(0, y)))
        self.window.deiconify()
        try:
            from .theme import use_dark_titlebar

            use_dark_titlebar(self.window)
        except Exception:
            pass
        self.window.grab_set()
        self.main_btn.focus_set()

    @property
    def busy(self):
        return bool(self.thread and self.thread.is_alive())

    def _open_page(self):
        webbrowser.open(self.release.html_url)
        self.close()

    def _say(self, text):
        self.status_var.set(text)
        self.status.grid()

    def start(self):
        if self.busy:
            return
        self.cancel.clear()
        self.main_btn.state(["disabled"])
        self.later_btn.configure(text=tr("Cancel"))
        self.progress.configure(value=0, mode="determinate")
        self.progress.grid()
        self._say(tr("Starting…"))
        self.thread = threading.Thread(target=self._work, daemon=True)
        self.thread.start()
        self.window.after(self.POLL_MS, self._poll)

    def _work(self):
        def progress(done, total, phase):
            self.events.put(("progress", done, total, phase))

        try:
            staged = self.updater.prepare(self.release, progress, self.cancel)
        except self.updater.Cancelled:
            self.events.put(("cancelled",))
        except OSError as exc:
            reason = getattr(exc, "reason", None) or exc
            self.events.put(("failed", tr(
                "The download failed ({reason}).", reason=reason)))
        except Exception as exc:
            self.events.put(
                ("failed", message(exc) or exc.__class__.__name__))
        else:
            self.events.put(("ready", staged))

    def _poll(self):
        latest = None
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event[0] != "progress":
                return self._finished(event)
            latest = event
        if latest:
            self._show_progress(*latest[1:])
        if self.window.winfo_exists():
            self.window.after(self.POLL_MS, self._poll)

    def _show_progress(self, done, total, phase):
        if total:
            self.progress.stop()
            self.progress.configure(mode="determinate",
                                    value=1000 * done / total)
        elif str(self.progress.cget("mode")) != "indeterminate":
            self.progress.configure(mode="indeterminate")
            self.progress.start(15)
        if phase == "Downloading" and total:
            text = tr("Downloading {done} of {total}",
                      done=_megabytes(done) or "0 MB",
                      total=_megabytes(total))
        elif phase == "Unpacking" and total:
            text = tr("Unpacking {done} of {total} files", done=done,
                      total=total)
        else:
            text = message(phase) + "…"
        self._say(text)

    def _finished(self, event):
        self.progress.stop()
        kind = event[0]
        if kind == "ready":
            self.progress.configure(mode="determinate", value=1000)
            self._say(tr("Restarting…"))
            self.later_btn.state(["disabled"])
            self.window.after(400, lambda: self.on_ready(event[1]))
            return
        if kind == "cancelled":
            self.close()
            return
        self.progress.grid_remove()
        self._say(tr("The update stopped. {reason} Your current version is "
                     "unchanged.", reason=event[1]))
        self.status.configure(style="CardError.TLabel")
        self.later_btn.configure(text=tr("Close"))
        self.main_btn.configure(text=tr("Open release page"),
                                command=self._open_page)
        self.main_btn.state(["!disabled"])

    def later(self):
        if self.busy:
            self.cancel.set()
            self._say(tr("Cancelling…"))
            return
        self.close()

    def close(self):
        if self.window.winfo_exists():
            self.window.grab_release()
            self.window.destroy()
        self.on_close()
