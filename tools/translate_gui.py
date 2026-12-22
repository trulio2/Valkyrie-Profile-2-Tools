#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""Tk interface for the VP2 translation builder."""

from __future__ import annotations

import ctypes
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import NamedTuple

from tools import build_seed
from tools.scripts.public_build import (
    build_iso, profile_entries, terminate_active_builds,
)
from tools.scripts.paths import PROJECT_ROOT, WORKSPACE_DIR
from tools.scripts.translation_pack import is_language_pack
from tools.ui.i18n import gigabytes, mark, message, number, tr
from tools.ui.page import TaskRunner, ToolPage
from tools.ui.theme import (
    DARK, ICON_ICO, ICON_PNG, apply_dark_theme, initial_window_geometry,
    theme, use_dark_titlebar,
)
from tools.ui.tk import (
    BooleanVar, END, Listbox, StringVar, TK_IMPORT_ERROR, Tk, Toplevel,
    filedialog, messagebox, ttk,
)

NOTHING_PICKED = object()
ANTI_CHEAT_OPTION = "option-anti-cheat"


def anti_cheat_enabled(entries, only):
    if not any(entry["id"] == ANTI_CHEAT_OPTION for entry in entries):
        return False
    return only is None or ANTI_CHEAT_OPTION in only

APP_NAME = "Valkyrie Profile 2 Translation Builder"
SHORT_NAME = "Translation Builder"
DEFAULT_WORKSPACE = str(WORKSPACE_DIR)

STEP_LINE = re.compile(r"^\[(\d+)/(\d+)\]\s+(\S+)\s+(\S+)")
COPY_LINE = re.compile(r"^copy:\s+(\d+)%")

class LanguagePack(NamedTuple):
    label: str
    locale: str
    path: Path


def picks_resources() -> bool:
    return not getattr(sys, "frozen", False)


def real_exe_dir() -> Path:
    """Directory containing the executable the user launched."""
    if sys.platform == "win32" and getattr(sys, "frozen", False):
        buffer = ctypes.create_unicode_buffer(32768)
        ctypes.windll.kernel32.GetModuleFileNameW(None, buffer, len(buffer))
        return Path(buffer.value).parent
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return PROJECT_ROOT / "build"


def output_path_for(source: Path, pack: LanguagePack, directory: Path) -> Path:
    return directory / f"{source.stem}.{pack.locale}.iso"


def language_packs(root: Path = PROJECT_ROOT) -> list[LanguagePack]:
    packs = []
    directory = root / "translations"
    for path in sorted(directory.iterdir() if directory.is_dir() else ()):
        if not is_language_pack(path):
            continue
        metadata = path / "pack.toml"
        try:
            values = tomllib.loads(metadata.read_text(encoding="utf-8"))
            locale = str(values["locale"])
            name = str(values.get("name") or locale)
        except (OSError, ValueError, KeyError, tomllib.TOMLDecodeError):
            continue
        packs.append(LanguagePack(f"{name}  ·  {locale}", locale, path))
    return packs


