# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The windows in every language they are offered in."""

import ast
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import vp2_tools  # noqa: E402
from tools.cheat_patcher import catalog  # noqa: E402
from tools.ui import i18n  # noqa: E402
from tools.ui.languages import CATALOGS  # noqa: E402

WINDOWS = (ROOT / "vp2_tools.py", ROOT / "tools" / "translate_gui.py",
           *sorted((ROOT / "tools").glob("*_patcher/gui.py")),
           *sorted((ROOT / "tools" / "ui").glob("*.py")))
FIELD = re.compile(r"\{\w+\}")


def _strings(node):
    return [item.value for item in ast.walk(node)
            if isinstance(item, ast.Constant) and isinstance(item.value, str)]


def _parse(path):
    return ast.parse(path.read_text(encoding="utf-8"))


def _window_text():
    """Every literal the windows pass to ``tr`` or ``mark``."""
    found = set()
    for path in WINDOWS:
        for node in ast.walk(_parse(path)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("tr", "mark") and node.args
                    and isinstance(node.args[0], ast.Constant)):
                found.add(node.args[0].value)
    return found


class CatalogTests(unittest.TestCase):
    def test_every_language_but_english_has_a_catalog(self):
        self.assertEqual(set(i18n.LANGUAGES) - {i18n.DEFAULT}, set(CATALOGS))
        self.assertEqual(set(i18n.LANGUAGES), set(i18n.SEPARATORS))

    def test_the_windows_are_translated_and_nothing_else_is(self):
        wanted = _window_text()
        for language, texts in CATALOGS.items():
            with self.subTest(language=language):
                self.assertEqual([], sorted(wanted - set(texts.TEXT)))
                self.assertEqual([], sorted(set(texts.TEXT) - wanted))

    def test_a_translation_keeps_the_fields_of_its_english(self):
        for language, texts in CATALOGS.items():
            for table in (texts.TEXT, texts.MESSAGES):
                for english, translated in table.items():
                    with self.subTest(language=language, text=english):
                        self.assertTrue(translated.strip())
                        self.assertEqual(sorted(FIELD.findall(english)),
                                         sorted(FIELD.findall(translated)))

    def test_the_tools_still_say_what_is_matched(self):
        said = "\n".join(
            text for path in (ROOT / "vp2_tools.py",
                              *(ROOT / "tools").rglob("*.py"))
            if "languages" not in path.parts for text in _strings(_parse(path)))
        for language, texts in CATALOGS.items():
            for english in texts.MESSAGES:
                for piece in FIELD.split(english):
                    with self.subTest(language=language, text=english):
                        self.assertTrue(piece in said, piece)

    def test_every_cheat_is_translated(self):
        for language, texts in CATALOGS.items():
            with self.subTest(language=language):
                self.assertEqual(sorted(catalog.BY_NAME), sorted(texts.CHEATS))
                for name, (title, summary) in texts.CHEATS.items():
                    self.assertTrue(title.strip() and summary.strip())
                    self.assertEqual(
                        catalog.BY_NAME[name].title.startswith("(!)"),
                        title.startswith("(!)"), name)


class ChoiceTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.use, i18n.current())
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "state" / "settings.json"

    def test_the_system_language_is_the_default(self):
        for names, expected in (
                (["pt_BR"], "pt-BR"), (["pt_PT"], "pt-BR"),
                (["sv_SE.UTF-8"], "sv-SE"), (["sv-FI"], "sv-SE"),
                (["en_GB"], "en-US"), (["de_DE"], "en-US"),
                (["de_DE", "sv"], "sv-SE"), (["C"], "en-US"), ([""], "en-US"),
                ([], "en-US")):
            with self.subTest(names=names):
                self.assertEqual(expected, i18n.detect(names))

    def test_a_choice_is_remembered_over_the_system(self):
        with mock.patch.object(i18n, "system_languages",
                               return_value=["pt_BR"]):
            self.assertEqual("pt-BR", i18n.start(self.path))
            self.assertFalse(self.path.exists())
            i18n.choose("sv-SE", self.path)
            i18n.use("en-US")
            self.assertEqual("sv-SE", i18n.start(self.path))

    def test_a_damaged_setting_falls_back_to_the_system(self):
        self.path.parent.mkdir()
        with mock.patch.object(i18n, "system_languages",
                               return_value=["sv_SE"]):
            for text in ("{", "[]", '{"language": "xx"}',
                         '{"language": ["pt-BR"]}'):
                with self.subTest(text=text):
                    self.path.write_text(text, encoding="utf-8")
                    self.assertEqual("sv-SE", i18n.start(self.path))

    def test_messages_from_the_tools_are_translated(self):
        i18n.use("pt-BR")
        self.assertEqual("baixando 5 de 20 MB",
                         i18n.message("downloading 5 of 20 MB"))
        self.assertIn("não há espaço livre", i18n.message(
            "not used (there is not enough free disk space); the build "
            "computes everything itself"))
        self.assertEqual("resource 5 exploded",
                         i18n.message("resource 5 exploded"))
        self.assertEqual("1.234,5", i18n.number(1234.5, 1))
        i18n.use("en-US")
        self.assertEqual("downloading 5 of 20 MB",
                         i18n.message("downloading 5 of 20 MB"))


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.use, i18n.current())
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.settings = Path(folder.name) / "settings.json"
        patched = mock.patch.object(i18n, "SETTINGS", self.settings)
        patched.start()
        self.addCleanup(patched.stop)
        try:
            self.root = vp2_tools.Tk()
        except Exception as exc:  # pragma: no cover - headless
            self.skipTest(f"no display: {exc!r}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.errors = []
        self.root.report_callback_exception = (
            lambda *info: self.errors.append(info))
        self.app = vp2_tools.App(self.root)

    def test_the_dropdown_changes_the_window_and_is_remembered(self):
        box = self.app.language_box
        self.assertEqual("English", box.get())
        below = self.app.links["GitHub"].button
        self.assertGreater(int(box.grid_info()["row"]),
                           int(below.grid_info()["row"]))
        box.current(1)
        box.event_generate("<<ComboboxSelected>>")
        self.root.update()
        self.assertEqual("pt-BR", i18n.current())
        self.assertEqual("Português", self.app.language_box.get())
        self.assertIn("Vozes",
                      self.app.nav_buttons["voices"].button.cget("text"))
        self.assertEqual([], self.errors)
        i18n.use("en-US")
        self.assertEqual("pt-BR", i18n.start())

    def test_what_was_entered_survives_the_change(self):
        for key in ("translate", "voices", "cheats", "glyphs"):
            self.app.show(key)
        self.app.apps["translate"].usa_var.set("disc.iso")
        self.app.apps["translate"].only = {"scene-1"}
        self.app.apps["cheats"].cheat_vars["angel-slayer"].set(True)
        self.app.apps["voices"].movie_sync_vars[11].set("0.5000")
        self.app.apps["voices"].notebook.select(2)
        self.app.apps["glyphs"].last_output = ROOT
        for language in ("sv-SE", "pt-BR", "en-US"):
            self.app.set_language(language)
            self.assertEqual("glyphs", self.app.current)
        for key in ("translate", "voices", "cheats"):
            self.app.show(key)
        self.root.update()
        self.assertEqual("disc.iso", self.app.apps["translate"].usa_var.get())
        self.assertEqual({"scene-1"}, self.app.apps["translate"].only)
        self.assertIn("angel-slayer",
                      self.app.apps["cheats"].selected_cheats())
        self.assertEqual("0.5000",
                         self.app.apps["voices"].movie_sync_vars[11].get())
        self.assertEqual(2, self.app.apps["voices"]._open_tab())
        self.assertEqual("grid",
                         self.app.apps["glyphs"].folder_btn.winfo_manager())
        self.assertEqual([], self.errors)

    def test_the_old_window_leaves_nothing_behind(self):
        self.app.show("cheats")
        before = self.root.bind("<MouseWheel>").count("if")
        for language in ("sv-SE", "pt-BR", "en-US"):
            self.app.set_language(language)
        self.assertEqual(before, self.root.bind("<MouseWheel>").count("if"))
        self.app.links["GitHub"].button.event_generate(
            "<MouseWheel>", delta=-120)
        self.root.update()
        self.assertEqual([], self.errors)

    def test_a_running_job_locks_the_language(self):
        self.app.show("cheats")
        self.app.apps["cheats"].set_busy(True)
        self.assertEqual("disabled", str(self.app.language_box.cget("state")))
        self.app.set_language("sv-SE")
        self.assertEqual("en-US", i18n.current())
        self.app.apps["cheats"].set_busy(False)
        self.assertEqual("readonly", str(self.app.language_box.cget("state")))


if __name__ == "__main__":
    unittest.main()
