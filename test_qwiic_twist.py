from machine import Pin
import sys
sys.path.append('library')  # Add library folder on Pico to path

from qwiic_twist import QwiicTwist
import time

# Initialize the Qwiic Twist
# I2C will be auto-detected by qwiic_i2c library for Raspberry Pi Pico
twist = QwiicTwist()

if not twist.begin():
    print("Qwiic Twist not connected. Please check your wiring.")
    sys.exit()

print("Qwiic Twist connected!")
print(f"Firmware version: {twist.get_version()}")

# Set initial LED color to blue
twist.set_color(0, 0, 100)
print("LED set to blue")

# Reset count to 0
twist.set_count(0)

print("\nTesting Qwiic Twist...")
print("Twist the knob and press the button!")
print("Press Ctrl+C to exit\n")

try:
    while True:
        # Check if the knob has been moved
        if twist.has_moved():
            count = twist.get_count()
            print(f"Count: {count}")

            # Change LED color based on position
            # Cycle through colors as you turn
            r = (count * 10) % 256
            g = (count * 15) % 256
            b = (count * 20) % 256
            twist.set_color(r, g, b)

        # Check if button was clicked
        if twist.was_clicked():
            print("Button clicked!")
            # Reset count on click
            twist.set_count(0)
            twist.set_color(0, 0, 100)  # Reset to blue

        # Check if button is currently pressed
        if twist.is_pressed():
            print("Button is being pressed...")
            twist.set_color(255, 0, 0)  # Red while pressed

        time.sleep(0.05)  # Small delay to avoid overwhelming output

except KeyboardInterrupt:
    print("\nTest complete!")
    twist.set_color(0, 0, 0)  # Turn off LED
