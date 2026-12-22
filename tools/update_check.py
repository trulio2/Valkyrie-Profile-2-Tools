# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Check GitHub Releases for a newer packaged build of these tools."""

from __future__ import annotations

import json
import os
import queue
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Optional

from . import app_meta


TIMEOUT_SECONDS = 5
USER_AGENT = "%s/%s" % (app_meta.PROJECT_NAME, app_meta.VERSION)
RESPONSE_LIMIT = 2 * 1024 * 1024
API_OVERRIDE = "VP2_UPDATE_API"
CHECKSUMS = "SHA256SUMS"
RECENT_RELEASES = 20
_VERSION_RE = re.compile(r"^\d+(?:\.\d+)*$")

AVAILABLE = "available"
CURRENT = "current"
FAILED = "failed"


@dataclass(frozen=True)
class ReleaseInfo:
    tag: str
    version: str
    html_url: str
    parts: tuple
    asset_name: str = ""
    asset_url: str = ""
    asset_size: int = 0
    sums_url: str = ""


@dataclass(frozen=True)
class CheckResult:
    state: str
    release: Optional[ReleaseInfo] = None


def _owner_repo(project_url: str) -> str:
    return "/".join(project_url.rstrip("/").split("/")[-2:])


def parse_version(tag: str) -> Optional[tuple]:
    body = tag.strip().lstrip("vV")
    if not _VERSION_RE.match(body):
        return None
    return tuple(int(piece) for piece in body.split("."))


def is_newer(release: ReleaseInfo, current: tuple) -> bool:
    return release.parts > current


def current_version_tuple() -> tuple:
    parsed = parse_version(app_meta.VERSION)
    return parsed or (0,)


def _releases_api() -> str:
    return "https://api.github.com/repos/%s/releases" % _owner_repo(
        app_meta.PROJECT_URL)


def latest_release_url() -> str:
    return os.environ.get(API_OVERRIDE) or _releases_api() + "/latest"


def recent_releases_url() -> str:
    override = os.environ.get(API_OVERRIDE)
    if override:
        return override.rsplit("/", 1)[0] + "/recent"
    return _releases_api() + "?per_page=%d" % RECENT_RELEASES


def release_tag(version: str = app_meta.VERSION) -> str:
    return "v" + version


def platform_package(version: str, platform: str = sys.platform):
    """The release asset this platform installs, or ``None``."""
    if platform == "win32":
        return "ValkyrieProfile2-Tools-%s-windows-x64.zip" % version
    if platform.startswith("linux"):
        return "ValkyrieProfile2-Tools-%s-linux-x64.tar.gz" % version
    return None


def trusted_download(url: str) -> bool:
    """Only this project's own release downloads are fetched."""
    override = os.environ.get(API_OVERRIDE)
    if override:
        base = urllib.parse.urlsplit(override)
        return urllib.parse.urlsplit(url)[:2] == base[:2]
    prefix = "%s/releases/download/" % app_meta.PROJECT_URL.rstrip("/")
    return url.startswith(prefix)


def _asset(data: dict, name: str) -> Optional[dict]:
    assets = data.get("assets")
    if not isinstance(assets, list):
        return None
    for asset in assets:
        if isinstance(asset, dict) and asset.get("name") == name:
            url = asset.get("browser_download_url")
            if isinstance(url, str) and trusted_download(url):
                return asset
    return None


def release_from(data: dict, platform: str = sys.platform):
    """Read one release answer; ``None`` when it is not a usable release."""
    if not isinstance(data, dict) or data.get("draft") or data.get(
            "prerelease"):
        return None
    tag = (data.get("tag_name") or "").strip()
    html_url = (data.get("html_url") or "").strip()
    parts = parse_version(tag)
    if not parts or not html_url:
        return None
    version = tag.lstrip("vV")
    package = platform_package(version, platform)
    asset = _asset(data, package) if package else None
    sums = _asset(data, CHECKSUMS)
    size = asset.get("size") if asset else 0
    return ReleaseInfo(
        tag=tag, version=version, html_url=html_url, parts=parts,
        asset_name=package if asset else "",
        asset_url=asset["browser_download_url"] if asset else "",
        asset_size=size if isinstance(size, int) and size > 0 else 0,
        sums_url=sums["browser_download_url"] if sums else "",
    )


def read_answer(url: str, timeout: float = TIMEOUT_SECONDS):
    """The decoded API answer at *url*, or ``None``."""
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                return None
            body = response.read(RESPONSE_LIMIT + 1)
        if len(body) > RESPONSE_LIMIT:
            return None
        return json.loads(body)
    except (urllib.error.URLError, urllib.error.HTTPError,
            TimeoutError, OSError, json.JSONDecodeError, ValueError):
        return None


def asset(data: dict, name: str) -> Optional[dict]:
    """The trusted release asset called *name*, or ``None``."""
    return _asset(data, name)


def recent_releases() -> Optional[list]:
    """Published releases, newest version first, or ``None``."""
    data = read_answer(recent_releases_url())
    if not isinstance(data, list):
        return None
    found = [(parse_version(str(item.get("tag_name") or "")), item)
             for item in data if isinstance(item, dict)
             and not item.get("draft") and not item.get("prerelease")]
    return [item for parts, item in sorted(
        (pair for pair in found if pair[0]),
        key=lambda pair: pair[0], reverse=True)]


def check_latest() -> CheckResult:
    """Ask once; the answer says whether a newer release exists."""
    data = read_answer(latest_release_url())
    if data is None:
        return CheckResult(FAILED)

    release = release_from(data)
    if release is None:
        return CheckResult(FAILED)
    if not is_newer(release, current_version_tuple()):
        return CheckResult(CURRENT, release)
    return CheckResult(AVAILABLE, release)


def fetch_latest_release() -> Optional[ReleaseInfo]:
    """Return the latest release if it is newer than the running build."""
    result = check_latest()
    return result.release if result.state == AVAILABLE else None


def worker(sink: "queue.Queue[CheckResult]") -> None:
    """Background entry point: check once and post the result to *sink*."""
    try:
        sink.put(check_latest())
    except BaseException:                       # pragma: no cover - safety net
        sink.put(CheckResult(FAILED))


def is_release_build() -> bool:
    """``True`` when the process is the packaged PyInstaller binary."""
    return bool(getattr(sys, "frozen", False))