def workspace_summary(workspace: Path = WORKSPACE_DIR) -> tuple[bool, str]:
    stamp = workspace / "internal" / "generation.json"
    try:
        details = json.loads(stamp.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, tr("Workspace not prepared · the first build reads "
                         "your disc, which takes a few minutes")
    rows = details.get("reference_rows")
    if not isinstance(rows, int):
        rows = sum(int(details.get(name, 0)) for name in
                   ("scene_lines", "container_lines", "chapter_lines"))
    languages = (tr("English + Japanese") if details.get("japanese")
                 else tr("English"))
    return True, tr("Workspace ready · {rows} reference rows · {languages}",
                    rows=number(rows), languages=languages)


def describe_disc(path: Path, expected_region: str) -> tuple[str, str]:
    if not path.is_file():
        return "error", tr("File does not exist.")
    try:
        from tools.scripts.disc_identity import identify
        boot, region = identify(path)
    except Exception as exc:
        return "error", message(exc)
    if region == expected_region:
        if region == "usa":
            return "ok", tr("USA source recognised ({boot}).", boot=boot)
        return "ok", tr("Japanese reference recognised ({boot}).", boot=boot)
    if expected_region == "usa":
        return "error", tr("This is {boot} ({region}), not the USA image.",
                           boot=boot, region=region)
    return "error", tr("This is {boot} ({region}), not the Japanese image.",
                       boot=boot, region=region)


def build_with_cache(locale, fetch, *args, **kwargs):
    """Fetch the newest build cache when asked, then build."""
    if fetch:
        build_seed.prepare(locale, progress=lambda line: print(line,
                                                             flush=True))
    return build_iso(*args, **kwargs)


class ResourcePicker:
    def __init__(self, parent, entries, selected, scale=1.0):
        self.entries = entries
        self.result = NOTHING_PICKED
        self._chosen = set(selected) if selected is not None else {
            entry["id"] for entry in entries}
        self._shown = list(entries)
        self.window = Toplevel(parent)
        self.window.title(tr("Resources to build"))
        self.window.configure(background=DARK["bg"])
        self.window.transient(parent)
        self.window.resizable(True, True)
        px = theme(parent.winfo_toplevel(), scale).px
        self.window.minsize(px(380), px(420))

        frame = ttk.Frame(self.window, style="Card.TFrame",
                          padding=(px(18), px(16)))
        frame.pack(fill="both", expand=True, padx=px(14), pady=px(14))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        self.filter_var = StringVar()
        self.filter_var.trace_add("write", lambda *_: self._refresh())
        search = ttk.Entry(frame, textvariable=self.filter_var)
        search.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Label(frame, text=tr("Type to filter · click a row to toggle it · "
                                 "unlisted rows keep the source disc's text"),
                  style="CardMuted.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(px(5), px(8)))

        self.list = Listbox(
            frame, selectmode="extended", activestyle="none",
            background=DARK["surface"], foreground=DARK["text"],
            selectbackground=DARK["surface_hi"],
            selectforeground=DARK["text"],
            highlightthickness=0, borderwidth=0, exportselection=False)
        self.list.grid(row=2, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, orient="vertical",
                               style="Card.TScrollbar",
                               command=self.list.yview)
        self.list.configure(yscrollcommand=scroll.set)
        scroll.grid(row=2, column=1, sticky="ns")
        self.list.bind("<space>", self._toggle_selection)
        self.list.bind("<Return>", self._toggle_selection)
        self.list.bind("<ButtonRelease-1>", self._toggle_clicked)

        self.count_var = StringVar()
        ttk.Label(frame, textvariable=self.count_var,
                  style="Card.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(px(8), 0))

        buttons = ttk.Frame(frame, style="Surface.TFrame")
        buttons.grid(row=4, column=0, columnspan=2, sticky="ew",
                     pady=(px(10), 0))
        self.all_var = StringVar()
        self.none_var = StringVar()
        ttk.Button(buttons, textvariable=self.all_var, width=-11,
                   command=self._choose_all).pack(side="left", padx=(0, px(6)))
        ttk.Button(buttons, textvariable=self.none_var, width=-11,
                   command=self._choose_none).pack(side="left", padx=(0, px(6)))
        ttk.Button(buttons, text=tr("Use these"), command=self._accept).pack(
            side="right")
        ttk.Button(buttons, text=tr("Cancel"), command=self.window.destroy).pack(
            side="right", padx=(0, px(6)))

        self._refresh()
        self.window.bind("<Escape>", lambda _event: self.window.destroy())
        self._centre(px(460), px(580))
        use_dark_titlebar(self.window)
        search.focus_set()
        self.window.grab_set()
        parent.wait_window(self.window)

    def _centre(self, width, height):
        """Open in the middle of the screen rather than the corner Tk picks."""
        self.window.update_idletasks()
        width = max(width, self.window.winfo_reqwidth())
        height = max(height, self.window.winfo_reqheight())
        left = (self.window.winfo_screenwidth() - width) // 2
        top = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry(f"{width}x{height}+{max(left, 0)}+{max(top, 0)}")

    def _matches(self, entry, needle):
        if not needle:
            return True
        if needle in entry["label"] or needle in entry["id"]:
            return True
        resource = entry["resource"]
        if not resource.isdigit():
            return False
        return (needle.lstrip("0") == resource
                or needle in "%s-%04d" % (entry["kind"], int(resource)))

    def _refresh(self, keep_view=False):
        needle = self.filter_var.get().strip().lower()
        before = self.list.yview()[0] if keep_view else None
        selection = self.list.curselection() if keep_view else ()
        self._shown = [entry for entry in self.entries
                       if self._matches(entry, needle)]
        self.list.delete(0, END)
        for entry in self._shown:
            chosen = entry["id"] in self._chosen
            self.list.insert(
                END, f"  {'✓' if chosen else '   '}   {entry['label']}")
            self.list.itemconfigure(
                END, foreground=DARK["text" if chosen else "muted"])
        if keep_view:
            self.list.yview_moveto(before)
            for index in selection:
                if index < self.list.size():
                    self.list.selection_set(index)
        total = len(self.entries)
        self.count_var.set(
            tr("{count} of {total} selected", count=len(self._chosen),
               total=total)
            + (" · " + tr("{count} shown", count=len(self._shown))
               if needle else ""))
        self.all_var.set(tr("Select shown") if needle else tr("Select all"))
        self.none_var.set(tr("Clear shown") if needle else tr("Clear all"))

    def _toggle(self, indexes):
        for index in indexes:
            if 0 <= index < len(self._shown):
                entry = self._shown[index]
                if entry["id"] in self._chosen:
                    self._chosen.discard(entry["id"])
                else:
                    self._chosen.add(entry["id"])
        self._refresh(keep_view=True)

    def _toggle_selection(self, _event=None):
        self._toggle(self.list.curselection() or ())
        return "break"

    def _toggle_clicked(self, event):
        index = self.list.nearest(event.y)
        if index < 0 or index >= len(self._shown):
            return None
        box = self.list.bbox(index)
        if box is None or not (box[1] <= event.y <= box[1] + box[3]):
            return None      # below the last row, not on it
        self._toggle((index,))
        return None

    def _choose_all(self):
        self._chosen |= {entry["id"] for entry in self._shown}
        self._refresh()

    def _choose_none(self):
        self._chosen -= {entry["id"] for entry in self._shown}
        self._refresh()

    def _accept(self):
        if not self._chosen:
            messagebox.showinfo(
                tr("Nothing selected"),
                tr("Choose at least one resource, or cancel to build them all."),
                parent=self.window)
            return
        self.result = (None if len(self._chosen) == len(self.entries)
                       else set(self._chosen))
        self.window.destroy()


class App(ToolPage):
    APP_NAME = APP_NAME
    TITLE = mark("Translation Builder")
    SUBTITLE = mark("Create a translated copy of the game from the USA disc "
                    "image.")
    READY = mark("Choose the USA disc image to build.")
    TRANSIENT = ToolPage.TRANSIENT | {"only_var", "workspace_var"}
    CLOSE_WARNING = mark("A job is still running. Closing now stops it, and the "
                     "unfinished file it was writing stays on disk.\n\n"
                     "Close anyway?")

    def __init__(self, root, parent=None, on_busy_change=None):
        self.packs = language_packs()
        if not self.packs:
            raise RuntimeError("no language packs are installed")
        self.pack_by_label = {pack.label: pack for pack in self.packs}
        self.usa_var = StringVar(master=root)
        self.jp_var = StringVar(master=root)
        self.pack_var = StringVar(master=root, value=self.packs[0].label)
        self.output_var = StringVar(master=root, value=str(real_exe_dir()))
        self.picks_resources = picks_resources()
        self.only = None
        self.only_var = StringVar(master=root, value=tr("All resources"))
        self.corrupt_save_var = BooleanVar(master=root, value=False)
        self.verify_var = BooleanVar(master=root, value=False)
        self.seed_var = BooleanVar(master=root, value=True)
        self.workspace_ready, note = workspace_summary()
        self.workspace_var = StringVar(master=root, value=note)
        super().__init__(root, parent, on_busy_change)
        self._append_log(f"workspace: {WORKSPACE_DIR}\n")
        self._sync_corrupt_save()
        self._sync_seed()

    def build_body(self, body):
        px = self._px
        discs = self.card(body, tr("Disc images"))
        discs.grid(row=0, column=0, sticky="ew")
        usa = self.path_field(
            discs, tr("USA"), self.usa_var, lambda: self._pick_disc("usa"),
            tr("Required · a clean USA image"))
        usa.frame.grid(row=1, column=0, sticky="new", pady=(px(12), 0))
        if self.picks_resources:
            discs.columnconfigure((0, 1), weight=1, uniform="discs")
            japanese = self.path_field(
                discs, tr("Japanese"), self.jp_var,
                lambda: self._pick_disc("japan"),
                tr("Optional · adds the original script to reference tables"))
            japanese.frame.grid(row=1, column=1, sticky="new",
                                padx=(px(20), 0), pady=(px(12), 0))
            self.jp_entry, self.jp_btn = japanese.entry, japanese.button

        card = self.card(body, tr("Build settings"))
        card.grid(row=1, column=0, sticky="ew", pady=(px(14), 0))
        card.columnconfigure((0, 1), weight=1, uniform="build")
        language = ttk.Frame(card, style="Surface.TFrame")
        language.grid(row=1, column=0, sticky="new", pady=(px(12), 0))
        language.columnconfigure(0, weight=1)
        self.caption(language, tr("Language")).grid(
            row=0, column=0, sticky="w", pady=(0, px(4)))
        self.language_combo = self.lockable(ttk.Combobox(
            language, textvariable=self.pack_var, font=self.fonts["body"],
            values=[pack.label for pack in self.packs], state="readonly",
            width=10))
        self.language_combo.grid(row=1, column=0, sticky="nsew")
        self.language_combo.bind(
            "<<ComboboxSelected>>",
            lambda _event: (self._reset_only(), self._sync_corrupt_save(),
                            self._sync_seed(),
                            self.language_combo.selection_clear()))
        if self.picks_resources:
            self.only_btn = self.lockable(ttk.Button(
                language, textvariable=self.only_var,
                command=self._pick_resources))
            self.only_btn.grid(row=1, column=1, sticky="ns",
                               padx=(px(8), 0))
        self.path_field(
            card, tr("Output folder"), self.output_var, self._pick_output,
            button=tr("Change…")).frame.grid(
            row=1, column=1, sticky="new", padx=(px(20), 0),
            pady=(px(12), 0))
        self.workspace_label = self.wrap(ttk.Label(
            card, textvariable=self.workspace_var,
            style="Ok.TLabel" if self.workspace_ready else "Warn.TLabel"))
        self.workspace_label.grid(row=2, column=0, columnspan=2, sticky="ew",
                                  pady=(px(10), 0))

        options = self.card(body, tr("Options"))
        options.grid(row=2, column=0, sticky="ew", pady=(px(14), 0))
        self.seed_chk, self.seed_note = self.option(
            options, tr("Download the build cache first"), self.seed_var, " ")
        self.seed_chk.grid(row=1, column=0, sticky="w", pady=(px(8), 0))
        self.seed_note.grid(row=2, column=0, sticky="ew",
                            padx=(self.indent, 0))
        self.verify_chk, note = self.option(
            options, tr("Thorough verification"), self.verify_var,
            tr("Reads the finished ISO back and checks every change. Slower."))
        self.verify_chk.grid(row=3, column=0, sticky="w", pady=(px(8), 0))
        note.grid(row=4, column=0, sticky="ew", padx=(self.indent, 0))
        self.corrupt_save_chk, self.corrupt_save_note = self.option(
            options, tr("Enable corrupt-save"), self.corrupt_save_var,
            tr("Off for an OPL build; on keeps the corrupted-save and "
               "memory-card recovery words."))
        self.corrupt_save_chk.grid(row=5, column=0, sticky="w",
                                   pady=(px(8), 0))
        self.corrupt_save_note.grid(row=6, column=0, sticky="ew",
                                    padx=(self.indent, 0))

    def build_actions(self, bar):
        self.build_btn = self.lockable(ttk.Button(
            bar, text=tr("Build translated ISO"), style="Accent.TButton",
            command=self._start_build))
        self.build_btn.grid(row=0, column=0)

    def _pick_disc(self, region):
        title = (tr("Select the USA Valkyrie Profile 2 ISO") if region == "usa"
                 else tr("Select the Japanese Valkyrie Profile 2 ISO"))
        path = filedialog.askopenfilename(
            title=title, filetypes=[(tr("Disc images"), "*.iso"),
                                   (tr("All files"), "*.*")])
        if path:
            (self.usa_var if region == "usa" else self.jp_var).set(path)
            level, note = describe_disc(Path(path), region)
            self.status_var.set(note)
            self.detail_var.set(gigabytes(Path(path).stat().st_size))
            if level == "error":
                messagebox.showerror(tr("Unexpected disc image"), note)

    def _pick_output(self):
        path = filedialog.askdirectory(title=tr("Where should the ISO be written?"))
        if path:
            self.output_var.set(path)

    def _reset_only(self):
        self.only = None
        self._show_only()

    def _show_only(self):
        total = getattr(self, "_only_total", 0)
        self.only_var.set(tr("All resources") if self.only is None
                          else tr("{count} of {total}",
                                  count=len(self.only), total=total))

    def _anti_cheat_enabled(self):
        pack = self.pack_by_label.get(self.pack_var.get())
        if pack is None:
            return False
        try:
            entries = profile_entries(pack.path)
        except Exception:
            return False
        return anti_cheat_enabled(entries, self.only)

    def _sync_corrupt_save(self):
        if self._anti_cheat_enabled():
            self.corrupt_save_chk.grid()
            self.corrupt_save_note.grid()
        else:
            self.corrupt_save_chk.grid_remove()
            self.corrupt_save_note.grid_remove()

    def _locale(self):
        pack = self.pack_by_label.get(self.pack_var.get())
        return pack.locale if pack is not None else ""

    def _sync_seed(self):
        self.seed_note.configure(text=message(build_seed.describe(self._locale())))

    def _pick_resources(self):
        pack = self.pack_by_label.get(self.pack_var.get())
        if pack is None:
            return
        try:
            entries = profile_entries(pack.path)
        except Exception as exc:
            messagebox.showerror(tr("Resources"), message(exc))
            return
        self._only_total = len(entries)
        picker = ResourcePicker(self.host, entries, self.only, self.scale)
        if picker.result is NOTHING_PICKED:
            return
        self.only = picker.result
        self._show_only()
        self._sync_corrupt_save()

    def _validated_usa(self):
        raw = self.usa_var.get().strip()
        if not raw:
            messagebox.showinfo(tr("Pick an ISO"),
                                tr("Choose the USA ISO first."))
            return None
        path = Path(raw)
        level, note = describe_disc(path, "usa")
        if level != "ok":
            messagebox.showerror(tr("Unusable image"), note)
            return None
        return path

    def _images(self, usa):
        """The discs to read, if this build has to read them."""
        images = [usa]
        jp = self.jp_var.get().strip() if self.picks_resources else ""
        if jp:
            japanese = Path(jp)
            level, note = describe_disc(japanese, "japan")
            if level != "ok":
                messagebox.showerror(tr("Unusable image"), note)
                return None
            images.append(japanese)
        return images

    def _start_build(self):
        if self.runner.busy:
            return
        usa = self._validated_usa()
        if usa is None:
            return
        images = self._images(usa)
        if images is None:
            return
        pack = self.pack_by_label[self.pack_var.get()]
        folder = Path(self.output_var.get().strip() or real_exe_dir())
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror(tr("Output folder"), str(exc))
            return
        output = output_path_for(usa, pack, folder)
        if output.exists() and not messagebox.askyesno(
                tr("Overwrite?"),
                tr("Output already exists:\n{path}\n\nOverwrite?",
                   path=output)):
            return
        ready, _note = workspace_summary()
        fetch = (self.seed_var.get()
                 and not build_seed.is_current(pack.locale))
        if fetch:
            self.progress.configure(mode="indeterminate", value=0)
            self.progress.start(12)
            self.status_var.set(tr("Getting the build cache…"))
        elif ready:
            self.progress.stop()
            self.progress.configure(mode="determinate", value=0)
            self.status_var.set(tr("Preparing the translation build…"))
        else:
            self.progress.configure(mode="indeterminate", value=0)
            self.progress.start(12)
            self.status_var.set(tr("Reading your disc for the first time…"))
        self.detail_var.set(pack.label)
        self._append_log(f"\n=== build: {usa.name} -> {output.name} ===\n")
        if self.only is not None:
            self._append_log(
                f"resources: {len(self.only)} of "
                f"{getattr(self, '_only_total', len(self.only))} "
                f"({', '.join(sorted(self.only)[:8])}"
                f"{', …' if len(self.only) > 8 else ''})\n"
                "this disc is for testing those rows: everything else keeps "
                "the source disc's text\n")
        self.begin("build", build_with_cache, pack.locale, fetch, usa,
                   pack.path,
                   workspace=DEFAULT_WORKSPACE, output=output,
                   no_verify=not self.verify_var.get(), images=images,
                   only=self.only, corrupt_save=self.corrupt_save_var.get())

    def _measured(self, value):
        """First real percentage ends the sweep the unread disc started."""
        if str(self.progress.cget("mode")) != "determinate":
            self.progress.stop()
            self.progress.configure(mode="determinate")
        self.progress.configure(value=value)

    def _track_progress(self, line):
        if line.startswith("build cache:"):
            self._track_seed(line)
            return
        if line.startswith("workspace: prepared"):
            self._refresh_workspace()
            return
        phases = {
            "inventory:": tr("Scanning disc inventory…"),
            "glyphs:": tr("Indexing font glyphs…"),
            "tables:": tr("Exporting text records…"),
            "reference:": tr("Arranging translator reference tables…"),
        }
        for prefix, status in phases.items():
            if line.startswith(prefix):
                self.status_var.set(status)
                self.detail_var.set(line)
                return
        copied = COPY_LINE.match(line)
        if copied:
            percent = int(copied.group(1))
            self._measured(percent * 0.2)
            self.status_var.set(
                tr("Copying the source image… {percent}%", percent=percent))
            return
        step = STEP_LINE.match(line)
        if step:
            index, total = int(step.group(1)), int(step.group(2))
            self._measured(20 + index * 80 / total)
            self.status_var.set(tr(
                "Patching resource {index} of {total}", index=index,
                total=total))
            self.detail_var.set(
                f"{step.group(3)} {step.group(4)} · "
                + tr("{time} elapsed", time=self.elapsed()))
        elif line.startswith("writing to"):
            self.status_var.set(tr("Preparing build data…"))
        elif line.startswith("wrote output"):
            self.status_var.set(tr("Finishing…"))

    def _track_seed(self, line):
        detail = line.split(":", 1)[1].strip()
        shown = message(detail)
        shown = shown[0].upper() + shown[1:]
        if detail.startswith(("downloading", "unpacking")):
            self.status_var.set(tr("Getting the build cache…"))
            self.detail_var.set(shown)
            return
        self._sync_seed()
        ready, _note = workspace_summary()
        if not ready:
            self.status_var.set(tr("Reading your disc for the first time…"))
        else:
            self.status_var.set(tr("Preparing the translation build…"))
        self.detail_var.set(shown)

    def _refresh_workspace(self):
        """A build may have generated it, so the line has to be re-read."""
        self.workspace_ready, note = workspace_summary()
        self.workspace_var.set(note)
        self.workspace_label.configure(
            style="Ok.TLabel" if self.workspace_ready else "Warn.TLabel")

    def _on_done(self, kind, result, error):
        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.set_busy(False)
        self._sync_seed()
        if error is not None:
            self.fail(tr("Build failed"), error)
            return
        self._refresh_workspace()
        self._append_log("=== build complete ===\n")
        self.finish(tr("Build complete in {time}.", time=self.elapsed()), result)

    def state(self):
        return {**super().state(), "only": self.only,
                "only_total": getattr(self, "_only_total", 0)}

    def restore(self, state):
        super().restore(state)
        self.only, self._only_total = state["only"], state["only_total"]
        self._show_only()
        self._sync_corrupt_save()
        self._sync_seed()

    def request_close(self):
        """Closing the window has to stop the work, not just hide it."""
        if self.runner.busy:
            if not super().request_close():
                return False
            terminate_active_builds()
        return True
