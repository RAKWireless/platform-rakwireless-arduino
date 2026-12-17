"""
Tests of the maintainer scripts. The one that compares RAK's repositories needs
the network, so it only runs with RAK_ARDUINO_NETWORK_TESTS=1.
"""

import importlib.util
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*parts):
    path = os.path.join(ROOT, *parts)
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHANGELOG = """# Changelog

## [1.1.0] - 2027-01-15

- `upstream/nordicnrf52`: platform-nordicnrf52 11.2.0 (`aaaaaaaa`), with a core

## [1.0.0] - Unreleased

- `upstream/nordicnrf52`: platform-nordicnrf52 11.1.0 (`1827c686`), with a core
"""


class CheckUpstream(unittest.TestCase):

    def setUp(self):
        self.tool = load("tools", "check_upstream.py")

    def errors(self, version="1.0.0", upstream="11.1.0", commit="1827c6869a03"):
        return self.tool.changelog_errors(CHANGELOG, version, [("nordicnrf52", upstream, commit)])

    def test_matching_entry(self):
        self.assertEqual(self.errors(), [])

    def test_wrong_version_commit_or_section(self):
        self.assertEqual(len(self.errors(upstream="11.1")), 1)
        self.assertEqual(len(self.errors(commit="bbbbbbbbbbbb")), 1)
        self.assertEqual(len(self.errors(version="1.1.0")), 1)
        self.assertEqual(len(self.errors(version="2.0.0")), 1)

    def test_missing_folder(self):
        self.assertEqual(len(self.tool.changelog_errors(CHANGELOG, "1.0.0", [("other", "1", "c" * 12)])), 1)


@unittest.skipUnless(os.environ.get("RAK_ARDUINO_NETWORK_TESTS"), "needs RAK_ARDUINO_NETWORK_TESTS=1")
class CheckRakBoards(unittest.TestCase):
    # Releases of RAK's BSP. 1.3.2 changed the RAK4631 variant, 1.3.3 only a library.
    URL = "https://github.com/RAKWireless/RAK-nRF52-Arduino.git"
    V1_3_1 = "07d7b94272953c54f9d4d38e3c596b3981d64a9d"
    V1_3_2 = "d0dd0e737025739cc3edd4e5d4369ef72c013487"
    V1_3_3 = "aa3db366659b3dfc55cf1eaf4800bee224b305dc"

    def setUp(self):
        with mock.patch.object(sys, "path", [os.path.join(ROOT, "tools")] + sys.path):
            self.tool = load("tools", "check_rak_boards.py")

    def test_reports_a_changed_board_file(self):
        latest, diff = self.tool.changes(self.URL, self.V1_3_1, ["variants"], self.V1_3_2)
        self.assertIn(self.V1_3_2, latest)
        self.assertIn("+++ b/variants/WisCore_RAK4631_Board/variant.h", diff)

    def test_ignores_changes_elsewhere(self):
        self.assertEqual(self.tool.changes(self.URL, self.V1_3_2, ["variants"], self.V1_3_3)[1], "")
        self.assertNotEqual(self.tool.changes(self.URL, self.V1_3_2, ["."], self.V1_3_3)[1], "")

    def test_a_change_fails_the_run(self):
        self.tool.SOURCES = [(self.URL, self.V1_3_1, ["variants"])]
        self.assertEqual(self.tool.main(), 1)


class ReleaseCheck(unittest.TestCase):

    def setUp(self):
        self.tool = load(".github", "scripts", "release_check.py")

    def test_notes_hold_only_the_section_of_the_version(self):
        errors, notes = self.tool.check("v1.1.0", {"version": "1.1.0"}, CHANGELOG)
        self.assertEqual(errors, [])
        self.assertIn("11.2.0", notes)
        self.assertNotIn("11.1.0", notes)
        self.assertIn("platform-rakwireless-arduino.git#v1.1.0", notes)

    def test_refuses_another_tag_an_undated_section_or_none(self):
        self.assertTrue(self.tool.check("v1.1.1", {"version": "1.1.0"}, CHANGELOG)[0])
        self.assertTrue(self.tool.check("v1.0.0", {"version": "1.0.0"}, CHANGELOG)[0])
        self.assertTrue(self.tool.check("v3.0.0", {"version": "3.0.0"}, CHANGELOG)[0])


if __name__ == "__main__":
    unittest.main()
