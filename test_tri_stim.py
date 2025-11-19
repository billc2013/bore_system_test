from machine import Pin, I2C
from opt4048_micropython import OPT4048
import time

# Your I2C setup
i2c = I2C(1, scl=Pin(7), sda=Pin(6), freq=400000)

# Initialize sensor
sensor = OPT4048(i2c,address=0x44)

if sensor.begin():
    sensor.set_basic_setup()
    time.sleep(0.5)  # Wait for first reading
    
    # Get color data
    color = sensor.get_all_channels()
    print(f"R:{color.red} G:{color.green} B:{color.blue} W:{color.white}")
    
    # Get lux and color temperature
    print(f"Lux: {sensor.get_lux():.1f}")
    print(f"CCT: {sensor.get_cct():.0f}K")