# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Each injected routine owns its own part of the shared code region."""

import unittest
from unittest import mock

from tools.cheat_patcher import build, elf, injected_code
from tools.cheat_patcher.cheats import add_characters, join_level_1
from tests.test_cheat_disable_anti_cheat import make_executable


class RoutineRegionTests(unittest.TestCase):
    def test_no_two_cheats_write_the_same_address(self):
        executable, _ = make_executable()
        real = elf.inject_load_segment
        owners = {}
        overrides = {address for address, _, _
                     in join_level_1.ADD_CHARACTERS_LEVEL_OVERRIDES}
        for name, module in build.PATCHERS.items():
            if name in build.SUPERSEDED_BY:
                continue
            for path, patch in getattr(module, "ISO_FILE_PATCHERS", ()):
                self.assertEqual(injected_code.EXECUTABLE_PATH, path)

                def record(data, address, payload, expected=None):
                    for word in range(address, address + len(payload), 4):
                        owners.setdefault(word, set()).add(name)
                    return real(data, address, payload, expected)

                with mock.patch.object(elf, "inject_load_segment", record):
                    patch(executable)
        shared = {word for word, names in owners.items() if len(names) > 1}
        self.assertTrue(owners)
        self.assertEqual(overrides, shared)
        self.assertTrue(all(owners[word] == {"add-characters", "join-level-1"}
                            for word in shared))
        self.assertIn(add_characters.INJECT_ADDRESS, owners)


if __name__ == "__main__":
    unittest.main()
