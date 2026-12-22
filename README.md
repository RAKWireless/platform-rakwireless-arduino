# RAKwireless Arduino platform for PlatformIO

[![CI](https://github.com/RAKWireless/platform-rakwireless-arduino/actions/workflows/ci.yml/badge.svg)](https://github.com/RAKWireless/platform-rakwireless-arduino/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RAKWireless/platform-rakwireless-arduino?filter=v*&sort=semver)](https://github.com/RAKWireless/platform-rakwireless-arduino/releases)
[![License](https://img.shields.io/github/license/RAKWireless/platform-rakwireless-arduino)](LICENSE)

Build and upload Arduino sketches for RAKwireless WisBlock Cores and WisDuo modules with
[PlatformIO](https://platformio.org). One platform covers every chip:

```ini
[env:rak4631]
platform = https://github.com/RAKWireless/platform-rakwireless-arduino.git#v1.0.0
board = rak4631
framework = arduino
```

There are no board files to copy into your project and nothing to patch in PlatformIO. The WisBlock
pin names (`WB_IO1`, `WB_A0`, ...) are defined on every board, and a release always builds with the
same Arduino cores.

For RUI3 firmware, use
[platform-rakwireless-rui3](https://github.com/RAKWireless/platform-rakwireless-rui3) instead.

## Requirements

- [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/) 6.1 or later, on its
  own or inside the PlatformIO IDE extension for VS Code
- [Git](https://git-scm.com/downloads), on Windows too: PlatformIO uses it to install the platform

Everything else is downloaded on the first build. How much depends on the chip: about 0.6 GB on disk
for the nRF52840, and 2 to 5 GB for the others.

## Supported boards

| `board =` | Product | Chip | Arduino core |
|---|---|---|---|
| `rak4630` | [RAK4630 WisDuo Module](https://docs.rakwireless.com/product-categories/wisduo/rak4630-module) | nRF52840 | Adafruit nRF52 1.7.0 |
| `rak4631` | [RAK4631 WisBlock Core (RAK4630)](https://docs.rakwireless.com/product-categories/wisblock/rak4631) | nRF52840 | Adafruit nRF52 1.7.0 |
| `rak3401` | [RAK3401 WisBlock Core](https://docs.rakwireless.com/product-categories/wisblock/rak3401) | nRF52840 | Adafruit nRF52 1.7.0 |
| `rak11200` | [RAK11200 WisBlock Core](https://docs.rakwireless.com/product-categories/wisblock/rak11200) | ESP32 | Arduino-ESP32 2.0.17 |
| `rak3112` | [RAK3112 WisDuo Module](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module) | ESP32-S3 | Arduino-ESP32 3.3.12 |
| `rak3312` | [RAK3312 WisBlock Core (RAK3112)](https://docs.rakwireless.com/product-categories/wisblock/rak3312) | ESP32-S3 | Arduino-ESP32 3.3.12 |
| `rak11300` | [RAK11300 WisDuo Module](https://docs.rakwireless.com/product-categories/wisduo/rak11300-module) | RP2040 | [arduino-pico](https://github.com/earlephilhower/arduino-pico) |
| `rak11310` | [RAK11310 WisBlock Core (RAK11300)](https://docs.rakwireless.com/product-categories/wisblock/rak11310) | RP2040 | [arduino-pico](https://github.com/earlephilhower/arduino-pico) |

The two ESP32 chips use different Arduino-ESP32 releases because RAK's own examples and libraries do:
those for the RAK11200 are written for 2.x, and those for the RAK3112 need 3.x.

The RAK3401 and RAK11200 have no LoRa radio of their own. They use a RAK13300 module in the IO slot
of the base board.

The `rak4630`, `rak4631` and `rak3401` boards are in
[platform-rakwireless-rui3](https://github.com/RAKWireless/platform-rakwireless-rui3) too, under the
same names. The `platform` line of the environment decides whether they run the Adafruit nRF52 core
or RUI3.

## Examples

- [`examples/lorawan-otaa`](examples/lorawan-otaa) joins a LoRaWAN network and sends an uplink every
  minute, on every board. It does not transmit until you set your keys.
- [`examples/pin-check`](examples/pin-check) blinks the LEDs and drives each `WB_IO` pin in turn. It
  uses no radio.

One project can hold several boards, whatever their chip:

```ini
[env]
platform = https://github.com/RAKWireless/platform-rakwireless-arduino.git#v1.0.0
framework = arduino
lib_deps = beegee-tokyo/SX126x-Arduino

[env:rak4631]
board = rak4631

[env:rak3312]
board = rak3312
```

## Serial monitor

The examples print at 115200 baud and set the monitor to match:

```ini
monitor_speed = 115200
```

Without it, `pio device monitor` opens at PlatformIO's default of 9600 baud. Boards with native USB
(nRF52840, ESP32-S3, RP2040) show the output anyway, but the RAK11200's ESP32 has no USB of its own
and reaches the computer through a USB-UART bridge, which then shows garbage.

## What the board files set

These were lines to add to `platformio.ini` before, and are now part of the board:

| Boards | Setting |
|---|---|
| nRF52840 | Serial receive buffer of 256 bytes, as in RAK's Arduino IDE package (Adafruit's default is 64) |
| ESP32 and ESP32-S3 | PSRAM on, and the `huge_app.csv` partition table: 3 MB for the application and no second slot for OTA updates |
| RP2040 | FreeRTOS on, which RAK's LoRa libraries need |

To use another partition table, set `board_build.partitions` in your project.

To use another serial buffer size, remove the board's value and add yours:

```ini
build_unflags = -D SERIAL_BUFFER_SIZE=256
build_flags = -D SERIAL_BUFFER_SIZE=512
```

## Moving from RAK_PATCH_V2

If your project has a `rakwireless` folder from the
[WisBlock repository](https://github.com/RAKWireless/WisBlock/tree/master/PlatformIO):

1. Delete the `rakwireless` folder, and the `boards_dir = rakwireless/boards` line.
2. In every environment, set `platform` to this platform's Git URL.
3. If the board is `rakwireless_rak11300`, change it to `rak11310` (WisBlock Core) or `rak11300`
   (module), and delete `board_build.core = earlephilhower`. The other board names still work.
   If the project uses WisBlock-API-V2, also add `lib_ldf_mode = chain+` to this environment.
   Without it PlatformIO builds the core's Bluetooth library, which fails on this chip.
4. Delete the `build_src_filter` line that names `rakwireless/variants`. If you added entries of your
   own to it, delete only that one.
5. From `build_flags`, delete the lines that the board files now cover:
   - `-I rakwireless/variants/...`
   - `-D _VARIANT_RAK3112_=1`
   - `-D ARDUINO_RAKWIRELESS_RAK11300=1`
   - `-DBOARD_HAS_PSRAM` and `-mfix-esp32-psram-cache-issue`
   - the `-D` lines for `WB_IO1` to `WB_IO6`, `WB_A0`, `WB_A1`, `PIN_LED1`, `PIN_LED2` and the `LED_...` names
6. Delete `board_build.partitions = huge_app.csv`, which is now the default.

If you ran the older RAK_PATCH script, it changed the platforms inside PlatformIO's own folder. This
platform does not use those, so nothing needs undoing.

## Known limits

- The platform installs by Git URL only: the source archives that GitHub attaches to releases leave
  out the Git submodules it is made of.
- RAK4631 audio is not supported yet: RAK's audio library expects I2S and PDM drivers that only
  RAK's Arduino IDE package has.
- RAK's WisBlockLoRaWAN library needs `lib_ldf_mode = chain+` on the RAK11300 and RAK11310. Add it
  to the environment in `platformio.ini`. Without it PlatformIO also builds a library of the core
  that does not support these boards, and fails.
- Some RAK11300 examples need changes. Many in the WisBlock repository are written for the Mbed core
  of RAK's Arduino IDE package (they include `mbed.h`). This platform uses arduino-pico.
- WisBlock-API-V2 2.0.28 does not build for the RAK3112 and RAK3312. It is written for
  Arduino-ESP32 2.x, and these boards use 3.x. It builds for the other boards.
- `lib_compat_mode = strict` rejects RAK's LoRa library on the RP2040, because the library does not
  list the `raspberrypi` platform. PlatformIO's default mode works.
- On the RAK3112 and RAK3312, printing slows a sketch down while no serial monitor is open. When the
  USB port is connected to a computer but no program has it open, Arduino-ESP32 makes each print
  wait up to 2 seconds. To drop the output instead, call `Serial.setTxTimeoutMs(0)` after
  `Serial.begin()`.
- `pio debug` is untested. It is left to the upstream platforms.

## How it works

Each board is built by an existing PlatformIO platform, pinned in [`upstream/`](upstream) as a Git
submodule and used without changes:

| Boards | Upstream platform |
|---|---|
| nRF52840 | [platformio/platform-nordicnrf52](https://github.com/platformio/platform-nordicnrf52) 11.1.0 |
| RAK11200 | [platformio/platform-espressif32](https://github.com/platformio/platform-espressif32) 7.1.3 |
| RAK3112, RAK3312 | [platformio/platform-espressif32](https://github.com/platformio/platform-espressif32) 8.0.0 |
| RP2040 | [maxgerhardt/platform-raspberrypi](https://github.com/maxgerhardt/platform-raspberrypi) 1.20.0 |

This repository adds the board files, the pin definitions and the code in `platform.py` that picks
the upstream platform for the selected board. Options documented for the upstream platforms
(`upload_protocol`, `monitor_filters`, `board_build...`) work here too.

To define a board of your own, copy one of the files in [`boards/`](boards) to your project's
`boards` folder under a new name, and keep its `"rak": {"upstream": ...}` entry.

## Development

```bash
git clone --recurse-submodules https://github.com/RAKWireless/platform-rakwireless-arduino.git
```

Point a project at the clone to use it in place, so that edits apply on the next build:

```ini
platform = symlink:///home/me/platform-rakwireless-arduino
```

PlatformIO remembers that link in its own folder. If you move or delete the clone and every `pio`
command then fails with "Could not find one of 'platform.json' manifest files", delete
`~/.platformio/platforms/platform-rakwireless-arduino.pio-link`.

```bash
# Tests, with PlatformIO's own Python
~/.platformio/penv/bin/python -m unittest discover -s tests

# Submodules unmodified, and versions as stated in CHANGELOG.md
python tools/check_upstream.py --online

# Sketches from RAK's WisBlock repository
python tools/rak_sketches.py --wisblock <clone of WisBlock> --out <folder>
```

## License

[Apache License 2.0](LICENSE). The files in `variants/` that come from RAKwireless and Arduino keep
their own notices.
