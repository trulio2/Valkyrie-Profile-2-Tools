# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Download, check and install a newer packaged release."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .update_check import API_OVERRIDE, USER_AGENT, trusted_download

STAGING_PREFIX = ".vp2-update-"
OLD_SUFFIX = ".vp2-old"
NEW_SUFFIX = ".vp2-new"
RESULT_FILE = ".vp2-update-result.json"
PLAN_FILE = "plan.json"
APPLY_COMMAND = "_apply-update"

PACKAGE_LIMIT = 1 << 30
UNPACKED_LIMIT = 4 << 30
SUMS_LIMIT = 128 * 1024
MEMBER_LIMIT = 20_000
SPARE_SPACE = 200 << 20
CHUNK = 1 << 20
WINDOWS_EXE = "ValkyrieProfile2-Tools.exe"
WINDOWS_RUNTIME = "_internal"


class UpdateError(Exception):
    """The update cannot go on; the running version is unchanged."""


class Cancelled(UpdateError):
    pass


@dataclass(frozen=True)
class Staged:
    folder: Path
    bundle: Path
    executable: Path
    version: str


def executable() -> Path:
    return Path(sys.executable).resolve()


def child_environment() -> dict:
    """Start another packaged copy as its own program, not as this one."""
    environment = dict(os.environ)
    environment["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return environment


def _writable(folder: Path) -> bool:
    try:
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


def unavailable_reason(release, frozen=None, target=None):
    """Why this release cannot install itself here, or ``None``."""
    if frozen is None:
        frozen = bool(getattr(sys, "frozen", False))
    if not frozen:
        return "This copy runs from source. Update it with git."
    if not release.asset_url:
        return ("This release has no package for this system. Download it "
                "from the release page.")
    if not release.sums_url:
        return ("This release cannot be checked, so it is not installed "
                "automatically. Download it from the release page.")
    folder = (target or executable()).parent
    if not _writable(folder):
        return ("This folder cannot be written to. Download the release "
                "from its page, or move the tools to a folder you own.")
    return None


def _open(url: str, timeout: float = 20):
    if not trusted_download(url):
        raise UpdateError("The download is not from this project's releases.")
    request = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT, "Accept": "application/octet-stream"})
    response = urllib.request.urlopen(request, timeout=timeout)
    scheme = urllib.parse.urlsplit(response.geturl()).scheme
    if scheme != "https" and not os.environ.get(API_OVERRIDE):
        response.close()
        raise UpdateError("The download did not stay on a secure connection.")
    return response


def parse_sums(text: str, name: str) -> str:
    """The SHA-256 a checksum list gives for *name*."""
    for line in text.splitlines():
        parts = line.split()
        if (len(parts) == 2 and parts[1].lstrip("*") == name
                and len(parts[0]) == 64
                and all(c in "0123456789abcdefABCDEF" for c in parts[0])):
            return parts[0].lower()
    raise UpdateError("The checksum list does not name this package.")


def expected_digest(release) -> str:
    with _open(release.sums_url) as response:
        body = response.read(SUMS_LIMIT + 1)
    if len(body) > SUMS_LIMIT:
        raise UpdateError("The checksum list is too large.")
    return parse_sums(body.decode("utf-8-sig", "replace"), release.asset_name)


def _check(cancel):
    if cancel is not None and cancel.is_set():
        raise Cancelled("Update cancelled. Nothing was changed.")


def download(release, folder: Path, digest: str, progress, cancel) -> Path:
    if release.asset_size > PACKAGE_LIMIT:
        raise UpdateError("The update package is too large.")
    if shutil.disk_usage(folder).free < release.asset_size * 3 + SPARE_SPACE:
        raise UpdateError("There is not enough free disk space.")
    target = folder / release.asset_name
    hasher, done = hashlib.sha256(), 0
    with _open(release.asset_url, timeout=30) as response, \
            target.open("xb") as out:
        total = int(response.headers.get("Content-Length") or 0)
        total = total or release.asset_size
        if total > PACKAGE_LIMIT:
            raise UpdateError("The update package is too large.")
        while True:
            _check(cancel)
            block = response.read(CHUNK)
            if not block:
                break
            done += len(block)
            if done > PACKAGE_LIMIT:
                raise UpdateError("The update package is too large.")
            out.write(block)
            hasher.update(block)
            progress(done, total, "Downloading")
    if hasher.hexdigest() != digest or (total and done != total):
        raise UpdateError("The download does not match its checksum.")
    return target


