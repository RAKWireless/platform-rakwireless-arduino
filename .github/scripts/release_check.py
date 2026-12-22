#!/usr/bin/env python3
"""
Check that the files of a release agree with its tag, and write its notes.

    python .github/scripts/release_check.py v1.0.0 --root . --notes notes.md

The tag has to be the version in platform.json, and CHANGELOG.md needs a dated
section for it, which becomes the release notes. Every Git URL of this platform
in README.md has to name the tag too.
"""

import argparse
import json
import os
import re
import sys

INSTALL_NOTE = """Install it by its Git URL:

```ini
platform = https://github.com/RAKWireless/platform-rakwireless-arduino.git#%s
```

The source archives below do not work as a platform: GitHub leaves the Git submodules out of them.
"""

README_URL = re.compile(r"platform-rakwireless-arduino\.git#(v[^\s`)]+)")


def check_readme(tag, readme):
    """Errors for the README's Git URLs of this platform that name another release.

    Users copy these lines, so a README that still pins the previous tag would
    install the old release.
    """
    errors = []
    found = False
    for number, line in enumerate(readme.splitlines(), 1):
        for match in README_URL.finditer(line):
            found = True
            if match.group(1) != tag:
                errors.append("README.md line %d installs %s, not %s" % (number, match.group(1), tag))
    if not found:
        errors.append("README.md has no Git URL pinned to %s" % tag)
    return errors


def check(tag, manifest, changelog):
    """(errors, release notes)"""
    errors = []
    version = manifest["version"]
    if tag != "v" + version:
        errors.append("the tag is %s, but platform.json has version %s" % (tag, version))
    match = re.search(r"^## \[%s\] - (.*?)$(.*?)(?=^## \[|^\[[^\]]+\]: |\Z)" % re.escape(version),
                      changelog, re.M | re.S)
    if not match:
        return errors + ["CHANGELOG.md has no section for %s" % version], ""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", match.group(1).strip()):
        errors.append("the CHANGELOG.md section for %s has no date" % version)
    return errors, INSTALL_NOTE % tag + "\n" + match.group(2).strip() + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tag")
    parser.add_argument("--root", default=".")
    parser.add_argument("--notes", required=True, help="file to write the release notes to")
    args = parser.parse_args(argv)
    with open(os.path.join(args.root, "platform.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    with open(os.path.join(args.root, "CHANGELOG.md"), encoding="utf-8") as f:
        changelog = f.read()
    errors, notes = check(args.tag, manifest, changelog)
    with open(os.path.join(args.root, "README.md"), encoding="utf-8") as f:
        errors += check_readme(args.tag, f.read())
    for error in errors:
        print("error: %s" % error, file=sys.stderr)
    if errors:
        return 1
    with open(args.notes, "w", encoding="utf-8") as f:
        f.write(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
