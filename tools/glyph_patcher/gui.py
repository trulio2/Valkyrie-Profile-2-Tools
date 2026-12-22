# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Window for the glyph texture tool."""

from __future__ import annotations

import re
from pathlib import Path

from . import build
from ..scripts.paths import output_root
from ..ui.i18n import gigabytes, mark, message, tr
from ..ui.page import TaskRunner, ToolPage
from ..ui.theme import DARK
from ..ui.tk import (
    BooleanVar, StringVar, TK_IMPORT_ERROR, filedialog, messagebox, ttk,
)


APP_NAME = "Valkyrie Profile 2 Glyph Tool"
SHORT_NAME = "Glyph Tool"
COPY_LINE = re.compile(r"^copy:\s+(\d+)%")
GLYPH_LINE = re.compile(r"^glyphs: (\d+)/(\d+)")
FAILED = {"patch": mark("Patch failed"), "extract": mark("Extract failed"),
          "create DDS": mark("Create DDS failed")}
FINISHED = {"patch": mark("Patch complete in {time}."),
            "extract": mark("Extract complete in {time}."),
            "create DDS": mark("Create DDS complete in {time}.")}


class App(ToolPage):
    APP_NAME = APP_NAME
    TITLE = mark("Glyph Tool")
    SUBTITLE = mark("Allow PCSX2 to replace the game's texts with "
                    "high-resolution textures.")
    READY = mark("Patch an ISO, extract its glyphs, or turn edited glyphs "
                 "into PCSX2 textures.")
    CLOSE_WARNING = mark("A glyph operation is still running. Close anyway?")

    def __init__(self, root, parent=None, on_busy_change=None):
        def text(value=""):
            return StringVar(master=root, value=value)

        default = str(output_root())
        self.patch_source_var = text()
        self.patch_output_var = text(default)
        self.corrupt_save_var = BooleanVar(master=root, value=False)
        self.export_source_var = text()
        self.export_output_var = text(default)
        self.masters_var = text()
        self.dds_output_var = text(default)
        super().__init__(root, parent, on_busy_change)

    def build_body(self, body):
        px = self._px
        patch_tab, export_tab, dds_tab = self.tabs(
            body, tr("1 · Patch ISO"), tr("2 · Extract glyphs"),
            tr("3 · Create DDS"))

        def steps(tab, title, source, output):
            """A source and an output side by side, with one shared note."""
            card = self.card(tab, title)
            card.columnconfigure((0, 1), weight=1, uniform="step")
            self.path_field(card, *source).frame.grid(
                row=1, column=0, sticky="new", pady=(px(12), 0))
            label, variable, question = output
            self.path_field(
                card, label, variable,
                lambda: self._pick_folder(variable, question),
                button=tr("Change…")).frame.grid(
                row=1, column=1, sticky="new", padx=(px(20), 0),
                pady=(px(12), 0))
            note = self.note(card)
            note.grid(row=2, column=0, columnspan=2, sticky="ew",
                      pady=(px(10), 0))
            card.grid(row=0, column=0, sticky="ew")
            return card, note

        patch, self.patch_note = steps(
            patch_tab, tr("Patch an ISO"),
            (tr("ISO"), self.patch_source_var, self._pick_patch_source),
            (tr("Output folder"), self.patch_output_var,
             tr("Where should the patched ISO be written?")))
        self.corrupt_save_chk, self.corrupt_save_note = self.option(
            patch, tr("Enable corrupt-save"), self.corrupt_save_var,
            tr("Off for an OPL build; on keeps the corrupted-save and "
               "memory-card recovery words."))
        self.corrupt_save_chk.grid(row=3, column=0, columnspan=2, sticky="w",
                                   pady=(px(10), 0))
        self.corrupt_save_note.grid(row=4, column=0, columnspan=2,
                                    sticky="ew", padx=(self.indent, 0))
        _card, self.export_note = steps(
            export_tab, tr("Extract the glyphs"),
            (tr("Patched ISO"), self.export_source_var,
             self._pick_export_source),
            (tr("Output folder"), self.export_output_var,
             tr("Where should the glyph folder be created?")))
        _card, self.dds_note = steps(
            dds_tab, tr("Create the textures"),
            (tr("Glyph PNGs"), self.masters_var, lambda: self._pick_folder(
                self.masters_var,
                tr("Select the folder of glyph-<hash>.png files"))),
            (tr("Output folder"), self.dds_output_var,
             tr("Where should the texture folder be created?")))
        for variable in (self.patch_source_var, self.patch_output_var,
                         self.export_source_var, self.export_output_var,
                         self.masters_var, self.dds_output_var):
            variable.trace_add("write", self._sync_notes)
        self._sync_notes()

    def build_actions(self, bar):
        self.patch_btn, self.export_btn, self.dds_btn = self.tab_actions(
            bar, (tr("Patch ISO"), self._start_patch),
            (tr("Extract glyphs"), self._start_export),
            (tr("Create DDS"), self._start_dds))

    def _sync_notes(self, *_args):
        source = self.patch_source_var.get().strip()
        folder = self.patch_output_var.get().strip()
        self.patch_note.configure(text=(
            tr("Writes {name} · also turns the anti-cheat off if it is on",
               name=build.patched_iso_path(source, folder).name)
            if source and folder else
            tr("Choose a clean or patched USA ISO")))
        source = self.export_source_var.get().strip()
        folder = self.export_output_var.get().strip()
        self.export_note.configure(text=(
            tr("Creates {path}", path=build.export_folder(source, folder))
            if source and folder else
            tr("Choose an ISO patched from the first tab · writes one "
               "glyph-<hash>.png per glyph and a sheet of them")))
        masters = self.masters_var.get().strip()
        folder = self.dds_output_var.get().strip()
        self.dds_note.configure(text=(
            tr("Creates {path} · copy it into PCSX2's textures/SLUS-21452/"
               "replacements folder", path=build.dds_folder(masters, folder))
            if masters and folder else
            tr("Reads only glyph-<hash>.png files, square, any size · three "
               "textures per glyph")))

    def _pick_iso(self, variable, title):
        path = filedialog.askopenfilename(title=title, filetypes=[
            (tr("Disc images"), "*.iso"), (tr("All files"), "*.*")])
        if not path:
            return None
        try:
            build.check_disc(path)
        except ValueError as exc:
            messagebox.showerror(tr("Unsupported disc image"), message(exc))
            return None
        variable.set(path)
        return path

    def _pick_patch_source(self):
        path = self._pick_iso(self.patch_source_var,
                              tr("Select a USA Valkyrie Profile 2 ISO"))
        if not path or self.runner.busy:
            return
        self.status_var.set(tr("Checking the ISO…"))
        self.detail_var.set(str(path))
        self.progress.configure(mode="indeterminate")
        self.progress.start(12)
        self.set_busy(True)
        self.runner.start("check", build.disc_state, path)

    def _finish_check(self, state, error):
        self.progress.stop()
        self.progress.configure(mode="determinate", value=0)
        self.set_busy(False)
        if error is not None:
            self.status_var.set(tr("Could not read the ISO."))
            self.detail_var.set(message(error))
            return
        self.status_var.set(tr(
            "Glyph textures: {glyphs} · anti-cheat: {anti_cheat}",
            glyphs=tr("already on") if state.glyph_textures else tr("off"),
            anti_cheat=tr("already off") if state.anti_cheat_off
            else tr("on")))
        try:
            size = Path(self.patch_source_var.get()).stat().st_size
        except OSError:
            return
        self.detail_var.set(gigabytes(size))

    def _pick_export_source(self):
        self._pick_iso(self.export_source_var,
                       tr("Select an ISO patched on the first tab"))

    def _pick_folder(self, variable, title):
        path = filedialog.askdirectory(title=title)
        if path:
            variable.set(path)

    def _required(self, variable, what):
        value = variable.get().strip()
        if not value:
            messagebox.showinfo(tr("Missing input"), what)
        return value

    def _confirm_replace(self, path, pattern):
        path = Path(path)
        existing = list(path.glob(pattern)) if path.is_dir() else []
        if not existing:
            return False
        return messagebox.askyesno(
            tr("Replace?"),
            tr("{path} already holds {count} file(s) from an earlier run."
               "\n\nReplace them?", path=path, count=len(existing))) or None

    def _begin(self, kind, function, *args, **kwargs):
        self.progress.configure(value=0)
        self._append_log("\n=== %s ===\n" % kind)
        self.begin(kind, function, *args, progress=print, **kwargs)

    def _start_patch(self):
        if self.runner.busy:
            return
        source = self._required(self.patch_source_var,
                                tr("Choose an ISO first."))
        folder = self._required(self.patch_output_var,
                                tr("Choose an output folder first."))
        if not source or not folder:
            return
        output = build.patched_iso_path(source, folder)
        if output.exists():
            if not messagebox.askyesno(
                    tr("Overwrite?"),
                    tr("Output already exists:\n{path}\n\nReplace it?",
                       path=output)):
                return
            try:
                output.unlink()
            except OSError as exc:
                messagebox.showerror(tr("Output folder"), str(exc))
                return
        self.status_var.set(tr("Patching the ISO…"))
        self.detail_var.set(str(output))
        self._begin("patch", build.patch_iso, source, folder,
                    corrupt_save=self.corrupt_save_var.get())

    def _start_export(self):
        if self.runner.busy:
            return
        source = self._required(self.export_source_var,
                                tr("Choose a patched ISO first."))
        folder = self._required(self.export_output_var,
                                tr("Choose an output folder first."))
        if not source or not folder:
            return
        replace = self._confirm_replace(
            build.export_folder(source, folder), "glyph*.png")
        if replace is None:
            return
        self.status_var.set(tr("Extracting glyphs…"))
        self.detail_var.set(str(build.export_folder(source, folder)))
        self._begin("extract", build.export_glyphs, source, folder,
                    replace=replace)

    def _start_dds(self):
        if self.runner.busy:
            return
        masters = self._required(
            self.masters_var, tr("Choose the folder of glyph PNGs first."))
        folder = self._required(self.dds_output_var,
                                tr("Choose an output folder first."))
        if not masters or not folder:
            return
        if not Path(masters).is_dir():
            messagebox.showerror(tr("Glyph PNGs"),
                                 tr("No such folder:\n{path}", path=masters))
            return
        replace = self._confirm_replace(
            build.dds_folder(masters, folder), "*.dds")
        if replace is None:
            return
        self.status_var.set(tr("Creating DDS textures…"))
        self.detail_var.set(str(build.dds_folder(masters, folder)))
        self._begin("create DDS", build.write_dds, masters, folder,
                    replace=replace)

    def _track_progress(self, line):
        copied = COPY_LINE.match(line)
        glyphs = GLYPH_LINE.match(line)
        if copied:
            percent = int(copied.group(1))
            self.progress.configure(value=percent * 0.9)
            self.status_var.set(
                tr("Copying the ISO… {percent}%", percent=percent))
        elif glyphs:
            current, total = map(int, glyphs.groups())
            self.progress.configure(value=current * 100 / total)
            self.status_var.set(tr(
                "Glyphs… {current}/{total}", current=current, total=total))
        elif line.startswith("write:"):
            self.progress.configure(value=92)
            self.status_var.set(tr("Writing the patches…"))
        elif line.startswith("verify:"):
            self.progress.configure(value=96)
            self.status_var.set(tr("Verifying the patched ISO…"))
        if self.started_at is not None:
            self.detail_var.set(
                tr("{time} elapsed", time=self.elapsed()))

    def _on_done(self, kind, result, error):
        if kind == "check":
            self._finish_check(result, error)
            return
        self.set_busy(False)
        if error is not None:
            self.fail(tr(FAILED[kind]), error)
            return
        self._append_log("=== done ===\n")
        self.finish(tr(FINISHED[kind], time=self.elapsed()),
                    result.output)
