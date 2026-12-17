# PlatformIO looks for a platform's serial monitor filters in its monitor
# folder. This one passes on the ESP32 exception decoder of the upstream
# platform, so `monitor_filters = esp32_exception_decoder` keeps working.
import os

from platformio.compat import load_python_module

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

Esp32ExceptionDecoder = load_python_module(
    "rak_arduino_esp32_exception_decoder",
    os.path.join(_ROOT, "upstream", "espressif32-arduino3", "monitor", "filter_exception_decoder.py"),
).Esp32ExceptionDecoder
