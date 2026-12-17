"""
Tests of platform.py on real PlatformIO objects. No downloads.

    ~/.platformio/penv/bin/python -m unittest discover -s tests
"""

import contextlib
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# `python -m unittest` puts the current folder first in the import path, where
# this repository's platform.py would hide Python's platform module.
sys.path = [p for p in sys.path if os.path.abspath(p or os.curdir) != ROOT]

# pylint: disable=wrong-import-position
from platformio.device.monitor.filters import base as monitor_filters
from platformio.exception import UserSideException
from platformio.platform.exception import UnknownBoard
from platformio.platform.factory import PlatformFactory
from platformio.project.config import ProjectConfig

LAST_NAME_ENV = "RAK_ARDUINO_LAST_PLATFORM"

# board: (upstream folder, PlatformIO platform name, variant, packages a build installs)
NRF52 = ("nordicnrf52", "nordicnrf52", "rak4630",
         {"framework-arduinoadafruitnrf52", "framework-cmsis", "tool-adafruit-nrfutil",
          "tool-sreccat", "toolchain-gccarmnoneeabi"})
ESP32S3 = ("espressif32-arduino3", "espressif32", "rak3112", {"framework-arduinoespressif32"})
RP2040 = ("raspberrypi", "raspberrypi", "rak11300", {"framework-arduinopico"})
MBED = ("raspberrypi", "raspberrypi", "WisBlock_RAK11300_Board",
        {"framework-arduino-mbed", "toolchain-gccarmnoneeabi"})
# RAK's Mbed core brings the pins itself.
VARIANTS_IN_THE_CORE = {"WisBlock_RAK11300_Board"}
BOARDS = {
    "rak4630": NRF52,
    "rak4631": NRF52,
    "rak3401": NRF52,
    "rak11200": ("espressif32-arduino2", "espressif32", "rak11200",
                 {"framework-arduinoespressif32", "toolchain-xtensa-esp32"}),
    "rak3112": ESP32S3,
    "rak3312": ESP32S3,
    "rak11300": RP2040,
    "rak11310": RP2040,
    "rak11300_mbed": MBED,
    "rak11310_mbed": MBED,
}


