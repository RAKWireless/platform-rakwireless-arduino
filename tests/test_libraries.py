"""
Library dependencies limited to one platform, installed by PlatformIO for
several environments in one process. Downloads a library, so it only runs with
RAK_ARDUINO_NETWORK_TESTS=1.
"""

import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# See test_platform.py.
sys.path = [p for p in sys.path if os.path.abspath(p or os.curdir) != ROOT]

# pylint: disable=wrong-import-position
from platformio.package.commands import install
from platformio.platform.factory import PlatformFactory
from platformio.project.config import ProjectConfig


@unittest.skipUnless(os.environ.get("RAK_ARDUINO_NETWORK_TESTS"), "needs RAK_ARDUINO_NETWORK_TESTS=1")
class LimitedDependencies(unittest.TestCase):

    def test_dependencies_follow_the_upstream_platform(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        project = os.path.join(folder, "project")
        shutil.copytree(os.path.join(ROOT, "tests", "projects", "limited-deps"), project,
                        ignore=shutil.ignore_patterns(".pio"))
        ini = os.path.join(project, "platformio.ini")
        with open(ini, encoding="utf-8") as f:
            text = f.read()
        with open(ini, "w", encoding="utf-8") as f:
            f.write(text.replace("symlink://../../..", ROOT))

        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(project)
        config = ProjectConfig.get_instance()
        for env in config.envs():
            # What `pio run` does for each environment, without downloading
            # its toolchain: configure the platform, then install libraries.
            PlatformFactory.from_env(env)
            install._install_project_env_libraries(env, {"silent": True})  # pylint: disable=protected-access

        for env in config.envs():
            with self.subTest(env=env):
                installed = os.listdir(os.path.join(project, ".pio", "libdeps", env))
                self.assertTrue(any(name.startswith("needs-") for name in installed))
                self.assertEqual("ArduinoJson" in installed, env.endswith("_match"))


if __name__ == "__main__":
    unittest.main()
