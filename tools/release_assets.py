# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Make the files a release carries beside the application."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from . import build_seed, web_patch
from .app_meta import VERSION
from .scripts import row_cache, slz_cache
from .scripts.paths import BUILD_DIR, DATA_DIR, PROJECT_ROOT, WORKSPACE_DIR
from .scripts.translation_pack import PackError
from .update_check import release_tag

RECORD = "assets.json"
DEFAULT_OUTPUT = PROJECT_ROOT / "release"
DEPLOY_WORKFLOW = "deploy.yml"
UNSHIPPED = {"replacements"}
WINDOW_FILES = {"gui.py", "updater.py", "update_check.py"}
RELEASE_FILES = {"app_meta.py", "build_seed.py", "release_assets.py"}


class AssetError(Exception):
    pass


def language_packs(root: Path = PROJECT_ROOT) -> list[tuple[str, Path]]:
    from .scripts.translation_pack import is_language_pack

    packs = []
    for path in sorted((root / "translations").iterdir()):
        if is_language_pack(path):
            packs.append((web_patch.pack_identity(path)[0], path))
    return packs


def released(pack: Path) -> bool:
    """False when ``pack.toml`` says ``release = false``."""
    with open(pack / "pack.toml", "rb") as handle:
        return tomllib.load(handle).get("release", True) is not False


