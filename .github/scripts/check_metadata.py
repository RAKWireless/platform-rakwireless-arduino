#!/usr/bin/env python3
"""
Check that `pio project metadata`, which IDEs read, describes the board's own
compiler and variant.

    python .github/scripts/check_metadata.py rak4631 metadata.json
"""

import json
import os
import sys

# board: (compiler, variant folder)
ARM = "arm-none-eabi-gcc"
EXPECTED = {
    "rak4630": (ARM, "rak4630"),
    "rak4631": (ARM, "rak4630"),
    "rak3401": (ARM, "rak4630"),
    "rak11200": ("xtensa-esp32-elf-gcc", "rak11200"),
    "rak3112": ("xtensa-esp32s3-elf-gcc", "rak3112"),
    "rak3312": ("xtensa-esp32s3-elf-gcc", "rak3112"),
    "rak11300": (ARM, "rak11300"),
    "rak11310": (ARM, "rak11300"),
}
VARIANTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "variants")


def same_path(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def main(board, path):
    compiler, variant = EXPECTED[board]
    with open(path, encoding="utf-8") as f:
        metadata = json.load(f)[board]
    found = os.path.splitext(os.path.basename(metadata["cc_path"]))[0]
    includes = metadata["includes"]
    folders = includes["build"] if isinstance(includes, dict) else includes
    errors = []
    if found != compiler:
        errors.append("compiler is %s, expected %s" % (found, compiler))
    if not any(same_path(folder, os.path.join(VARIANTS, variant)) for folder in folders):
        errors.append("variants/%s is not an include folder" % variant)
    for error in errors:
        print("%s: %s" % (board, error), file=sys.stderr)
    if not errors:
        print("%s: %s, variants/%s" % (board, compiler, variant))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
