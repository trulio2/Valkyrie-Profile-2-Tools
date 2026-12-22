# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""Build caches: checked seeds, downloading one, and making release files."""

import argparse
import hashlib
import http.server
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import build_seed, release_assets, update_check  # noqa: E402
from tools.app_meta import VERSION  # noqa: E402
from tools.cheat_patcher import slz12, slz3  # noqa: E402
from tools.scripts import paths, slz, slz_cache, slz_compress  # noqa: E402

PACK_DIGEST = release_assets.pack_digest
PLAIN = (b"Valkyrie Profile 2 " * 40) + bytes(range(256)) * 3


class Folder(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="vp2-seed-test-"))
        self.addCleanup(shutil.rmtree, self.folder, True)


class CheckedSeedTests(Folder):
    def test_a_checked_seed_is_used_only_when_it_passes(self):
        store, seed = self.folder / "store", self.folder / "seed"
        key = slz_cache.name("t", b"x", 1)
        slz_cache.write(seed, key, b"from-seed")
        made = slz_cache.cached(store, key, lambda: b"fresh",
                                checked=(seed,), accept=lambda blob: True)
        self.assertEqual(b"from-seed", made)
        self.assertIsNone(slz_cache.read(store, key))
        other = slz_cache.name("t", b"y", 1)
        slz_cache.write(seed, other, b"wrong")
        made = slz_cache.cached(store, other, lambda: b"fresh",
                                checked=(seed,), accept=lambda blob: False)
        self.assertEqual(b"fresh", made)
        self.assertEqual(b"fresh", slz_cache.read(store, other))

    def test_the_local_store_wins_over_a_downloaded_seed(self):
        store, seed = self.folder / "store", self.folder / "seed"
        key = slz_cache.name("t", b"x", 1)
        slz_cache.write(store, key, b"local")
        slz_cache.write(seed, key, b"seed")
        self.assertEqual(b"local", slz_cache.cached(
            store, key, lambda: b"fresh", checked=(seed,),
            accept=lambda blob: True))

    def test_recording_keeps_what_was_handed_out(self):
        store, record = self.folder / "store", self.folder / "record"
        with mock.patch.dict(os.environ,
                             {slz_cache.RECORD_SETTING: str(record)}):
            slz_cache.cached(store, "a" * 64, lambda: b"one", kind="slz")
            slz_cache.cached(store, "a" * 64, lambda: b"again", kind="slz")
            slz_cache.cached(store, "b" * 64, lambda: b"two")
        slz_cache.cached(store, "c" * 64, lambda: b"three", kind="slz")
        self.assertEqual(b"one", slz_cache.read(record / "slz", "a" * 64))
        self.assertEqual([("slz/aa/" + "a" * 64 + ".slz")],
                         [name for name, _ in build_seed.recorded(record)])

    def test_reproduces_needs_the_exact_stream(self):
        blob = slz_compress._compress_uncached(PLAIN, mode=1)
        self.assertTrue(slz_cache.reproduces(blob, PLAIN, 1))
        self.assertFalse(slz_cache.reproduces(blob, PLAIN, 2))
        self.assertFalse(slz_cache.reproduces(blob, PLAIN + b"!", 1))
        self.assertFalse(slz_cache.reproduces(blob, PLAIN, 1, next_offset=4))
        self.assertFalse(slz_cache.reproduces(blob[:-1], PLAIN, 1))
        self.assertFalse(slz_cache.reproduces(b"junk", PLAIN, 1))
        broken = bytearray(blob)
        broken[20] ^= 0xFF
        self.assertFalse(slz_cache.reproduces(bytes(broken), PLAIN, 1))

    def test_seed_folders_skip_unfinished_downloads(self):
        for name in ("pt-BR", ".pt-BR.new", "en-US"):
            (self.folder / name / "slz").mkdir(parents=True)
        (self.folder / "en-US" / "overlay").mkdir()
        with mock.patch.dict(os.environ,
                             {slz_cache.SEED_SETTING: str(self.folder)}):
            self.assertEqual(
                (str(self.folder / "en-US" / "slz"),
                 str(self.folder / "pt-BR" / "slz")),
                slz_cache.seed_folders("slz"))
            self.assertEqual((str(self.folder / "en-US" / "overlay"),),
                             slz_cache.seed_folders("overlay"))
        with mock.patch.dict(os.environ, {slz_cache.SEED_SETTING: "0"}):
            self.assertEqual((), slz_cache.seed_folders("slz"))


