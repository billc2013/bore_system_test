# OPT4048 Tristimulus Color Sensor - MicroPython Driver
# Adapted 11/19/2025 for Raspberry Pi Pico from SparkFun's Qwiic library
# https://www.sparkfun.com/products/22638

from machine import I2C
import time

# I2C Addresses
OPT4048_ADDR_LOW = 0x44  # Default
OPT4048_ADDR_HIGH = 0x45

# Registers
REG_DEVICE_ID = 0x11
REG_CONTROL = 0x00
REG_EXP_RES_CH0 = 0x07  # Red
REG_EXP_RES_CH1 = 0x09  # Green
REG_EXP_RES_CH2 = 0x0B  # Blue
REG_EXP_RES_CH3 = 0x0D  # White

# Expected Device ID
DEVICE_ID = 0x821

# Range options
RANGE_AUTO = 0b1100
RANGE_2KLUX2 = 0b0000
RANGE_4KLUX5 = 0b0001
RANGE_9LUX = 0b0010
RANGE_18LUX = 0b0011
RANGE_36LUX = 0b0100
RANGE_72LUX = 0b0101
RANGE_144LUX = 0b0110

# Conversion time options
CONV_TIME_600US = 0b0000
CONV_TIME_1MS = 0b0001
CONV_TIME_1MS8 = 0b0010
CONV_TIME_3MS4 = 0b0011
CONV_TIME_6MS5 = 0b0100
CONV_TIME_12MS7 = 0b0101
CONV_TIME_25MS = 0b0110
CONV_TIME_50MS = 0b0111
CONV_TIME_100MS = 0b1000
CONV_TIME_200MS = 0b1001
CONV_TIME_400MS = 0b1010
CONV_TIME_800MS = 0b1011

# Operation modes
MODE_POWER_DOWN = 0b00
MODE_FORCED_AUTO_RANGE = 0b01
MODE_ONE_SHOT = 0b10
MODE_CONTINUOUS = 0b11


class ColorData:
    """Simple class to hold color readings"""
    def __init__(self):
        self.red = 0
        self.green = 0
        self.blue = 0
        self.white = 0