def _safe_parts(name: str) -> tuple:
    path = PurePosixPath(name)
    if (path.is_absolute() or not path.parts or "\\" in name
            or any(part in (".", "..") or ":" in part
                   or part.rstrip(" .") != part for part in path.parts)):
        raise UpdateError("The package holds an unsafe file name.")
    return path.parts


def _room(folder: Path, size: int, count: int):
    if count > MEMBER_LIMIT or size > UNPACKED_LIMIT:
        raise UpdateError("The package is larger than any release.")
    if size + SPARE_SPACE > shutil.disk_usage(folder).free:
        raise UpdateError("There is not enough free disk space.")


def _write(source, target: Path, cancel):
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        while block := source.read(CHUNK):
            _check(cancel)
            out.write(block)


def _unzip(archive: Path, into: Path, progress, cancel):
    with zipfile.ZipFile(archive) as package:
        members = package.infolist()
        for item in members:
            _safe_parts(item.filename.rstrip("/") or ".")
            mode = item.external_attr >> 16
            if stat.S_ISLNK(mode) or item.external_attr & 0x400:
                raise UpdateError("The package holds a link.")
        _room(into, sum(item.file_size for item in members), len(members))
        for index, item in enumerate(members):
            _check(cancel)
            target = into.joinpath(*_safe_parts(item.filename.rstrip("/")))
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                with package.open(item) as source:
                    _write(source, target, cancel)
            progress(index + 1, len(members), "Unpacking")


def _untar(archive: Path, into: Path, progress, cancel):
    with tarfile.open(archive, "r:*") as package:
        members = package.getmembers()
        for item in members:
            _safe_parts(item.name)
            if not (item.isfile() or item.isdir()):
                raise UpdateError("The package holds a link or device.")
        _room(into, sum(item.size for item in members), len(members))
        for index, item in enumerate(members):
            _check(cancel)
            target = into.joinpath(*_safe_parts(item.name))
            if item.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                with package.extractfile(item) as source:
                    _write(source, target, cancel)
                if item.mode & 0o111:
                    target.chmod(0o755)
            progress(index + 1, len(members), "Unpacking")


def unpack(archive: Path, into: Path, progress, cancel) -> Path:
    """Unpack the package; it must hold exactly one bundle."""
    into.mkdir()
    if archive.name.endswith(".zip"):
        _unzip(archive, into, progress, cancel)
    else:
        _untar(archive, into, progress, cancel)
    entries = list(into.iterdir())
    if len(entries) != 1:
        raise UpdateError("The package does not hold one application.")
    return entries[0]


def bundle_executable(bundle: Path) -> Path:
    if bundle.is_dir():
        program = bundle / WINDOWS_EXE
        if not program.is_file() or not (bundle / WINDOWS_RUNTIME).is_dir():
            raise UpdateError("The package is missing application files.")
        return program
    if not bundle.is_file():
        raise UpdateError("The package is missing its application.")
    return bundle


def _run(command, timeout):
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    return subprocess.run(
        command, cwd=Path(command[0]).parent, env=child_environment(),
        stdin=subprocess.DEVNULL, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
        creationflags=flags)


