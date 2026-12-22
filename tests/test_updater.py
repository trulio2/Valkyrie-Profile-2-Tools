# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""The updater: finding, downloading, checking and installing a release."""

import hashlib
import http.server
import io
import json
import os
import queue
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import app_meta, update_check, updater  # noqa: E402

DOWNLOADS = app_meta.PROJECT_URL + "/releases/download/v9.9.9/"


def _release(**changes):
    values = dict(tag="v9.9.9", version="9.9.9", html_url="https://example",
                  parts=(9, 9, 9), asset_name="pkg.zip",
                  asset_url=DOWNLOADS + "pkg.zip", asset_size=0,
                  sums_url=DOWNLOADS + "SHA256SUMS")
    values.update(changes)
    return update_check.ReleaseInfo(**values)


def _answer(tag="v9.9.9", names=None, base=DOWNLOADS, **extra):
    names = names or [update_check.platform_package("9.9.9"), "SHA256SUMS"]
    return dict(tag_name=tag, html_url="https://example/r", assets=[
        dict(name=name, browser_download_url=base + name, size=123)
        for name in names], **extra)


def _zip(path, files):
    with zipfile.ZipFile(path, "w") as package:
        for name, data in files.items():
            package.writestr(name, data)
    return path


class Folder(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)


class ReleaseAnswerTests(unittest.TestCase):
    def test_the_package_for_this_system_and_its_checksums_are_found(self):
        for platform, name in (
                ("win32", "ValkyrieProfile2-Tools-9.9.9-windows-x64.zip"),
                ("linux", "ValkyrieProfile2-Tools-9.9.9-linux-x64.tar.gz")):
            with self.subTest(platform=platform):
                release = update_check.release_from(
                    _answer(names=[name, "SHA256SUMS", "other.zip"]),
                    platform)
                self.assertEqual(name, release.asset_name)
                self.assertEqual(DOWNLOADS + name, release.asset_url)
                self.assertEqual(123, release.asset_size)
                self.assertEqual(DOWNLOADS + "SHA256SUMS", release.sums_url)

    def test_a_download_from_anywhere_else_is_ignored(self):
        release = update_check.release_from(
            _answer(base="https://evil.example/"), "win32")
        self.assertEqual("", release.asset_url)
        self.assertEqual("", release.sums_url)
        self.assertEqual((9, 9, 9), release.parts)

    def test_drafts_prereleases_and_unknown_systems(self):
        self.assertIsNone(update_check.release_from(_answer(prerelease=True)))
        self.assertIsNone(update_check.release_from(_answer(draft=True)))
        release = update_check.release_from(_answer(), "darwin")
        self.assertEqual("", release.asset_url)

    def _check(self, payload, current=(1, 0, 0)):
        response = mock.MagicMock(status=200)
        response.read.return_value = payload
        with mock.patch.object(update_check, "current_version_tuple",
                               return_value=current), \
                mock.patch.object(update_check.urllib.request,
                                  "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value = response
            return update_check.check_latest()

    def test_the_check_tells_new_from_current_from_failed(self):
        body = json.dumps(_answer()).encode()
        self.assertEqual(update_check.AVAILABLE, self._check(body).state)
        self.assertEqual(update_check.CURRENT,
                         self._check(body, (9, 9, 9)).state)
        self.assertEqual(update_check.FAILED, self._check(b"{").state)
        too_big = b" " * (update_check.RESPONSE_LIMIT + 1)
        self.assertEqual(update_check.FAILED, self._check(too_big).state)

    def test_a_test_server_is_trusted_only_through_the_override(self):
        local = "http://127.0.0.1:9/pkg.zip"
        self.assertFalse(update_check.trusted_download(local))
        with mock.patch.dict(os.environ, {
                update_check.API_OVERRIDE: "http://127.0.0.1:9/latest"}):
            self.assertTrue(update_check.trusted_download(local))
            self.assertFalse(update_check.trusted_download(DOWNLOADS + "x"))


class ChecksumTests(unittest.TestCase):
    def test_the_named_package_is_read_in_either_form(self):
        digest = "ab" * 32
        for line in (f"{digest}  pkg.zip", f"{digest} *pkg.zip"):
            self.assertEqual(digest, updater.parse_sums(
                "00" * 32 + "  other.zip\n" + line + "\n", "pkg.zip"))

    def test_a_missing_or_malformed_entry_stops_the_update(self):
        for text in ("", "xyz  pkg.zip", "ab" * 32 + "  pkg.zip.old"):
            with self.assertRaises(updater.UpdateError):
                updater.parse_sums(text, "pkg.zip")


class UnpackTests(Folder):
    def _unpack(self, archive):
        return updater.unpack(archive, self.folder / "out",
                              lambda *_: None, None)

    def test_a_windows_bundle_unpacks_to_its_one_folder(self):
        archive = _zip(self.folder / "pkg.zip", {
            "App/ValkyrieProfile2-Tools.exe": b"exe",
            "App/_internal/base.dll": b"dll"})
        bundle = self._unpack(archive)
        self.assertEqual("App", bundle.name)
        self.assertEqual(bundle / "ValkyrieProfile2-Tools.exe",
                         updater.bundle_executable(bundle))

    def test_unsafe_names_links_and_extra_folders_are_refused(self):
        cases = {
            "parent": {"../evil.exe": b"x"},
            "absolute": {"/evil.exe": b"x"},
            "drive": {"C:/evil.exe": b"x"},
            "two apps": {"A/x": b"1", "B/y": b"2"},
        }
        for label, files in cases.items():
            with self.subTest(label):
                shutil.rmtree(self.folder / "out", ignore_errors=True)
                with self.assertRaises(updater.UpdateError):
                    self._unpack(_zip(self.folder / f"{label}.zip", files))
        link = zipfile.ZipInfo("App/link")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(self.folder / "link.zip", "w") as package:
            package.writestr(link, "target")
        shutil.rmtree(self.folder / "out", ignore_errors=True)
        with self.assertRaises(updater.UpdateError):
            self._unpack(self.folder / "link.zip")

    def test_a_linux_package_keeps_its_program_runnable(self):
        archive = self.folder / "pkg.tar.gz"
        with tarfile.open(archive, "w:gz") as package:
            info = tarfile.TarInfo("ValkyrieProfile2-Tools-9.9.9-linux-x64")
            info.size, info.mode = 3, 0o755
            package.addfile(info, io.BytesIO(b"elf"))
        program = self._unpack(archive)
        self.assertEqual(b"elf", program.read_bytes())
        self.assertEqual(program, updater.bundle_executable(program))
        if os.name == "posix":
            self.assertTrue(os.access(program, os.X_OK))

    def test_a_link_inside_a_tar_is_refused(self):
        archive = self.folder / "link.tar"
        with tarfile.open(archive, "w") as package:
            info = tarfile.TarInfo("app")
            info.type, info.linkname = tarfile.SYMTYPE, "/etc/passwd"
            package.addfile(info)
        with self.assertRaises(updater.UpdateError):
            self._unpack(archive)

    def test_a_bundle_without_its_runtime_is_refused(self):
        bundle = self.folder / "App"
        bundle.mkdir()
        (bundle / "ValkyrieProfile2-Tools.exe").write_bytes(b"exe")
        with self.assertRaises(updater.UpdateError):
            updater.bundle_executable(bundle)


class _Server:
    """A local release server; the override makes the updater trust it."""

    def __init__(self, files):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = files.get(self.path.lstrip("/"))
                if body is None:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_args):
                pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.base = "http://127.0.0.1:%d/" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class PrepareTests(Folder):
    def setUp(self):
        super().setUp()
        self.app = self.folder / "Tools"
        self.app.mkdir()
        self.program = self.app / "ValkyrieProfile2-Tools.exe"
        self.program.write_bytes(b"old")
        self.package = _zip(self.folder / "pkg.zip", {
            "New/ValkyrieProfile2-Tools.exe": b"new",
            "New/_internal/base.dll": b"dll"}).read_bytes()

    def _serve(self, sums):
        server = _Server({"pkg.zip": self.package, "SHA256SUMS": sums})
        self.addCleanup(server.close)
        patcher = mock.patch.dict(os.environ, {
            update_check.API_OVERRIDE: server.base + "latest"})
        patcher.start()
        self.addCleanup(patcher.stop)
        return _release(asset_url=server.base + "pkg.zip",
                        sums_url=server.base + "SHA256SUMS",
                        asset_size=len(self.package))

    def _sums(self, data=None):
        digest = hashlib.sha256(data or self.package).hexdigest()
        return f"{digest}  pkg.zip\n".encode()

    def test_a_verified_package_is_staged_and_started_once(self):
        release = self._serve(self._sums())
        phases = []
        with mock.patch.object(updater, "trial_start") as trial:
            staged = updater.prepare(
                release, lambda d, t, phase: phases.append(phase),
                target=self.program)
        trial.assert_called_once_with(staged.executable, "9.9.9")
        self.assertEqual(self.app / ".vp2-update-9.9.9", staged.folder)
        self.assertEqual(b"new", staged.executable.read_bytes())
        self.assertFalse((staged.folder / "pkg.zip").exists())
        self.assertEqual(b"old", self.program.read_bytes())
        self.assertIn("Downloading", phases)
        self.assertIn("Unpacking", phases)

    def test_a_package_that_does_not_match_leaves_nothing_behind(self):
        release = self._serve(self._sums(b"something else"))
        with mock.patch.object(updater, "trial_start") as trial, \
                self.assertRaisesRegex(updater.UpdateError, "checksum"):
            updater.prepare(release, lambda *_: None, target=self.program)
        trial.assert_not_called()
        self.assertEqual(["ValkyrieProfile2-Tools.exe"],
                         [p.name for p in self.app.iterdir()])

    def test_a_failed_trial_start_leaves_nothing_behind(self):
        release = self._serve(self._sums())
        with mock.patch.object(updater, "trial_start",
                               side_effect=updater.UpdateError("no")), \
                self.assertRaises(updater.UpdateError):
            updater.prepare(release, lambda *_: None, target=self.program)
        self.assertEqual(1, len(list(self.app.iterdir())))

    def test_cancelling_stops_the_download(self):
        release = self._serve(self._sums())
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(updater.Cancelled):
            updater.prepare(release, lambda *_: None, cancel,
                            target=self.program)
        self.assertEqual(1, len(list(self.app.iterdir())))

    def test_only_this_projects_downloads_are_fetched(self):
        with self.assertRaises(updater.UpdateError):
            updater.prepare(_release(sums_url="https://evil.example/SUMS"),
                            lambda *_: None, target=self.program)