class CompressorSeedTests(Folder):
    """Each compressor takes a seeded result instead of computing it."""

    def _environment(self):
        seeds = self.folder / "seeds"
        patcher = mock.patch.dict(os.environ, {
            slz_cache.SEED_SETTING: str(seeds),
            "VP2_SLZ_CACHE": str(self.folder / "slz"),
            "VP2_OVERLAY_CACHE": str(self.folder / "overlay")})
        patcher.start()
        self.addCleanup(patcher.stop)
        return seeds / "pt-BR"

    def _check(self, compress, module, kind, key, good):
        seed = self._environment()
        slz_cache.write(seed / kind, key, good)
        with mock.patch.object(module, "_compress_uncached") as fresh:
            self.assertEqual(good, compress())
        fresh.assert_not_called()
        shutil.rmtree(self.folder / kind, ignore_errors=True)
        slz_cache.write(seed / kind, key, good[:-2] + b"\0\0")
        with mock.patch.object(module, "_compress_uncached",
                               return_value=b"made") as fresh:
            self.assertEqual(b"made", compress())
        fresh.assert_called_once()

    def test_the_record_compressor(self):
        good = slz_compress._compress_uncached(PLAIN, mode=2)
        key = slz_compress._cache_key(PLAIN, 2, True, None)
        self._check(lambda: slz_compress.compress(PLAIN, mode=2),
                    slz_compress, "slz", key, good)

    def test_the_mode_3_overlay_compressor(self):
        good = slz3._compress_uncached(PLAIN, 0x40, slz3.MAX_CHAIN)
        key = slz_cache.name(slz3._CACHE_NAMESPACE, PLAIN, 0x40,
                             slz3.MAX_CHAIN)
        self.assertEqual(PLAIN, slz.decompress(good))
        self._check(lambda: slz3.compress(PLAIN, 0x40), slz3, "overlay", key,
                    good)

    def test_the_mode_1_overlay_compressor(self):
        good = slz12._compress_uncached(PLAIN, 1, 0)
        key = slz_cache.name(slz12._CACHE_NAMESPACE, PLAIN, 1, 0)
        self._check(lambda: slz12.compress(PLAIN, 1), slz12, "overlay", key,
                    good)

    def test_a_recorded_build_makes_a_seed_that_serves_the_next_one(self):
        seed = self._environment()
        record = self.folder / "record"
        with mock.patch.dict(os.environ,
                             {slz_cache.RECORD_SETTING: str(record)}):
            first = slz_compress.compress(PLAIN, mode=1)
            overlay = slz3.compress(PLAIN, 8)
        archive = self.folder / "seed.zip"
        build_seed.write_seed(record, archive, "pt-BR", "1.0")
        with zipfile.ZipFile(archive) as package:
            names = package.namelist()
            self.assertEqual(build_seed.MANIFEST, names[0])
            self.assertEqual(["overlay", "slz"],
                             sorted(name.split("/")[0] for name in names[1:]))
            package.extractall(seed)
        shutil.rmtree(self.folder / "slz")
        shutil.rmtree(self.folder / "overlay")
        with mock.patch.object(slz_compress, "_compress_uncached") as one, \
                mock.patch.object(slz3, "_compress_uncached") as three:
            self.assertEqual(first, slz_compress.compress(PLAIN, mode=1))
            self.assertEqual(overlay, slz3.compress(PLAIN, 8))
        one.assert_not_called()
        three.assert_not_called()


