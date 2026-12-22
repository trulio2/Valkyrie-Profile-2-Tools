# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Window for voice extraction, voice patching and Japanese audio."""

from __future__ import annotations

import re
from pathlib import Path

from .build import (
    default_japanese_audio_output, default_patch_output, default_voice_root,
    describe_disc, extract_voices, import_japanese_audio, patch_iso,
)
from . import movie
from .layout import (
    JAPAN_BOOT, JAPANESE_AUDIO_TARGET_BOOTS, VOICE_SOURCE_BOOTS,
)
from ..ui.page import TaskRunner, ToolPage
from ..ui.theme import DARK, apply_dark_theme
from ..ui.tk import (
    BooleanVar, StringVar, TK_IMPORT_ERROR, filedialog, messagebox, ttk,
)


APP_NAME = "Valkyrie Profile 2 Voice Tool"
SHORT_NAME = "Voice Tool"
COPY_LINE = re.compile(r"^copy:\s+(\d+)%")
EXTRACT_LINE = re.compile(r"^extract: bank \d+ \((\d+)/(\d+)\)")
IMPORT_LINE = re.compile(r"^repack: resource \d+ \((\d+)/(\d+)\)")
RELEASE_LABELS = {
    "en": "USA (English)", "jp": "Japan (Japanese)",
    "pal-en": "Europe/Australia (English)", "fr": "France",
    "de": "Germany", "it": "Italy", "es": "Spain",
}