@contextlib.contextmanager
def project(ini, root=ROOT, files=None):
    """A temporary project as the current folder, with no state left from
    another one. "PLATFORM" in the ini is this platform, as a symlink."""
    folder = tempfile.mkdtemp()
    previous = os.getcwd()
    last = os.environ.pop(LAST_NAME_ENV, None)
    try:
        for name, content in dict(files or {}, **{
                "platformio.ini": ini.replace("PLATFORM", root)}).items():
            path = os.path.join(folder, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        os.chdir(folder)
        yield folder
    finally:
        os.chdir(previous)
        os.environ.pop(LAST_NAME_ENV, None)
        if last is not None:
            os.environ[LAST_NAME_ENV] = last
        shutil.rmtree(folder, ignore_errors=True)


def ini_for(*boards):
    return "".join("[env:%s]\nplatform = PLATFORM\nboard = %s\nframework = arduino\n\n" % (b, b)
                   for b in boards)


def required(platform):
    return {name for name, options in platform.packages.items() if not options.get("optional")}


class BoardFiles(unittest.TestCase):

    def test_the_boards_are_the_published_ones(self):
        with project(""):
            self.assertEqual(set(PlatformFactory.new(ROOT).get_boards()), set(BOARDS))

    def test_board_files(self):
        for board, (folder, _, variant, _) in BOARDS.items():
            with self.subTest(board=board):
                with open(os.path.join(ROOT, "boards", board + ".json"), encoding="utf-8") as f:
                    data = json.load(f)
                self.assertEqual(data["rak"]["upstream"], folder)
                self.assertEqual(data["build"]["variant"], variant)
                self.assertNotEqual(os.path.isdir(os.path.join(ROOT, "variants", variant)),
                                    variant in VARIANTS_IN_THE_CORE)
                self.assertEqual(data["frameworks"], ["arduino"])

    def test_the_readme_lists_every_board(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        for board in BOARDS:
            self.assertIn("| `%s` |" % board, readme)


class Selection(unittest.TestCase):

    def check(self, platform, board):
        folder, name, variant, packages = BOARDS[board]
        upstream = os.path.join(ROOT, "upstream", folder)
        self.assertEqual(platform.name, name)
        self.assertEqual(platform.get_build_script(), os.path.join(upstream, "builder", "main.py"))
        with open(os.path.join(upstream, "platform.json"), encoding="utf-8") as f:
            self.assertEqual(platform.version, json.load(f)["version"])
        self.assertLessEqual(packages, required(platform))
        others = {"framework-arduinoadafruitnrf52", "framework-arduinoespressif32",
                  "framework-arduinopico", "framework-arduino-mbed"} - packages
        self.assertFalse(others & required(platform))
        config = platform.board_config(board)
        self.assertEqual(config.get("platform"), name)
        self.assertEqual(config.get("build.variants_dir", None),
                         None if variant in VARIANTS_IN_THE_CORE else os.path.join(ROOT, "variants"))

    def test_every_board_becomes_its_upstream_platform(self):
        with project(ini_for(*BOARDS)):
            for board in BOARDS:
                with self.subTest(board=board):
                    self.check(PlatformFactory.from_env(board), board)

    def test_switching_back_and_forth_leaves_nothing_behind(self):
        order = ["rak4631", "rak3312", "rak11310", "rak11310_mbed", "rak11200", "rak11310", "rak4631",
                 "rak11200", "rak3312"]
        with project(ini_for(*BOARDS)):
            kept = [(board, PlatformFactory.from_env(board)) for board in order]
            for board, platform in kept:
                with self.subTest(board=board):
                    self.check(platform, board)

    def test_a_new_object_has_the_name_of_the_last_environment(self):
        # What PlatformIO's library installer sees.
        with project(ini_for("rak4631", "rak3312")):
            self.assertEqual(PlatformFactory.new(ROOT).name, "rakwireless-arduino")
            for board, name in (("rak4631", "nordicnrf52"), ("rak3312", "espressif32"),
                                ("rak4631", "nordicnrf52")):
                PlatformFactory.from_env(board)
                self.assertEqual(PlatformFactory.new(ROOT).name, name)

    def test_a_configured_platform_lists_only_its_own_boards(self):
        with project(ini_for(*BOARDS)):
            for board, expected in (("rak4631", {"rak4630", "rak4631", "rak3401"}),
                                    ("rak11200", {"rak11200"}),
                                    ("rak3112", {"rak3112", "rak3312"}),
                                    ("rak11310", {"rak11300", "rak11310", "rak11300_mbed",
                                                  "rak11310_mbed"})):
                self.assertEqual(set(PlatformFactory.from_env(board).get_boards()), expected)

    def test_the_mbed_boards_use_the_core_of_rak(self):
        def core(board):
            return PlatformFactory.from_env(board).get_package_spec("framework-arduino-mbed")

        with project(ini_for("rak11300_mbed", "rak11310_mbed", "rak11310")):
            for board in ("rak11300_mbed", "rak11310_mbed"):
                self.assertRegex(core(board).uri, r"github\.com/RAKWireless/RAK-RP-Arduino\.git#v[\d.]+$")
            self.assertIsNone(core("rak11310").uri)

    def test_a_project_can_replace_the_core(self):
        own = "https://example.com/core.git#main"
        with project(ini_for("rak11310_mbed") + "platform_packages = framework-arduino-mbed@" + own):
            spec = PlatformFactory.from_env("rak11310_mbed").get_package_spec("framework-arduino-mbed")
            self.assertTrue(spec.uri.endswith(own), spec.uri)

    def test_the_installed_package_is_found_by_its_folder(self):
        # `pio pkg list` fails otherwise.
        with project(ini_for("rak4631")):
            self.assertEqual(PlatformFactory.from_env("rak4631").get_dir(), ROOT)

    def test_the_build_log_names_both_versions(self):
        with open(os.path.join(ROOT, "platform.json"), encoding="utf-8") as f:
            version = json.load(f)["version"]
        with project(ini_for("rak4631")):
            self.assertEqual(PlatformFactory.from_env("rak4631").title,
                             "RAKwireless Arduino %s on Nordic nRF52" % version)


class ProjectBoards(unittest.TestCase):

    def board(self, **changes):
        with open(os.path.join(ROOT, "boards", "rak4631.json"), encoding="utf-8") as f:
            return dict(json.load(f), **changes)

    def test_a_project_board_file_replaces_ours(self):
        files = {"boards/rak4631.json": json.dumps(self.board(name="Mine"))}
        with project(ini_for("rak4631"), files=files):
            config = PlatformFactory.from_env("rak4631").board_config("rak4631")
            self.assertEqual(config.get("name"), "Mine")
            self.assertEqual(config.get("build.variants_dir"), os.path.join(ROOT, "variants"))

    def test_a_project_can_add_a_board(self):
        files = {"boards/carrier.json": json.dumps(self.board(name="My carrier"))}
        with project(ini_for("carrier"), files=files):
            platform = PlatformFactory.from_env("carrier")
            self.assertEqual(platform.name, "nordicnrf52")
            self.assertEqual(platform.board_config("carrier").get("name"), "My carrier")

    def test_a_project_board_without_upstream_is_explained(self):
        board = self.board()
        del board["rak"]
        with project(ini_for("carrier"), files={"boards/carrier.json": json.dumps(board)}):
            with self.assertRaisesRegex(UserSideException, "upstream"):
                PlatformFactory.from_env("carrier")


class Errors(unittest.TestCase):

    def test_no_board(self):
        with project("[env:x]\nplatform = PLATFORM\nframework = arduino\n"):
            with self.assertRaisesRegex(UserSideException, r"Set `board` in \[env:x\].*rak4631"):
                PlatformFactory.from_env("x")

    def test_unknown_board(self):
        with project(ini_for("rak9999")):
            with self.assertRaises(UnknownBoard):
                PlatformFactory.from_env("rak9999")

    def copy_without(self, *emptied):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        root = os.path.join(folder, "platform")
        os.makedirs(root)
        for name in ("platform.json", "platform.py"):
            shutil.copy(os.path.join(ROOT, name), root)
        for name in ("boards", "variants"):
            shutil.copytree(os.path.join(ROOT, name), os.path.join(root, name))
        shutil.copytree(os.path.join(ROOT, "upstream", "nordicnrf52"),
                        os.path.join(root, "upstream", "nordicnrf52"),
                        ignore=shutil.ignore_patterns("examples"))
        for path in emptied:
            path = os.path.join(root, *path.split("/"))
            shutil.rmtree(path)
            os.makedirs(path)
        return os.path.realpath(root)

    def test_complete_copy(self):
        with project(ini_for("rak4631"), root=self.copy_without()):
            self.assertEqual(PlatformFactory.from_env("rak4631").name, "nordicnrf52")

    def test_missing_submodule(self):
        with project(ini_for("rak4631"), root=self.copy_without("upstream/nordicnrf52")):
            with self.assertRaisesRegex(UserSideException, "Git URL"):
                PlatformFactory.from_env("rak4631")

    def test_missing_nested_submodule(self):
        nested = "upstream/nordicnrf52/builder/frameworks/arduino"
        with project(ini_for("rak4631"), root=self.copy_without(nested)):
            with self.assertRaisesRegex(UserSideException, "arduino is empty"):
                PlatformFactory.from_env("rak4631")


class Monitor(unittest.TestCase):

    def test_the_esp32_exception_decoder_is_available(self):
        transformations = monitor_filters.miniterm.TRANSFORMATIONS
        transformations.pop("esp32_exception_decoder", None)
        with project(ini_for("rak3312")):
            ProjectConfig.get_instance()
            monitor_filters.register_filters(platform=PlatformFactory.new(ROOT), options={
                "environment": None, "port": None, "baud": 115200, "filters": [],
                "eol": "CRLF", "quiet": True})
        self.assertIn("esp32_exception_decoder", transformations)


if __name__ == "__main__":
    unittest.main()