def _git(*arguments) -> str:
    try:
        done = subprocess.run(["git", "-C", os.fspath(PROJECT_ROOT),
                               *arguments], capture_output=True, text=True,
                              timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def commit() -> str:
    return _git("rev-parse", "HEAD")


def uncommitted() -> list[str]:
    """Changed files that a release would not contain."""
    lines = _git("status", "--porcelain", "--", "tools", "data",
                 "translations", "vp2_translate.py", "vp2_glyphs.py")
    return [line[3:] for line in lines.splitlines() if line.strip()]


def window_only(name: str) -> bool:
    """Whether a path under ``tools/`` only serves the window."""
    parts = name.split("/")
    return (parts[0] == "ui" or parts[-1] in WINDOW_FILES
            or parts[-1].endswith("_gui.py"))


def runtime_digest(tools: Path = PROJECT_ROOT / "tools",
                   data: Path = DATA_DIR) -> str:
    """The code and data a build reads, whatever the version is called."""
    digest = hashlib.sha256()
    for item in sorted(tools.rglob("*.py")):
        name = item.relative_to(tools).as_posix()
        if ("__pycache__" in item.parts or window_only(name)
                or name in RELEASE_FILES):
            continue
        digest.update(name.encode("utf-8") + b"\0")
        row_cache._file_digest(digest, os.fspath(item))
    row_cache._tree_digest(digest, os.fspath(data))
    return digest.hexdigest()


def pack_digest(pack: Path) -> str:
    digest = hashlib.sha256()
    row_cache._tree_digest(digest, os.fspath(pack), skip=UNSHIPPED)
    return digest.hexdigest()


def stamp(runtime: str, sources, *packs: str) -> str:
    """What one asset is made from: the runtime, the images, the packs."""
    digest = hashlib.sha256(runtime.encode("ascii") + b"\0")
    for name, path in sources:
        info = Path(path).stat()
        digest.update(f"{name}\0{info.st_size}\0".encode("utf-8"))
    for pack in packs:
        digest.update(pack.encode("ascii") + b"\0")
    return digest.hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_record(output: Path) -> dict:
    try:
        with open(output / RECORD, encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError):
        return {}
    return record if isinstance(record, dict) else {}


def plan(sources, output: Path, languages=None) -> list[dict]:
    """Every asset, its stamp, and whether the file on disk still matches."""
    runtime = runtime_digest()
    record = read_record(output).get("assets", {})
    packs = [(locale, pack) for locale, pack in language_packs()
             if (locale in languages if languages else released(pack))]
    digests = {locale: pack_digest(pack) for locale, pack in packs}
    wanted = []
    for locale, pack in packs:
        for name, kind, used in (
                (build_seed.asset_name(locale), "seed", sources[:1]),
                (f"web-patch-{locale}.zip", "web", sources)):
            wanted.append({"name": name, "kind": kind, "locale": locale,
                           "pack": pack,
                           "stamp": stamp(runtime, used, digests[locale])})
    if not languages:
        wanted.append({"name": f"web-patch-{web_patch.GLYPHS}.zip",
                       "kind": "glyphs", "locale": "", "pack": None,
                       "stamp": stamp(runtime, sources,
                                      *sorted(digests.values()))})
    for asset in wanted:
        path = output / asset["name"]
        known = record.get(asset["name"], {})
        if not path.is_file():
            asset["state"] = "missing"
        elif known.get("stamp") != asset["stamp"]:
            asset["state"] = "stale"
        else:
            asset["state"] = "current"
    return wanted


def make_seed(source: str, pack: Path, locale: str, archive: Path,
              workspace: str, log=print) -> dict:
    """Build once with the row cache off and keep what it compressed."""
    from .scripts.public_build import build_iso

    scratch = Path(BUILD_DIR) / "release-seed-build.iso"
    record = Path(BUILD_DIR) / "release-seed-record"
    shutil.rmtree(record, ignore_errors=True)
    settings = {"VP2_ROW_CACHE": "0", slz_cache.SEED_SETTING: "0",
                slz_cache.RECORD_SETTING: os.fspath(record)}
    saved = {name: os.environ.get(name) for name in settings}
    os.environ.update(settings)
    try:
        build_iso(source, pack, workspace=workspace, output=scratch,
                  no_verify=True, corrupt_save=False)
        manifest = build_seed.write_seed(record, archive, locale, VERSION,
                                         commit())
    finally:
        scratch.unlink(missing_ok=True)
        shutil.rmtree(record, ignore_errors=True)
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    log(f"{archive.name}: {manifest['entries']} entries, "
        f"{archive.stat().st_size / 1e6:.1f} MB")
    return manifest


def make_web(sources, locale: str, output: Path, workspace: str) -> Path:
    import vp2_translate

    folder = Path(BUILD_DIR) / "web-patch"
    vp2_translate.make_web_patch(argparse.Namespace(
        language=locale, workspace=workspace, output=str(folder),
        source=[f"{name}={path}" for name, path in sources]))
    return _move(folder / f"web-patch-{locale}.zip", output)


def make_glyphs(sources, output: Path) -> Path:
    import vp2_glyphs

    folder = Path(BUILD_DIR) / "web-patch"
    archive = vp2_glyphs.web_patch(argparse.Namespace(
        output=str(folder),
        source=[f"{name}={path}" for name, path in sources]))
    return _move(Path(archive), output)


def _move(made: Path, output: Path) -> Path:
    target = output / made.name
    os.replace(made, target)
    return target


def write_sums(output: Path) -> Path:
    """One checksum line for every file the record lists."""
    sums = output / build_seed.SUMS
    names = sorted(read_record(output).get("assets", {}))
    lines = [f"{file_sha256(output / name)}  {name}\n" for name in names
             if (output / name).is_file()]
    sums.write_text("".join(lines), encoding="utf-8", newline="\n")
    return sums


def write_record(output: Path, assets, sources) -> None:
    record = read_record(output)
    entries = record.get("assets", {})
    for asset in assets:
        path = output / asset["name"]
        if asset["state"] == "current" and path.is_file():
            entries[asset["name"]] = {
                "stamp": asset["stamp"], "version": VERSION,
                "commit": asset.get("commit", ""),
                "sha256": file_sha256(path), "bytes": path.stat().st_size}
    record.update({"version": VERSION, "tag": release_tag(),
                   "sources": [name for name, _path in sources],
                   "assets": entries})
    with open(output / RECORD, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=1)


def upload(output: Path, names, tag: str, log=print) -> int:
    files = [os.fspath(output / name) for name in sorted(names)]
    gh = shutil.which("gh")
    if gh is None:
        log("gh is not installed. Upload these to release " + tag + ":")
        for path in files:
            log("  " + path)
        log("then run the deploy workflow so the page takes the new patch.")
        return 1
    done = subprocess.run([gh, "release", "upload", tag, *files, "--clobber"],
                          cwd=os.fspath(PROJECT_ROOT))
    if done.returncode:
        return done.returncode
    log(f"uploaded {len(files)} file(s) to {tag}")
    done = subprocess.run([gh, "workflow", "run", DEPLOY_WORKFLOW],
                          cwd=os.fspath(PROJECT_ROOT))
    if done.returncode == 0:
        log("started the page deploy")
    return done.returncode


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release_assets.py", description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "source", nargs="?", metavar="[NAME=]IMAGE",
        help="the clean USA image; it makes the build caches")
    parser.add_argument(
        "--source", dest="extra", action="append", default=[],
        metavar="[NAME=]IMAGE",
        help="another USA image the page accepts; repeat for each one")
    parser.add_argument(
        "--language", action="append", metavar="LOCALE",
        help="only this language pack; repeat for more (default: all)")
    parser.add_argument(
        "--output", default=str(DEFAULT_OUTPUT),
        help="where the release files go (default: %(default)s)")
    parser.add_argument("--workspace", default=str(WORKSPACE_DIR),
                        help=argparse.SUPPRESS)
    parser.add_argument("--status", action="store_true",
                        help="say which files are out of date, and stop")
    parser.add_argument("--force", action="store_true",
                        help="remake every file, current or not")
    parser.add_argument("--upload", action="store_true",
                        help="attach the files to this version's release "
                             "with gh, then redeploy the page")
    parser.add_argument("--allow-uncommitted", action="store_true",
                        help="make files from a tree with uncommitted "
                             "changes (for testing)")
    return parser


