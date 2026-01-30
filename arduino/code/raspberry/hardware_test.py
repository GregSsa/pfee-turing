import time
import sys
import argparse
from hardware import HardwareInterface
import config

def test_leds(hw):
    print("Testing LEDs...")
    colors = [
        (255, 0, 0),   # Red
        (0, 255, 0),   # Green
        (0, 0, 255),   # Blue
        (255, 255, 255), # White
        (0, 0, 0)      # Off
    ]
    
    for r, g, b in colors:
        print(f"Setting All to RGB({r},{g},{b})")
        # Set a few LEDs
        for i in range(10): 
            hw.set_led(i, r, g, b)
        time.sleep(0.5)
    
    print("LED Test Complete.")

def test_motor(hw):
    print("Testing Motor...")
    steps = config.STEPS_PER_CELL
    print(f"Moving Forward {steps} steps...")
    hw.move_tape(steps)
    time.sleep(1)
    
    print(f"Moving Backward {steps} steps...")
    hw.move_tape(-steps)
    time.sleep(1)
    print("Motor Test Complete.")

def test_sensor(hw):
    print("Testing Sensor (Press Ctrl+C to stop)...")
    try:
        while True:
            data = hw.read_sensors()
            if data:
                print(f"R: {data['r']:3} | G: {data['g']:3} | B: {data['b']:3} | SW: {data['sw']}")
            else:
                print("Read Error")
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("Stopped.")

def main():
    parser = argparse.ArgumentParser(description='Hardware Component Tester')
    parser.add_argument('--port', type=str, default=config.DEFAULT_SERIAL_PORT, help='Arduino Serial Port')
    args = parser.parse_args()

    print(f"Connecting to Arduino on {args.port}...")
    hw = HardwareInterface(port=args.port)
    
    if hw.connect():
        print("SUCCESS: Connected to Arduino.")
    else:
        print("FAILURE: Could not connect.")
        return

    while True:
        print("\n--- Hardware Test Menu ---")
        print("1. Test LEDs (Color Cycle)")
        print("2. Test Motor (Move Forward/Back)")
        print("3. Test Sensor (Reading Loop)")
        print("4. Clear LEDs")
        print("5. Exit")
        
        choice = input("Select: ")
        
        if choice == '1':
            test_leds(hw)
        elif choice == '2':
            test_motor(hw)
        elif choice == '3':
            test_sensor(hw)
        elif choice == '4':
            hw.clear_leds()
            print("LEDs Cleared.")
        elif choice == '5':
            hw.close()
            break
        else:
            print("Invalid Selection")

if __name__ == "__main__":
    main()
