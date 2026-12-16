# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Apply the supported ISO patches in one copy-and-verify transaction."""

import contextlib
from dataclasses import dataclass
import os
from pathlib import Path
from types import SimpleNamespace
from typing import Optional

from . import deferral, iso9660, triace
from .cheats import (
    add_characters,
    all_items_99,
    angel_slayer,
    angel_slayer_passive,
    battle_anti_freeze,
    battle_menu_always,
    character_limit_36,
    disable_anti_cheat,
    drop_rate_100,
    dupe_attacks,
    equip_everything,
    ether_set_effects,
    infinite_ap_attacks,
    heavenly_punishment_15_ap,
    hold_circle_float,
    join_all_unlocked,
    join_level_1,
    negate_encounters,
    no_limit_sealstone_withdrawals,
    restore_all_sealstones,
    skill_points_99,
    stop_removing_characters,
    unlocked_items_99,
)


PATCHERS = {
    "add-characters": add_characters,
    "angel-slayer": angel_slayer,
    "angel-slayer-passive": angel_slayer_passive,
    "equip-everything": equip_everything,
    "99-skill-points": skill_points_99,
    "battle-anti-freeze": battle_anti_freeze,
    "battle-menu-always": battle_menu_always,
    "36-character-limit": character_limit_36,
    "infinite-ap-attacks": infinite_ap_attacks,
    "dupe-attacks": dupe_attacks,
    "100-percent-drop-rate": drop_rate_100,
    "negate-encounters": negate_encounters,
    "hold-circle-float": hold_circle_float,
    "disable-anti-cheat": disable_anti_cheat,
    "stop-removing-characters": stop_removing_characters,
    "join-all-unlocked": join_all_unlocked,
    "join-level-1": join_level_1,
    "ether-set-effects": ether_set_effects,
    "heavenly-punishment-15-ap": heavenly_punishment_15_ap,
    "restore-all-sealstones": restore_all_sealstones,
    "no-limit-sealstone-withdrawals": no_limit_sealstone_withdrawals,
    "all-items-99": all_items_99,
    "unlocked-items-99": unlocked_items_99,
}

# The item-count cheats share one hook.  Keep the broader one when both are
# selected, since only one routine can occupy that hook.
SUPERSEDED_BY = {"unlocked-items-99": "all-items-99"}


def _anti_cheat_patcher(patcher, corrupt_save):
    battle = patcher.BATTLE_RESOURCE
    resources = tuple(
        (number, patch) for number, patch in patcher.RESOURCE_PATCHERS
        if number != battle
        and (corrupt_save
             or patch is not patcher.patch_memory_card_resource)
    )
    battle_patcher = patcher.patch_battle_resource
    if corrupt_save:
        battle_patcher = lambda resource: patcher.patch_battle_resource(
            resource, patcher.ALL_BATTLE_PATCHES)
    resources += ((battle, battle_patcher),)
    return SimpleNamespace(
        RESOURCE_PATCHERS=resources,
        ISO_FILE_PATCHERS=patcher.ISO_FILE_PATCHERS,
        combine_details=patcher.combine_details,
    )


@dataclass(frozen=True)
class AppliedPatch:
    name: str
    resource: Optional[int]
    iso_offset: Optional[int]
    details: object


@dataclass(frozen=True)
class BuildResult:
    output: Path
    patches: tuple


@dataclass(frozen=True)
class Plan:
    index: object
    resources: dict
    files: dict
    writes: tuple
    patches: tuple


def default_output_path(source):
    """Where a patched image goes when the caller does not say."""
    from ..scripts.paths import output_root

    source = Path(source)
    return output_root() / (source.stem + "-cheat-patched.iso")


def _selected_patchers(selected):
    names = tuple(selected) if selected else tuple(PATCHERS)
    if len(set(names)) != len(names):
        raise ValueError("the same patch was selected more than once")
    unknown = [name for name in names if name not in PATCHERS]
    if unknown:
        raise ValueError("unknown patch: %s" % ", ".join(unknown))
    if not names:
        raise ValueError("select at least one patch")
    chosen = set(names)
    for name, broader in SUPERSEDED_BY.items():
        if name in chosen and broader in chosen:
            chosen.discard(name)
    return [(name, PATCHERS[name]) for name in names if name in chosen]