class SwapTests(Folder):
    def setUp(self):
        super().setUp()
        self.app = self.folder / "Tools"
        (self.app / "_internal").mkdir(parents=True)
        (self.app / "_internal" / "old.dll").write_bytes(b"old dll")
        (self.app / "ValkyrieProfile2-Tools.exe").write_bytes(b"old exe")
        (self.app / "My build.pt-BR.iso").write_bytes(b"iso")
        self.bundle = self.folder / "staged" / "New"
        (self.bundle / "_internal").mkdir(parents=True)
        (self.bundle / "_internal" / "new.dll").write_bytes(b"new dll")
        (self.bundle / "ValkyrieProfile2-Tools.exe").write_bytes(b"new exe")
        self.pairs = updater.pairs_for(
            self.bundle, self.app / "ValkyrieProfile2-Tools.exe")

    def _names(self, folder):
        return sorted(p.relative_to(folder).as_posix()
                      for p in folder.rglob("*"))

    def test_the_application_is_replaced_and_everything_else_kept(self):
        updater.swap(self.pairs)
        updater.clean_leftovers(self.app)
        self.assertEqual(
            ["My build.pt-BR.iso", "ValkyrieProfile2-Tools.exe",
             "_internal", "_internal/new.dll"], self._names(self.app))
        self.assertEqual(b"new exe",
                         (self.app / "ValkyrieProfile2-Tools.exe").read_bytes())
        self.assertEqual(b"iso", (self.app / "My build.pt-BR.iso").read_bytes())

    def test_a_failure_part_way_puts_the_old_version_back(self):
        before = {name: (self.app / name).read_bytes()
                  for name in self._names(self.app)
                  if (self.app / name).is_file()}
        real_replace, calls = os.replace, []

        def flaky(source, target):
            calls.append(source)
            if len(calls) == 3:
                raise OSError("disk full")
            return real_replace(source, target)

        with mock.patch.object(updater.os, "replace", side_effect=flaky), \
                self.assertRaises(OSError):
            updater.swap(self.pairs)
        self.assertEqual(
            before, {name: (self.app / name).read_bytes()
                     for name in self._names(self.app)
                     if (self.app / name).is_file()})

    def test_a_running_file_on_linux_is_replaced_in_place(self):
        program = self.app / "ValkyrieProfile2-Tools-1.0-linux-x64"
        program.write_bytes(b"old")
        new = self.folder / "ValkyrieProfile2-Tools-9.9.9-linux-x64"
        new.write_bytes(b"new")
        self.assertEqual([(new, program)], updater.pairs_for(new, program))
        updater.swap(updater.pairs_for(new, program))
        self.assertEqual(b"new", program.read_bytes())


