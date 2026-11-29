from machine import I2C, Pin
from lcd1602 import LCD1602

i2c = I2C(0, sda=Pin(8), scl=Pin(9), freq=100000)

print([hex(a) for a in i2c.scan()])

lcd = LCD1602(i2c, 2, 0)

lcd.clear()

lcd.setCursor(0, 0)
lcd.print("Hello World!")

lcd.setCursor(0, 1)
lcd.print("Lab 10 LCD")