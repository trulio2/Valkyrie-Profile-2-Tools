#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""Unified graphical launcher for the Valkyrie Profile 2 tools."""

from __future__ import annotations

import argparse
import ctypes
import gc
import importlib
import io
import os
import queue
import sys
import threading
import webbrowser

from tools import app_meta, translate_gui
from tools.ui import i18n, theme as look
from tools.ui.home import HomePage
from tools.ui.i18n import mark, message, tr
from tools.ui.page import WHEEL_EVENTS
from tools.ui.tk import StringVar, TK_IMPORT_ERROR, Tk, messagebox, ttk


UPDATE_DELAY_MS = 4_000
UPDATE_POLL_MS = 250
GUI_MODULES = {
    "translate": "tools.translate_gui",
    "voices": "tools.voice_patcher.gui",
    "cheats": "tools.cheat_patcher.gui",
    "glyphs": "tools.glyph_patcher.gui",
}
HOME = "home"
NAVIGATION = (
    (mark("HOME"), (
        (HOME, mark("Home")),
    )),
    (mark("TOOLS"), (
        ("translate", mark("Translate")),
        ("voices", mark("Voices")),
        ("cheats", mark("Cheats")),
        ("glyphs", mark("Glyphs")),
    )),
)
LINKS = (
    ("report", mark("Report a problem"), app_meta.PROJECT_URL + "/issues"),
    ("external", "GitHub", app_meta.PROJECT_URL),
)


def tool_gui(key):
    """Import one tool window when the user first opens it."""
    return importlib.import_module(GUI_MODULES[key])


def _schedule_update_check(root, callback):
    """Let a packaged window settle before its one network request."""
    if not getattr(sys, "frozen", False):
        return None
    return root.after(UPDATE_DELAY_MS, callback)


class NavigationItem:
    """One sidebar row."""

    def __init__(self, parent, theme, icon, label, command):
        def image(colour):
            return theme.icon(icon, colour, 17)

        self.selected = False
        self.disabled = False
        self.plain = (image("muted"), "disabled", image("disabled"),
                      "active", image("text"))
        self.marked = (image("accent"), "disabled", image("accent"))
        self.button = ttk.Button(
            parent, text="  " + label, image=self.plain, compound="left",
            style="Nav.TButton", command=command, cursor="hand2")

    def grid(self, **kwargs):
        self.button.grid(**kwargs)

    def invoke(self):
        self.button.invoke()

    def set_selected(self, selected):
        self.selected = bool(selected)
        self.button.configure(
            style="NavSelected.TButton" if selected else "Nav.TButton",
            image=self.marked if selected else self.plain)

    def set_disabled(self, disabled):
        self.disabled = bool(disabled)
        self.button.configure(
            state="disabled" if disabled else "normal",
            cursor="arrow" if disabled else "hand2")


