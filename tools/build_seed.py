# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The build cache each release offers for its languages"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import zipfile
from pathlib import Path

from .app_meta import VERSION
from .scripts.paths import CACHE_ROOT, SEED_ROOT

FORMAT = "vp2-build-cache-1"
MANIFEST = "manifest.json"
MARKER = "seed.json"
SUMS = "SHA256SUMS-assets"
KINDS = ("slz", "overlay")
ARCHIVE_LIMIT = 1 << 30
UNPACKED_LIMIT = 2 << 30
MEMBER_LIMIT = 200_000
SPARE_SPACE = 200 << 20
CHUNK = 1 << 20
TRIM_ABOVE = 1 << 30
TRIM_TO = 768 << 20

_MEMBER = re.compile(r"^(slz|overlay)/([0-9a-f]{2})/\2[0-9a-f]{62}\.slz$")


class SeedError(Exception):
    """The build cache cannot be used; the build goes on without it."""


def asset_name(locale: str) -> str:
    return f"build-cache-{locale}.zip"


def folder(locale: str, root=None) -> Path:
    return Path(root or SEED_ROOT) / locale


def installed(locale: str, root=None):
    """The marker of the downloaded cache for *locale*, or ``None``."""
    try:
        with open(folder(locale, root) / MARKER, encoding="utf-8") as handle:
            marker = json.load(handle)
    except (OSError, ValueError):
        return None
    return marker if isinstance(marker, dict) else None


def is_current(locale: str, version: str = VERSION, root=None) -> bool:
    """Whether this version already looked for a newer cache."""
    marker = installed(locale, root)
    return bool(marker and marker.get("format") == FORMAT
                and marker.get("checked", marker.get("version")) == version)


# -- making one ---------------------------------------------------------------

def recorded(folder) -> list:
    """``(member name, file)`` for every blob a recorded build kept."""
    found = []
    for kind in KINDS:
        for item in sorted(Path(folder, kind).glob("??/*.slz")):
            name = f"{kind}/{item.parent.name}/{item.name}"
            if _MEMBER.match(name):
                found.append((name, item))
    return found


def write_seed(folder, archive, locale: str, version: str = VERSION,
               commit: str = "") -> dict:
    """Zip what a build recorded into *folder* as a build cache."""
    archive = Path(archive)
    found = recorded(folder)
    manifest = {"format": FORMAT, "locale": locale, "version": version,
                "commit": commit, "entries": len(found)}
    temporary = archive.with_name(archive.name + ".partial")
    with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=6) as package:
        package.writestr(MANIFEST, json.dumps(manifest, indent=1))
        for name, item in found:
            package.write(item, name)
    os.replace(temporary, archive)
    return manifest


# -- fetching one -------------------------------------------------------------

def offer(locale: str):
    """``(name, url, size, sums url)`` of the newest published cache."""
    from . import update_check

    releases = update_check.recent_releases()
    if releases is None:
        raise SeedError("the releases could not be read")
    name = asset_name(locale)
    for data in releases:
        package = update_check.asset(data, name)
        sums = update_check.asset(data, SUMS)
        if package is None or sums is None:
            continue
        size = package.get("size")
        return (name, package["browser_download_url"],
                size if isinstance(size, int) and size > 0 else 0,
                sums["browser_download_url"])
    raise SeedError(f"no release has a build cache for {locale}")


def _expected(sums_url: str, name: str) -> str:
    from . import updater
    with updater._open(sums_url) as response:
        body = response.read(updater.SUMS_LIMIT + 1)
    if len(body) > updater.SUMS_LIMIT:
        raise SeedError("the checksum list is too large")
    try:
        return updater.parse_sums(body.decode("utf-8-sig", "replace"), name)
    except updater.UpdateError as exc:
        raise SeedError(str(exc).rstrip(".").lower()) from exc


def _cancelled(cancel):
    if cancel is not None and cancel.is_set():
        raise SeedError("cancelled")


def _download(url: str, target: Path, size: int, digest: str, progress,
              cancel) -> None:
    from . import updater
    if size > ARCHIVE_LIMIT:
        raise SeedError("the build cache is too large")
    if shutil.disk_usage(target.parent).free < size * 3 + SPARE_SPACE:
        raise SeedError("there is not enough free disk space")
    hasher, done, shown = hashlib.sha256(), 0, ""
    with updater._open(url, timeout=30) as response, target.open("wb") as out:
        total = int(response.headers.get("Content-Length") or 0) or size
        while True:
            _cancelled(cancel)
            block = response.read(CHUNK)
            if not block:
                break
            done += len(block)
            if done > ARCHIVE_LIMIT:
                raise SeedError("the build cache is too large")
            out.write(block)
            hasher.update(block)
            line = (f"build cache: downloading {done / 1e6:.0f} of "
                    f"{total / 1e6:.0f} MB")
            if line != shown:
                shown = line
                progress(line)
    if hasher.hexdigest() != digest or (total and done != total):
        raise SeedError("the download does not match its checksum")


