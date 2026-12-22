# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The cheat patcher's window."""

from __future__ import annotations

import re
from pathlib import Path

from .build import build_iso, default_output_path
from .catalog import ANTI_CHEAT, CHEATS, required_with
from ..scripts import disc_identity
from ..scripts.paths import PROJECT_ROOT
from ..ui.page import ScrollArea, TaskRunner, ToolPage
from ..ui.theme import DARK, ICON_ICO, ICON_PNG, asset_path
from ..ui.tk import (
    BooleanVar, DISABLED, NORMAL, StringVar, TK_IMPORT_ERROR, Tk, filedialog,
    messagebox, ttk,
)


APP_NAME = "Valkyrie Profile 2 Cheat Patcher"
SHORT_NAME = "Cheat Patcher"
SUPPORTED_BOOT = "SLUS_214.52"

COPY_LINE = re.compile(r"^copy:\s+(\d+)%")


def output_path_for(source, directory):
    return Path(directory) / default_output_path(source).name


def describe_disc(path):
    """Recognise the one game release whose addresses this patcher owns."""
    path = Path(path)
    if not path.is_file():
        return "error", "File does not exist."
    try:
        boot, region = disc_identity.identify(path)
    except disc_identity.DiscError as exc:
        return "error", str(exc)
    if boot == SUPPORTED_BOOT:
        return "ok", "USA source recognised (%s)." % boot
    return (
        "error",
        "This is %s (%s), not the supported USA image (%s)."
        % (boot, region, SUPPORTED_BOOT),
    )


