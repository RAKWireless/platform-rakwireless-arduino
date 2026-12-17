// RAK11300 module and RAK11310 WisBlock Core (RP2040).
//
// The pins come from the variant that ships with arduino-pico. This file adds
// the WisBlock and LED names, which that variant lacks, and corrects Serial2.
#pragma once

// Found through the core's include folder, cores/rp2040.
#include "../../variants/rakwireless_rak11300/pins_arduino.h"

// arduino-pico has these two the wrong way round. The RP2040 can route UART1
// TX to GPIO4 and RX to GPIO5 only, and that is how the WisBlock Core wires
// them.
#undef PIN_SERIAL2_TX
#undef PIN_SERIAL2_RX
#define PIN_SERIAL2_TX (4u)
#define PIN_SERIAL2_RX (5u)

// RAK's libraries and examples recognise the board by this name.
#ifndef _VARIANT_RAK11300_
#define _VARIANT_RAK11300_
#endif

#define WB_IO1 6
#define WB_IO2 22
#define WB_IO3 7
#define WB_IO4 28
#define WB_IO5 9
#define WB_IO6 8
#define WB_A0 26
#define WB_A1 27

#define PIN_LED1 23
#define PIN_LED2 24
#define LED_GREEN PIN_LED1
#define LED_BLUE PIN_LED2
#define LED_BUILTIN LED_GREEN
#define LED_CONN PIN_LED2
