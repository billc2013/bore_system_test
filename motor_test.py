from machine import Pin, PWM
import time

# Setup pins
ain1 = Pin(16, Pin.OUT)
ain2 = Pin(17, Pin.OUT)
pwma = PWM(Pin(18))
pwma.freq(1000)  # 1kHz PWM frequency
stby = Pin(14, Pin.OUT)  # Add this wire!

# Enable the motor driver
stby.value(1)

# Motor forward for 2 seconds
ain1.value(1)
ain2.value(0)
pwma.duty_u16(32768)  # 50% speed (0-65535 range)
time.sleep(2)

# Pause
pwma.duty_u16(0)
time.sleep(1)

# Motor reverse for 2 seconds
ain1.value(0)
ain2.value(1)
pwma.duty_u16(32768)
time.sleep(2)

# Stop
pwma.duty_u16(0)
stby.value(0)  # Optional: disable driver when done