class ApplyTests(Folder):
    def _plan(self, pairs, pid):
        program = self.folder / "ValkyrieProfile2-Tools.exe"
        program.write_bytes(b"old")
        plan = self.folder / "plan.json"
        plan.write_text(json.dumps({
            "pid": pid, "version": "9.9.9", "restart": str(program),
            "result": str(self.folder / updater.RESULT_FILE),
            "pairs": [[str(a), str(b)] for a, b in pairs]}), encoding="utf-8")
        return plan, program

    def _finished_pid(self):
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        child.wait()
        return child.pid

    def test_it_installs_reports_once_and_restarts(self):
        new = self.folder / "new.exe"
        new.write_bytes(b"new")
        plan, program = self._plan([], self._finished_pid())
        plan_data = json.loads(plan.read_text())
        plan_data["pairs"] = [[str(new), str(program)]]
        plan.write_text(json.dumps(plan_data))
        with mock.patch.object(updater, "_start_detached") as start:
            self.assertEqual(0, updater.apply(plan))
        start.assert_called_once_with([program], program.parent)
        self.assertEqual(b"new", program.read_bytes())
        self.assertEqual({"version": "9.9.9", "ok": True},
                         updater.take_result(self.folder))
        self.assertIsNone(updater.take_result(self.folder))

    def test_a_failed_install_still_restarts_the_old_version(self):
        plan, program = self._plan(
            [(self.folder / "missing", self.folder / "x")],
            self._finished_pid())
        with mock.patch.object(updater, "_start_detached") as start:
            self.assertEqual(1, updater.apply(plan))
        start.assert_called_once_with([program], program.parent)
        result = updater.take_result(self.folder)
        self.assertFalse(result["ok"])
        self.assertTrue(result["error"])
        self.assertEqual(b"old", program.read_bytes())

    def test_waiting_ends_when_the_old_version_exits(self):
        self.assertTrue(updater.wait_for_exit(self._finished_pid(), 5))
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"])
        self.addCleanup(child.kill)
        started = time.monotonic()
        self.assertFalse(updater.wait_for_exit(child.pid, 0.3))
        self.assertLess(time.monotonic() - started, 5)

    def test_leftovers_go_and_other_files_stay(self):
        for name in ("_internal.vp2-old", ".vp2-update-9.9.9"):
            (self.folder / name).mkdir()
            (self.folder / name / "f").write_bytes(b"x")
        (self.folder / "ValkyrieProfile2-Tools.exe.vp2-old").write_bytes(b"x")
        (self.folder / "game.iso").write_bytes(b"x")
        (self.folder / ".vp2-update-notes.txt").write_bytes(b"x")
        updater.clean_leftovers(self.folder)
        self.assertEqual(
            [".vp2-update-notes.txt", "game.iso"],
            sorted(p.name for p in self.folder.iterdir()))


