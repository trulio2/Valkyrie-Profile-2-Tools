# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only

"""Content-addressed store for compressor output."""

import hashlib
import os

SEED_SETTING = "VP2_BUILD_SEED"
RECORD_SETTING = "VP2_CACHE_RECORD"


def name(namespace, source, *parameters):
    """The store name for *source* compressed under these parameters."""
    digest = hashlib.sha256()
    digest.update(namespace.encode("ascii"))
    digest.update(b"\0")
    for parameter in parameters:
        digest.update(b"%d\0" % (parameter,))
    digest.update(bytes(source))
    return digest.hexdigest()


def path(store, key):
    return os.path.join(store, key[:2], key + ".slz")


def read(store, key):
    try:
        with open(path(store, key), "rb") as source:
            return source.read()
    except FileNotFoundError:
        return None


def write(store, key, blob):
    destination = path(store, key)
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    temporary = destination + ".tmp"
    with open(temporary, "wb") as output:
        output.write(blob)
    os.replace(temporary, destination)


def resolve(explicit, default, variable):
    if explicit is not None:
        return explicit
    setting = os.environ.get(variable)
    if setting == "0":
        return ""
    if setting:
        return setting
    return default


def seed_folders(kind):
    """The downloaded seed folders holding *kind* entries."""
    setting = os.environ.get(SEED_SETTING)
    if setting == "0":
        return ()
    if setting:
        root = setting
    else:
        from .paths import SEED_ROOT
        root = os.fspath(SEED_ROOT)
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return ()
    return tuple(os.path.join(root, name, kind) for name in names
                 if not name.startswith(".")
                 and os.path.isdir(os.path.join(root, name, kind)))


def reproduces(blob, source, mode, next_offset=0, body_size=None):
    """Whether *blob* is a complete SLZ stream that expands to *source*."""
    import struct
    from . import slz

    if len(blob) < 16 or blob[:3] != b"SLZ" or blob[3] != mode:
        return False
    body, size, offset = struct.unpack_from("<III", blob, 4)
    if (body != len(blob) - 16 or size != len(source)
            or offset != next_offset
            or (body_size is not None and body != body_size)):
        return False
    try:
        return slz.decompress(blob) == bytes(source)
    except (ValueError, IndexError, struct.error):
        return False


def _lookup(store, key, produce, seeds, checked, accept):
    for seed in seeds:
        blob = read(seed, key)
        if blob is not None:
            return blob
    blob = read(store, key)
    if blob is not None:
        return blob
    for seed in checked:
        blob = read(seed, key)
        if blob is not None and accept is not None and accept(blob):
            return blob
    blob = produce()
    write(store, key, blob)
    return blob


def cached(store, key, produce, seeds=(), checked=(), accept=None,
           kind=None):
    blob = _lookup(store, key, produce, seeds, checked, accept)
    record = os.environ.get(RECORD_SETTING)
    if record and kind is not None:
        folder = os.path.join(record, kind)
        if not os.path.exists(path(folder, key)):
            write(folder, key, blob)
    return blob