def trial_start(program: Path, version: str, timeout: float = 240):
    """Start the new copy once: right version, and every part loads."""
    try:
        reported = _run([str(program), "--version"], 60).stdout.strip()
        if reported != version:
            raise UpdateError(
                "The new copy reports version %r, not %s." % (reported, version))
        checked = _run([str(program), "--self-check"], timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise UpdateError("The new copy did not start: %s" % exc) from exc
    if checked.returncode:
        raise UpdateError("The new copy failed its self-check.")


def prepare(release, progress, cancel=None, target=None) -> Staged:
    """Download, check, unpack and test-start *release* beside *target*."""
    program = target or executable()
    folder = program.parent / (STAGING_PREFIX + release.version)
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir()
    try:
        progress(0, 0, "Reading the checksum")
        digest = expected_digest(release)
        archive = download(release, folder, digest, progress, cancel)
        bundle = unpack(archive, folder / "files", progress, cancel)
        archive.unlink()
        new_program = bundle_executable(bundle)
        _check(cancel)
        progress(0, 0, "Starting the new version once")
        trial_start(new_program, release.version)
        _check(cancel)
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return Staged(folder, bundle, new_program, release.version)


def pairs_for(bundle: Path, program: Path):
    """``[(new file, file it replaces)]``."""
    if bundle.is_dir():
        return [(entry, program.parent / entry.name)
                for entry in sorted(bundle.iterdir())]
    return [(bundle, program)]


def write_plan(staged: Staged, program: Path, pid: int) -> Path:
    plan = {
        "pid": pid,
        "version": staged.version,
        "restart": str(program),
        "result": str(program.parent / RESULT_FILE),
        "pairs": [[str(new), str(old)]
                  for new, old in pairs_for(staged.bundle, program)],
    }
    path = staged.folder / PLAN_FILE
    path.write_text(json.dumps(plan, indent=1), encoding="utf-8")
    return path


def _start_detached(command, cwd):
    options = dict(cwd=str(cwd), env=child_environment(), close_fds=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    if sys.platform == "win32":
        options["creationflags"] = (subprocess.DETACHED_PROCESS
                                    | subprocess.CREATE_NEW_PROCESS_GROUP)
    else:
        options["start_new_session"] = True
    return subprocess.Popen([str(part) for part in command], **options)


def hand_over(staged: Staged, program=None, pid=None):
    """Start the staged copy, which installs itself once this one exits."""
    program = program or executable()
    plan = write_plan(staged, program, os.getpid() if pid is None else pid)
    return _start_detached(
        [staged.executable, APPLY_COMMAND, plan], staged.folder)


# -- run by the staged copy --------------------------------------------------

def wait_for_exit(pid: int, timeout: float = 120) -> bool:
    deadline = time.monotonic() + timeout
    if sys.platform == "win32":
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.OpenProcess.restype = ctypes.c_void_p
        handle = kernel32.OpenProcess(0x00100000, False, pid)
        if not handle:
            return True
        try:
            return kernel32.WaitForSingleObject(
                ctypes.c_void_p(handle), int(timeout * 1000)) == 0
        finally:
            kernel32.CloseHandle(ctypes.c_void_p(handle))
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            pass
        time.sleep(0.2)
    return False


def _retry(action, attempts: int = 40, delay: float = 0.25):
    """Windows briefly holds a file that a scanner or Explorer is reading."""
    for attempt in range(attempts):
        try:
            return action()
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(delay)


def _remove(path: Path):
    if path.is_dir() and not path.is_symlink():
        _retry(lambda: shutil.rmtree(path))
    elif path.exists() or path.is_symlink():
        _retry(path.unlink)


def _copy(source: Path, target: Path):
    if source.is_dir():
        shutil.copytree(source, target)
    else:
        shutil.copy2(source, target)


def swap(pairs):
    """Put every new file in place, or put every old one back."""
    staged = []
    for new, live in pairs:
        landing = live.with_name(live.name + NEW_SUFFIX)
        for leftover in (landing, live.with_name(live.name + OLD_SUFFIX)):
            _remove(leftover)
        _copy(new, landing)
        staged.append((landing, live))
    swapped = []
    try:
        for landing, live in staged:
            old = live.with_name(live.name + OLD_SUFFIX)
            existed = live.exists()
            if existed:
                _retry(lambda: os.replace(live, old))
            swapped.append((live, old, existed))
            _retry(lambda: os.replace(landing, live))
    except BaseException:
        for live, old, existed in reversed(swapped):
            if live.exists():
                _remove(live)
            if existed and old.exists():
                _retry(lambda: os.replace(old, live))
        for landing, _live in staged:
            _remove(landing)
        raise


def apply(plan_path) -> int:
    """Install a staged release, then start whichever version is in place."""
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    restart = Path(plan["restart"])
    result = {"version": plan["version"], "ok": False}
    try:
        if not wait_for_exit(int(plan["pid"])):
            raise UpdateError("The old version did not close.")
        swap([(Path(new), Path(old)) for new, old in plan["pairs"]])
        result["ok"] = True
    except Exception as exc:
        result["error"] = str(exc) or exc.__class__.__name__
    try:
        Path(plan["result"]).write_text(json.dumps(result), encoding="utf-8")
    except OSError:
        pass
    _start_detached([restart], restart.parent)
    return 0 if result["ok"] else 1


# -- run by the installed copy at start-up -----------------------------------

def take_result(folder=None):
    """What the last update did, once; ``None`` when nothing happened."""
    path = Path(folder or executable().parent) / RESULT_FILE
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
        path.unlink()
    except (OSError, ValueError):
        return None
    return result if isinstance(result, dict) else None


def clean_leftovers(folder=None):
    """Remove what an earlier update left behind; retried next start."""
    folder = Path(folder or executable().parent)
    try:
        entries = list(folder.iterdir())
    except OSError:
        return
    for entry in entries:
        name = entry.name
        if (name.endswith(OLD_SUFFIX) or name.endswith(NEW_SUFFIX)
                or (name.startswith(STAGING_PREFIX) and entry.is_dir())):
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry, ignore_errors=True)
            else:
                try:
                    entry.unlink()
                except OSError:
                    pass
