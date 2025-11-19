import sys
sys.path.append('library')  # Add library folder on Pico to path

from opt4048_qwiic import OPT4048
import time

# Initialize the OPT4048 sensor
# I2C will be auto-detected by qwiic_i2c library for Raspberry Pi Pico
sensor = OPT4048()

if not sensor.begin():
    print("OPT4048 sensor not connected. Please check your wiring.")
    print(f"Looking for device at address: 0x{sensor.address:02X}")
    sys.exit()

print("OPT4048 Tristimulus Color Sensor connected!")
print(f"Device ID: 0x{sensor.get_device_id():03X}")

# Configure sensor for continuous readings
sensor.set_basic_setup()
print("Sensor configured with:")
print("  - Auto range")
print("  - 200ms conversion time")
print("  - Continuous mode")

# Wait for first conversion
time.sleep(0.5)

print("\nReading color sensor data...")
print("Press Ctrl+C to exit\n")

try:
    while True:
        # Read all color channels
        color = sensor.get_all_channels()

        # Read calculated values
        lux = sensor.get_lux()
        cie_x, cie_y = sensor.get_cie_coordinates()
        cct = sensor.get_cct()

        # Display the data
        print("=" * 50)
        print(f"Red:   {color.red:8d}  ADC counts")
        print(f"Green: {color.green:8d}  ADC counts")
        print(f"Blue:  {color.blue:8d}  ADC counts")
        print(f"White: {color.white:8d}  ADC counts")
        print(f"\nLux:          {lux:8.1f}  lx")
        print(f"CIE x,y:      ({cie_x:.4f}, {cie_y:.4f})")
        print(f"CCT:          {cct:8.0f}  K")
        print()

        # Wait before next reading
        time.sleep(1)

except KeyboardInterrupt:
    print("\nTest complete!")
