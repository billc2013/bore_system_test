from machine import Pin, PWM, I2C
import time
from ssd1306 import SSD1306_I2C

# Motor setup
ain1 = Pin(16, Pin.OUT)
ain2 = Pin(17, Pin.OUT)
pwma = PWM(Pin(18))
pwma.freq(1000)
stby = Pin(14, Pin.OUT)

# OLED setup
i2c = I2C(1, scl=Pin(7), sda=Pin(6), freq=400000)
oled = SSD1306_I2C(128, 64, i2c, addr=0x3D)  # Width=128, Height=64

# Enable motor driver
stby.value(1)

# Display status
oled.fill(0)  # Clear display
oled.text("Motor Test", 0, 0)
oled.text("Forward...", 0, 20)
oled.show()

# Motor forward
ain1.value(1)
ain2.value(0)
pwma.duty_u16(32768)
time.sleep(2)

# Pause
oled.fill(0)
oled.text("Paused", 0, 20)
oled.show()
pwma.duty_u16(0)
time.sleep(1)

# Reverse
oled.fill(0)
oled.text("Motor Test", 0, 0)
oled.text("Reverse...", 0, 20)
oled.show()
ain1.value(0)
ain2.value(1)
pwma.duty_u16(32768)
time.sleep(2)

# Stop
oled.fill(0)
oled.text("Stopped", 0, 20)
oled.show()
pwma.duty_u16(0)
stby.value(0)
time.sleep(2)
oled.fill(0)
oled.show()