class OPT4048:
    """
    MicroPython driver for OPT4048 Tristimulus Color Sensor
    """
    
    # CIE conversion matrix from datasheet
    CIE_MATRIX = [
        [0.000234892992, -0.0000189652390, 0.0000120811684, 0],
        [0.0000407467441, 0.000198958202, -0.0000158848115, 0.00215],
        [0.0000928619404, -0.0000169739553, 0.000674021520, 0],
        [0, 0, 0, 0],
    ]
    
    def __init__(self, i2c, address=OPT4048_ADDR_LOW):
        """
        Initialize the OPT4048 sensor
        
        :param i2c: MicroPython I2C object
        :param address: I2C address (default 0x44)
        """
        self.i2c = i2c
        self.address = address
        
    def begin(self):
        """
        Initialize and verify the sensor
        
        :return: True if successful, False otherwise
        """
        device_id = self.get_device_id()
        if device_id != DEVICE_ID:
            print(f"Device ID mismatch: expected {hex(DEVICE_ID)}, got {hex(device_id)}")
            return False
        return True
    
    def get_device_id(self):
        """
        Read the device ID
        
        :return: Device ID (should be 0x821)
        """
        data = self.i2c.readfrom_mem(self.address, REG_DEVICE_ID, 2)
        return (data[0] << 8) | data[1]
    
    def set_basic_setup(self):
        """
        Configure with default settings:
        - Auto range
        - 200ms conversion time
        - Continuous operation mode
        """
        self.set_range(RANGE_AUTO)
        self.set_conversion_time(CONV_TIME_200MS)
        self.set_operation_mode(MODE_CONTINUOUS)
    
    def set_range(self, color_range):
        """Set the measurement range"""
        data = self.i2c.readfrom_mem(self.address, REG_CONTROL, 2)
        control_reg = (data[0] << 8) | data[1]
        
        control_reg &= ~0x3C00  # Clear range bits
        control_reg |= color_range << 10
        
        self.i2c.writeto_mem(self.address, REG_CONTROL, bytes([control_reg >> 8, control_reg & 0xFF]))
    
    def set_conversion_time(self, conv_time):
        """Set the conversion time"""
        data = self.i2c.readfrom_mem(self.address, REG_CONTROL, 2)
        control_reg = (data[0] << 8) | data[1]
        
        control_reg &= ~0x03C0  # Clear conversion time bits
        control_reg |= conv_time << 6
        
        self.i2c.writeto_mem(self.address, REG_CONTROL, bytes([control_reg >> 8, control_reg & 0xFF]))
    
    def set_operation_mode(self, mode):
        """Set the operation mode"""
        data = self.i2c.readfrom_mem(self.address, REG_CONTROL, 2)
        control_reg = (data[0] << 8) | data[1]
        
        control_reg &= ~0x0030  # Clear mode bits
        control_reg |= mode << 4
        
        self.i2c.writeto_mem(self.address, REG_CONTROL, bytes([control_reg >> 8, control_reg & 0xFF]))
    
    def _read_channel_adc(self, reg_address):
        """
        Read ADC value from a specific channel
        
        :param reg_address: Register address for the channel
        :return: ADC code
        """
        data = self.i2c.readfrom_mem(self.address, reg_address, 4)
        
        # Parse the exponent and result from the data
        exp_res = (data[0] << 8) | data[1]
        res_cnt_crc = (data[2] << 8) | data[3]
        
        exponent = (exp_res >> 12) & 0x0F
        result_msb = exp_res & 0x0FFF
        result_lsb = (res_cnt_crc >> 8) & 0xFF
        
        mantissa = (result_msb << 8) | result_lsb
        adc_code = mantissa << exponent
        
        return adc_code
    
    def get_red(self):
        """Get red channel ADC value"""
        return self._read_channel_adc(REG_EXP_RES_CH0)
    
    def get_green(self):
        """Get green channel ADC value"""
        return self._read_channel_adc(REG_EXP_RES_CH1)
    
    def get_blue(self):
        """Get blue channel ADC value"""
        return self._read_channel_adc(REG_EXP_RES_CH2)
    
    def get_white(self):
        """Get white channel ADC value"""
        return self._read_channel_adc(REG_EXP_RES_CH3)
    
    def get_all_channels(self):
        """
        Read all color channels
        
        :return: ColorData object with red, green, blue, white values
        """
        color = ColorData()
        color.red = self.get_red()
        color.green = self.get_green()
        color.blue = self.get_blue()
        color.white = self.get_white()
        return color
    
    def get_lux(self):
        """
        Calculate illuminance in lux
        
        :return: Lux value
        """
        adc_ch1 = self.get_green()
        return adc_ch1 * self.CIE_MATRIX[1][3]
    
    def get_cie_coordinates(self):
        """
        Calculate CIE 1931 x,y chromaticity coordinates
        
        :return: Tuple of (x, y) coordinates
        """
        color = self.get_all_channels()
        
        x_sum = y_sum = z_sum = 0
        
        for row in range(3):  # Only need first 3 rows
            x_sum += color.red * self.CIE_MATRIX[row][0]
            y_sum += color.green * self.CIE_MATRIX[row][1]
            z_sum += color.blue * self.CIE_MATRIX[row][2]
        
        total = x_sum + y_sum + z_sum
        if total == 0:
            return (0, 0)
        
        cie_x = x_sum / total
        cie_y = y_sum / total
        
        return (cie_x, cie_y)
    
    def get_cct(self):
        """
        Calculate Correlated Color Temperature (CCT) in Kelvin
        
        :return: CCT value in Kelvin
        """
        cie_x, cie_y = self.get_cie_coordinates()
        
        if cie_y == 0:
            return 0
        
        # McCamy's formula from datasheet
        n = (cie_x - 0.3320) / (0.1858 - cie_y)
        cct = 437 * n**3 + 3601 * n**2 + 6861 * n + 5517
        
        return cct


# Example usage
if __name__ == "__main__":
    from machine import Pin
    
    # Initialize I2C
    i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)
    
    # Create sensor object
    sensor = OPT4048(i2c)
    
    # Initialize sensor
    if sensor.begin():
        print("OPT4048 initialized successfully!")
        
        # Setup for continuous readings
        sensor.set_basic_setup()
        time.sleep(0.5)  # Wait for first conversion
        
        # Read color data
        color = sensor.get_all_channels()
        print(f"Red: {color.red}")
        print(f"Green: {color.green}")
        print(f"Blue: {color.blue}")
        print(f"White: {color.white}")
        
        # Get calculated values
        lux = sensor.get_lux()
        print(f"Lux: {lux:.2f}")
        
        cie_x, cie_y = sensor.get_cie_coordinates()
        print(f"CIE x,y: ({cie_x:.4f}, {cie_y:.4f})")
        
        cct = sensor.get_cct()
        print(f"CCT: {cct:.0f}K")
    else:
        print("Failed to initialize OPT4048")