class _Server:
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

        self.files = files
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.base = "http://127.0.0.1:%d/" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class FetchTests(Folder):
    LOCALE = "pt-BR"

    def setUp(self):
        super().setUp()
        self.root = self.folder / "build-cache"
        blob = slz_compress._compress_uncached(PLAIN, mode=1)
        self.record = self.folder / "record"
        slz_cache.write(self.record / "slz", "ab" + "0" * 62, blob)
        slz_cache.write(self.record / "overlay", "cd" + "1" * 62, blob)

    def _publish(self, archive_bytes=None, sums=None, version=VERSION,
                 names=None, newer=()):
        if archive_bytes is None:
            archive = self.folder / "made.zip"
            build_seed.write_seed(self.record, archive, self.LOCALE, version)
            archive_bytes = archive.read_bytes()
        name = build_seed.asset_name(self.LOCALE)
        if sums is None:
            sums = f"{hashlib.sha256(archive_bytes).hexdigest()}  {name}\n"
        files = {name: archive_bytes, build_seed.SUMS: sums.encode()}
        server = _Server(files)
        self.addCleanup(server.close)
        tag = update_check.release_tag()
        names = names if names is not None else list(files)
        files["recent"] = json.dumps([{"tag_name": tag, "assets": [
            {"name": item, "size": len(files[item]),
             "browser_download_url": server.base + item}
            for item in names]}, *newer]).encode()
        patcher = mock.patch.dict(os.environ, {
            update_check.API_OVERRIDE: server.base + "latest"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def _fetch(self):
        lines = []
        marker = build_seed.fetch(self.LOCALE, lines.append, root=self.root)
        return marker, lines

    def _left(self):
        return sorted(p.name for p in self.root.iterdir())

    def test_a_published_cache_is_checked_and_installed(self):
        self._publish()
        marker, lines = self._fetch()
        self.assertEqual(VERSION, marker["version"])
        self.assertEqual(2, marker["entries"])
        self.assertTrue(build_seed.is_current(self.LOCALE, root=self.root))
        live = self.root / self.LOCALE
        self.assertTrue((live / "slz" / "ab" / ("ab" + "0" * 62 + ".slz"))
                        .is_file())
        self.assertTrue((live / "overlay" / "cd").is_dir())
        self.assertEqual([self.LOCALE], self._left())
        self.assertTrue(any("downloading" in line for line in lines))

    def test_a_newer_cache_replaces_the_old_one(self):
        old = self.root / self.LOCALE / "slz" / "ee"
        old.mkdir(parents=True)
        (old / "stale.slz").write_bytes(b"x")
        self._publish()
        self._fetch()
        self.assertFalse(old.exists())
        self.assertEqual([self.LOCALE], self._left())

    def test_a_download_that_does_not_match_installs_nothing(self):
        self._publish(sums=f"{'0' * 64}  "
                           f"{build_seed.asset_name(self.LOCALE)}\n")
        with self.assertRaisesRegex(build_seed.SeedError, "checksum"):
            self._fetch()
        self.assertEqual([], self._left())

    def test_a_cache_made_by_another_version_is_used(self):
        self._publish(version="0.0.1")
        marker, _lines = self._fetch()
        self.assertEqual("0.0.1", marker["version"])
        self.assertTrue(build_seed.is_current(self.LOCALE, root=self.root))

    def test_a_release_without_a_cache_is_passed_over(self):
        self._publish(newer=[{"tag_name": "v999.0", "assets": []},
                             {"tag_name": "v999.1", "draft": True}])
        marker, _lines = self._fetch()
        self.assertEqual(2, marker["entries"])

    def test_a_new_version_keeps_an_unchanged_cache(self):
        self._publish()
        self._fetch()
        self.assertFalse(build_seed.is_current(self.LOCALE, "999.0",
                                               self.root))
        with mock.patch.object(build_seed, "_download") as download:
            build_seed.fetch(self.LOCALE, version="999.0", root=self.root)
        download.assert_not_called()
        self.assertTrue(build_seed.is_current(self.LOCALE, "999.0",
                                              self.root))

    def test_an_earlier_cache_stays_in_use_when_none_can_be_read(self):
        self._publish()
        self._fetch()
        lines = []
        with mock.patch.object(build_seed, "SEED_ROOT", self.root), \
                mock.patch.object(build_seed, "is_current",
                                  return_value=False), \
                mock.patch.object(update_check, "read_answer",
                                  return_value=None):
            self.assertTrue(build_seed.prepare(self.LOCALE, lines.append))
        self.assertIn("already here", lines[-1])

    def test_an_unexpected_file_is_refused(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as package:
            package.writestr(build_seed.MANIFEST, json.dumps({
                "format": build_seed.FORMAT, "locale": self.LOCALE,
                "version": VERSION}))
            package.writestr("slz/../../evil.slz", b"x")
        self._publish(buffer.getvalue())
        with self.assertRaisesRegex(build_seed.SeedError, "unexpected"):
            self._fetch()
        self.assertEqual([], self._left())

    def test_a_release_without_this_language_says_so(self):
        self._publish(names=[build_seed.SUMS])
        with self.assertRaisesRegex(build_seed.SeedError, "no release has"):
            self._fetch()

    def test_prepare_never_stops_a_build(self):
        self._publish(names=[build_seed.SUMS])
        lines = []
        with mock.patch.object(build_seed, "SEED_ROOT", self.root):
            self.assertFalse(build_seed.prepare(self.LOCALE, lines.append))
        self.assertIn("not used", lines[-1])

    def test_prepare_skips_a_current_cache(self):
        self._publish()
        self._fetch()
        lines = []
        with mock.patch.object(build_seed, "SEED_ROOT", self.root), \
                mock.patch.object(build_seed, "fetch") as fetch:
            self.assertTrue(build_seed.prepare(self.LOCALE, lines.append))
        fetch.assert_not_called()
        self.assertEqual(["build cache: already downloaded"], lines)


class KeptCacheTests(Folder):
    def test_trim_drops_the_oldest_until_below_the_mark(self):
        for number in range(6):
            path = self.folder / f"{number}.slz"
            path.write_bytes(b"x" * 100)
            os.utime(path, (number, number))
        self.assertEqual(0, build_seed.trim(self.folder, above=600, to=300))
        self.assertEqual(3, build_seed.trim(self.folder, above=500, to=300))
        self.assertEqual(["3.slz", "4.slz", "5.slz"],
                         sorted(p.name for p in self.folder.iterdir()))
        self.assertEqual(300, build_seed.usage((self.folder,)))
        build_seed.clear((self.folder,))
        self.assertFalse(self.folder.exists())

    def test_a_packaged_run_keeps_compressor_results(self):
        with mock.patch.object(paths, "FROZEN", True), \
                mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("VP2_STATE_ROOT", None)
            self.assertEqual(paths.user_state_root() / "cache",
                             paths._cache_root())
            scratch = paths._scratch_root()
        self.addCleanup(shutil.rmtree, scratch, True)
        self.assertTrue(Path(scratch).name.startswith("vp2-build-cache-"))
        self.assertNotEqual(paths.user_state_root() / "cache", scratch)

    def test_the_build_child_caches_where_the_window_does(self):
        """The child is given the state root; it must not use the bundle."""
        state = self.folder / "state"
        with mock.patch.object(paths, "FROZEN", True), \
                mock.patch.dict(os.environ, {"VP2_STATE_ROOT": str(state)}):
            cache = paths._cache_root()
            scratch = paths._scratch_root()
        self.addCleanup(shutil.rmtree, scratch, True)
        self.assertEqual(state.resolve() / "cache", cache)
        self.assertFalse(str(scratch).startswith(str(paths.PROJECT_ROOT)))

    def test_rows_stay_in_the_per_run_folder(self):
        from tools.scripts import row_cache
        self.assertEqual(os.path.join(os.fspath(paths.SCRATCH_ROOT), "rows"),
                         row_cache.DEFAULT_STORE)
        self.assertEqual(paths.WORKSPACE_DIR / "build-cache", paths.SEED_ROOT)


class TranslateJobTests(unittest.TestCase):
    def test_the_cache_is_fetched_only_when_asked(self):
        from tools import translate_gui
        with mock.patch.object(translate_gui.build_seed, "prepare") as prep, \
                mock.patch.object(translate_gui, "build_iso",
                                  return_value="out.iso") as build:
            self.assertEqual("out.iso", translate_gui.build_with_cache(
                "pt-BR", False, "usa.iso", "pack", output="o"))
            prep.assert_not_called()
            translate_gui.build_with_cache("pt-BR", True, "usa.iso", "pack")
        prep.assert_called_once()
        self.assertEqual("pt-BR", prep.call_args.args[0])
        self.assertEqual(2, build.call_count)


class RuntimeStampTests(Folder):
    def _tree(self):
        tools = self.folder / "tools"
        for name in ("scripts/build.py", "ui/home.py", "translate_gui.py",
                     "voice_patcher/gui.py", "updater.py", "update_check.py",
                     "app_meta.py"):
            (tools / name).parent.mkdir(parents=True, exist_ok=True)
            (tools / name).write_text("one", encoding="utf-8")
        data = self.folder / "data"
        data.mkdir()
        (data / "table.csv").write_text("one", encoding="utf-8")
        return tools, data

    def test_only_window_code_leaves_the_stamp_alone(self):
        tools, data = self._tree()
        before = release_assets.runtime_digest(tools, data)
        for name in ("ui/home.py", "translate_gui.py", "voice_patcher/gui.py",
                     "updater.py", "update_check.py", "app_meta.py"):
            (tools / name).write_text("two", encoding="utf-8")
        self.assertEqual(before, release_assets.runtime_digest(tools, data))
        (tools / "scripts/build.py").write_text("two", encoding="utf-8")
        self.assertNotEqual(before, release_assets.runtime_digest(tools, data))

    def test_data_changes_the_stamp(self):
        tools, data = self._tree()
        before = release_assets.runtime_digest(tools, data)
        (data / "table.csv").write_text("two", encoding="utf-8")
        self.assertNotEqual(before, release_assets.runtime_digest(tools, data))


class ReleaseAssetTests(Folder):
    def setUp(self):
        super().setUp()
        self.image = self.folder / "usa.iso"
        self.image.write_bytes(b"\0" * 64)
        self.sources = [("USA", str(self.image))]
        self.output = self.folder / "release"
        for name, value in (("pack_digest", lambda pack: pack.name),
                            ("runtime_digest", lambda: "runtime")):
            patcher = mock.patch.object(release_assets, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _args(self, **changes):
        values = dict(source=None, extra=[], language=None,
                      output=str(self.output), workspace="ws", status=False,
                      force=False, upload=False, allow_uncommitted=False)
        values.update(changes)
        return argparse.Namespace(**values)

    def _run(self, **changes):
        made = []

        def seed(_source, _pack, locale, archive, _workspace, log):
            archive.write_bytes(locale.encode())
            made.append(archive.name)

        def web(_sources, locale, output, _workspace):
            path = output / f"web-patch-{locale}.zip"
            path.write_bytes(b"web")
            made.append(path.name)
            return path

        def glyphs(_sources, output):
            path = output / "web-patch-glyphs.zip"
            path.write_bytes(b"glyphs")
            made.append(path.name)
            return path

        with mock.patch.object(release_assets, "_sources",
                               return_value=self.sources), \
                mock.patch.object(release_assets, "make_seed", seed), \
                mock.patch.object(release_assets, "make_web", web), \
                mock.patch.object(release_assets, "make_glyphs", glyphs), \
                mock.patch.object(release_assets, "uncommitted",
                                  return_value=[]), \
                mock.patch.object(release_assets, "commit",
                                  return_value="abc"), \
                redirect_stdout(io.StringIO()):
            code = release_assets.run(self._args(source="usa", **changes),
                                      log=lambda *_: None)
        return code, made

    def test_every_pack_gets_a_cache_and_a_patch(self):
        code, made = self._run()
        self.assertEqual(0, code)
        locales = [locale for locale, pack in release_assets.language_packs()
                   if release_assets.released(pack)]
        self.assertIn("pt-BR", locales)
        for locale in locales:
            self.assertIn(build_seed.asset_name(locale), made)
            self.assertIn(f"web-patch-{locale}.zip", made)
        self.assertIn("web-patch-glyphs.zip", made)
        sums = (self.output / build_seed.SUMS).read_text(encoding="utf-8")
        self.assertEqual(len(made), len(sums.splitlines()))
        record = json.loads((self.output / release_assets.RECORD)
                            .read_text(encoding="utf-8"))
        self.assertEqual(VERSION, record["version"])
        self.assertEqual("abc",
                         record["assets"]["web-patch-glyphs.zip"]["commit"])

    def test_a_second_run_remakes_only_what_changed(self):
        self._run()
        code, made = self._run()
        self.assertEqual((0, []), (code, made))
        with mock.patch.object(
                release_assets, "pack_digest",
                lambda pack: "edited" if pack.name == "pt-BR" else pack.name):
            states = {a["name"]: a["state"] for a in release_assets.plan(
                self.sources, self.output)}
        self.assertEqual("stale", states[build_seed.asset_name("pt-BR")])
        self.assertEqual("stale", states["web-patch-pt-BR.zip"])
        self.assertEqual("stale", states["web-patch-glyphs.zip"])
        self.assertEqual("current", states["web-patch-en-US.zip"])
        with mock.patch.object(release_assets, "VERSION", "999.0"):
            self.assertEqual({"current"}, {a["state"] for a in
                             release_assets.plan(self.sources, self.output)})
        code, made = self._run(force=True)
        self.assertIn("web-patch-glyphs.zip", made)

    def test_one_language_keeps_the_others_in_the_checksums(self):
        self._run()
        code, made = self._run(language=["pt-BR"], force=True)
        self.assertEqual([build_seed.asset_name("pt-BR"),
                          "web-patch-pt-BR.zip"], made)
        sums = (self.output / build_seed.SUMS).read_text(encoding="utf-8")
        self.assertIn("web-patch-glyphs.zip", sums)

    def test_a_pack_held_back_is_made_only_when_named(self):
        packs = []
        for locale, extra in (("aa-AA", ""), ("bb-BB", "release = false\n")):
            pack = self.folder / locale
            pack.mkdir()
            (pack / "pack.toml").write_text(
                f'format = 2\nlocale = "{locale}"\n{extra}', encoding="utf-8")
            packs.append((locale, pack))
        with mock.patch.object(release_assets, "language_packs",
                               return_value=packs):
            _code, made = self._run()
            self.assertEqual([build_seed.asset_name("aa-AA"),
                              "web-patch-aa-AA.zip", "web-patch-glyphs.zip"],
                             made)
            _code, made = self._run(language=["bb-BB"])
        self.assertEqual([build_seed.asset_name("bb-BB"),
                          "web-patch-bb-BB.zip"], made)

    def test_a_failed_run_keeps_what_it_finished(self):
        with mock.patch.object(release_assets, "write_sums",
                               side_effect=OSError("stopped")), \
                self.assertRaises(OSError):
            self._run()
        code, made = self._run()
        self.assertEqual((0, []), (code, made))
        record = release_assets.read_record(self.output)["assets"]
        self.assertEqual({"abc"}, {item["commit"] for item in record.values()})

    def test_uncommitted_changes_are_refused(self):
        with mock.patch.object(release_assets, "_sources",
                               return_value=self.sources), \
                mock.patch.object(release_assets, "uncommitted",
                                  return_value=["tools/x.py"]), \
                self.assertRaisesRegex(release_assets.AssetError,
                                       "tools/x.py"):
            release_assets.run(self._args(source="usa"), log=lambda *_: None)

    def test_a_pack_digest_follows_its_content(self):
        pack = self.folder / "pack"
        (pack / "replacements").mkdir(parents=True)
        (pack / "a.csv").write_text("one", encoding="utf-8")
        first = PACK_DIGEST(pack)
        (pack / "replacements" / "big.png").write_bytes(b"x")
        self.assertEqual(first, PACK_DIGEST(pack))
        (pack / "a.csv").write_text("two", encoding="utf-8")
        self.assertNotEqual(first, PACK_DIGEST(pack))

    def test_without_gh_the_files_are_listed(self):
        lines = []
        with mock.patch.object(release_assets.shutil, "which",
                               return_value=None):
            code = release_assets.upload(self.folder, ["a.zip"], "v1",
                                         lines.append)
        self.assertEqual(1, code)
        self.assertTrue(any(line.strip().endswith("a.zip") for line in lines))


if __name__ == "__main__":
    unittest.main()
