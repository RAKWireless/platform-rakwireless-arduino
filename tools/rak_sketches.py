#!/usr/bin/env python3
"""
Build sketches from RAK's WisBlock repository with this platform. They use
functions that differ between Arduino-ESP32 releases, so they show whether an
upstream version still suits RAK's code.

    git clone https://github.com/RAKWireless/WisBlock.git
    python tools/rak_sketches.py --wisblock WisBlock --out build-folder

PlatformIO has to be on PATH, or named with --pio.
"""

import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The commit of the WisBlock repository these were last checked with.
WISBLOCK_COMMIT = "307fec9686f4751aec7279fce632afd1213d0c77"

LORA = "beegee-tokyo/SX126x-Arduino"
MAX3010X = "sparkfun/SparkFun MAX3010x Pulse and Proximity Sensor Library"
NIMBLE = "h2zero/NimBLE-Arduino"
OTAA = "PlatformIO/RAK_PATCH_V2/examples/WisBlock-LoRaWAN-OTAA/src"
AUDIO = "rakwireless/RAKwireless-Audio-library"
LORAWAN = "beegee-tokyo/WisBlockLoRaWAN"
TIME = "paulstoffregen/Time"
RAK11200 = "examples/RAK11200/"
RAK11300 = "examples/RAK11300/communications/"
RAK3112 = "examples/RAK3112/communications/"

# (board, folder of the sketch, libraries, further lines for platformio.ini)
SKETCHES = [
    ("rak11200", RAK11200 + "communications/BLE/BLE_Health", [MAX3010X]),
    ("rak11200", RAK11200 + "communications/BLE/ble_uart", []),
    ("rak11200", RAK11200 + "IO/RAK17000_Motor_Driver_DRV8833", []),
    ("rak11200", RAK11200 + "IO/RAK17001_HBridge_STSPIN250", []),
    ("rak11200", RAK11200 + "IO/RAK18000_Stereo", []),
    ("rak11200", RAK11200 + "sensors/RAK18001_Buzzer", []),
    ("rak11200", OTAA, [LORA, NIMBLE]),
    ("rak3112", RAK3112 + "BLE/RAK3112-BLE-Scanner", []),
    ("rak3112", RAK3112 + "BLE/RAK3112_BLE_UART", []),
    ("rak3112", RAK3112 + "LoRa/RAK3112_OTAA", [LORA]),
    ("rak3112", RAK3112 + "LoRa/RAK3112_P2P-PingPong", [LORA]),
    ("rak3112", RAK3112 + "WiFi/RAK3112_WiFi_AccessPoint", []),
    ("rak3112", RAK3112 + "WiFi/RAK3112_WiFi_Client", []),
    ("rak3312", OTAA, [LORA]),
    ("rak4631", OTAA, [LORA]),
    ("rak3401", OTAA, [LORA]),
    ("rak11310", OTAA, [LORA]),
    ("rak11310", RAK11300 + "LoRa-V2/LoRaWAN_OTAA", [LORAWAN, TIME], "lib_ldf_mode = chain+"),
    ("rak11310_mbed", RAK11300 + "LoRa/LoRaWAN/LoRaWAN_OTAA_ABP", [LORA]),
    ("rak11310_mbed", RAK11300 + "LoRa/AT-Command/AT-Command", [LORA]),
    ("rak11310_mbed", "examples/WisBlock-Audio/RAK11300/PDMSerialPlotter", [AUDIO]),
]


def write_project(folder, wisblock, board, sketch, libraries, options):
    source = os.path.join(wisblock, *sketch.split("/"))
    if not os.path.isdir(source):
        raise SystemExit("%s is not in %s" % (sketch, wisblock))
    shutil.rmtree(os.path.join(folder, "src"), ignore_errors=True)
    shutil.copytree(source, os.path.join(folder, "src"))
    lines = ["[env:%s]" % board, "platform = symlink://%s" % ROOT.replace(os.sep, "/"),
             "board = %s" % board, "framework = arduino"] + options
    if libraries:
        lines += ["lib_deps ="] + ["    " + library for library in libraries]
    with open(os.path.join(folder, "platformio.ini"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wisblock", required=True, help="clone of RAKWireless/WisBlock")
    parser.add_argument("--out", required=True, help="folder for the generated projects")
    parser.add_argument("--board", action="append", help="only this board (may be repeated)")
    parser.add_argument("--pio", default="pio", help="the PlatformIO command")
    args = parser.parse_args(argv)

    results = []
    for board, sketch, libraries, *options in SKETCHES:
        if args.board and board not in args.board:
            continue
        name = "WisBlock-LoRaWAN-OTAA" if sketch == OTAA else sketch.rsplit("/", 1)[-1]
        folder = os.path.join(args.out, "%s-%s" % (board, name))
        os.makedirs(folder, exist_ok=True)
        write_project(folder, args.wisblock, board, sketch, libraries, options)
        built = subprocess.run([args.pio, "run", "-d", folder], check=False).returncode == 0
        results.append((board, name, built))

    print("\n%-13s %-35s %s" % ("board", "sketch", "result"))
    for board, name, built in results:
        print("%-13s %-35s %s" % (board, name, "ok" if built else "FAILED"))
    return 0 if results and all(built for _, _, built in results) else 1


if __name__ == "__main__":
    sys.exit(main())
