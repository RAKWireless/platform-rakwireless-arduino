# Changelog

All notable changes to the platform are listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). Moving a board to a newer Arduino core that breaks
existing sketches is a major version.

## [1.0.0] - Unreleased

### Added

- Boards: `rak4630`, `rak4631`, `rak3401`, `rak11200`, `rak3112`, `rak3312`, `rak11300` and `rak11310`.
- Boards `rak11300_mbed` and `rak11310_mbed`, with RAK's Mbed core, for existing sketches that need it.
- The WisBlock pin names (`WB_IO1` to `WB_IO6`, `WB_A0`, `WB_A1`) and LED names on every board.
- Examples: `lorawan-otaa` and `pin-check`.

### Upstream versions

- `upstream/nordicnrf52`: platformio/platform-nordicnrf52 11.1.0 (`1827c686`), with Adafruit nRF52 Arduino 1.7.0
- `upstream/espressif32-arduino2`: platformio/platform-espressif32 7.1.3 (`ac95e7aa`), with Arduino-ESP32 2.0.17
- `upstream/espressif32-arduino3`: platformio/platform-espressif32 8.0.0 (`39d87f8c`), with Arduino-ESP32 3.3.12
- `upstream/raspberrypi`: maxgerhardt/platform-raspberrypi 1.20.0 (`b106a279`), with arduino-pico at `5ff4b2e4`
- RAK's Mbed core for the RP2040: RAKWireless/RAK-RP-Arduino 0.0.8