class App:
    """Own the window chrome and host the tool views."""

    def __init__(self, root):
        self.root = root
        self.theme = look.theme(root)
        self.current = None
        self.pages = {}
        self.apps = {}
        self.kept = {}
        self.nav_buttons = {}
        self.busy_tools = set()
        self.update_dialog = None
        self.pending_release = None
        self.found_release = None
        self.update_offered = False
        self._update_queue = None

        px = self.theme.px
        root.title(app_meta.WINDOW_TITLE)
        root.minsize(px(900), px(620))
        root.geometry(look.initial_window_geometry(root, px(1120), px(720)))
        look.apply_window_icon(root)
        self._build_shell()
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show(HOME)
        self._update_after = _schedule_update_check(
            self.root, self._check_for_updates)
        if getattr(sys, "frozen", False):
            self.root.after(UPDATE_DELAY_MS // 2, self._after_update)
            self._measure_cache(trim=True)

    def _build_shell(self):
        px = self.theme.px
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(2, weight=1)

        sidebar = ttk.Frame(self.root, width=px(212), style="Side.TFrame",
                            padding=(px(12), px(18), px(12), px(16)))
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.columnconfigure(0, weight=1)
        ttk.Frame(self.root, width=px(1), style="Line.TFrame").grid(
            row=0, column=1, sticky="ns")

        row = 0
        for heading, items in NAVIGATION:
            row = self._heading(sidebar, row, tr(heading))
            for key, label in items:
                item = NavigationItem(
                    sidebar, self.theme, key, tr(label),
                    command=lambda chosen=key: self.show(chosen))
                item.grid(row=row, column=0, sticky="ew", pady=px(1))
                self.nav_buttons[key] = item
                row += 1
        row = self._heading(sidebar, row, tr("HELP"))
        self.links = {}
        for icon, label, url in LINKS:
            link = NavigationItem(
                sidebar, self.theme, icon, tr(label),
                command=lambda target=url: webbrowser.open(target))
            link.grid(row=row, column=0, sticky="ew", pady=px(1))
            self.links[label] = link
            row += 1
        self.language_var = StringVar(
            master=self.root, value=i18n.LANGUAGES[i18n.current()])
        self.language_box = ttk.Combobox(
            sidebar, textvariable=self.language_var, state="readonly",
            style="Side.TCombobox", font=self.theme.fonts["nav"], width=10,
            values=list(i18n.LANGUAGES.values()), cursor="hand2")
        self.language_box.grid(row=row, column=0, sticky="ew",
                               pady=(px(8), 0))
        self.language_box.bind("<<ComboboxSelected>>", self._language_picked)
        row += 1

        sidebar.rowconfigure(row, weight=1)
        self.update_link = ttk.Button(
            sidebar, style="SideLink.TButton", cursor="hand2",
            image=self.theme.icon("update", "accent", 15), compound="left")
        self.update_link.grid(row=row + 1, column=0, sticky="w",
                              padx=px(10), pady=(0, px(6)))
        self.update_link.grid_remove()
        self.version_label = ttk.Label(
            sidebar, text=tr("Version {version}", version=app_meta.VERSION),
            style="SideFaint.TLabel")
        self.version_label.grid(row=row + 2, column=0, sticky="w",
                                padx=px(10))

        self.content = ttk.Frame(self.root, style="Page.TFrame")
        self.content.grid(row=0, column=2, sticky="nsew")
        self.content.rowconfigure(0, weight=1)
        self.content.columnconfigure(0, weight=1)

    def _language_picked(self, _event=None):
        chosen = list(i18n.LANGUAGES)[self.language_box.current()]
        self.language_box.selection_clear()
        self.root.after_idle(lambda: self.set_language(chosen))

    def set_language(self, language):
        """Build the window again in *language*, keeping what was entered."""
        if self.busy_tools or language == i18n.current():
            return
        i18n.choose(language)
        current = self.current
        self.kept.update({key: app.state() for key, app in self.apps.items()})
        # A task a destroyed widget left waiting would reach a new one.
        self.root.update_idletasks()
        for child in self.root.winfo_children():
            child.destroy()
        for event in WHEEL_EVENTS:
            self.root.unbind(event)
        self.current = self.home = None
        self.pages, self.apps, self.nav_buttons = {}, {}, {}
        gc.collect()
        self._build_shell()
        self.show(HOME)
        self.show(current)
        if self.found_release is not None:
            self._show_release(self.found_release)
        self.language_box.focus_set()

    def _heading(self, sidebar, row, text):
        px = self.theme.px
        if row:
            ttk.Frame(sidebar, height=px(1), style="Line.TFrame").grid(
                row=row, column=0, sticky="ew", padx=px(10),
                pady=(px(12), px(14)))
            row += 1
        ttk.Label(sidebar, text=text, style="SideSection.TLabel").grid(
            row=row, column=0, sticky="w", padx=px(10), pady=(0, px(6)))
        return row + 1

    def _measure_cache(self, trim=False, clear=False):
        """Size the kept build cache off the window thread, then show it."""
        from tools import build_seed

        answer = queue.Queue()

        def work():
            try:
                if clear:
                    build_seed.clear()
                elif trim:
                    build_seed.trim()
                answer.put(build_seed.usage())
            except OSError:
                answer.put(0)

        def poll():
            try:
                size = answer.get_nowait()
            except queue.Empty:
                self.root.after(100, poll)
                return
            if self.home is not None:
                self.home.set_cache_status(size)

        threading.Thread(target=work, daemon=True).start()
        poll()

    def clear_build_cache(self):
        if self.busy_tools:
            return
        if not messagebox.askyesno(
                tr("Clear build cache"),
                tr("Remove the results kept from earlier builds and any "
                   "downloaded build cache?\n\nThe next build computes "
                   "everything again, unless it downloads the cache first."),
                parent=self.root):
            return
        self._measure_cache(clear=True)

    def _after_update(self):
        """Report an update that just ran and tidy what it left behind."""
        from tools import updater

        result = updater.take_result()
        threading.Thread(target=updater.clean_leftovers, daemon=True).start()
        if not result:
            return
        if result.get("ok"):
            self.version_label.configure(
                text=tr("Version {version} · updated",
                        version=app_meta.VERSION))
            self.home.set_update_status(
                tr("Updated to version {version}.",
                   version=app_meta.VERSION), "ok")
        else:
            messagebox.showwarning(
                tr("Update not installed"),
                tr("Version {version} could not be installed: {reason}\n\n"
                   "Version {current} was kept.",
                   version=result.get("version", "?"),
                   reason=message(result.get("error", "unknown error")),
                   current=app_meta.VERSION),
                parent=self.root)

    def check_for_updates(self):
        """The Home page button: always answers, even when nothing is new."""
        self._check_for_updates(manual=True)

    def _check_for_updates(self, manual=False):
        """Ask GitHub once for a newer release, off the window thread."""
        from tools import update_check

        if self._update_queue is not None:
            return
        if not manual and not update_check.is_release_build():
            return
        self._update_queue = queue.Queue()
        self._update_polls = 0
        self._update_manual = manual
        if manual:
            self.home.set_update_status(tr("Checking…"), checking=True)
        thread = threading.Thread(
            target=update_check.worker, args=(self._update_queue,), daemon=True)
        thread.start()
        self.root.after(UPDATE_POLL_MS, self._poll_update)

    def _poll_update(self):
        from tools import update_check

        try:
            result = self._update_queue.get_nowait()
        except queue.Empty:
            self._update_polls += 1
            if self._update_polls < 30_000 // UPDATE_POLL_MS:
                self.root.after(UPDATE_POLL_MS, self._poll_update)
            else:
                self._update_queue = None
                if self._update_manual:
                    self.home.set_update_status(
                        tr("GitHub did not answer. Try again later."), "warn")
            return
        self._update_queue = None
        manual = self._update_manual
        if result.state == update_check.FAILED:
            if manual:
                self.home.set_update_status(
                    tr("Could not reach GitHub. Try again later."), "warn")
            return
        if result.state == update_check.CURRENT:
            if manual:
                self.home.set_update_status(
                    tr("You have the latest version ({version}).",
                       version=app_meta.VERSION),
                    "ok")
            return
        release = self.found_release = result.release
        self._show_release(release)
        if manual or not self.update_offered:
            self.offer_update(release)

    def _show_release(self, release):
        self.home.set_update_status(
            tr("Version {version} is available.", version=release.version),
            "accent")
        self.update_link.configure(
            text="  " + tr("Get version {version}", version=release.version),
            command=lambda: self.offer_update(release))
        self.update_link.grid()

    def offer_update(self, release):
        """Open the update window now, or as soon as no job is running."""
        from tools import updater
        from tools.ui.update_dialog import UpdateDialog

        self.update_offered = True
        if self.update_dialog is not None:
            self.update_dialog.window.lift()
            return
        if self.busy_tools:
            self.pending_release = release
            return
        self.pending_release = None
        self.update_dialog = UpdateDialog(
            self.root, self.theme, release, updater.unavailable_reason(release),
            on_ready=self._install_update, on_close=self._update_closed)

    def _update_closed(self):
        self.update_dialog = None

    def _install_update(self, staged):
        """Close every tool and let the staged copy take over."""
        from tools import updater

        for app in self.apps.values():
            if not app.request_close():
                self.update_dialog.close()
                return
        try:
            updater.hand_over(staged)
        except OSError as exc:
            self.update_dialog.close()
            messagebox.showerror(
                tr("Update not installed"),
                tr("The new version did not start: {reason}", reason=exc),
                parent=self.root)
            return
        self.root.destroy()

    def show(self, key):
        if self.busy_tools and key != self.current:
            return False
        if key == self.current:
            return True
        if self.current is not None:
            self.pages[self.current].grid_remove()
            self.nav_buttons[self.current].set_selected(False)
        if key not in self.pages:
            page = ttk.Frame(self.content, style="Page.TFrame")
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page
            if key == HOME:
                self.home = HomePage(page, self.theme, self.show,
                                     translate_gui.workspace_summary,
                                     check_updates=self.check_for_updates,
                                     clear_cache=self.clear_build_cache)
                self._measure_cache()
            else:
                self.apps[key] = tool_gui(key).App(
                    self.root, parent=page,
                    on_busy_change=lambda busy, tool=key:
                        self._tool_busy_changed(tool, busy),
                )
                if key in self.kept:
                    self.apps[key].restore(self.kept.pop(key))
        else:
            self.pages[key].grid()
            if key == HOME:
                self.home.refresh()
                self._measure_cache()
        self.nav_buttons[key].set_selected(True)
        self.current = key
        return True

    def _tool_busy_changed(self, key, busy):
        if busy:
            self.busy_tools.add(key)
        else:
            self.busy_tools.discard(key)
        locked = bool(self.busy_tools)
        for item in self.nav_buttons.values():
            item.set_disabled(locked)
        self.language_box.configure(
            state="disabled" if locked else "readonly",
            cursor="arrow" if locked else "hand2")
        if not locked and self.pending_release is not None:
            self.root.after(500, lambda: self.pending_release is not None
                            and self.offer_update(self.pending_release))

    def _on_close(self):
        for app in self.apps.values():
            if not app.request_close():
                return
        self.root.destroy()


def _wrap_inherited_handle(std_id, name):
    import msvcrt

    kernel32 = ctypes.windll.kernel32
    kernel32.GetStdHandle.restype = ctypes.c_void_p
    handle = kernel32.GetStdHandle(std_id)
    if not handle or handle == ctypes.c_void_p(-1).value:
        return False
    try:
        descriptor = msvcrt.open_osfhandle(handle, os.O_WRONLY)
        stream = os.fdopen(
            descriptor, "w", encoding="utf-8", buffering=1, closefd=False)
    except (OSError, ValueError):
        return False
    setattr(sys, name, stream)
    return True


def attach_console_for_output():
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return
    got_output = _wrap_inherited_handle(-11, "stdout")
    got_error = _wrap_inherited_handle(-12, "stderr")
    if got_output and got_error:
        return
    if not ctypes.windll.kernel32.AttachConsole(-1):
        return
    for name, attached in (("stdout", got_output), ("stderr", got_error)):
        if not attached:
            try:
                setattr(sys, name, open(
                    "CONOUT$", "w", encoding="utf-8", buffering=1))
            except OSError:
                pass


def self_check(stream=None):
    """Exercise every payload plus the shared window runtime."""
    from tools.scripts.public_release import self_check as translation_check

    output = stream or sys.stdout
    checks = (
        ("translation", translation_check),
        ("cheats", importlib.import_module("vp2_cheats").self_check),
        ("voices", importlib.import_module("vp2_voices").self_check),
        ("glyphs", importlib.import_module("vp2_glyphs").self_check),
    )
    failed = False
    for label, check in checks:
        captured = io.StringIO()
        status = check(captured)
        print(f"[{label}]", file=output)
        print(captured.getvalue().rstrip(), file=output)
        failed = failed or bool(status)
    for label in ("translate", "cheats", "voices", "glyphs"):
        module = tool_gui(label)
        if module.TK_IMPORT_ERROR is not None:
            print(f"FAIL  {label} window: {module.TK_IMPORT_ERROR}", file=output)
            failed = True
    if failed:
        print("\nunified self-check failed", file=output)
        return 1
    print("\nunified self-check ok", file=output)
    return 0


def run_gui():
    if TK_IMPORT_ERROR is not None:
        print(f"this build has no Tk: {TK_IMPORT_ERROR}", file=sys.stderr)
        return 3
    look.enable_dpi_awareness()
    i18n.start()
    root = Tk()
    root.withdraw()
    App(root)
    look.use_dark_titlebar(root)
    root.deiconify()
    root.mainloop()
    return 0


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--self-check", action="store_true",
        help="verify the packaged application and exit",
    )
    parser.add_argument(
        "--version", action="store_true",
        help="print the application version and exit",
    )
    return parser


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["_runtime-build"]:
        attach_console_for_output()
        translate_cli = importlib.import_module("vp2_translate")
        return translate_cli.run_internal_build(argv[1:])
    if argv[:1] == ["_apply-update"] and len(argv) == 2:
        from tools import updater

        return updater.apply(argv[1])
    args = _parser().parse_args(argv)
    if args.version:
        attach_console_for_output()
        print(app_meta.VERSION)
        return 0
    if args.self_check:
        attach_console_for_output()
        return self_check()
    return run_gui()


if __name__ == "__main__":
    raise SystemExit(main())
