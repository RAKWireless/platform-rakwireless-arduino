# RAKwireless Arduino PlatformIO platform

A PlatformIO platform for RAK's WisBlock Cores and WisDuo modules with the Arduino framework. It
contains no build logic: `platform.py` picks a pinned upstream platform for the selected board and
becomes it. This repository owns the board files, the variants and that selection code.

## Commands

```bash
# Tests. They need PlatformIO's Python. The library test downloads, so it is off by default.
~/.platformio/penv/bin/python -m unittest discover -s tests
RAK_ARDUINO_NETWORK_TESTS=1 ~/.platformio/penv/bin/python -m unittest discover -s tests

# Submodules at their recorded commits and unmodified, versions as in CHANGELOG.md
python tools/check_upstream.py --online

# Changes RAK made to the board files that some of ours come from
python tools/check_rak_boards.py

# Builds
pio run -d examples/lorawan-otaa -e rak4631
pio run -d tests/projects/pins -e rak4631          # compile-time checks of pins and settings
python tools/rak_sketches.py --wisblock <clone> --out <folder>

# Workflow lint: actionlint, from the repository root
```

## Structure

```
platform.json     manifest; "packages" is empty because the upstream manifest replaces it
platform.py       picks and becomes the upstream platform
boards/           one file per product; "rak.upstream" names the folder under upstream/, and
                  "rak.packages" replaces the source of one of its packages
variants/         pin definitions, found through build.variants_dir
monitor/          passes on the ESP32 exception decoder of the upstream platform
upstream/         the pinned upstream platforms (Git submodules, some with nested ones)
examples/         lorawan-otaa, pin-check
tests/            unit tests, and projects that CI builds
tools/            maintainer scripts
```

## How the selection works

PlatformIO creates one platform object from `platform.py` before it knows the board, then calls
`configure_default_packages()` with the environment's options. That method loads the upstream
manifest and reassigns `self.__class__` to a subclass of the upstream platform class. This is not a
documented PlatformIO interface. Things that depend on PlatformIO Core's internals:

- **`name` before configuring.** When PlatformIO installs an environment's libraries, it creates a
  new object, reads its `name`, and silently skips library dependencies limited to other platforms.
  The object does not know its environment, so `name` is the one configured last in the process.
- **`get_dir()`** returns the upstream folder in the SCons process, where the upstream builders look
  for their own files, and this repository's root elsewhere. `pio pkg list` crashes otherwise.
- **`build.variants_dir`** is set to an absolute path. The upstream builders join it to
  `$PROJECT_DIR`, and joining an absolute path drops the first part.
- **Monitor filters** are looked up in `monitor/` under `get_dir()`, hence the file there.

The weekly CI run uses the latest PlatformIO Core to notice a change in any of these.

## Conventions

- **Upstream is never modified**, forked or copied. A fix it needs is sent upstream.
- **An upstream version moves in a change of its own**, with every board rebuilt, the "Upstream
  versions" list in `CHANGELOG.md` updated and `tools/rak_sketches.py` run.
- **Board ids are public**: never rename or remove one. A module and the WisBlock Core built on it
  have separate ids and share a variant.
- **No libraries and no BSP** are shipped with the platform. The `_mbed` boards need RAK's own core:
  their board files give its Git URL and tag, and PlatformIO downloads it.
- **The `_mbed` boards are for existing sketches.** Mbed is no longer supported by Arm, so new work
  goes to the arduino-pico boards.
- **Pin values come from RAK's datasheets and schematics.** The expected values in
  `tests/projects/pins` are written from those, not copied from `variants/`.
- **Variants build on the core's own** where it has one (RAK3112, RAK11300): include it, then add the
  names it lacks and correct what is wrong, with a comment saying why.
- **Build helpers are pure Python** and work on Linux, Windows and macOS.
- **Tracked files stand on their own**: they do not refer to local notes or folders that Git ignores.
- **Line endings** are LF.

## Git workflow

- **Commit messages** are one line, `<type>: <summary>`, with type `feat`, `fix`, `docs` or `example`.
- Agents prepare changes in the working tree. They do not commit, tag, push or publish unless asked.
- **Changes users can see** get a line in `CHANGELOG.md`.

## When RAK's repositories change

Nothing here reads them when a user installs or builds, so a change there reaches users only through
a release of this platform. What matters:

- **Board files in [WisBlock](https://github.com/RAKWireless/WisBlock)**, under
  `PlatformIO/RAK_PATCH_V2/rakwireless`: the RAK11200 variant comes from there.
- **Board files in [RAK-nRF52-Arduino](https://github.com/RAKWireless/RAK-nRF52-Arduino)**: the
  RAK4630 variant comes from release 1.3.3.
- **Releases of [RAK-RP-Arduino](https://github.com/RAKWireless/RAK-RP-Arduino)**: the `_mbed` boards
  use the one whose tag is in their board files, pins included. Nothing watches for a new one.
- **Examples in WisBlock**: `tools/rak_sketches.py` builds some of them.

The weekly CI run fails when the board files differ from the recorded commits, or when a sketch no
longer builds from the latest WisBlock commit. Pushes and pull requests use the recorded commit and
are not affected. To see the board file changes, run `python tools/check_rak_boards.py`. Then:

| Change | What to do |
|---|---|
| A pin or board setting | Check it against the datasheet or schematic. If it is right, change `variants/` or `boards/`, the expected values in `tests/projects/pins` and `CHANGELOG.md`, run `examples/pin-check` on the board, and release. If it is wrong, tell RAK's maintainers. |
| A new WisBlock Core or module | Add its board file, its variant if it needs one, and its environments in the examples, the tests and CI. Add it to `README.md` and `CHANGELOG.md`, run `examples/pin-check` on it, and release. |
| A release of RAK-RP-Arduino | Change the tag in both `_mbed` board files, `README.md` and `CHANGELOG.md`, build the pin tests and sketches, run `examples/pin-check` on a board, and release. |
| A sketch needs a newer Arduino core | Move that upstream version, as described under Conventions, and release. |
| A sketch moved, or needs another library | Update the list in `tools/rak_sketches.py`. No release. |
| Anything else | Nothing. |

After a change to the board files or to one of the sketches, record the commit you checked, even if
nothing here had to change: `WISBLOCK_COMMIT` in `tools/rak_sketches.py`, once the sketches build from
it, or `BSP_COMMIT` in `tools/check_rak_boards.py`. Until a board file change is recorded, the weekly
run keeps failing.

GitHub reports a failed weekly run only to the person who last changed its `cron` line or re-enabled
the workflow, so that has to be whoever looks after this. It also switches scheduled runs off after
60 days without activity in a public repository. Turn them back on from the Actions tab.

## Releasing

1. In `CHANGELOG.md`, give the version's section its date. Set the same version in `platform.json`,
   and in the Git URLs of `README.md` and the examples.
2. Push a tag `vX.Y.Z-rc.1`. `release.yml` installs the platform from that tag on clean Linux,
   Windows and macOS machines and builds every board.
3. Tag `vX.Y.Z` on `master`. The same checks run again and create a draft release.
4. Review the draft and publish it.