class App(ToolPage):
    APP_NAME = APP_NAME
    TITLE = SHORT_NAME
    SUBTITLE = ("Write chosen cheats into a copy of your disc, so they can run "
                "anywhere.")
    READY = ""
    SCROLLS = False
    CLOSE_WARNING = ("A patch is still running. Closing now abandons it; the "
                     "unfinished .partial file is removed on the next run."
                     "\n\nClose anyway?")

    def __init__(self, root, parent=None, on_busy_change=None):
        self.source_var = StringVar(master=root)
        self.output_var = StringVar(
            master=root, value=str(PROJECT_ROOT / "build"))
        self.cheat_vars = {
            cheat.name: BooleanVar(master=root,
                                   value=cheat.name == ANTI_CHEAT)
            for cheat in CHEATS}
        self.corrupt_save_var = BooleanVar(master=root, value=False)
        self.cheat_boxes = {}
        super().__init__(root, parent, on_busy_change)
        for variable in self.cheat_vars.values():
            variable.trace_add("write", self._sync_dependency)
        self._sync_dependency()

    def build_body(self, body):
        px = self._px
        body.rowconfigure(1, weight=1)
        disc = self.card(body, "Disc image")
        disc.grid(row=0, column=0, sticky="ew")
        disc.columnconfigure((0, 1), weight=1, uniform="disc")
        self.path_field(
            disc, "Source", self.source_var, self._pick_source,
            "A clean or patched USA image").frame.grid(
            row=1, column=0, sticky="new", pady=(px(12), 0))
        output = self.path_field(
            disc, "Output folder", self.output_var, self._pick_output, "",
            button="Change…")
        output.frame.grid(row=1, column=1, sticky="new", padx=(px(20), 0),
                          pady=(px(12), 0))
        self.output_label = output.hint
        self.source_var.trace_add("write", self._sync_output_name)
        self.output_var.trace_add("write", self._sync_output_name)
        self._build_cheat_card(body)

    def _build_cheat_card(self, body):
        px = self._px
        card = self.cheat_card = self.card(body, "Cheats")
        card.grid(row=1, column=0, sticky="nsew", pady=(px(14), 0))
        card.configure(padding=(px(20), px(12), px(12), px(12)))
        card.rowconfigure(1, weight=1)
        self.count_label = ttk.Label(card, style="CardMuted.TLabel")
        self.count_label.grid(row=0, column=1, sticky="e",
                              padx=(0, px(12)))
        self.toggle_all_cheats_btn = self.lockable(ttk.Button(
            card, text="Disable all cheats", command=self._toggle_all_cheats))
        self.toggle_all_cheats_btn.grid(row=0, column=2, sticky="e",
                                        padx=(0, px(14)))
        self.cheat_list = ScrollArea(card, self.theme, "surface")
        self.cheat_list.grid(row=1, column=0, columnspan=3, sticky="nsew",
                             pady=(px(10), 0))
        rows = self.cheat_list.content
        for index, cheat in enumerate(CHEATS):
            box, note = self.option(rows, cheat.title,
                                    self.cheat_vars[cheat.name],
                                    cheat.summary)
            box.configure(style="Cheat.TCheckbutton")
            box.grid(row=index * 2, column=0, sticky="w")
            note.grid(row=index * 2 + 1, column=0, sticky="ew",
                      padx=(self.indent, 0), pady=(0, px(9)))
            self.cheat_boxes[cheat.name] = box
        last = len(CHEATS) * 2
        self.corrupt_save_box, self.corrupt_save_note = self.option(
            rows, "Enable corrupt-save", self.corrupt_save_var,
            "Writes the corrupted-save and memory-card recovery words. "
            "Turn it off for an OPL build, which is what freezes after "
            "a battle.")
        self.corrupt_save_box.configure(style="Cheat.TCheckbutton")
        self.corrupt_save_box.grid(row=last, column=0, sticky="w")
        self.corrupt_save_note.grid(row=last + 1, column=0, sticky="ew",
                                    padx=(self.indent, 0))
        self.dependency_label = self.note(card, style="Warn.TLabel")
        self.dependency_label.grid(row=2, column=0, columnspan=3,
                                   sticky="ew", pady=(px(8), 0))

    def build_actions(self, bar):
        self.patch_btn = self.lockable(ttk.Button(
            bar, text="Patch ISO", style="Accent.TButton",
            command=self._start_patch))
        self.patch_btn.grid(row=0, column=0)

    def _sync_output_name(self, *_args):
        source = self.source_var.get().strip()
        folder = self.output_var.get().strip()
        if not source or not folder:
            self.output_label.configure(text="")
            return
        self.output_label.configure(
            text="Writes %s" % output_path_for(Path(source), folder).name)

    def _sync_dependency(self, *_args):
        """Keep the anti-cheat box ticked and locked while a (!) cheat needs it."""
        needed = [cheat for cheat in CHEATS
                  if cheat.requires_anti_cheat
                  and self.cheat_vars[cheat.name].get()]
        anti = self.cheat_vars[ANTI_CHEAT]
        if needed:
            if not anti.get():
                anti.set(True)
            self.dependency_label.configure(
                text="%s needs Disable Anti-Cheat Systems, so it stays on."
                     % needed[0].title)
            self.dependency_label.grid()
        else:
            self.dependency_label.grid_remove()
        self.count_label.configure(text="%d of %d on" % (
            sum(variable.get() for variable in self.cheat_vars.values()),
            len(CHEATS)))
        self.toggle_all_cheats_btn.configure(
            text=("Disable all cheats"
                  if any(variable.get() for variable in self.cheat_vars.values())
                  else "Enable all cheats")
        )
        if anti.get():
            self.corrupt_save_box.grid()
            self.corrupt_save_note.grid()
        else:
            self.corrupt_save_box.grid_remove()
            self.corrupt_save_note.grid_remove()
        if not self.runner.busy:
            self.cheat_boxes[ANTI_CHEAT].configure(
                state=DISABLED if needed else NORMAL)

    def _toggle_all_cheats(self):
        if any(variable.get() for variable in self.cheat_vars.values()):
            for name, variable in self.cheat_vars.items():
                if name != ANTI_CHEAT:
                    variable.set(False)
            self.cheat_vars[ANTI_CHEAT].set(False)
        else:
            self.cheat_vars[ANTI_CHEAT].set(True)
            for name, variable in self.cheat_vars.items():
                if name != ANTI_CHEAT:
                    variable.set(True)

    def _pick_source(self):
        path = filedialog.askopenfilename(
            title="Select the USA Valkyrie Profile 2 ISO",
            filetypes=[("Disc images", "*.iso"), ("All files", "*.*")])
        if path:
            self.source_var.set(path)
            level, note = describe_disc(Path(path))
            size = Path(path).stat().st_size / (1 << 30)
            self.status_var.set(note)
            self.detail_var.set(f"{size:.2f} GB")
            if level == "error":
                messagebox.showerror("Unexpected disc image", note)

    def _pick_output(self):
        path = filedialog.askdirectory(title="Where should the ISO be written?")
        if path:
            self.output_var.set(path)

    def selected_cheats(self):
        return required_with(
            [name for name, var in self.cheat_vars.items() if var.get()])

    def _validated_source(self):
        raw = self.source_var.get().strip()
        if not raw:
            messagebox.showinfo("Pick an ISO", "Choose the USA ISO first.")
            return None
        source = Path(raw)
        level, note = describe_disc(source)
        if level != "ok":
            messagebox.showerror("Unusable image", note)
            return None
        return source

    def _start_patch(self):
        if self.runner.busy:
            return
        source = self._validated_source()
        if source is None:
            return
        selected = self.selected_cheats()
        if not selected:
            messagebox.showinfo("Pick a cheat", "Choose at least one cheat.")
            return
        folder = Path(self.output_var.get().strip() or (PROJECT_ROOT / "build"))
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror("Output folder", str(exc))
            return
        output = output_path_for(source, folder)
        if output.exists():
            if not messagebox.askyesno(
                    "Overwrite?",
                    f"Output already exists:\n{output}\n\nReplace it?"):
                return
            try:
                output.unlink()
            except OSError as exc:
                messagebox.showerror("Output folder", str(exc))
                return

        self.progress.stop()
        self.progress.configure(mode="determinate", value=0)
        self.status_var.set("Reading the disc and rebuilding the patches…")
        self.detail_var.set("%d cheat(s)" % len(selected))
        self._append_log(
            "\n=== patch: %s -> %s ===\n" % (source.name, output.name))
        for name in selected:
            self._append_log("  %s\n" % name)
        self.begin("patch", build_iso, source, output, selected=selected,
                   progress=print, corrupt_save=self.corrupt_save_var.get())

    def set_busy(self, busy):
        super().set_busy(busy)
        if not busy:
            self._sync_dependency()

    def _track_progress(self, line):
        copied = COPY_LINE.match(line)
        if copied:
            percent = int(copied.group(1))
            self.progress.configure(value=percent * 0.9)
            self.status_var.set(f"Copying the source image… {percent}%")
            self.detail_var.set(f"{self.elapsed()} elapsed")
            return
        if line.startswith("patch: "):
            self.status_var.set("Reading the disc and rebuilding the patches…")
            self.detail_var.set(line[len("patch: "):])
        elif line.startswith("write: "):
            self.progress.configure(value=92)
            self.status_var.set("Writing the patched regions…")
        elif line.startswith("verify: "):
            self.progress.configure(value=96)
            self.status_var.set("Verifying every patched byte from disk…")

    def _on_done(self, kind, result, error):
        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.set_busy(False)
        if error is not None:
            self.fail("Patch failed", error)
            return
        self._append_log("=== done ===\n")
        self.finish(f"Patched ISO written in {self.elapsed()}.",
                    result.output)
