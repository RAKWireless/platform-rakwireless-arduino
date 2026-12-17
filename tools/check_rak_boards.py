#!/usr/bin/env python3
"""
Check whether RAK has changed the board files that some of ours come from. If
so, print the changes and exit with 1.

    python tools/check_rak_boards.py

When our files have been brought into line, or need no change, record the latest
commit here: WISBLOCK_COMMIT in rak_sketches.py, BSP_COMMIT below.
"""

import subprocess
import sys
import tempfile

from rak_sketches import WISBLOCK_COMMIT

# RAK's Arduino core for the nRF52, release 1.3.3.
BSP_COMMIT = "aa3db366659b3dfc55cf1eaf4800bee224b305dc"

# (repository, commit our files were last compared with, paths). The paths hold
# every board, so that a new one shows up too.
SOURCES = [
    ("https://github.com/RAKWireless/WisBlock.git", WISBLOCK_COMMIT,
     ["PlatformIO/RAK_PATCH_V2/rakwireless"]),
    ("https://github.com/RAKWireless/RAK-nRF52-Arduino.git", BSP_COMMIT,
     ["boards.txt", "variants"]),
]


def changes(url, recorded, paths, latest="HEAD"):
    """The latest commit, and what changed in `paths` since the recorded one."""
    with tempfile.TemporaryDirectory() as folder:
        def git(*args):
            return subprocess.run(("git",) + args, cwd=folder, check=True, stdout=subprocess.PIPE,
                                  encoding="utf-8", errors="replace").stdout

        git("init", "--quiet")
        git("remote", "add", "origin", url)
        # Without the file contents: the WisBlock repository is large, and git
        # fetches the few files that differ when it needs them.
        git("fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin",
            recorded, "%s:refs/heads/latest" % latest)
        return (git("log", "-1", "--format=%H of %cs", "latest").strip(),
                git("diff", "--no-renames", recorded, "latest", "--", *paths))


def main():
    changed = False
    for url, recorded, paths in SOURCES:
        latest, diff = changes(url, recorded, paths)
        print("%s\n    recorded %s\n    latest   %s\n    %s: %s"
              % (url, recorded, latest, ", ".join(paths), "CHANGED" if diff else "no changes"))
        if diff:
            print("\n%s" % diff)
            changed = True
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
