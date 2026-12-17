// RAK's WisBlock-API-V2 tests this name before it includes anything, so it has
// to come from the board file and not from the variant.
#if (defined(BOARD_rak3112) || defined(BOARD_rak3312)) && !defined(_VARIANT_RAK3112_)
#error "_VARIANT_RAK3112_ is missing from the board's build flags"
#endif

#include <Arduino.h>

#define CHECK(name, value) static_assert((name) == (value), #name " is not " #value)

#if defined(BOARD_rak4630) || defined(BOARD_rak4631) || defined(BOARD_rak3401)
// nRF52840: P0.x is pin x, P1.x is pin 32 + x
CHECK(WB_IO1, 17);	 // P0.17
CHECK(WB_IO2, 34);	 // P1.02
CHECK(WB_IO3, 21);	 // P0.21
CHECK(WB_IO4, 4);	 // P0.04
CHECK(WB_IO5, 9);	 // P0.09
CHECK(WB_IO6, 10);	 // P0.10
CHECK(WB_A0, 5);	 // P0.05
CHECK(WB_A1, 31);	 // P0.31
CHECK(LED_GREEN, 35); // P1.03
CHECK(LED_BLUE, 36);	 // P1.04
CHECK(PIN_WIRE_SDA, 13);
CHECK(PIN_WIRE_SCL, 14);
CHECK(PIN_WIRE1_SDA, 24);
CHECK(PIN_WIRE1_SCL, 25);
// Serial1 and Serial2 are as in RAK's Arduino BSP. RAK's schematic numbers them
// the other way round: it calls P0.15 and P0.16 "UART2".
CHECK(PIN_SERIAL1_RX, 15);
CHECK(PIN_SERIAL1_TX, 16);
CHECK(PIN_SERIAL2_RX, 19);
CHECK(PIN_SERIAL2_TX, 20);
CHECK(MISO, 29);
CHECK(MOSI, 30);
CHECK(SCK, 3);
CHECK(SS, 26);

#ifndef EXPECTED_SERIAL_BUFFER_SIZE
#define EXPECTED_SERIAL_BUFFER_SIZE 256
#endif
static_assert(SERIAL_BUFFER_SIZE == EXPECTED_SERIAL_BUFFER_SIZE, "unexpected SERIAL_BUFFER_SIZE");

#if defined(BOARD_rak3401) != defined(_VARIANT_RAK3400_)
#error "only the RAK3401 may define _VARIANT_RAK3400_"
#endif
#ifndef _VARIANT_RAK4630_
#error "_VARIANT_RAK4630_ is missing"
#endif

#elif defined(BOARD_rak11200)
CHECK(WB_IO1, 14);
CHECK(WB_IO2, 27);
CHECK(WB_IO3, 26);
CHECK(WB_IO4, 23);
CHECK(WB_IO5, 13);
CHECK(WB_IO6, 22);
CHECK(WB_A0, 36);
CHECK(WB_A1, 39);
CHECK(WB_SW1, 34);
CHECK(LED_GREEN, 12);
CHECK(LED_BLUE, 2);
CHECK(SDA, 4);
CHECK(SCL, 5);
CHECK(SDA1, 15);
CHECK(SCL1, 18);
CHECK(TX, 1);
CHECK(RX, 3);
CHECK(TX1, 21);
CHECK(RX1, 19);
CHECK(MISO, 35);
CHECK(MOSI, 25);
CHECK(SCK, 33);
CHECK(SS, 32);
#ifndef _VARIANT_RAK11200_
#error "_VARIANT_RAK11200_ is missing"
#endif

#elif defined(BOARD_rak3112) || defined(BOARD_rak3312)
CHECK(WB_IO1, 21);
CHECK(WB_IO2, 14);
CHECK(WB_IO3, 41);
CHECK(WB_IO4, 42);
CHECK(WB_IO5, 38);
CHECK(WB_IO6, 39);
CHECK(WB_A0, 1);
CHECK(WB_A1, 2);
CHECK(PIN_A0, 1);
CHECK(PIN_A1, 2);
CHECK(LED_GREEN, 46);
CHECK(LED_BLUE, 45);
CHECK(SDA, 9);
CHECK(SCL, 40);
CHECK(SDA1, 17);
CHECK(SCL1, 18);
CHECK(PIN_WIRE_SDA, SDA);
CHECK(PIN_WIRE_SCL, SCL);
CHECK(PIN_WIRE1_SDA, SDA1);
CHECK(PIN_WIRE1_SCL, SCL1);
CHECK(TX, 43);
CHECK(RX, 44);
CHECK(MISO, 10);
CHECK(MOSI, 11);
CHECK(SCK, 13);
CHECK(SS, 12);
CHECK(LORA_SX126X_CS, 7);
CHECK(LORA_SX126X_SCK, 5);
CHECK(LORA_SX126X_MISO, 3);
CHECK(LORA_SX126X_MOSI, 6);
CHECK(LORA_SX126X_RESET, 8);
CHECK(LORA_SX126X_DIO1, 47);
CHECK(LORA_SX126X_BUSY, 48);
#ifndef _VARIANT_RAK3112_
#error "_VARIANT_RAK3112_ is missing"
#endif

#elif defined(BOARD_rak11300) || defined(BOARD_rak11310) || defined(BOARD_rak11300_mbed) || defined(BOARD_rak11310_mbed)
CHECK(WB_IO1, 6);
CHECK(WB_IO2, 22);
CHECK(WB_IO3, 7);
CHECK(WB_IO4, 28);
CHECK(WB_IO5, 9);
CHECK(WB_IO6, 8);
CHECK(WB_A0, 26);
CHECK(WB_A1, 27);
CHECK(LED_GREEN, 23);
CHECK(LED_BLUE, 24);
CHECK(PIN_SERIAL1_TX, 0);
CHECK(PIN_SERIAL1_RX, 1);
CHECK(PIN_SERIAL2_TX, 4);
CHECK(PIN_SERIAL2_RX, 5);
CHECK(MISO, 16);
CHECK(MOSI, 19);
CHECK(SCK, 18);
CHECK(SS, 17);
#ifndef _VARIANT_RAK11300_
#error "_VARIANT_RAK11300_ is missing"
#endif
#if defined(BOARD_rak11300_mbed) || defined(BOARD_rak11310_mbed)
CHECK(PIN_WIRE_SDA, 2);
CHECK(PIN_WIRE_SCL, 3);
CHECK(PIN_WIRE_SDA1, 20);
CHECK(PIN_WIRE_SCL1, 21);
#ifndef ARDUINO_ARCH_MBED
#error "this board should use the Mbed core"
#endif
#else
CHECK(PIN_WIRE0_SDA, 2);
CHECK(PIN_WIRE0_SCL, 3);
CHECK(PIN_WIRE1_SDA, 20);
CHECK(PIN_WIRE1_SCL, 21);
#ifndef __FREERTOS
#error "FreeRTOS is off; RAK's LoRa library needs it"
#endif
#endif

#else
#error "no expected values for this board"
#endif

CHECK(LED_BUILTIN, LED_GREEN);
CHECK(PIN_LED1, LED_GREEN);
CHECK(PIN_LED2, LED_BLUE);
CHECK(LED_CONN, LED_BLUE);

void setup() {}
void loop() {}
