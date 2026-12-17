import os
import sys

from platformio import fs
from platformio.compat import load_python_module
from platformio.exception import UserSideException
from platformio.platform.base import PlatformBase
from platformio.platform.board import PlatformBoardConfig

ROOT = os.path.dirname(os.path.abspath(__file__))
BOARDS_DIR = os.path.join(ROOT, "boards")
VARIANTS_DIR = os.path.join(ROOT, "variants")
UPSTREAM_DIR = os.path.join(ROOT, "upstream")

# The PlatformIO name of the upstream platform used last in this process.
# When PlatformIO installs an environment's libraries it creates a new platform
# object, never tells it the environment, and skips every library dependency
# limited to another platform name. It does so right after configuring the same
# environment, so the last name is the right one.
LAST_NAME_ENV = "RAK_ARDUINO_LAST_PLATFORM"


class PlatformSetupError(UserSideException):
    """PlatformIO prints it as its name and message, without a traceback."""


def check_upstream(folder):
    """Stop early when the platform was installed without its submodules."""
    path = os.path.join(UPSTREAM_DIR, folder)
    missing = [path] if not os.path.isfile(os.path.join(path, "platform.json")) else []
    gitmodules = os.path.join(path, ".gitmodules")
    if not missing and os.path.isfile(gitmodules):
        with open(gitmodules, encoding="utf-8") as f:
            nested = [line.split("=", 1)[1].strip() for line in f if line.strip().startswith("path")]
        for item in nested:
            item = os.path.join(path, *item.split("/"))
            if not os.path.isdir(item) or not os.listdir(item):
                missing.append(item)
    if missing:
        raise PlatformSetupError(
            "%s is empty. This platform needs its Git submodules, which GitHub's source archives "
            "leave out. Install it from its Git URL: platform = "
            "https://github.com/RAKWireless/platform-rakwireless-arduino.git#vX.Y.Z. "
            "In a clone, run: git submodule update --init --recursive"
            % os.path.relpath(missing[0], ROOT))


def board_ids():
    return sorted(name[:-5] for name in os.listdir(BOARDS_DIR) if name.endswith(".json"))


def delegate_class(folder):
    """The platform class of upstream/<folder>, with RAK's boards and variants.

    Everything else (packages, builder, uploads) stays the upstream platform's.
    """
    upstream_path = os.path.join(UPSTREAM_DIR, folder)
    upstream_name = fs.load_json(os.path.join(upstream_path, "platform.json"))["name"]
    module = load_python_module(
        "rak_arduino_upstream_" + folder.replace("-", "_"),
        os.path.join(upstream_path, "platform.py"))
    upstream_class = getattr(module, upstream_name.capitalize() + "Platform")

    class RakDelegatePlatform(upstream_class):

        @property
        def title(self):
            # The first line of a build log: this platform's version, then the
            # upstream one, whose version PlatformIO adds itself.
            own = fs.load_json(os.path.join(ROOT, "platform.json"))
            return "%s %s on %s" % (own["title"], own["version"], super().title)

        def get_dir(self):
            # The upstream builders, which run in the SCons process, look for
            # their own files here. Everywhere else PlatformIO looks up the
            # installed package by this folder.
            return upstream_path if "SCons" in sys.modules else ROOT

        def get_build_script(self):
            return os.path.join(upstream_path, "builder", "main.py")

        def get_boards(self, id_=None):
            if id_ is None:
                boards = {name: self._own_board(name) for name in board_ids()}
                return {name: self.get_boards(name) for name, board in boards.items()
                        if board.get("rak.upstream") == folder}
            if id_ not in self._BOARDS_CACHE and id_ in board_ids() and not self._user_board(id_):
                self._BOARDS_CACHE[id_] = self._own_board(id_)
            board = super().get_boards(id_)
            # The upstream builders put $PROJECT_DIR in front of variants_dir;
            # joining an absolute path to it leaves only the absolute path.
            build = board.manifest["build"]
            if os.path.isdir(os.path.join(VARIANTS_DIR, build.get("variant") or "-")):
                build.setdefault("variants_dir", VARIANTS_DIR)
            return board

        def _own_board(self, id_):
            board = PlatformBoardConfig(os.path.join(BOARDS_DIR, id_ + ".json"))
            board.manifest["platform"] = self.name
            return board

        def _user_board(self, id_):
            """Whether the project or the user has a board file with this id,
            which then replaces ours, as it would an upstream platform's."""
            folders = (self.config.get("platformio", "boards_dir"),
                       os.path.join(self.config.get("platformio", "core_dir"), "boards"))
            return any(os.path.isfile(os.path.join(f, id_ + ".json")) for f in folders)

    return RakDelegatePlatform


class RakwirelessarduinoPlatform(PlatformBase):
    """Becomes the upstream platform of the selected board.

    PlatformIO creates the platform object before it knows the board, and then
    calls configure_default_packages() with the environment's options. From
    that call on, this object is a RakDelegatePlatform.
    """

    @property
    def name(self):
        return os.environ.get(LAST_NAME_ENV) or self._manifest["name"]

    def is_embedded(self):
        return True

    def configure_default_packages(self, options, targets):
        board = options.get("board")
        if not board:
            raise PlatformSetupError(
                "Set `board` in [env:%s]. This platform has: %s"
                % (self.project_env, ", ".join(board_ids())))
        config = self.board_config(board)
        folder = config.get("rak.upstream", "")
        if not folder:
            raise PlatformSetupError(
                "The board file of `%s` has no \"rak\": {\"upstream\": ...} key, which names the "
                "upstream platform to build it with. Copy it from a file in %s" % (board, BOARDS_DIR))
        check_upstream(folder)

        self.__class__ = delegate_class(folder)
        self.manifest_path = os.path.join(UPSTREAM_DIR, folder, "platform.json")
        self._manifest = fs.load_json(self.manifest_path)
        # A board can take a package from another place than the upstream
        # platform does: the Mbed boards need RAK's own core.
        for package, version in config.get("rak.packages", {}).items():
            self._manifest["packages"][package]["version"] = version
        self._BOARDS_CACHE = {}
        os.environ[LAST_NAME_ENV] = self.name
        return self.configure_default_packages(options, targets)
