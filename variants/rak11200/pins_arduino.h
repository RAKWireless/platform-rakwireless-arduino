#ifndef Pins_Arduino_h
#define Pins_Arduino_h

#ifndef _VARIANT_RAK11200_
#define _VARIANT_RAK11200_
#endif

#include <stdint.h>

#define PIN_LED1 12
#define PIN_LED2 2
#define LED_GREEN PIN_LED1
#define LED_BLUE PIN_LED2
#define LED_CONN PIN_LED2

#ifdef LED_BUILTIN
#undef LED_BUILTIN
#endif
#define LED_BUILTIN LED_GREEN

static const uint8_t TX = 1;
static const uint8_t RX = 3;

#define TX1 21
#define RX1 19

#define WB_IO1 14
#define WB_IO2 27
#define WB_IO3 26
#define WB_IO4 23
#define WB_IO5 13
#define WB_IO6 22
#define WB_SW1 34
#define WB_A0 36
#define WB_A1 39
#define WB_CS 32
#define WB_LED1 12
#define WB_LED2 2

static const uint8_t SDA = 4;
static const uint8_t SCL = 5;

// I2C2 on the WisConnector
#define WIRE1_PIN_DEFINED
static const uint8_t SDA1 = 15;
static const uint8_t SCL1 = 18;

static const uint8_t SS = 32;
static const uint8_t MOSI = 25;
static const uint8_t MISO = 35;
static const uint8_t SCK = 33;

#endif /* Pins_Arduino_h */
