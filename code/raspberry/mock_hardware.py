import logging

import logging
from config import TAPE_LENGTH, STEPS_PER_CELL, INITIAL_HEAD_POSITION

class MockHardwareInterface:
    def __init__(self):
        self.logger = logging.getLogger("MockHW")
        self.tape_length = TAPE_LENGTH * 2 # Mock can be larger for viz
        self.leds = [(0, 0, 0)] * self.tape_length
        self.current_index = INITIAL_HEAD_POSITION 
        self.logger.info(f"Mock Hardware Initialized. Tape Length: {self.tape_length}. Head at {self.current_index}")

    def connect(self):
        return True

    def send_command(self, cmd):
        return "ACK"

    def move_tape(self, steps):
        # We assume STEPS_PER_CELL steps = 1 cell.
        # Positive steps = Move Logical Head Right -> Index + 1
        # Negative steps = Move Logical Head Left -> Index - 1
        direction = 1 if steps > 0 else -1
        count = abs(steps) // STEPS_PER_CELL
        if count == 0 and steps != 0: count = 1 # Force at least 1 if small move
        
        self.current_index += (direction * count)
        # self.logger.info(f"Mock Motor: Moved to Index {self.current_index}")
        return True

    def set_led(self, index, r, g, b):
        if 0 <= index < self.tape_length:
            self.leds[index] = (r, g, b)
            return True
        return False

    def clear_leds(self):
        self.leds = [(0, 0, 0)] * self.tape_length
        return True

    def read_sensors(self):
        # Return the color of the LED at the current head position
        if 0 <= self.current_index < self.tape_length:
            r, g, b = self.leds[self.current_index]
            return {'r': r, 'g': g, 'b': b, 'sw': 1}
        else:
            return {'r': 0, 'g': 0, 'b': 0, 'sw': 1} # Out of bounds = Black

    def reset(self):
        self.current_index = INITIAL_HEAD_POSITION
        self.leds = [(0, 0, 0)] * self.tape_length
        self.logger.info("Mock Hardware Reset.")

    def display_text(self, text):
        print(f"[DISPLAY 8-SEG]: {text}")
        return True

    def close(self):
        pass

    def print_tape(self, color_map=None, reverse_map=None):
        # Visual representation
        # Show a window around current index
        window = 10
        start = max(0, self.current_index - window)
        end = min(self.tape_length, self.current_index + window)
        
        # Helper to reverse lookup color
        def get_symbol(r, g, b):
            # 1. Direct Reverse Map (Color -> Sym)
            if reverse_map:
                return reverse_map.get((r,g,b), '?')
            
            # 2. Forward Map (Sym -> Color) - Slow lookup
            if color_map:
                 for sym, col in color_map.items():
                    if col == (r, g, b):
                        return sym
                 return '?'

            # 3. Fallback
            if (r,g,b) == (0,0,0): return '_'
            return '#'

        # Collect symbols first to determine width
        symbols = []
        for i in range(start, end):
            r, g, b = self.leds[i]
            symbols.append(str(get_symbol(r, g, b)))
            
        # Determine max width for alignment (min 3)
        max_len = 0
        for s in symbols:
            max_len = max(max_len, len(s))
        cell_width = max(3, max_len + 2) # Padding
        
        line_chars = ""
        line_ptr = ""
        
        for i in range(len(symbols)):
            sym = symbols[i]
            # Center symbol in cell
            line_chars += sym.center(cell_width)
            
            # Pointer
            abs_idx = start + i
            if abs_idx == self.current_index:
                line_ptr += "^".center(cell_width)
            else:
                line_ptr += " " * cell_width
        
        print("\n" + "-" * (len(line_chars)))
        print(f"Tape View (Idx {self.current_index}):")
        print(line_chars)
        print(line_ptr)
        print("-" * (len(line_chars)) + "\n")

