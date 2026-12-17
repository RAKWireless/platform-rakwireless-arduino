// Joins a LoRaWAN network over the air and sends an uplink every minute.
//
// Set the region and the three keys from your network server below. With the
// keys left at zero the sketch does not transmit.
//
// The RAK11200 and RAK3401 have no LoRa radio of their own: they need a
// RAK13300 module in the IO slot of the base board.

#include <Arduino.h>
#include <LoRaWan-Arduino.h>
#include <SPI.h>

#if defined(ARDUINO_ARCH_NRF52)
#include <Adafruit_TinyUSB.h>
#endif

#ifndef LORAWAN_REGION
#define LORAWAN_REGION LORAMAC_REGION_EU868
#endif

static uint8_t dev_eui[8] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
static uint8_t app_eui[8] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
static uint8_t app_key[16] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
							  0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};

static const uint32_t send_interval_ms = 60000;
static const uint8_t send_port = 2;

static uint8_t tx_buffer[4];
static lmh_app_data_t tx_data = {tx_buffer, 0, 0, 0, 0};

static void on_joined(void) { Serial.println("Joined the network"); }
static void on_join_failed(void) { Serial.println("Join failed. Check the keys, the region and the gateway"); }
static void on_class_changed(DeviceClass_t new_class) { Serial.println("Device class changed"); }
static void on_sent(void) { Serial.println("Uplink sent"); }
static void on_sent_confirmed(bool acknowledged) { Serial.println(acknowledged ? "Uplink acknowledged" : "Uplink not acknowledged"); }
static void on_received(lmh_app_data_t *data)
{
	Serial.print("Downlink on port ");
	Serial.print(data->port);
	Serial.print(", bytes: ");
	Serial.println(data->buffsize);
}

static lmh_param_t parameters = {LORAWAN_ADR_ON, LORAWAN_DEFAULT_DATARATE, LORAWAN_PUBLIC_NETWORK,
								 3, LORAWAN_DEFAULT_TX_POWER, LORAWAN_DUTYCYCLE_OFF};

static lmh_callback_t callbacks = {BoardGetBatteryLevel, BoardGetUniqueId, BoardGetRandomSeed,
								   on_received, on_joined, on_class_changed, on_join_failed,
								   on_sent, on_sent_confirmed};

// Each board connects to the SX1262 in its own way.
static uint32_t init_radio(void)
{
#if defined(_VARIANT_RAK3400_)
	return lora_rak3400_init();
#elif defined(_VARIANT_RAK4630_)
	return lora_rak4630_init();
#elif defined(_VARIANT_RAK11200_)
	return lora_rak13300_init();
#elif defined(_VARIANT_RAK3112_)
	return lora_rak3112_init();
#elif defined(_VARIANT_RAK11300_)
	return lora_rak11300_init();
#else
#error "This board is not one of the platform's"
#endif
}

static bool keys_are_set(void)
{
	for (size_t i = 0; i < sizeof(app_key); i++)
	{
		if (app_key[i] != 0)
		{
			return true;
		}
	}
	return false;
}

static bool joining = false;

void setup()
{
	pinMode(LED_GREEN, OUTPUT);
	digitalWrite(LED_GREEN, LOW);

	// Power for the sensor and IO slots
	pinMode(WB_IO2, OUTPUT);
	digitalWrite(WB_IO2, HIGH);

	Serial.begin(115200);
	uint32_t start = millis();
	while (!Serial && millis() - start < 5000)
	{
		delay(100);
	}

	if (!keys_are_set())
	{
		return;
	}
	if (init_radio() != 0)
	{
		Serial.println("The SX1262 does not answer");
		return;
	}
	lmh_setDevEui(dev_eui);
	lmh_setAppEui(app_eui);
	lmh_setAppKey(app_key);
	if (lmh_init(&callbacks, parameters, true, CLASS_A, LORAWAN_REGION) != 0)
	{
		Serial.println("The LoRaWAN stack did not start");
		return;
	}
	lmh_join();
	joining = true;
}

void loop()
{
	static uint32_t last_send = 0;
	static uint32_t counter = 0;

	if (!joining)
	{
		Serial.println("Not transmitting: set the region and keys in src/main.cpp");
		delay(5000);
		return;
	}
	if (lmh_join_status_get() == LMH_SET && (last_send == 0 || millis() - last_send >= send_interval_ms))
	{
		last_send = millis();
		counter++;
		memcpy(tx_buffer, &counter, sizeof(counter));
		tx_data.port = send_port;
		tx_data.buffsize = sizeof(counter);
		if (lmh_send(&tx_data, LMH_UNCONFIRMED_MSG) != LMH_SUCCESS)
		{
			Serial.println("The uplink was not queued");
		}
	}
	digitalWrite(LED_GREEN, !digitalRead(LED_GREEN));
	delay(500);
}
