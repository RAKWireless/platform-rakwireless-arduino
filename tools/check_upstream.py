#!/usr/bin/env python3
"""
Check the upstream platforms: every submodule, nested ones included, is at the
recorded commit and unmodified, and CHANGELOG.md states the versions pinned.

    python tools/check_upstream.py [--online]

With --online it also asks each upstream repository for the commit, which
proves that the commit is public and not only in this clone.
"""

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args, cwd=ROOT):
    return subprocess.run(("git",) + args, cwd=cwd, check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def submodules():
    """(path, commit, state) of every submodule. The state is " " when the
    recorded commit is checked out, "-" when nothing is and "+" for another."""
    result = []
    for line in git("submodule", "status", "--recursive").splitlines():
        commit, path = line[1:].split()[:2]
        result.append((path, commit, line[0]))
    return result


def changelog_section(text, version):
    match = re.search(r"^## \[%s\].*?$(.*?)(?=^## \[|\Z)" % re.escape(version), text, re.M | re.S)
    return match.group(1) if match else None


def changelog_errors(text, version, pinned):
    """`pinned` is a list of (folder, upstream version, commit)."""
    section = changelog_section(text, version)
    if section is None:
        return ["CHANGELOG.md has no section for version %s" % version]
    errors = []
    for folder, upstream, commit in pinned:
        line = next((l for l in section.splitlines() if l.startswith("- `upstream/%s`:" % folder)), None)
        if line is None:
            errors.append("CHANGELOG.md %s does not mention upstream/%s" % (version, folder))
        elif " %s " % upstream not in line or "`%s`" % commit[:8] not in line:
            errors.append("CHANGELOG.md %s should give %s `%s` for upstream/%s"
                          % (version, upstream, commit[:8], folder))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--online", action="store_true", help="ask the upstream repositories too")
    args = parser.parse_args(argv)

    errors, pinned = [], []
    for path, commit, state in submodules():
        folder = os.path.join(ROOT, *path.split("/"))
        if state == "-":
            errors.append("%s is empty: git submodule update --init --recursive" % path)
            continue
        url = git("remote", "get-url", "origin", cwd=folder).strip()
        version = ""
        if os.path.isfile(os.path.join(folder, "platform.json")):
            with open(os.path.join(folder, "platform.json"), encoding="utf-8") as f:
                version = json.load(f)["version"]
        print("%s\n    %s\n    %s %s" % (path, url, commit, version))
        if state != " ":
            errors.append("%s is not at the recorded commit" % path)
        if git("status", "--porcelain", "--ignore-submodules=none", cwd=folder).strip():
            errors.append("%s has local changes" % path)
        if path.count("/") == 1:
            pinned.append((path.split("/")[1], version, commit))
        if args.online:
            try:
                git("fetch", "--quiet", "--depth", "1", url, commit, cwd=folder)
            except subprocess.CalledProcessError:
                errors.append("%s does not have commit %s" % (url, commit))

    with open(os.path.join(ROOT, "platform.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        errors += changelog_errors(f.read(), version, pinned)

    for error in errors:
        print("error: %s" % error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
