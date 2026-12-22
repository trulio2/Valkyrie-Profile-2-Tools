# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""Release-window and frozen handoff regressions."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import vp2_tools as tools_launcher  # noqa: E402
from tools import translate_gui as launcher  # noqa: E402
from tools.scripts import public_build  # noqa: E402
from tools.scripts import release_version  # noqa: E402


class LauncherLogicTests(unittest.TestCase):
    def test_no_arguments_selects_the_gui(self):
        args = tools_launcher._parser().parse_args([])
        self.assertFalse(args.self_check)

    def test_legacy_launchers_are_command_line_only(self):
        import contextlib
        import io
        import vp2_cheats
        import vp2_glyphs
        import vp2_translate
        import vp2_voices

        for module in (vp2_translate, vp2_cheats, vp2_voices,
                       vp2_glyphs):
            with self.subTest(module=module.__name__), \
                    contextlib.redirect_stderr(io.StringIO()):
                try:
                    status = module.main([])
                except SystemExit as exc:
                    status = exc.code
                self.assertEqual(2, status)
            source = (ROOT / (module.__name__ + ".py")).read_text(
                encoding="utf-8")
            self.assertNotIn("tkinter", source)
            self.assertNotIn("run_gui", source)
            self.assertNotIn(".gui import", source)

    def test_language_packs_are_named_for_people(self):
        packs = launcher.language_packs(ROOT)
        self.assertIn("pt-BR", [pack.locale for pack in packs])
        self.assertTrue(all(pack.path.is_dir() for pack in packs))

    def test_output_name_carries_the_locale(self):
        pack = launcher.LanguagePack("Português", "pt-BR", Path("pack"))
        output = launcher.output_path_for(
            Path("Valkyrie Profile 2.iso"), pack, Path("releases"))
        self.assertEqual(
            Path("releases/Valkyrie Profile 2.pt-BR.iso"), output)

    def test_optional_tools_and_update_client_are_lazy(self):
        import subprocess

        names = (
            "vp2_cheats", "vp2_glyphs", "vp2_translate", "vp2_voices",
            "tools.cheat_patcher.gui", "tools.glyph_patcher.gui",
            "tools.voice_patcher.gui", "tools.update_check",
        )
        script = (
            "import sys, vp2_tools; "
            f"names={names!r}; "
            "assert not [name for name in names if name in sys.modules]"
        )
        result = subprocess.run(
            [sys.executable, "-c", script], cwd=ROOT,
            capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_packaged_update_check_waits_for_the_window(self):
        calls = []

        class Root:
            def after(self, delay, callback):
                calls.append((delay, callback))
                return "timer"

        previous = getattr(sys, "frozen", None)
        sys.frozen = True
        callback = object()
        try:
            timer = tools_launcher._schedule_update_check(Root(), callback)
        finally:
            if previous is None:
                del sys.frozen
            else:
                sys.frozen = previous
        self.assertEqual("timer", timer)
        self.assertEqual([(tools_launcher.UPDATE_DELAY_MS, callback)], calls)
        self.assertGreaterEqual(tools_launcher.UPDATE_DELAY_MS, 2_000)
        self.assertLessEqual(tools_launcher.UPDATE_DELAY_MS, 10_000)

    def test_window_is_centred_and_never_uses_the_withdrawn_sentinel(self):
        class Screen:
            def winfo_screenwidth(self):
                return 1920

            def winfo_screenheight(self):
                return 1080

        self.assertEqual(
            "900x570+510+255",
            launcher.initial_window_geometry(Screen(), 900, 570))


class FrozenRuntimeTests(unittest.TestCase):
    def test_source_build_uses_python_module_mode(self):
        command = public_build.runtime_command(["source.iso"])
        self.assertEqual([sys.executable, "-m", "tools.scripts.vp2_build"],
                         command[:3])

    def test_frozen_build_reenters_the_launcher_without_dash_m(self):
        previous = getattr(sys, "frozen", None)
        sys.frozen = True
        try:
            command = public_build.runtime_command(["source.iso", "--no-verify"])
        finally:
            if previous is None:
                del sys.frozen
            else:
                sys.frozen = previous
        self.assertEqual(
            [sys.executable, "_runtime-build", "source.iso", "--no-verify"],
            command)


class ReleaseSpecTests(unittest.TestCase):
    def setUp(self):
        self.spec_path = ROOT / "data" / "vp2_tools.spec"
        self.spec = self.spec_path.read_text(encoding="utf-8")

    def test_spec_and_pyinstaller_work_tree_use_internal_build_storage(self):
        """Only the unified GUI ships and it scratches inside the workspace."""
        self.assertTrue(self.spec_path.is_file())
        self.assertFalse((ROOT / "data" / "vp2_release.spec").exists())
        self.assertFalse((ROOT / "data" / "vp2_cheats.spec").exists())
        self.assertFalse((ROOT / "data" / "vp2_voices.spec").exists())
        expected_workpath = "--workpath workspace/internal/build"
        for path in (
                ROOT / "Dockerfile",
                ROOT / ".github" / "workflows" / "release.yml"):
            source = path.read_text(encoding="utf-8")
            self.assertIn("data/vp2_tools.spec", source, path)
            for old in ("data/vp2_release.spec", "data/vp2_cheats.spec",
                        "data/vp2_voices.spec"):
                self.assertNotIn(old, source, "%s: %s" % (path, old))
            self.assertIn(expected_workpath, source, path)
            self.assertIn("build_tac_encoder.py", source, path)
            self.assertNotIn(
                "--workpath workspace/internal/build/vp2_release", source,
                path)

    def test_double_click_builds_for_the_window_subsystem(self):
        self.assertIn("console=False", self.spec)
        self.assertNotIn('"tkinter", "_tkinter"', self.spec)
        self.assertIn("vp2-tac-encode", self.spec)

    def test_windows_executable_has_matching_version_metadata(self):
        import tempfile

        version = release_version.windows_version_text()
        parts = tuple(
            int(piece)
            for piece in tools_launcher.app_meta.VERSION.split("."))
        numeric = parts + (0,) * (4 - len(parts))
        self.assertIn(f"filevers={numeric!r}", version)
        self.assertIn(f"prodvers={numeric!r}", version)
        self.assertIn(
            "StringStruct('ProductVersion', "
            f"'{tools_launcher.app_meta.VERSION}')", version)
        self.assertIn(
            f"StringStruct('FileVersion', "
            f"'{'.'.join(str(number) for number in numeric)}')", version)
        self.assertFalse((ROOT / "data" / "windows-version.txt").exists())
        with tempfile.TemporaryDirectory() as folder:
            generated = release_version.write_windows_version(
                Path(folder) / "windows-version.txt")
            self.assertEqual(version, generated.read_text(encoding="utf-8"))
        self.assertIn("WINDOWS_VERSION", self.spec)
        self.assertIn("write_windows_version(WINDOWS_VERSION)", self.spec)
        self.assertIn("version=os.fspath(WINDOWS_VERSION)", self.spec)

    def test_release_tag_must_match_the_application_version(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text(
            encoding="utf-8")
        expected = "v" + tools_launcher.app_meta.VERSION
        self.assertIsNone(release_version.verify_release_tag(expected))
        with self.assertRaisesRegex(ValueError, "does not match"):
            release_version.verify_release_tag("v0.0.0")
        self.assertIn("Release tag matches application version", workflow)
        self.assertIn(
            'python -m tools.scripts.release_version "$GITHUB_REF_NAME"',
            workflow)

    def test_windows_release_is_a_folder_and_linux_stays_a_single_file(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text(
            encoding="utf-8")
        self.assertIn('WINDOWS_ONE_FOLDER = sys.platform == "win32"',
                      self.spec)
        self.assertIn("exclude_binaries=WINDOWS_ONE_FOLDER", self.spec)
        self.assertIn("if WINDOWS_ONE_FOLDER:", self.spec)
        self.assertIn("bundle = COLLECT(", self.spec)
        self.assertIn('${binary}/${binary}.exe', workflow)
        self.assertIn('mv "dist/${binary}" "dist/${name}"', workflow)
        self.assertIn(
            '"${bundles[0]}/ValkyrieProfile2-Tools.exe" --self-check',
            workflow)

    def test_icon_and_backdrop_are_bundled(self):
        self.assertIn("icon=", self.spec)
        from tools.scripts.public_release import RELEASE_ARTWORK
        from tools.ui import theme

        names = (theme.ICON_ICO, theme.ICON_PNG, *theme.HERO_PNGS.values())
        self.assertEqual(sorted(names), sorted(RELEASE_ARTWORK))
        for name in names:
            self.assertTrue((ROOT / name).is_file(), name)
            self.assertIn(name, self.spec)

    def test_self_check_initializes_tcl_not_just_the_python_wrapper(self):
        source = (ROOT / "tools" / "scripts" / "public_release.py").read_text(
            encoding="utf-8")
        self.assertIn("tkinter.Tcl()", source)
        self.assertIn("_tcl_data/init.tcl", source)
        self.assertIn("_tk_data/tk.tcl", source)

    def test_linux_release_uses_the_same_pinned_container_locally_and_in_ci(self):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text(
            encoding="utf-8")
        self.assertIn("FROM ubuntu:24.04", dockerfile)
        self.assertIn("ARG PYTHON_VERSION=3.11.16", dockerfile)
        self.assertIn("ARG PYINSTALLER_VERSION=6.22.2", dockerfile)
        self.assertIn("docker build", workflow)
        self.assertIn('pyinstaller==6.22.2', workflow)

    def test_source_runtime_requirements_are_explicit_and_pip_installable(self):
        requirements = ROOT / "requirements.txt"
        lines = requirements.read_text(encoding="utf-8").splitlines()
        packages = [line.strip() for line in lines
                    if line.strip() and not line.lstrip().startswith("#")]
        self.assertEqual([], packages)
        readme = (ROOT / "Readme.md").read_text(encoding="utf-8")
        self.assertIn("pip install -r requirements.txt", readme)
        self.assertIn("import tkinter; tkinter.Tcl()", readme)


class WindowSmokeTests(unittest.TestCase):
    def test_unified_window_owns_navigation_and_footer(self):
        try:
            import tkinter
            root = tkinter.Tk()
        except Exception as exc:
            self.skipTest(f"no usable Tk display: {exc}")
        root.withdraw()
        try:
            app = tools_launcher.App(root)
            self.assertEqual("home", app.current)
            self.assertEqual({}, app.apps)
            self.assertEqual(
                ["home", "translate", "voices", "cheats", "glyphs"],
                [key for _heading, items in tools_launcher.NAVIGATION
                 for key, _label in items],
            )
            self.assertIn(tools_launcher.app_meta.VERSION,
                          app.version_label.cget("text"))
            self.assertNotIn(tools_launcher.app_meta.VERSION, root.title())
            root.update_idletasks()
            self.assertEqual(1, len({item.button.winfo_rootx()
                                     for item in app.nav_buttons.values()}))

            app.home.start_btn.invoke()
            self.assertEqual("translate", app.current)
            self.assertEqual(
                tools_launcher.translate_gui.SHORT_NAME,
                app.apps["translate"].title_label.cget("text"))

            app.apps["translate"].set_busy(True)
            self.assertTrue(all(item.disabled
                                for item in app.nav_buttons.values()))
            self.assertFalse(app.show("voices"))
            self.assertEqual("translate", app.current)

            app.apps["translate"].set_busy(False)
            self.assertFalse(any(item.disabled
                                 for item in app.nav_buttons.values()))
            app.nav_buttons["voices"].invoke()
            self.assertEqual("voices", app.current)
            self.assertEqual(
                tools_launcher.tool_gui("voices").SHORT_NAME,
                app.apps["voices"].title_label.cget("text"),
            )
            app.show("cheats")
            self.assertEqual("cheats", app.current)
            self.assertEqual(
                tools_launcher.tool_gui("cheats").SHORT_NAME,
                app.apps["cheats"].title_label.cget("text"),
            )
            app.show("glyphs")
            self.assertEqual("glyphs", app.current)
            self.assertEqual(
                tools_launcher.tool_gui("glyphs").SHORT_NAME,
                app.apps["glyphs"].title_label.cget("text"),
            )
        finally:
            root.destroy()

    def test_home_opens_every_tool_and_follows_the_workspace(self):
        from unittest import mock

        root = _window()
        self.addCleanup(root.destroy)
        with mock.patch.object(tools_launcher.translate_gui,
                               "workspace_summary",
                               return_value=(False, "Workspace not prepared")):
            app = tools_launcher.App(root)
        home = app.home
        self.assertEqual("Workspace not prepared",
                         home.canvas.itemcget(home.state_item, "text"))
        for key, card in home.cards.items():
            app.show("home")
            card.link.invoke()
            self.assertEqual(key, app.current)
        home.workspace_summary = lambda: (True, "Workspace ready · 9 rows")
        app.show("home")
        self.assertEqual("Ready to build",
                         home.canvas.itemcget(home.state_item, "text"))

    def test_a_found_update_shows_its_link(self):
        import queue
        from unittest import mock

        from tools import update_check

        root = _window()
        self.addCleanup(root.destroy)
        app = tools_launcher.App(root)
        self.assertEqual("", app.update_link.winfo_manager())
        release = update_check.ReleaseInfo(
            tag="v9.9.9", version="9.9.9",
            html_url="https://example.invalid/release", parts=(9, 9, 9))
        app._update_queue = queue.Queue()
        app._update_polls, app._update_manual = 0, False
        app._update_queue.put(
            update_check.CheckResult(update_check.AVAILABLE, release))
        with mock.patch.object(app, "offer_update") as offer:
            app._poll_update()
            offer.assert_called_once_with(release)
            self.assertEqual("grid", app.update_link.winfo_manager())
            self.assertIn("9.9.9", app.update_link.cget("text"))
            app.update_link.invoke()
        self.assertEqual(2, offer.call_count)

    def test_a_home_card_keeps_its_hover_over_its_own_text(self):
        from unittest import mock

        root = _window()
        self.addCleanup(root.destroy)
        errors = []
        root.report_callback_exception = lambda *info: errors.append(info)
        app = tools_launcher.App(root)
        card = app.home.cards["voices"]
        label = card.parts[1][0]
        card._hover(True)
        with mock.patch.object(card.frame, "winfo_containing",
                               return_value=label):
            card.frame.event_generate("<Leave>", rootx=1, rooty=1)
        self.assertTrue(card.frame.instate(["active"]))
        with mock.patch.object(card.frame, "winfo_containing",
                               return_value=None):
            card.frame.event_generate("<Leave>", rootx=1, rooty=1)
        self.assertFalse(card.frame.instate(["active"]))
        self.assertEqual([], errors)

    def test_the_kept_build_cache_can_be_cleared_from_home(self):
        from unittest import mock

        root = _window()
        self.addCleanup(root.destroy)
        app = tools_launcher.App(root)
        home = app.home
        home.set_cache_status(0)
        self.assertEqual("hidden",
                         home.canvas.itemcget(home.cache_btn_item, "state"))
        home.set_cache_status(5_000_000)
        self.assertEqual("normal",
                         home.canvas.itemcget(home.cache_btn_item, "state"))
        self.assertIn("5 MB", home.canvas.itemcget(home.cache_item, "text"))
        with mock.patch.object(tools_launcher.messagebox, "askyesno",
                               return_value=True) as ask, \
                mock.patch.object(app, "_measure_cache") as measure:
            home.cache_btn.invoke()
            measure.assert_called_once_with(clear=True)
            app.busy_tools.add("translate")
            home.cache_btn.invoke()
        self.assertEqual(1, ask.call_count)
        self.assertEqual(1, measure.call_count)

    def test_each_tab_shows_only_its_own_action(self):
        root = _window()
        self.addCleanup(root.destroy)
        app = tools_launcher.App(root)
        for key in ("voices", "glyphs"):
            app.show(key)
            page = app.apps[key]
            for index in range(3):
                page.notebook.select(index)
                page._tab_changed()
                with self.subTest(tool=key, tab=index):
                    self.assertEqual(
                        [index], [place for place, button
                                  in enumerate(page.tab_buttons)
                                  if button.winfo_manager()])

    def test_a_wrapped_note_settles_whatever_its_length(self):
        import subprocess

        _window().destroy()
        note = "Workspace ready · 10,619 reference rows · English + Japanese"
        script = (
            "import sys\n"
            "from tkinter import Tk\n"
            "import vp2_tools\n"
            "vp2_tools.translate_gui.workspace_summary = "
            "lambda *_: (True, sys.argv[1])\n"
            "root = Tk(); root.withdraw()\n"
            "vp2_tools.App(root).show('translate')\n"
            "root.update_idletasks()\n")
        for text in (note, note[:40], note * 3):
            with self.subTest(length=len(text)):
                try:
                    subprocess.run([sys.executable, "-c", script, text],
                                   cwd=ROOT, check=True, timeout=20,
                                   capture_output=True)
                except subprocess.TimeoutExpired:
                    self.fail("the window never finished its layout")

    def test_window_constructs(self):
        try:
            import tkinter
            root = tkinter.Tk()
        except Exception as exc:
            self.skipTest(f"no usable Tk display: {exc}")
        root.withdraw()
        try:
            app = launcher.App(root)
            self.assertEqual(0, app.progress["value"])
            app._track_progress("copy: 50%")
            self.assertAlmostEqual(10, float(app.progress["value"]))
            app._track_progress("[2/10] scene 0033 ok (0.2s)")
            self.assertGreater(float(app.progress["value"]), 20)

            popdown = root.tk.call(
                "ttk::combobox::PopdownWindow", str(app.language_combo))
            listbox = f"{popdown}.f.l"
            self.assertEqual(
                launcher.DARK["surface_hi"],
                root.tk.call(listbox, "cget", "-background"))
            self.assertEqual(
                launcher.DARK["text"],
                root.tk.call(listbox, "cget", "-foreground"))
            self.assertEqual(
                launcher.DARK["accent_dim"],
                root.tk.call(listbox, "cget", "-selectbackground"))
        finally:
            root.destroy()



def _window():
    if launcher.TK_IMPORT_ERROR is not None:
        raise unittest.SkipTest(f"no Tk: {launcher.TK_IMPORT_ERROR}")
    try:
        root = launcher.Tk()
    except Exception as exc:                     # pragma: no cover - headless
        raise unittest.SkipTest(f"no display: {exc!r}")
    root.withdraw()
    return root


class PackagedReleaseChoiceTests(unittest.TestCase):
    def test_a_packaged_run_does_not_offer_to_narrow_a_build(self):
        previous = getattr(sys, "frozen", None)
        sys.frozen = True
        try:
            self.assertFalse(launcher.picks_resources())
        finally:
            if previous is None:
                del sys.frozen
            else:
                sys.frozen = previous

    def test_a_source_checkout_does(self):
        previous = getattr(sys, "frozen", None)
        if hasattr(sys, "frozen"):
            del sys.frozen
        try:
            self.assertTrue(launcher.picks_resources())
        finally:
            if previous is not None:
                sys.frozen = previous


class PackagedReleaseTests(unittest.TestCase):
    def frozen(self, frozen):
        previous = getattr(sys, "frozen", None)
        if frozen:
            sys.frozen = True
        elif hasattr(sys, "frozen"):
            del sys.frozen

        def restore():
            if previous is None:
                if hasattr(sys, "frozen"):
                    del sys.frozen
            else:
                sys.frozen = previous

        self.addCleanup(restore)

    def app(self):
        root = _window()
        self.addCleanup(root.destroy)
        return launcher.App(root)

    def test_a_source_checkout_offers_it(self):
        self.frozen(False)
        app = self.app()
        self.assertTrue(app.picks_resources)
        self.assertTrue(hasattr(app, "only_btn"))

    def test_a_packaged_release_does_not(self):
        self.frozen(True)
        app = self.app()
        self.assertFalse(app.picks_resources)
        self.assertFalse(hasattr(app, "only_btn"))

    def test_a_packaged_release_still_builds_the_whole_profile(self):
        self.frozen(True)
        self.assertIsNone(self.app().only)

    def test_a_source_checkout_offers_the_japanese_image(self):
        self.frozen(False)
        app = self.app()
        self.assertTrue(hasattr(app, "jp_entry"))
        self.assertTrue(hasattr(app, "jp_btn"))

    def test_a_packaged_release_hides_the_japanese_image(self):
        self.frozen(True)
        app = self.app()
        self.assertFalse(hasattr(app, "jp_entry"))
        self.assertFalse(hasattr(app, "jp_btn"))


class ResourcePickerTests(unittest.TestCase):
    ENTRIES = [
        {"id": "scene-49", "label": "scene-49",
         "kind": "scene", "resource": "49"},
        {"id": "scene-73", "label": "scene-73",
         "kind": "scene", "resource": "73"},
        {"id": "container-31", "label": "container-31",
         "kind": "container", "resource": "31"},
        {"id": "fontless-31", "label": "fontless-31",
         "kind": "fontless", "resource": "31"},
        {"id": "misc-1781", "label": "misc",
         "kind": "misc", "resource": "1781"},
    ]

    def picker(self, selected=None):
        root = _window()
        self.addCleanup(root.destroy)
        launcher.apply_dark_theme(root, 1.0)
        made = {}
        original = launcher.ResourcePicker.__init__

        def capture(picker, parent, entries, chosen, scale=1.0):
            made["picker"] = picker
            original(picker, parent, entries, chosen, scale)

        self.addCleanup(setattr, launcher.ResourcePicker, "__init__", original)
        launcher.ResourcePicker.__init__ = capture
        root.after(10, lambda: self.run_case(made["picker"]))
        launcher.ResourcePicker(root, self.ENTRIES, selected, 1.0)
        return made["picker"]

    def run_case(self, picker):        # overridden per test
        picker.window.destroy()

    def test_clearing_leaves_what_the_filter_hides_alone(self):
        seen = {}

        def case(picker):
            picker.filter_var.set("scene-")
            picker.window.update_idletasks()
            picker._choose_none()
            seen["after"] = set(picker._chosen)
            picker.window.destroy()

        self.run_case = case
        self.picker(selected=None)
        self.assertEqual({"container-31", "fontless-31", "misc-1781"},
                         seen["after"])

    def test_selecting_adds_the_shown_rows_to_what_is_already_chosen(self):
        seen = {}

        def case(picker):
            picker._choose_none()
            picker.filter_var.set("scene-49")
            picker.window.update_idletasks()
            picker._choose_all()
            picker.filter_var.set("misc")
            picker.window.update_idletasks()
            picker._choose_all()
            seen["after"] = set(picker._chosen)
            picker.window.destroy()

        self.run_case = case
        self.picker(selected=None)
        self.assertEqual({"scene-49", "misc-1781"}, seen["after"])

    def test_the_buttons_say_which_rows_they_act_on(self):
        seen = {}

        def case(picker):
            seen["plain"] = (picker.all_var.get(), picker.none_var.get())
            picker.filter_var.set("scene-")
            picker.window.update_idletasks()
            seen["filtered"] = (picker.all_var.get(), picker.none_var.get())
            picker.window.destroy()

        self.run_case = case
        self.picker(selected=None)
        self.assertEqual(("Select all", "Clear all"), seen["plain"])
        self.assertEqual(("Select shown", "Clear shown"), seen["filtered"])

    def test_one_click_toggles_a_row_both_ways(self):
        seen = {}

        class Click:
            def __init__(self, y):
                self.y = y

        def case(picker):
            picker.window.deiconify()
            picker.window.update()
            picker._choose_none()
            box = picker.list.bbox(0)
            picker._toggle_clicked(Click(box[1] + 1))
            seen["on"] = set(picker._chosen)
            picker._toggle_clicked(Click(box[1] + 1))
            seen["off"] = set(picker._chosen)
            seen["below"] = picker._toggle_clicked(Click(10_000))
            seen["after_below"] = set(picker._chosen)
            picker.window.destroy()

        self.run_case = case
        self.picker(selected=None)
        self.assertEqual({self.ENTRIES[0]["id"]}, seen["on"])
        self.assertEqual(set(), seen["off"])
        self.assertEqual(set(), seen["after_below"])

    def test_closing_the_window_is_not_an_answer(self):
        picker = self.picker(selected={"scene-49"})
        self.assertIs(launcher.NOTHING_PICKED, picker.result)

    def test_choosing_everything_reads_as_every_row(self):
        seen = {}

        def case(picker):
            picker._choose_all()
            picker._accept()

        self.run_case = case
        picker = self.picker(selected={"scene-49"})
        self.assertIsNone(picker.result)


class WindowTests(unittest.TestCase):

    def setUp(self):
        self.root = _window()
        self.addCleanup(self.root.destroy)
        self.app = launcher.App(self.root)

    def _label_for(self, locale):
        for pack in self.app.packs:
            if pack.locale == locale:
                return pack.label
        self.fail(f"{locale} is not installed")

    def test_the_dropdown_chooses_which_pack_is_built(self):
        """The build must use the language on screen, not the default."""
        import tempfile
        from unittest import mock

        started = []
        with tempfile.TemporaryDirectory() as folder:
            self.app.output_var.set(folder)
            self.app.pack_var.set(self._label_for("sv-SE"))
            image = Path(folder) / "disc.iso"
            with mock.patch.object(launcher.App, "_validated_usa",
                                   return_value=image), \
                    mock.patch.object(launcher, "workspace_summary",
                                      return_value=(True, "ready")), \
                    mock.patch.object(self.app.runner, "start",
                                      side_effect=lambda *a, **k:
                                          started.append((a, k))):
                self.app._start_build()

        self.assertEqual(1, len(started))
        (kind, function, locale, _fetch, usa, pack), keywords = started[0]
        self.assertEqual("build", kind)
        self.assertIs(launcher.build_with_cache, function)
        self.assertEqual("sv-SE", locale)
        self.assertEqual(ROOT / "translations" / "sv-SE", pack)
        self.assertEqual("disc.sv-SE.iso", Path(keywords["output"]).name)

    def test_the_corrupt_save_box_follows_the_profile_and_picker(self):
        self.app.pack_var.set(self._label_for("pt-BR"))
        self.app.only = None
        self.app._sync_corrupt_save()
        self.assertEqual("grid", self.app.corrupt_save_chk.winfo_manager())
        self.app.only = {"scene-1195"}
        self.app._sync_corrupt_save()
        self.assertEqual("", self.app.corrupt_save_chk.winfo_manager())
        self.app.only = {"option-anti-cheat", "scene-1195"}
        self.app._sync_corrupt_save()
        self.assertEqual("grid", self.app.corrupt_save_chk.winfo_manager())

    def test_the_build_carries_the_corrupt_save_choice(self):
        import tempfile
        from unittest import mock
        started = []
        with tempfile.TemporaryDirectory() as folder:
            self.app.output_var.set(folder)
            self.app.corrupt_save_var.set(False)
            image = Path(folder) / "disc.iso"
            with mock.patch.object(launcher.App, "_validated_usa",
                                   return_value=image), \
                    mock.patch.object(launcher, "workspace_summary",
                                      return_value=(True, "ready")), \
                    mock.patch.object(self.app, "set_busy"), \
                    mock.patch.object(self.app.runner, "start",
                                      side_effect=lambda *a, **k:
                                          started.append((a, k))):
                self.app._start_build()
        self.assertFalse(started[0][1]["corrupt_save"])

    def test_a_running_job_takes_every_control_away(self):
        self.assertTrue(self.app.locked)
        for widget, _idle in self.app.locked:
            self.assertNotEqual("disabled", str(widget.cget("state")))

        self.app.set_busy(True)
        for widget, _idle in self.app.locked:
            with self.subTest(widget=str(widget)):
                self.assertEqual("disabled", str(widget.cget("state")))

        self.app.set_busy(False)
        for widget, idle in self.app.locked:
            with self.subTest(widget=str(widget)):
                self.assertEqual(idle, str(widget.cget("state")))

    def test_the_language_dropdown_never_becomes_typable(self):
        """Re-enabling must restore readonly, not normal."""
        self.app.set_busy(True)
        self.app.set_busy(False)
        self.assertEqual("readonly",
                         str(self.app.language_combo.cget("state")))

    def test_the_controls_a_job_reads_are_all_locked(self):
        locked = {str(widget) for widget, _idle in self.app.locked}
        for name, widget in (("language", self.app.language_combo),
                             ("resources", self.app.only_btn),
                             ("build", self.app.build_btn),
                             ("verify", self.app.verify_chk),
                             ("build cache", self.app.seed_chk),
                             ("corrupt-save", self.app.corrupt_save_chk)):
            with self.subTest(control=name):
                self.assertIn(str(widget), locked)
        self.assertEqual(12, len(self.app.locked))

    def test_verification_is_off_until_asked_for(self):
        """The slow read-back pass is opt-in, so a build finishes sooner."""
        self.assertFalse(self.app.verify_var.get())

    def test_there_is_one_action_and_it_is_the_build(self):
        """Preparing is part of building, so it is not a button any more."""
        self.assertFalse(hasattr(self.app, "prepare_btn"))
        self.assertEqual([self.app.build_btn],
                         self.app.actions.winfo_children())

    def test_a_finished_build_offers_its_folder_without_a_dialog(self):
        from unittest import mock

        output = ROOT / "build" / "disc.pt-BR.iso"
        self.assertEqual("", self.app.folder_btn.winfo_manager())
        with mock.patch.object(launcher.messagebox, "askyesno") as asked:
            self.app._on_done("build", output, None)
        asked.assert_not_called()
        self.assertEqual("grid", self.app.folder_btn.winfo_manager())
        self.assertEqual(str(output), self.app.detail_var.get())
        with mock.patch("tools.ui.page.open_folder") as opened:
            self.app.folder_btn.invoke()
        opened.assert_called_once_with(output.parent)

        with mock.patch.object(self.app.runner, "start"):
            self.app.begin("build", None)
        self.assertEqual("", self.app.folder_btn.winfo_manager())

    def test_a_failed_build_opens_the_details(self):
        from unittest import mock

        with mock.patch.object(launcher.messagebox, "showerror") as shown:
            self.app._on_done("build", None, ValueError("no room"))
        shown.assert_called_once_with("Build failed", "no room")
        self.assertTrue(self.app.log_shown.get())
        self.assertEqual("BarError.TLabel",
                         str(self.app.status_label.cget("style")))
        self.app.status_var.set("Choose a disc")
        self.assertEqual("Bar.TLabel",
                         str(self.app.status_label.cget("style")))

    def test_the_workspace_line_survives_the_button(self):
        self.app._refresh_workspace()
        self.assertTrue(self.app.workspace_var.get())
        self.assertIn(str(self.app.workspace_label.cget("style")),
                      ("Ok.TLabel", "Warn.TLabel"))

    def test_a_real_percentage_ends_the_indeterminate_sweep(self):
        """An unread disc has no step count, so the bar sweeps until it does."""
        self.app.progress.configure(mode="indeterminate")
        self.app.progress.start(12)
        self.app._track_progress("copy:  40%")
        self.assertEqual("determinate", str(self.app.progress.cget("mode")))
        self.assertAlmostEqual(8, float(self.app.progress["value"]))

    def test_the_workspace_line_updates_as_soon_as_the_disc_is_read(self):
        from unittest import mock
        self.app.workspace_var.set("Workspace not prepared")
        self.app.workspace_ready = False
        with mock.patch.object(launcher, "workspace_summary",
                               return_value=(True, "Workspace ready · 9 rows")):
            self.app._track_progress("workspace: prepared")
        self.assertTrue(self.app.workspace_ready)
        self.assertEqual("Workspace ready · 9 rows",
                         self.app.workspace_var.get())
        self.assertEqual("Ok.TLabel",
                         str(self.app.workspace_label.cget("style")))

    def test_the_runtime_announces_that_it_prepared_one(self):
        """The window can only react to a line the build actually prints."""
        import inspect
        from tools.scripts import public_build
        source = inspect.getsource(public_build.build_iso)
        self.assertIn('"workspace: prepared"', source)


if __name__ == "__main__":
    unittest.main()


class DrainBoundTests(unittest.TestCase):
    RUNNERS = ("tools.translate_gui", "tools.cheat_patcher.gui",
               "tools.voice_patcher.gui")

    def _runner(self, module_name):
        import importlib
        module = importlib.import_module(module_name)
        return module.TaskRunner

    def test_every_runner_bounds_one_callback(self):
        for name in self.RUNNERS:
            with self.subTest(runner=name):
                self.assertGreater(self._runner(name).BATCH, 0)

    def test_a_callback_returns_while_more_is_still_arriving(self):
        """The old loop never reached this assertion; it never returned."""
        import queue as _queue
        for name in self.RUNNERS:
            with self.subTest(runner=name):
                runner_class = self._runner(name)
                runner = runner_class.__new__(runner_class)
                runner.events = _queue.Queue()
                runner.root = None
                seen = []
                runner.on_line = seen.append
                runner.on_done = lambda *a: None
                for index in range(runner_class.BATCH * 3):
                    runner.events.put(("line", "line %d\n" % index))
                drain = getattr(runner, "_drain", None)
                if drain is None:          # this one drains inside _poll
                    continue
                drain()
                self.assertLessEqual(len(seen), runner_class.BATCH)
                self.assertFalse(runner.events.empty(),
                                 "a bounded drain leaves the rest for next time")

    def test_the_unbounded_shape_is_gone(self):
        """`while True: get_nowait()` is the shape that cannot return."""
        import inspect
        for name in self.RUNNERS:
            with self.subTest(runner=name):
                source = inspect.getsource(self._runner(name))
                self.assertNotIn("while True:", source)
                self.assertIn("range(self.BATCH)", source)
