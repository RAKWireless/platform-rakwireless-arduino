// Bench check for RAK's WisBlock Cores: USB serial, LEDs and WisBlock pins.
//
// Every second it drives one WB_IO pin high and all others low, and says which
// one on the serial port, so that each can be measured with a multimeter. The
// green and blue LEDs blink in turn, and WB_A0 and WB_A1 are read.
//
// WB_IO2 also switches the 3V3_S supply of the sensor and IO slots. Remove the
// modules from the base board before running this.

#include <Arduino.h>

#if defined(ARDUINO_ARCH_NRF52)
#include <Adafruit_TinyUSB.h>
#endif

struct Pin
{
	const char *name;
	uint8_t number;
};

static const Pin pins[] = {
	{"WB_IO1", WB_IO1},
	{"WB_IO2", WB_IO2},
	{"WB_IO3", WB_IO3},
	{"WB_IO4", WB_IO4},
	{"WB_IO5", WB_IO5},
	{"WB_IO6", WB_IO6},
};
static const size_t pin_count = sizeof(pins) / sizeof(pins[0]);

void setup()
{
	Serial.begin(115200);
	pinMode(LED_GREEN, OUTPUT);
	pinMode(LED_BLUE, OUTPUT);
	for (size_t i = 0; i < pin_count; i++)
	{
		pinMode(pins[i].number, OUTPUT);
		digitalWrite(pins[i].number, LOW);
	}
}

void loop()
{
	static uint32_t round = 0;
	Serial.print("pin-check on " PIN_CHECK_BOARD ", round ");
	Serial.println(++round);

	for (size_t i = 0; i < pin_count; i++)
	{
		digitalWrite(LED_GREEN, i % 2 == 0 ? HIGH : LOW);
		digitalWrite(LED_BLUE, i % 2 == 0 ? LOW : HIGH);
		digitalWrite(pins[i].number, HIGH);
		Serial.print("  ");
		Serial.print(pins[i].name);
		Serial.print(" (pin ");
		Serial.print(pins[i].number);
		Serial.println(") is high");
		delay(1000);
		digitalWrite(pins[i].number, LOW);
	}

	Serial.print("  WB_A0 reads ");
	Serial.print(analogRead(WB_A0));
	Serial.print(", WB_A1 reads ");
	Serial.println(analogRead(WB_A1));
}