def _resource_patchers(patcher):
    if hasattr(patcher, "RESOURCE_PATCHERS"):
        return patcher.RESOURCE_PATCHERS
    return ((patcher.RESOURCE, patcher.patch_resource),)


def _read_iso_file(handle, path):
    extent = iso9660.locate_file(handle, path)
    handle.seek(extent.offset)
    data = handle.read(extent.size)
    if len(data) != extent.size:
        raise ValueError("ISO9660 file extends past the end of the image: %s" % path)
    return extent, data


COPY_CHUNK = 8 * 1024 * 1024


def _copy_with_progress(source, target, say):
    """`shutil.copyfile` that reports progress."""
    total = source.stat().st_size
    done = last = 0
    with source.open("rb") as reader, target.open("wb") as writer:
        while True:
            chunk = reader.read(COPY_CHUNK)
            if not chunk:
                break
            writer.write(chunk)
            done += len(chunk)
            percent = done * 100 // total if total else 100
            if percent != last:
                say("copy: %d%%" % percent)
                last = percent


def _patchers_for(selected, extra_patchers, corrupt_save):
    patchers = _selected_patchers(selected) + list(extra_patchers)
    return [
        ((name, _anti_cheat_patcher(patcher, corrupt_save))
         if name == "disable-anti-cheat"
         else (name, patcher))
        for name, patcher in patchers
    ]


def plan_patches(source, selected=None, progress=None, extra_patchers=(),
                 corrupt_save=True):
    say = progress if progress is not None else (lambda message: None)
    patchers = _patchers_for(selected, extra_patchers, corrupt_save)
    touches = [resource for _, patcher in patchers
               for resource, _ in _resource_patchers(patcher)]
    shared = {resource for resource in touches if touches.count(resource) > 1}
    opened = (contextlib.nullcontext(source) if hasattr(source, "read")
              else Path(source).open("rb"))
    with opened as source_handle:
        with deferral.Session() as session:
            plan = _plan(source_handle, patchers, say, session, shared)
        unfinished = session.unfinished()
        if unfinished:
            with deferral.Session() as session:
                plan = _plan(source_handle, patchers, (lambda message: None),
                             session, shared - unfinished)
            if session.unfinished():
                raise ValueError("a deferred stream was never compressed")
    return plan


def _plan(source_handle, patchers, say, session, batched):
    resource_states = {}
    file_states = {}
    pending = []
    last = {}
    for position, resource in enumerate(
            resource for _, patcher in patchers
            for resource, _ in _resource_patchers(patcher)):
        last[resource] = position
    position = -1
    source_index = triace.read_index(source_handle)
    for name, patcher in patchers:
        say("patch: reading and rebuilding %s" % name)
        resource_details = []
        file_details = []
        touched_resources = []
        for resource, patch_resource in _resource_patchers(patcher):
            position += 1
            if resource not in resource_states:
                iso_offset, allocation = source_index.extent(resource)
                original = triace.read_resource(
                    source_handle, source_index, resource
                )
                resource_states[resource] = {
                    "offset": iso_offset,
                    "allocation": allocation,
                    "original": original,
                    "current": original,
                }
            state = resource_states[resource]
            session.begin(resource, resource in batched
                          and position != last[resource])
            try:
                details = patch_resource(state["current"])
            finally:
                session.end()
            if (details.allocation_size != state["allocation"] or
                    len(details.data) != state["allocation"]):
                raise ValueError(
                    "resource %d allocation changed unexpectedly" % resource
                )
            state["current"] = details.data
            resource_details.append(details)
            touched_resources.append(resource)

        for path, patch_file in getattr(patcher, "ISO_FILE_PATCHERS", ()):
            key = path.upper()
            if key not in file_states:
                extent, original = _read_iso_file(source_handle, path)
                source_handle.seek(extent.offset + extent.size)
                slack = source_handle.read(
                    extent.allocation_size - extent.size
                )
                if (len(slack) != extent.allocation_size - extent.size or
                        any(slack)):
                    raise ValueError(
                        "ISO9660 file has nonzero or truncated allocation "
                        "slack: %s" % path
                    )
                file_states[key] = {
                    "path": path,
                    "extent": extent,
                    "original": original,
                    "current": original,
                }
            state = file_states[key]
            details = patch_file(state["current"])
            if (details.allocation_size != len(details.data) or
                    not len(state["current"]) <= len(details.data)
                    <= state["extent"].allocation_size):
                raise ValueError(
                    "ISO9660 file exceeded its fixed allocation: %s" % path
                )
            state["current"] = details.data
            file_details.append(details)

        if hasattr(patcher, "combine_details"):
            details = patcher.combine_details(
                resource_details, file_details
            )
        else:
            details = resource_details[0]
        resource = (touched_resources[0]
                    if len(touched_resources) == 1 and not file_details
                    else None)
        iso_offset = (resource_states[resource]["offset"]
                      if resource is not None else None)
        pending.append((name, resource, iso_offset, details))

    writes = [(state["offset"], state["current"])
              for state in resource_states.values()]
    for state in file_states.values():
        writes.append((state["extent"].offset, state["current"]))
        if len(state["current"]) != state["extent"].size:
            writes.extend(iso9660.file_size_writes(
                state["extent"], len(state["current"])))
    return Plan(
        index=source_index,
        resources=resource_states,
        files=file_states,
        writes=tuple(sorted(writes)),
        patches=tuple(AppliedPatch(name, resource, iso_offset, details)
                      for name, resource, iso_offset, details in pending),
    )