class HandOverTests(Folder):
    def test_the_staged_copy_is_started_with_a_plan(self):
        bundle = self.folder / "stage" / "files" / "New"
        bundle.mkdir(parents=True)
        (bundle / "ValkyrieProfile2-Tools.exe").write_bytes(b"new")
        staged = updater.Staged(self.folder / "stage", bundle,
                                bundle / "ValkyrieProfile2-Tools.exe", "9.9.9")
        program = self.folder / "ValkyrieProfile2-Tools.exe"
        with mock.patch.object(updater.subprocess, "Popen") as popen:
            updater.hand_over(staged, program, pid=4321)
        command = popen.call_args.args[0]
        self.assertEqual([str(staged.executable), "_apply-update"],
                         command[:2])
        self.assertEqual("1", popen.call_args.kwargs["env"][
            "PYINSTALLER_RESET_ENVIRONMENT"])
        plan = json.loads(Path(command[2]).read_text(encoding="utf-8"))
        self.assertEqual(4321, plan["pid"])
        self.assertEqual(str(program), plan["restart"])
        self.assertEqual([[str(bundle / "ValkyrieProfile2-Tools.exe"),
                           str(program)]], plan["pairs"])

    def test_why_a_release_cannot_install_itself(self):
        program = self.folder / "ValkyrieProfile2-Tools.exe"
        self.assertIn("source", updater.unavailable_reason(
            _release(), frozen=False))
        self.assertIn("package", updater.unavailable_reason(
            _release(asset_url=""), frozen=True, target=program))
        self.assertIn("checked", updater.unavailable_reason(
            _release(sums_url=""), frozen=True, target=program))
        self.assertIsNone(updater.unavailable_reason(
            _release(), frozen=True, target=program))
        with mock.patch.object(updater, "_writable", return_value=False):
            self.assertIn("written", updater.unavailable_reason(
                _release(), frozen=True, target=program))


