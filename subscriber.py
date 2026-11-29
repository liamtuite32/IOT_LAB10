# Lab 10: Subscriber
# Liam Tuite - c21447352
# Oisin Kiely - c21501436
# Providence Obiozor - c20499732

import network
import machine
import time
from umqtt.simple import MQTTClient
from temperature_upb2 import TemperatureReading
from machine import I2C, Pin
from lcd1602 import LCD1602

# LCD Configuration
i2c = I2C(0, sda=Pin(8), scl=Pin(9), freq=100000)

lcd = LCD1602(i2c, 2, 0)

lcd.clear()
lcd.print("Waiting for data")

# WiFi and MQTT Configuration
WIFI_NAME = "WIFI_NAME"
WIFI_PASSWORD = "WIFI_PASSWORD"
BROKER_IP = "IP_ADDRESS"

led = machine.Pin(15, machine.Pin.OUT)
led.value(0)

# Scrolling variables
scrolling = False
scroll_message = ""
scroll_position = 0
last_scroll = 0
scroll_delay = 5000


def temperature_message(temperature):

    if temperature < 16:
        status = "too cold"
    elif temperature > 25:
        status = "too hot"
    else:
        status = "just right"

    message = f"The temperature is {temperature:.1f} degrees. This is {status}."

    return message


def received_message(topic, message):

    global scrolling
    global scroll_message
    global scroll_position
    global last_scroll

    # Ignore incoming messages while scrolling
    if scrolling:
        return

    reading = TemperatureReading.decode(message)

    temperature = reading.temperature

    print("Received temperature:", temperature)
    print("Publisher ID:", reading.publisher_id)
    print("Time:", reading.timestamp.hour,
          reading.timestamp.minute,
          reading.timestamp.second)

    if temperature > 25:
        led.value(1)
    else:
        led.value(0)

    # Prepare scrolling message
    scroll_message = temperature_message(temperature)
    scroll_position = 0
    scrolling = True

    lcd.clear()
    lcd.setCursor(0, 0)
    lcd.print(scroll_message[:16])

    last_scroll = time.ticks_ms()


def update_scroll():

    global scrolling
    global scroll_position
    global last_scroll

    if not scrolling:
        return

    now = time.ticks_ms()

    if time.ticks_diff(now, last_scroll) >= scroll_delay:

        last_scroll = now

        scroll_position += 1

        if scroll_position > len(scroll_message) - 16:
            scrolling = False
            return

        text = scroll_message[
            scroll_position:scroll_position + 16
        ]

        lcd.setCursor(0, 0)
        lcd.print(text)


# Connect to WiFi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_NAME, WIFI_PASSWORD)

while not wlan.isconnected():
    print("Connecting to WiFi...")
    time.sleep(1)

print("Connected to WiFi. IP Address:", wlan.ifconfig()[0])

# Connect to MQTT broker
client = MQTTClient("subscriber", BROKER_IP)
client.set_callback(received_message)
client.connect()
client.subscribe(b"temperature/pico")

print("Subscribed to topic: temperature/pico")

# Main loop
while True:
    client.check_msg()
    update_scroll()
    time.sleep(0.1)