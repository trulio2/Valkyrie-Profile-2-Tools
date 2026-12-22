# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Window for the glyph texture tool."""

from __future__ import annotations

import re
from pathlib import Path

from . import build
from ..scripts.paths import output_root
from ..ui.page import TaskRunner, ToolPage
from ..ui.theme import DARK
from ..ui.tk import (
    BooleanVar, StringVar, TK_IMPORT_ERROR, filedialog, messagebox, ttk,
)


APP_NAME = "Valkyrie Profile 2 Glyph Tool"
SHORT_NAME = "Glyph Tool"
COPY_LINE = re.compile(r"^copy:\s+(\d+)%")
GLYPH_LINE = re.compile(r"^glyphs: (\d+)/(\d+)")
ISO_TYPES = [("Disc images", "*.iso"), ("All files", "*.*")]


class App(ToolPage):
    APP_NAME = APP_NAME
    TITLE = SHORT_NAME
    SUBTITLE = ("Allow PCSX2 to replace the game's texts with high-resolution "
                "textures.")
    READY = ("Patch an ISO, extract its glyphs, or turn edited glyphs into "
             "PCSX2 textures.")
    CLOSE_WARNING = "A glyph operation is still running. Close anyway?"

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
            body, "1 · Patch ISO", "2 · Extract glyphs", "3 · Create DDS")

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
                button="Change…").frame.grid(
                row=1, column=1, sticky="new", padx=(px(20), 0),
                pady=(px(12), 0))
            note = self.note(card)
            note.grid(row=2, column=0, columnspan=2, sticky="ew",
                      pady=(px(10), 0))
            card.grid(row=0, column=0, sticky="ew")
            return card, note

        patch, self.patch_note = steps(
            patch_tab, "Patch an ISO",
            ("ISO", self.patch_source_var, self._pick_patch_source),
            ("Output folder", self.patch_output_var,
             "Where should the patched ISO be written?"))
        self.corrupt_save_chk, self.corrupt_save_note = self.option(
            patch, "Enable corrupt-save", self.corrupt_save_var,
            "Off for an OPL build; on keeps the corrupted-save and "
            "memory-card recovery words.")
        self.corrupt_save_chk.grid(row=3, column=0, columnspan=2, sticky="w",
                                   pady=(px(10), 0))
        self.corrupt_save_note.grid(row=4, column=0, columnspan=2,
                                    sticky="ew", padx=(self.indent, 0))
        _card, self.export_note = steps(
            export_tab, "Extract the glyphs",
            ("Patched ISO", self.export_source_var, self._pick_export_source),
            ("Output folder", self.export_output_var,
             "Where should the glyph folder be created?"))
        _card, self.dds_note = steps(
            dds_tab, "Create the textures",
            ("Glyph PNGs", self.masters_var, lambda: self._pick_folder(
                self.masters_var,
                "Select the folder of glyph-<hash>.png files")),
            ("Output folder", self.dds_output_var,
             "Where should the texture folder be created?"))
        for variable in (self.patch_source_var, self.patch_output_var,
                         self.export_source_var, self.export_output_var,
                         self.masters_var, self.dds_output_var):
            variable.trace_add("write", self._sync_notes)
        self._sync_notes()

    def build_actions(self, bar):
        self.patch_btn, self.export_btn, self.dds_btn = self.tab_actions(
            bar, ("Patch ISO", self._start_patch),
            ("Extract glyphs", self._start_export),
            ("Create DDS", self._start_dds))

    def _sync_notes(self, *_args):
        source = self.patch_source_var.get().strip()
        folder = self.patch_output_var.get().strip()
        self.patch_note.configure(text=(
            "Writes %s · also turns the anti-cheat off if it is on"
            % build.patched_iso_path(source, folder).name
            if source and folder else
            "Choose a clean or patched USA ISO"
            ""))
        source = self.export_source_var.get().strip()
        folder = self.export_output_var.get().strip()
        self.export_note.configure(text=(
            "Creates %s" % build.export_folder(source, folder)
            if source and folder else
            "Choose an ISO patched from the first tab · writes one "
            "glyph-<hash>.png per glyph and a sheet of them"))
        masters = self.masters_var.get().strip()
        folder = self.dds_output_var.get().strip()
        self.dds_note.configure(text=(
            "Creates %s · copy it into PCSX2's textures/SLUS-21452/"
            "replacements folder" % build.dds_folder(masters, folder)
            if masters and folder else
            "Reads only glyph-<hash>.png files, square, any size · three "
            "textures per glyph"))

    def _pick_iso(self, variable, title):
        path = filedialog.askopenfilename(title=title, filetypes=ISO_TYPES)
        if not path:
            return None
        try:
            build.check_disc(path)
        except ValueError as exc:
            messagebox.showerror("Unsupported disc image", str(exc))
            return None
        variable.set(path)
        return path

    def _pick_patch_source(self):
        path = self._pick_iso(self.patch_source_var,
                              "Select a USA Valkyrie Profile 2 ISO")
        if not path or self.runner.busy:
            return
        self.status_var.set("Checking the ISO…")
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
            self.status_var.set("Could not read the ISO.")
            self.detail_var.set(str(error))
            return
        self.status_var.set("Glyph textures: %s · anti-cheat: %s" % (
            "already on" if state.glyph_textures else "off",
            "already off" if state.anti_cheat_off else "on"))
        try:
            size = Path(self.patch_source_var.get()).stat().st_size
        except OSError:
            return
        self.detail_var.set("%.2f GB" % (size / (1 << 30)))

    def _pick_export_source(self):
        self._pick_iso(self.export_source_var,
                       "Select an ISO patched on the first tab")

    def _pick_folder(self, variable, title):
        path = filedialog.askdirectory(title=title)
        if path:
            variable.set(path)

    def _required(self, variable, what):
        value = variable.get().strip()
        if not value:
            messagebox.showinfo("Missing input", "Choose %s first." % what)
        return value

    def _confirm_replace(self, path, pattern):
        path = Path(path)
        existing = list(path.glob(pattern)) if path.is_dir() else []
        if not existing:
            return False
        return messagebox.askyesno(
            "Replace?", "%s already holds %d file(s) from an earlier run."
            "\n\nReplace them?" % (path, len(existing))) or None

    def _begin(self, kind, function, *args, **kwargs):
        self.progress.configure(value=0)
        self._append_log("\n=== %s ===\n" % kind)
        self.begin(kind, function, *args, progress=print, **kwargs)

    def _start_patch(self):
        if self.runner.busy:
            return
        source = self._required(self.patch_source_var, "an ISO")
        folder = self._required(self.patch_output_var, "an output folder")
        if not source or not folder:
            return
        output = build.patched_iso_path(source, folder)
        if output.exists():
            if not messagebox.askyesno(
                    "Overwrite?",
                    "Output already exists:\n%s\n\nReplace it?" % output):
                return
            try:
                output.unlink()
            except OSError as exc:
                messagebox.showerror("Output folder", str(exc))
                return
        self.status_var.set("Patching the ISO…")
        self.detail_var.set(str(output))
        self._begin("patch", build.patch_iso, source, folder,
                    corrupt_save=self.corrupt_save_var.get())

    def _start_export(self):
        if self.runner.busy:
            return
        source = self._required(self.export_source_var, "a patched ISO")
        folder = self._required(self.export_output_var, "an output folder")
        if not source or not folder:
            return
        replace = self._confirm_replace(
            build.export_folder(source, folder), "glyph*.png")
        if replace is None:
            return
        self.status_var.set("Extracting glyphs…")
        self.detail_var.set(str(build.export_folder(source, folder)))
        self._begin("extract", build.export_glyphs, source, folder,
                    replace=replace)

    def _start_dds(self):
        if self.runner.busy:
            return
        masters = self._required(self.masters_var, "the folder of glyph PNGs")
        folder = self._required(self.dds_output_var, "an output folder")
        if not masters or not folder:
            return
        if not Path(masters).is_dir():
            messagebox.showerror("Glyph PNGs", "No such folder:\n%s" % masters)
            return
        replace = self._confirm_replace(
            build.dds_folder(masters, folder), "*.dds")
        if replace is None:
            return
        self.status_var.set("Creating DDS textures…")
        self.detail_var.set(str(build.dds_folder(masters, folder)))
        self._begin("create DDS", build.write_dds, masters, folder,
                    replace=replace)

    def _track_progress(self, line):
        copied = COPY_LINE.match(line)
        glyphs = GLYPH_LINE.match(line)
        if copied:
            percent = int(copied.group(1))
            self.progress.configure(value=percent * 0.9)
            self.status_var.set("Copying the ISO… %d%%" % percent)
        elif glyphs:
            current, total = map(int, glyphs.groups())
            self.progress.configure(value=current * 100 / total)
            self.status_var.set("Glyphs… %d/%d" % (current, total))
        elif line.startswith("write:"):
            self.progress.configure(value=92)
            self.status_var.set("Writing the patches…")
        elif line.startswith("verify:"):
            self.progress.configure(value=96)
            self.status_var.set("Verifying the patched ISO…")
        if self.started_at is not None:
            self.detail_var.set("%s elapsed" % self.elapsed())

    def _on_done(self, kind, result, error):
        if kind == "check":
            self._finish_check(result, error)
            return
        self.set_busy(False)
        title = kind[0].upper() + kind[1:]
        if error is not None:
            self.fail("%s failed" % title, error)
            return
        self._append_log("=== done ===\n")
        self.finish("%s complete in %s." % (title, self.elapsed()),
                    result.output)
