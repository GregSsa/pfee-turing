import time
import logging
import os
from config import STEPS_PER_CELL, TAPE_LENGTH, INITIAL_HEAD_POSITION, DEFAULT_COLOR_MAP

class TuringMachine:
    def __init__(self, hardware, tape_length=TAPE_LENGTH):
        self.hw = hardware
        self.tape_length = tape_length
        self.tape = ['B'] * tape_length # Initialize with Blank ('B')
        self.head_position = INITIAL_HEAD_POSITION
        self.state = 'q0' 
        self.transitions = {} # Dict[ (state, symbol) ] = (new_state, write_symbol, direction)
        self.logger = logging.getLogger("TuringLogic")
        
        # Color Calibration Map (Symbol -> (R, G, B))
        self.color_map = DEFAULT_COLOR_MAP.copy()
    
    def load_transition_table(self, filepath):
        self.transitions = {}
        self.state = 'q0' # Reset state
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'): continue
                    if '->' not in line: continue
                    
                    # Parse: q0, 0 -> q0, 0, R
                    lhs, rhs = line.split('->')
                    
                    # LHS: q0, 0
                    current_state, read_sym = [x.strip() for x in lhs.split(',')]
                    
                    # RHS: q0, 0, R
                    parts = [x.strip() for x in rhs.split(',')]
                    if len(parts) == 3:
                        new_state, write_sym, direction = parts
                        
                        # Store
                        self.transitions[(current_state, read_sym)] = (new_state, write_sym, direction)
                        
            self.logger.info(f"Loaded {len(self.transitions)} transitions from {os.path.basename(filepath)}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load table: {e}")
            return False

    def get_symbol_from_color(self, r, g, b):
        # Find closest Euclidean distance
        best_sym = 'B'
        min_dist = float('inf')
        
        for sym, color in self.color_map.items():
            cr, cg, cb = color
            dist = (r - cr)**2 + (g - cg)**2 + (b - cb)**2
            if dist < min_dist:
                min_dist = dist
                best_sym = sym
        
        # Threshold? If too dark, maybe B/0?
        # For now, nearest neighbor
        return best_sym

    def read_tape_symbol(self):
        # 1. Read Sensor
        data = self.hw.read_sensors()
        if not data:
            self.logger.error("Sensor read failed")
            return 'B'
        
        r, g, b = data['r'], data['g'], data['b']
        sym = self.get_symbol_from_color(r, g, b)
        self.logger.info(f"Sensor RGB({r},{g},{b}) -> Symbol '{sym}'")
        return sym

    def write_tape_symbol(self, symbol):
        # Set LED to represent symbol
        if symbol in self.color_map:
            r, g, b = self.color_map[symbol]
            self.hw.set_led(self.head_position, r, g, b)
            # Update internal model if we were tracking it
            self.tape[self.head_position] = symbol 

    def step(self):
        start_time = time.time()
        
        # 1. Read Symbol
        read_sym = self.read_tape_symbol()
        
        # 2. Lookup Transition
        key = (self.state, read_sym)
        match = self.transitions.get(key)
        
        if not match:
            # Check for wildcard symbol '*'
            key_wild = (self.state, '*')
            match = self.transitions.get(key_wild)

        if match:
            new_state, write_sym, move_dir = match
            
            if new_state == 'HALT' or new_state == 'REJECT':
                self.logger.info(f"Terminated: {new_state}")
                return False # Stop

            self.logger.info(f"State: {self.state}, Read: {read_sym} -> Write: {write_sym}, Move: {move_dir}, New: {new_state}")
            
            # 3. Write
            if write_sym != read_sym and write_sym != '*': 
                 self.write_tape_symbol(write_sym)
            
            # Update Display (MAX7219)
            try:
                state_num = int(self.state[1:]) if self.state.startswith('q') else 0
            except ValueError: 
                state_num = 0
            
            # Format: "II  SS" (Index, Space, State)
            disp_str = f"{self.head_position:02d} {state_num:02d}"
            if hasattr(self.hw, 'display_text'):
                self.hw.display_text(disp_str)
            
            # 4. Move
            if move_dir == 'R':
                self.head_position += 1
                self.hw.move_tape(STEPS_PER_CELL)
            elif move_dir == 'L':
                self.head_position -= 1
                self.hw.move_tape(-STEPS_PER_CELL)
            
            # 5. Update State
            self.state = new_state
            return True
        else:
            self.logger.info(f"Halted: No transition for ({self.state}, {read_sym})")
            return False
