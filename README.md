# IoT Lab 10 – LCD Display

## Team Members

- Liam Tuite – c21447352
- Oisin Kiely – c21501436
- Providence Obiozor – c20499732

## Overview

This project extends the temperature-monitoring system to display temperature readings and their classifications on a 16x2 LCD. A publisher running on a Raspberry Pi Pico reads the Pico's internal temperature sensor and sends readings to an MQTT broker. A subscriber receives and decodes those readings, then displays a message on the LCD.

The publisher and subscriber communicate using Protocol Buffers and the MQTT topic `temp/pico`.

## Temperature Classification

The subscriber classifies each reading using the thresholds specified in the lab:

| Temperature | Classification |
|---|---|
| Below 16°C | Too cold |
| 16°C to 25°C inclusive | Just right |
| Above 25°C | Too hot |

The LCD displays a message in the following format:

```text
The temperature is 23.0 degrees. This is just right.
```

As the message is longer than the LCD's 16-character display width, it is shown in 16-character sections. The subscriber ignores incoming MQTT messages while the current message is scrolling and resumes listening once scrolling has finished.

The scrolling interval is configured in `subscriber.py` using `scroll_delay = 5000` (milliseconds), which advances the display by one character every five seconds.

## Hardware and Connections

The project uses two Raspberry Pi Pico boards:

### Publisher Pico

- Uses the Pico's internal temperature sensor through `machine.ADC(4)`.
- Connects to the configured Wi-Fi network and MQTT broker.
- Publishes a temperature reading every second.

### Subscriber Pico

- LCD1602 connected over I2C:
  - SDA: GP8
  - SCL: GP9
  - I2C bus: 0
  - The LCD driver defaults to I2C address `0x3E`.
- Optional external LED output: GP15. The subscriber turns this output on when the received temperature is above 25°C.

Connect the LCD power and ground according to the requirements of the LCD module, and ensure the Pico and LCD share a common ground. If the I2C scan reports an address other than `0x3E`, update the LCD address used by the driver or its constructor to match the connected module.

## Project Files

| File | Description |
|---|---|
| `publisher.py` | Reads the internal temperature sensor and publishes Protobuf readings to MQTT. |
| `subscriber.py` | Receives readings, classifies temperatures, controls the LED output, and scrolls messages on the LCD. |
| `lcd1602.py` | LCD1602 I2C driver used by the subscriber. |
| `lcd_test.py` | Standalone test for scanning the I2C bus and displaying text on the LCD. |
| `temperature.proto` | Protocol Buffers schema defining `Time` and `TemperatureReading`. |
| `temperature_upb2.py` | Generated MicroPython message classes for the Protobuf schema. |
| `uprotobuf.py` | Lightweight Protobuf implementation used by the generated message classes. |
| `test_protobuf.py` | Basic Protobuf encode/decode test. |

## Configuration and Setup

1. Install MicroPython on both Raspberry Pi Pico boards.
2. Ensure the `umqtt.simple` library is available on both boards.
3. In both `publisher.py` and `subscriber.py`, configure the following values:

   ```python
   WIFI_NAME = "YOUR_WIFI_NAME"
   WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
   BROKER_IP = "YOUR_MQTT_BROKER_IP"
   ```

4. Make sure both Picos can connect to the same Wi-Fi network and reach the MQTT broker. The code uses the default MQTT port, 1883.
5. Upload the following files to the **publisher Pico**:
   - `publisher.py`
   - `temperature_upb2.py`
   - `uprotobuf.py`
6. Upload the following files to the **subscriber Pico**:
   - `subscriber.py`
   - `lcd1602.py`
   - `temperature_upb2.py`
   - `uprotobuf.py`

## Running the Project

1. Start the MQTT broker and confirm that it is reachable from both Picos.
2. Run `subscriber.py` on the subscriber Pico. It connects to the broker and subscribes to `temp/pico`.
3. Run `publisher.py` on the publisher Pico.
4. The publisher sends a temperature reading every second. The subscriber displays the classified reading on the LCD and ignores further incoming readings while the message is scrolling.

## Testing

- Run `lcd_test.py` on the subscriber Pico to scan for the LCD and check that text can be displayed.
- Run `test_protobuf.py` to check that a sample `TemperatureReading` can be encoded and decoded.
- Run the publisher and subscriber together to test the complete MQTT and LCD workflow on the hardware.