def _unpack(archive: Path, into: Path, locale: str, cancel) -> dict:
    try:
        package = zipfile.ZipFile(archive)
    except zipfile.BadZipFile as exc:
        raise SeedError("the build cache is not a zip") from exc
    with package:
        members = package.infolist()
        if len(members) > MEMBER_LIMIT or sum(
                item.file_size for item in members) > UNPACKED_LIMIT:
            raise SeedError("the build cache is larger than any release")
        try:
            manifest = json.loads(package.read(MANIFEST))
        except (KeyError, ValueError) as exc:
            raise SeedError("the build cache has no manifest") from exc
        if (not isinstance(manifest, dict)
                or manifest.get("format") != FORMAT
                or manifest.get("locale") != locale):
            raise SeedError("the build cache is not one this version reads")
        for item in members:
            if item.filename == MANIFEST:
                continue
            if not _MEMBER.match(item.filename):
                raise SeedError("the build cache holds an unexpected file")
        into.mkdir(parents=True)
        for item in members:
            _cancelled(cancel)
            if item.filename == MANIFEST:
                continue
            target = into.joinpath(*item.filename.split("/"))
            target.parent.mkdir(parents=True, exist_ok=True)
            with package.open(item) as source, target.open("xb") as out:
                shutil.copyfileobj(source, out, CHUNK)
    return manifest


def _remove(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
    elif path.exists():
        path.unlink(missing_ok=True)


def _write_marker(where: Path, marker: dict) -> None:
    temporary = where / (MARKER + ".partial")
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(marker, handle, indent=1)
    os.replace(temporary, where / MARKER)


def fetch(locale: str, progress=print, cancel=None, version: str = VERSION,
          root=None) -> dict:
    """Install the newest published cache for *locale*, if not here yet."""
    base = Path(root or SEED_ROOT)
    base.mkdir(parents=True, exist_ok=True)
    name, url, size, sums_url = offer(locale)
    digest = _expected(sums_url, name)
    here = installed(locale, base)
    if (here and here.get("format") == FORMAT
            and here.get("sha256") == digest):
        here["checked"] = version
        _write_marker(folder(locale, base), here)
        return here
    archive = base / f".{locale}.zip.partial"
    staging = base / f".{locale}.new"
    retired = base / f".{locale}.old"
    for leftover in (archive, staging, retired):
        _remove(leftover)
    try:
        _download(url, archive, size, digest, progress, cancel)
        progress("build cache: unpacking")
        manifest = _unpack(archive, staging, locale, cancel)
        marker = {"format": FORMAT, "locale": locale,
                  "version": manifest.get("version", ""),
                  "checked": version, "sha256": digest,
                  "entries": manifest.get("entries", 0),
                  "bytes": archive.stat().st_size}
        _write_marker(staging, marker)
        live = folder(locale, base)
        if live.exists():
            live.rename(retired)
        staging.rename(live)
    finally:
        _remove(archive)
        _remove(staging)
        _remove(retired)
    return marker


def prepare(locale: str, progress=print, cancel=None) -> bool:
    """Get the newest cache when there is one; never stops a build."""
    if is_current(locale):
        progress("build cache: already downloaded")
        return True
    from .updater import UpdateError
    try:
        marker = fetch(locale, progress, cancel)
    except (SeedError, UpdateError, OSError) as exc:
        if installed(locale):
            progress(f"build cache: using the one already here ({exc})")
            return True
        progress(f"build cache: not used ({exc}); "
                 "the build computes everything itself")
        return False
    progress(f"build cache: ready, {marker['entries']} entries")
    return True


# -- what is kept on disk -----------------------------------------------------

def _files(root: Path):
    for base, _folders, names in os.walk(root):
        for name in names:
            path = Path(base) / name
            try:
                yield path, path.stat()
            except OSError:
                continue


def usage(roots=None) -> int:
    """Bytes held by the kept caches and the downloaded ones."""
    return sum(info.st_size for root in (roots or (CACHE_ROOT, SEED_ROOT))
               for _path, info in _files(Path(root)))


def clear(roots=None) -> None:
    for root in roots or (CACHE_ROOT, SEED_ROOT):
        shutil.rmtree(root, ignore_errors=True)


def trim(root=None, above: int = TRIM_ABOVE, to: int = TRIM_TO) -> int:
    """Drop the oldest kept results once the store passes *above*."""
    found = sorted(_files(Path(root or CACHE_ROOT)),
                   key=lambda item: item[1].st_mtime)
    total = sum(info.st_size for _path, info in found)
    if total <= above:
        return 0
    removed = 0
    for path, info in found:
        if total <= to:
            break
        try:
            path.unlink()
        except OSError:
            continue
        total -= info.st_size
        removed += 1
    return removed


def describe(locale: str) -> str:
    """One line about the cache for *locale*."""
    marker = installed(locale)
    if marker:
        return f"Downloaded, {marker.get('bytes', 0) / 1e6:.0f} MB."
    return ("A small download that makes the first build several times "
            "faster.")