def build_iso(source, output=None, selected=None, progress=None,
              extra_patchers=(), corrupt_save=True):
    say = progress if progress is not None else (lambda message: None)
    source = Path(source).expanduser().resolve()
    output = (Path(output).expanduser().resolve()
              if output else default_output_path(source))
    if not source.is_file():
        raise ValueError("source ISO does not exist: %s" % source)
    if source == output:
        raise ValueError("output must be different from the source ISO")
    if output.exists():
        raise ValueError("output already exists; refusing to overwrite: %s" % output)
    partial = output.with_name(output.name + ".partial")
    if partial.exists():
        raise ValueError("partial output already exists; remove it first: %s" % partial)

    plan = plan_patches(source, selected, say, extra_patchers, corrupt_save)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        say("copy: 0%")
        _copy_with_progress(source, partial, say)
        say("write: applying %d patch(es)" % len(plan.patches))
        with partial.open("r+b") as candidate_handle:
            for offset, data in plan.writes:
                candidate_handle.seek(offset)
                candidate_handle.write(data)
            candidate_handle.flush()
            os.fsync(candidate_handle.fileno())

        say("verify: reading every patched region back from disk")
        with partial.open("rb") as candidate_handle:
            candidate_index = triace.read_index(candidate_handle)
            if candidate_index != plan.index:
                raise ValueError("ISO resource index changed during patching")
            for resource, state in plan.resources.items():
                candidate = triace.read_resource(
                    candidate_handle, candidate_index, resource
                )
                if candidate != state["current"]:
                    raise ValueError(
                        "resource %d did not read back byte-for-byte"
                        % resource
                    )
            for state in plan.files.values():
                extent, candidate = _read_iso_file(
                    candidate_handle, state["path"]
                )
                original_extent = state["extent"]
                if (extent.path != original_extent.path or
                        extent.offset != original_extent.offset or
                        extent.allocation_size != original_extent.allocation_size or
                        extent.record_offset != original_extent.record_offset or
                        extent.size != len(state["current"])):
                    raise ValueError(
                        "ISO9660 file extent changed: %s" % state["path"]
                    )
                if candidate != state["current"]:
                    raise ValueError(
                        "ISO9660 file did not read back byte-for-byte: %s"
                        % state["path"]
                    )
        if partial.stat().st_size != source.stat().st_size:
            raise ValueError("output ISO size differs from source")
        partial.replace(output)
        say("wrote %s" % output)
    except Exception:
        partial.unlink(missing_ok=True)
        raise

    return BuildResult(output=output, patches=plan.patches)
