
import time
import argparse
import sys
import os
import json
from hardware import HardwareInterface
from turing import TuringMachine
from brainfuck import BrainfuckRunner
import config
import logging

try:
    from mock_hardware import MockHardwareInterface
except ImportError:
    MockHardwareInterface = None

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(message)s') # Simplified format for CLI
logger = logging.getLogger("Main")


def list_files(directory, ext):
    try:
        files = [f for f in os.listdir(directory) if f.endswith(ext)]
        return files
    except FileNotFoundError:
        logger.error(f"Directory {directory} not found.")
        return []

def calibration_mode(hw):
    print("\n--- Calibration Mode ---")
    print("Place sensor over a color and press Enter to read.")
    print("Then type the symbol (0-9, +, -, *, =, B) to map it.")
    
    color_map = {}
    
    # Load existing if available
    try:
        with open(config.CALIBRATION_FILE, 'r') as f:
            color_map = json.load(f)
            for k,v in color_map.items(): color_map[k] = tuple(v)
    except:
        pass

    while True:
        cmd = input("Press Enter to Read (or 'q' to quit, 's' to save): ")
        if cmd == 'q': break
        if cmd == 's':
            with open(config.CALIBRATION_FILE, 'w') as f:
                json.dump(color_map, f)
            print(f"Saved to {config.CALIBRATION_FILE}")
            continue
            
        data = hw.read_sensors()
        if data:
            r, g, b = data['r'], data['g'], data['b']
            print(f"READ: R={r}, G={g}, B={b}")
            sym = input("Enter Symbol for this color: ").strip()
            if sym:
                color_map[sym] = (r, g, b)
                print(f"Mapped RGB({r},{g},{b}) -> '{sym}'")
        else:
            print("Read failed.")
    
    return color_map

def main():
    parser = argparse.ArgumentParser(description='Cybernetic Turing Machine Controller')
    parser.add_argument('--port', type=str, default=config.DEFAULT_SERIAL_PORT, help='Arduino Serial Port')
    parser.add_argument('--sim', action='store_true', help='Run in Simulation Mode (No Hardware)')
    args = parser.parse_args()
    hw = None
    if args.sim:
        print(">>> STARTING IN SIMULATION MODE <<<")
        hw = MockHardwareInterface() if MockHardwareInterface else None
        if not hw:
            print("MockHardwareInterface source not found.")
            return
        hw.connect()
    else:
        hw = HardwareInterface(port=args.port)
        if not hw.connect():
            print("Could not connect to Arduino. Hardware operations will fail.")
    
    # Check for calibration
    default_calibration = {}
    if os.path.exists(config.CALIBRATION_FILE):
        print("Loading calibration file...")
    elif args.sim:
        print("Loading default SIMULATION calibration...")
        # Populate Default Colors for Sim
        # Matches turing.py default map
        default_calibration = config.DEFAULT_COLOR_MAP
    else:
        print("No calibration file found. Please run Calibration Mode.")

    while True:
        print("\n=== Turing Machine Controller ===")
        print("1. Run Transaction Table (Select File)")
        print("2. Run Brainfuck Demo")
        print("3. Calibration Mode")
        print("4. Manual Control")
        print("5. Exit")
        
        choice = input("Select: ")
        
        if choice == '1':
            files = list_files(config.TRANSITION_DIR, '.txt')
            if not files:
                print("No files found.")
                continue
            
            print("\nAvailable Tables:")
            for i, f in enumerate(files):
                print(f"{i+1}. {f}")
            
            try:
                idx = int(input("Select file #: ")) - 1
                if 0 <= idx < len(files):
                    tm = TuringMachine(hw)
                    
                    # Load Calibration
                    if default_calibration:
                        tm.color_map = default_calibration
                    elif os.path.exists(config.CALIBRATION_FILE):
                         with open(config.CALIBRATION_FILE, 'r') as f:
                             d = json.load(f)
                             tm.color_map = {k: tuple(v) for k,v in d.items()}
                    
                    if args.sim and hasattr(tm.hw, 'reset'):
                        tm.hw.reset()

                    filepath = os.path.join(config.TRANSITION_DIR, files[idx])
                    if tm.load_transition_table(filepath):
                        print(f"Loaded {filepath}. Starting...")
                        
                        if args.sim:
                            if idx == 1:
                                example = "111+1"
                            elif idx == 2:
                                example = "9+8"
                            elif idx == 3:
                                example = "1"
                            else:
                                example = "101"
                            init_str = input(f"Sim: Enter initial tape string (e.g. '{example}'): ")
                            for i, c in enumerate(init_str):
                                # Set color based on map
                                if c in tm.color_map:
                                    r,g,b = tm.color_map[c]
                                    tm.hw.set_led(tm.head_position + i, r, g, b)
                                    
                        while True:
                            # Visual Sim
                            if hasattr(hw, 'print_tape'):
                                hw.print_tape(tm.color_map)
                            
                            if not tm.step():
                                break
                            
                            if args.sim:
                                time.sleep(config.SIMULATION_DELAY) # Slow down for viewing
                    else:
                        print("Failed to load table.")
                else:
                    print("Invalid selection")
            except ValueError as e:
                print(f"Error: {e}")
            
        elif choice == '2':
            files = list_files(config.BRAINFUCK_DIR, '.bf')
            if not files:
                print("No .bf files found in brainfuck_prgm.")
                continue
                
            print("\nAvailable BF Programs:")
            for i, f in enumerate(files):
                print(f"{i+1}. {f}")
            
            try:
                idx = int(input("Select file #: ")) - 1
                if 0 <= idx < len(files):
                    filepath = os.path.join(config.BRAINFUCK_DIR, files[idx])
                    with open(filepath, 'r') as f:
                        code = f.read().strip()
                    
                    if args.sim and hasattr(hw, 'reset'):
                        hw.reset()
                        
                    bf = BrainfuckRunner(hw)
                    print(f"Running BF: {files[idx]}")
                    print(f"Code: {code}")
                    bf.run(code)
                else:
                    print("Invalid selection")
            except ValueError:
                print("Invalid input")
            
        elif choice == '3':
            if args.sim:
                print("Calibration skipped in Sim mode.")
            else:
                calibration_mode(hw)
            
        elif choice == '4':
            cmd = input("Enter Cmd (M <steps>, L <idx> <r> <g> <b>, S): ")
            hw.send_command(cmd)
            
        elif choice == '5':
            hw.close()
            break

main()