class App(ToolPage):
    APP_NAME = APP_NAME
    TITLE = SHORT_NAME
    SUBTITLE = ("Extract voice lines, put replacement WAVs back, or create a "
                "Japanese-audio ISO (more complete than the old 2011 UNDUB).")
    READY = "Choose a disc image to begin."
    CLOSE_WARNING = "A voice operation is still running. Close anyway?"

    def __init__(self, root, parent=None, on_busy_change=None):
        def text(value=""):
            return StringVar(master=root, value=str(value))

        self.source_var = text()
        self.undub_base_var = text()
        self.japan_var = text()
        self.extract_root_var = text(default_voice_root())
        self.voices_var = text()
        self.iso_output_var = text(default_patch_output("Example.iso").parent)
        self.undub_output_var = text(
            default_japanese_audio_output("Example.iso").parent)
        self.allow_overlong_var = BooleanVar(master=root, value=False)
        self.v1_scope_var = BooleanVar(master=root, value=False)
        self.movie_sync_vars = {
            entry: text("0.0000") for entry in (11, 20, 14)}
        super().__init__(root, parent, on_busy_change)

    def build_body(self, body):
        px = self._px
        extract_tab, patch_tab, undub_tab = self.tabs(
            body, "Extract voices", "Patch voices", "Japanese audio / undub")

        def source_card(tab):
            card = self.card(tab, "Disc image")
            self.path_field(
                card, "Source", self.source_var, self._pick_source,
                "USA (English) or Japan (Japanese) "
                "").frame.grid(
                row=1, column=0, sticky="ew", pady=(px(12), 0))
            card.grid(row=0, column=0, sticky="ew")

        source_card(extract_tab)
        extract = self.card(extract_tab, "Output")
        self.path_field(
            extract, "Voice folder", self.extract_root_var,
            self._pick_extract_root,
            "Creates en/ or jp/, grouped by known cutscene resource",
            "Change…").frame.grid(
            row=1, column=0, sticky="ew", pady=(px(12), 0))
        extract.grid(row=1, column=0, sticky="ew", pady=(px(14), 0))

        source_card(patch_tab)
        patch = self.card(patch_tab, "Replacement voices")
        patch.columnconfigure((0, 1), weight=1, uniform="patch")
        self.path_field(
            patch, "WAV folder", self.voices_var,
            self._pick_voices).frame.grid(
            row=1, column=0, sticky="new", pady=(px(12), 0))
        output = self.path_field(
            patch, "Output folder", self.iso_output_var,
            self._pick_iso_output, "", button="Change…")
        output.frame.grid(row=1, column=1, sticky="new", padx=(px(20), 0),
                          pady=(px(12), 0))
        self.output_name = output.hint
        self.note(
            patch, "USA cutscene WAVs can use the larger cached USA/Japanese "
                   "slot; affected banks are rebuilt automatically.").grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(px(2), px(6)))
        self.allow_overlong, _note = self.option(
            patch, "Allow WAVs beyond available slots (trim their tails)",
            self.allow_overlong_var)
        self.allow_overlong.grid(row=3, column=0, columnspan=2, sticky="w")
        self.v1_scope, _note = self.option(
            patch, "V1 scope: cutscenes 0010–1389, Alicia and Lezard lines",
            self.v1_scope_var)
        self.v1_scope.grid(row=4, column=0, columnspan=2, sticky="w")
        patch.grid(row=1, column=0, sticky="ew", pady=(px(14), 0))

        sync = self.card(
            patch_tab, "Movie WAV sync",
            "Seconds · negative starts earlier · TAC values round to "
            "21.333 ms frames")
        sync.columnconfigure(0, weight=1)
        row = ttk.Frame(sync, style="Surface.TFrame")
        row.grid(row=2, column=0, sticky="w", pady=(px(10), 0))
        for column, (entry, scene) in enumerate(
                ((11, "0010"), (20, "1323"), (14, "1337"))):
            self.caption(row, "Scene %s" % scene).grid(
                row=0, column=column, sticky="w", pady=(0, px(4)))
            self.lockable(ttk.Spinbox(
                row, from_=-10.0, to=10.0, increment=movie.TAC_FRAME_SECONDS,
                textvariable=self.movie_sync_vars[entry], width=10,
                format="%.4f", font=self.fonts["body"],
            )).grid(row=1, column=column, sticky="w", padx=(0, px(16)))
        sync.grid(row=2, column=0, sticky="ew", pady=(px(14), 0))

        target = self.card(
            undub_tab, "Target and Japanese",
            "Keeps the target release's text and creates a separate ISO. "
            "Extracted WAV files are not required.")
        target.columnconfigure((0, 1), weight=1, uniform="undub")
        target.grid_slaves(row=1)[0].grid(columnspan=2)
        self.path_field(
            target, "Target ISO", self.undub_base_var, self._pick_undub_base,
            "USA, Europe/Australia, France, Germany, Italy or Spain",
        ).frame.grid(row=2, column=0, sticky="new", pady=(px(12), 0))
        self.path_field(
            target, "Japanese ISO", self.japan_var, self._pick_japan,
            "The original Japanese release").frame.grid(
            row=2, column=1, sticky="new", padx=(px(20), 0),
            pady=(px(12), 0))
        output = self.path_field(
            target, "Output folder", self.undub_output_var,
            self._pick_undub_output, "", button="Change…")
        output.frame.grid(row=3, column=0, columnspan=2, sticky="ew",
                          pady=(px(10), 0))
        self.jp_output_name = output.hint
        target.grid(row=0, column=0, sticky="ew")

        for variable in (self.source_var, self.undub_base_var,
                         self.iso_output_var, self.undub_output_var):
            variable.trace_add("write", self._sync_output_name)
        self._sync_output_name()

    def build_actions(self, bar):
        self.extract_btn, self.patch_btn, self.import_btn = (
            self.tab_actions(
                bar, ("Extract every voice", self._start_extract),
                ("Patch ISO", self._start_patch),
                ("Create Japanese-audio ISO", self._start_import)))

    def _pick_source(self):
        path = filedialog.askopenfilename(
            title="Select the USA or Japanese Valkyrie Profile 2 ISO",
            filetypes=[("Disc images", "*.iso"), ("All files", "*.*")]
        )
        if not path:
            return
        self.source_var.set(path)
        try:
            region, boot = describe_disc(path)
        except ValueError as exc:
            self.status_var.set("Unsupported disc image.")
            self.detail_var.set(str(exc))
            messagebox.showerror("Unexpected disc image", str(exc))
        else:
            if boot not in VOICE_SOURCE_BOOTS:
                messagebox.showerror(
                    "USA or Japanese ISO required",
                    "The Voice WAVs tab currently supports the USA and "
                    "Japanese releases. Use PAL images on the Japanese "
                    "Audio / Undub tab.",
                )
                self.source_var.set("")
                return
            label = RELEASE_LABELS[region]
            self.status_var.set("%s voice source recognised." % label)
            self.detail_var.set("%s · %.2f GB" % (
                boot, Path(path).stat().st_size / (1 << 30)
            ))

    def _pick_undub_base(self):
        path = filedialog.askopenfilename(
            title="Select a USA or PAL Valkyrie Profile 2 ISO",
            filetypes=[("Disc images", "*.iso"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            release, boot = describe_disc(path)
        except ValueError as exc:
            messagebox.showerror("Unexpected disc image", str(exc))
            return
        if boot not in JAPANESE_AUDIO_TARGET_BOOTS:
            messagebox.showerror(
                "Target ISO required",
                "Choose a supported USA or PAL Valkyrie Profile 2 ISO.",
            )
            return
        self.undub_base_var.set(path)
        self.status_var.set("%s target recognised." % RELEASE_LABELS[release])
        self.detail_var.set("%s · %.2f GB" % (
            boot, Path(path).stat().st_size / (1 << 30)
        ))

    def _pick_extract_root(self):
        path = filedialog.askdirectory(title="Where should en/ or jp/ be created?")
        if path:
            self.extract_root_var.set(path)

    def _pick_voices(self):
        path = filedialog.askdirectory(
            title="Select a folder of replacement WAV files"
        )
        if path:
            self.voices_var.set(path)

    def _pick_japan(self):
        path = filedialog.askopenfilename(
            title="Select the Japanese Valkyrie Profile 2 ISO",
            filetypes=[("Disc images", "*.iso"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            region, _boot = describe_disc(path)
        except ValueError as exc:
            messagebox.showerror("Unexpected disc image", str(exc))
            return
        if _boot != JAPAN_BOOT:
            messagebox.showerror(
                "Japanese ISO required",
                "Choose the original Japanese Valkyrie Profile 2 ISO.",
            )
            return
        self.japan_var.set(path)

    def _pick_iso_output(self):
        path = filedialog.askdirectory(title="Where should the patched ISO be written?")
        if path:
            self.iso_output_var.set(path)

    def _pick_undub_output(self):
        path = filedialog.askdirectory(
            title="Where should the Japanese-audio ISO be written?"
        )
        if path:
            self.undub_output_var.set(path)

    def _sync_output_name(self, *_args):
        source = self.source_var.get().strip()
        folder = self.iso_output_var.get().strip()
        if source and folder:
            self.output_name.configure(
                text="Writes %s" % (Path(folder) / default_patch_output(source).name).name
            )
        else:
            self.output_name.configure(text="")

        target = self.undub_base_var.get().strip()
        undub_folder = self.undub_output_var.get().strip()
        if target and undub_folder:
            self.jp_output_name.configure(
                text="Writes %s" % default_japanese_audio_output(target).name
            )
        else:
            self.jp_output_name.configure(
                text="Choose a target ISO to see the output name"
            )

    def _validated_source(self):
        raw = self.source_var.get().strip()
        if not raw:
            messagebox.showinfo("Pick an ISO", "Choose the USA or Japanese ISO first.")
            return None
        try:
            _region, boot = describe_disc(raw)
        except ValueError as exc:
            messagebox.showerror("Unusable image", str(exc))
            return None
        if boot not in VOICE_SOURCE_BOOTS:
            messagebox.showerror(
                "USA or Japanese ISO required",
                "Use a USA or Japanese ISO for extracted WAV operations.",
            )
            return None
        return Path(raw)

    def _validated_undub_base(self):
        raw = self.undub_base_var.get().strip()
        if not raw:
            messagebox.showinfo(
                "Pick a target ISO", "Choose a supported USA or PAL ISO first."
            )
            return None
        try:
            _release, boot = describe_disc(raw)
        except ValueError as exc:
            messagebox.showerror("Unusable image", str(exc))
            return None
        if boot not in JAPANESE_AUDIO_TARGET_BOOTS:
            messagebox.showerror(
                "Target ISO required",
                "Choose a supported USA or PAL Valkyrie Profile 2 ISO.",
            )
            return None
        return Path(raw)

    def _begin(self, kind, function, *args, **kwargs):
        self.progress.configure(value=0)
        self._append_log("\n=== %s ===\n" % kind)
        self.begin(kind, function, *args, progress=print, **kwargs)

    def _start_extract(self):
        if self.runner.busy:
            return
        source = self._validated_source()
        if source is None:
            return
        root = Path(self.extract_root_var.get().strip() or default_voice_root())
        try:
            region, _boot = describe_disc(source)
        except ValueError:
            return
        if (root / region).exists():
            messagebox.showerror(
                "Output already exists",
                "Move or remove this existing extraction first:\n%s" % (root / region),
            )
            return
        self.status_var.set("Extracting every voice line…")
        self.detail_var.set("Output: %s" % (root / region))
        self._begin("extract", extract_voices, source, root)

    def _start_patch(self):
        if self.runner.busy:
            return
        source = self._validated_source()
        if source is None:
            return
        voices = Path(self.voices_var.get().strip())
        if not voices.is_dir():
            messagebox.showinfo(
                "Pick voice files", "Choose the folder containing replacement WAVs."
            )
            return
        try:
            movie_sync = {
                entry: float(variable.get().strip() or "0")
                for entry, variable in self.movie_sync_vars.items()
            }
            movie_sync.update({
                entry: movie_sync[14] for entry in (15, 16, 18)
            })
            for seconds in movie_sync.values():
                movie.tac_sync_frames(seconds)
        except ValueError as exc:
            messagebox.showerror("Movie WAV sync", str(exc))
            return
        folder = Path(
            self.iso_output_var.get().strip()
            or default_patch_output(source).parent
        )
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror("Output folder", str(exc))
            return
        output = folder / default_patch_output(source).name
        if output.exists():
            if not messagebox.askyesno(
                    "Overwrite?", "Output already exists:\n%s\n\nReplace it?" % output):
                return
            try:
                output.unlink()
            except OSError as exc:
                messagebox.showerror("Output folder", str(exc))
                return
        self.status_var.set("Reading and encoding replacement voices…")
        self.detail_var.set(str(voices))
        self._begin(
            "patch", patch_iso, source, voices, output,
            allow_overlong=self.allow_overlong_var.get(),
            scope="v1" if self.v1_scope_var.get() else "all",
            movie_sync=movie_sync,
        )

    def _start_import(self):
        if self.runner.busy:
            return
        source = self._validated_undub_base()
        if source is None:
            return
        japan = Path(self.japan_var.get().strip())
        try:
            _donor_region, donor_boot = describe_disc(japan)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Japanese ISO required", str(exc))
            return
        if donor_boot != JAPAN_BOOT:
            messagebox.showerror(
                "Japanese ISO required",
                "Choose the original Japanese Valkyrie Profile 2 ISO.",
            )
            return
        folder = Path(
            self.undub_output_var.get().strip()
            or default_japanese_audio_output(source).parent
        )
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror("Output folder", str(exc))
            return
        output = folder / default_japanese_audio_output(source).name
        if output.exists():
            if not messagebox.askyesno(
                    "Overwrite?", "Output already exists:\n%s\n\nReplace it?"
                    % output):
                return
            try:
                output.unlink()
            except OSError as exc:
                messagebox.showerror("Output folder", str(exc))
                return
        self.status_var.set("Creating the Japanese-audio edition…")
        self.detail_var.set(str(japan))
        self._begin(
            "Japanese audio import", import_japanese_audio,
            source, japan, output,
        )

    def _track_progress(self, line):
        copied = COPY_LINE.match(line)
        extracted = EXTRACT_LINE.match(line)
        imported = IMPORT_LINE.match(line)
        if copied:
            percent = int(copied.group(1))
            self.progress.configure(value=percent * 0.9)
            self.status_var.set("Copying source ISO… %d%%" % percent)
        elif extracted:
            current, total = map(int, extracted.groups())
            self.progress.configure(value=current * 100 / total)
            self.status_var.set(
                "Extracting voice banks… %d/%d" % (current, total))
        elif imported:
            current, total = map(int, imported.groups())
            self.progress.configure(value=90 + current * 5 / total)
            self.status_var.set(
                "Repacking the complete game archive… %d/%d"
                % (current, total))
        elif line.startswith("write:"):
            self.progress.configure(value=92)
            self.status_var.set("Writing replacement voices…")
        elif line.startswith("verify:"):
            self.progress.configure(value=96)
            self.status_var.set("Verifying every rebuilt resource…")
        self.detail_var.set("%s elapsed" % self.elapsed())

    def _on_done(self, kind, result, error):
        self.set_busy(False)
        title = kind[0].upper() + kind[1:]
        if error is not None:
            self.fail("%s failed" % title, error)
            return
        self._append_log("=== done ===\n")
        self.finish("%s complete in %s." % (title, self.elapsed()),
                    result.output)