def _sources(args) -> list[tuple[str, str]]:
    values = ([args.source] if args.source else []) + list(args.extra)
    if not values:
        raise AssetError("give the clean USA image")
    try:
        return web_patch.parse_sources(values)
    except web_patch.PatchError as exc:
        raise AssetError(str(exc)) from exc


def run(args, log=print) -> int:
    output = Path(args.output).expanduser().resolve()
    sources = _sources(args) if args.source or not args.status else []
    assets = plan(sources, output, args.language) if sources else []
    if args.status:
        if not sources:
            recorded = read_record(output).get("assets", {})
            if not recorded:
                log(f"no release files recorded in {output}")
            for name, entry in sorted(recorded.items()):
                log(f"{name}: made for {entry.get('version')}")
            log("give the USA image to check them against this tree")
            return 0
        for asset in assets:
            log(f"{asset['name']}: {asset['state']}")
        return 0 if all(a["state"] == "current" for a in assets) else 1
    changes = uncommitted()
    if changes and not args.allow_uncommitted:
        raise AssetError(
            "these files have uncommitted changes, so the release would not "
            "contain what the assets were made from: " + ", ".join(changes))
    output.mkdir(parents=True, exist_ok=True)
    made = commit()
    source = sources[0][1]
    if not args.language:
        for locale, pack in language_packs():
            if not released(pack):
                log(f"{locale}: skipped (release = false in its pack.toml)")
    for asset in assets:
        if asset["state"] == "current" and not args.force:
            log(f"{asset['name']}: current")
            continue
        log(f"--- {asset['name']} ---")
        if asset["kind"] == "seed":
            make_seed(source, asset["pack"], asset["locale"],
                      output / asset["name"], args.workspace, log)
        elif asset["kind"] == "web":
            make_web(sources, asset["locale"], output, args.workspace)
        else:
            make_glyphs(sources, output)
        asset["state"], asset["commit"] = "current", made
        write_record(output, [asset], sources)
    names = [asset["name"] for asset in assets]
    sums = write_sums(output)
    log(f"wrote {sums}")
    if args.upload:
        return upload(output, names + [sums.name], release_tag(), log)
    return 0


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    try:
        return run(args)
    except (AssetError, OSError, PackError, web_patch.PatchError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
