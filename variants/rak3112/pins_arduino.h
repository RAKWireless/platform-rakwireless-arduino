// RAK3112 module and RAK3312 WisBlock Core (ESP32-S3).
//
// The pins come from the variant that ships with Arduino-ESP32. This file adds
// the names that RAK's examples and libraries use and that variant lacks.
#pragma once

// Found through the core's include folder, cores/esp32.
#include "../../variants/rakwireless_rak3112/pins_arduino.h"

#define PIN_LED1 WB_LED1
#define PIN_LED2 WB_LED2
#define LED_CONN PIN_LED2
#define LED_STATE_ON 1

#define PIN_A0 WB_A0
#define PIN_A1 WB_A1

#define PIN_SERIAL1_TX (43)
#define PIN_SERIAL1_RX (44)

#define SPI_INTERFACES_COUNT 1
#define PIN_SPI_MISO (10)
#define PIN_SPI_MOSI (11)
#define PIN_SPI_SCK (13)
#define SPI_CS (12)

#define WIRE_INTERFACES_COUNT 2
#define PIN_WIRE_SDA (9)
#define PIN_WIRE_SCL (40)
#define PIN_WIRE1_SDA (17)
#define PIN_WIRE1_SCL (18)

// SX1262 LoRa transceiver inside the module
#define LORA_SX126X_SCK LORA_SCK
#define LORA_SX126X_MISO LORA_MISO
#define LORA_SX126X_MOSI LORA_MOSI
#define LORA_SX126X_CS LORA_CS
#define LORA_SX126X_RESET LORA_RST
#define LORA_SX126X_DIO1 LORA_DIO1
#define LORA_SX126X_BUSY LORA_BUSY
#define LORA_SX126X_DIO2_AS_RF_SWITCH 1
#define LORA_SX126X_DIO3_TCXO_VOLTAGE 1.8
