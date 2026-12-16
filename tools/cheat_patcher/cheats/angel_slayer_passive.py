# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Give Angel Slayer the HP-recovery passive effect."""

from . import _overlay_patch


RESOURCE = 3
LABEL = "Angel Slayer Passive Effect"
PATCHES = ((0x0031528C, 0x000000AF, 0x00000005),)


def patch_resource(resource):
    return _overlay_patch.patch_resource3_words(resource, LABEL, PATCHES)
