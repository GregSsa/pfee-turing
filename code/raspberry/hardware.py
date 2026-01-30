import serial
import time
import logging
from config import DEFAULT_SERIAL_PORT, BAUDRATE, SERIAL_TIMEOUT

class HardwareInterface:
    def __init__(self, port=DEFAULT_SERIAL_PORT, baudrate=BAUDRATE):
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        self.logger = logging.getLogger("Hardware")

    def connect(self):
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=SERIAL_TIMEOUT)
            time.sleep(2) # Wait for Arduino reset
            self.logger.info(f"Connected to Arduino on {self.port}")
            self.ser.reset_input_buffer()
            return True
        except serial.SerialException as e:
            self.logger.error(f"Failed to connect: {e}")
            return False

    def send_command(self, cmd):
        if not self.ser:
            self.logger.error("Not connected")
            return None
        
        full_cmd = f"{cmd}\n"
        self.ser.write(full_cmd.encode('utf-8'))
        try:
            response = self.ser.readline().decode('utf-8').strip()
            return response
        except UnicodeDecodeError:
            return ""

    def move_tape(self, steps):
        self.logger.info(f"Moving tape {steps} steps")
        resp = self.send_command(f"M {steps}")
        return resp == "ACK M"

    def set_led(self, index, r, g, b):
        resp = self.send_command(f"L {index} {int(r)} {int(g)} {int(b)}")
        return resp == "ACK L"

    def clear_leds(self):
        resp = self.send_command("C")
        return resp == "ACK C"

    def read_sensors(self):
        """
        Returns {'r': int, 'g': int, 'b': int, 'sw': int}
        Protocol: S -> "R:100,G:200,B:50,SW:1"
        """
        resp = self.send_command("S")
        if not resp or "R:" not in resp:
            return None
        
        try:
            parts = resp.split(',')
            data = {}
            for p in parts:
                k, v = p.split(':')
                data[k.lower()] = int(v)
            return data
        except Exception as e:
            self.logger.error(f"Error parsing sensor data '{resp}': {e}")
            return None

    def display_text(self, text):
        # Truncate to 8 chars
        clean_text = text[:8]
        resp = self.send_command(f"D {clean_text}")
        return resp == "ACK D"

    def close(self):
        if self.ser:
            self.ser.close()