class CommandTests(unittest.TestCase):
    def test_the_version_and_the_install_command(self):
        result = subprocess.run(
            [sys.executable, "vp2_tools.py", "--version"], cwd=ROOT,
            capture_output=True, text=True, timeout=60)
        self.assertEqual(app_meta.VERSION, result.stdout.strip())
        import vp2_tools

        with mock.patch("tools.updater.apply", return_value=7) as apply:
            self.assertEqual(7, vp2_tools.main(["_apply-update", "plan.json"]))
        apply.assert_called_once_with("plan.json")


class WindowTests(unittest.TestCase):
    def setUp(self):
        import vp2_tools

        if vp2_tools.TK_IMPORT_ERROR is not None:
            self.skipTest("no Tk")
        try:
            self.root = vp2_tools.Tk()
        except Exception as exc:
            self.skipTest(f"no display: {exc!r}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.app = vp2_tools.App(self.root)

    def _answer(self, result, manual=True):
        self.app._update_queue = queue.Queue()
        self.app._update_polls = 0
        self.app._update_manual = manual
        self.app._update_queue.put(result)
        self.app._poll_update()

    def _status(self):
        home = self.app.home
        return home.canvas.itemcget(home.update_item, "text")

    def test_the_home_button_reports_every_answer(self):
        check = update_check
        self._answer(check.CheckResult(check.FAILED))
        self.assertIn("Could not reach", self._status())
        self._answer(check.CheckResult(check.CURRENT, _release()))
        self.assertIn("latest version", self._status())
        self.assertIsNone(self.app.update_dialog)
        with mock.patch("vp2_tools.threading.Thread"), \
                mock.patch.object(self.root, "after"):
            self.app.home.update_btn.invoke()
        self.assertEqual("Checking…", self._status())
        self.assertTrue(self.app.home.update_btn.instate(["disabled"]))

    def test_a_new_release_opens_the_window_once_and_waits_for_a_job(self):
        check = update_check
        self.app.busy_tools.add("cheats")
        self._answer(check.CheckResult(check.AVAILABLE, _release()), False)
        self.assertIsNone(self.app.update_dialog)
        self.assertIn("9.9.9", self.app.update_link.cget("text"))
        self.app._tool_busy_changed("cheats", False)
        self.root.update()
        time.sleep(0.6)
        self.root.update()
        self.assertIsNotNone(self.app.update_dialog)
        self.app.update_dialog.later()
        self.assertIsNone(self.app.update_dialog)
        self._answer(check.CheckResult(check.AVAILABLE, _release()), False)
        self.assertIsNone(self.app.update_dialog)
        self.app.update_link.invoke()
        self.assertIsNotNone(self.app.update_dialog)
        self.app.update_dialog.later()

    def _dialog(self, outcome):
        with mock.patch("tools.updater.unavailable_reason",
                        return_value=None), \
                mock.patch("tools.updater.prepare", side_effect=outcome):
            self.app.offer_update(_release(asset_size=48 << 20))
            dialog = self.app.update_dialog
            dialog.main_btn.invoke()
            self.assertEqual("Cancel", dialog.later_btn.cget("text"))
            dialog.thread.join(5)
            end = time.monotonic() + 3
            while time.monotonic() < end and dialog.events.qsize():
                self.root.update()
                time.sleep(0.02)
            dialog._poll()
        return dialog

    def test_an_installed_update_hands_over_and_closes(self):
        staged = object()
        with mock.patch.object(self.app, "_install_update") as install:
            dialog = self._dialog(lambda *a, **k: staged)
            self.assertEqual("Restarting…", dialog.status_var.get())
            end = time.monotonic() + 2
            while time.monotonic() < end and not install.called:
                self.root.update()
                time.sleep(0.02)
        install.assert_called_once_with(staged)
        with mock.patch("tools.updater.hand_over") as hand_over, \
                mock.patch.object(self.root, "destroy") as destroy:
            self.app._install_update(staged)
        hand_over.assert_called_once_with(staged)
        destroy.assert_called_once_with()
        dialog.close()

    def test_a_failed_update_says_why_and_offers_the_page(self):
        def fail(*_args, **_kwargs):
            raise updater.UpdateError("The download does not match.")

        dialog = self._dialog(fail)
        self.assertIn("does not match", dialog.status_var.get())
        self.assertIn("unchanged", dialog.status_var.get())
        self.assertEqual("Close", dialog.later_btn.cget("text"))
        self.assertEqual("Open release page", dialog.main_btn.cget("text"))
        dialog.later()
        self.assertIsNone(self.app.update_dialog)

    def test_cancelling_closes_the_window(self):
        def wait(_release, _progress, cancel):
            cancel.wait(5)
            raise updater.Cancelled("stop")

        with mock.patch("tools.updater.unavailable_reason",
                        return_value=None), \
                mock.patch("tools.updater.prepare", side_effect=wait):
            self.app.offer_update(_release())
            dialog = self.app.update_dialog
            dialog.main_btn.invoke()
            dialog.later()
            self.assertEqual("Cancelling…", dialog.status_var.get())
            dialog.thread.join(5)
            dialog._poll()
        self.assertIsNone(self.app.update_dialog)

    def test_a_finished_update_is_reported_on_the_next_start(self):
        with mock.patch("tools.updater.take_result",
                        return_value={"ok": True, "version": "0.0.1"}), \
                mock.patch("tools.updater.clean_leftovers"):
            self.app._after_update()
        self.assertIn("updated", self.app.version_label.cget("text"))
        with mock.patch("tools.updater.take_result", return_value={
                "ok": False, "version": "9.9.9", "error": "locked"}), \
                mock.patch("tools.updater.clean_leftovers"), \
                mock.patch("vp2_tools.messagebox.showwarning") as warn:
            self.app._after_update()
        self.assertIn("locked", warn.call_args.args[1])


if __name__ == "__main__":
    unittest.main()
