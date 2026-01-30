import logging
import sys
import time

from config import STEPS_PER_CELL, TAPE_LENGTH, INITIAL_HEAD_POSITION, BF_COLOR_CYCLE_1, BF_COLOR_CYCLE_2

class BrainfuckRunner:
    def __init__(self, hardware, tape_length=TAPE_LENGTH):
        self.hw = hardware
        self.tape_length = tape_length
        self.tape = [0] * tape_length
        self.ptr = 0 # Data Pointer
        self.logger = logging.getLogger("Brainfuck")
        
        # BF Command Color Map
        self.cmd_map = {
            '>': (0, 0, 255),       # Blue
            '<': (0, 0, 128),       # Navy
            '+': (0, 255, 0),       # Green
            '-': (255, 0, 0),       # Red
            '.': (255, 255, 0),     # Yellow
            ',': (0, 255, 255),     # Cyan
            '[': (255, 165, 0),     # Orange
            ']': (255, 100, 0),     # Dark Orange
        }

    def run(self, code):
        self.logger.info("Starting Brainfuck execution...")
        self.hw.reset() # Start fresh
        
        # 1. Write Code to Tape (Physical/Mock)
        self.logger.info("Writing Program to Tape...")
        for i, char in enumerate(code):
            if char in self.cmd_map:
                r,g,b = self.cmd_map[char]
                self.hw.set_led(i, r, g, b)
            else:
                self.hw.set_led(i, 50, 50, 50) # Unknown/Comment -> Gray

        # Pre-compute jumps
        jumps = {}
        stack = []
        for i, c in enumerate(code):
            if c == '[': stack.append(i)
            elif c == ']':
                if not stack: raise ValueError("Unmatched ]")
                start = stack.pop()
                jumps[start] = i
                jumps[i] = start
        if stack: raise ValueError("Unmatched [")

        pc = 0 # Program Counter
        curr_hw_pos = 0 # Track hardware head position (PC)
        
        while pc < len(code):
            cmd = code[pc]
            
            # Move Hardware Tape to PC
            move_delta = pc - curr_hw_pos
            if move_delta != 0:
                self.hw.move_tape(move_delta * STEPS_PER_CELL)
                curr_hw_pos = pc

            # Execute Logic
            if cmd == '>':
                self.ptr = (self.ptr + 1) % self.tape_length
            elif cmd == '<':
                self.ptr = (self.ptr - 1) % self.tape_length
            elif cmd == '+':
                self.tape[self.ptr] = (self.tape[self.ptr] + 1) % 256
            elif cmd == '-':
                self.tape[self.ptr] = (self.tape[self.ptr] - 1) % 256
            elif cmd == '.':
                sys.stdout.write(chr(self.tape[self.ptr]))
                sys.stdout.flush()
            elif cmd == ',':
                pass 
            elif cmd == '[':
                if self.tape[self.ptr] == 0: pc = jumps[pc]
            elif cmd == ']':
                if self.tape[self.ptr] != 0: pc = jumps[pc]
            
            # Visual Debug
            print("\n" + "="*50)
            print(f"Code Exec: PC={pc} Cmd='{cmd}'")

            # Memory View (Virtual)
            start = max(0, self.ptr - 5)
            end = min(self.tape_length, self.ptr + 6)
            mem_view = ""
            ptr_view = ""
            for i in range(start, end):
                mem_view += f" {self.tape[i]:3} "
                if i == self.ptr: ptr_view += "  ^  "
                else: ptr_view += "     "
            print(f"Memory (Data): {mem_view}")
            print(f"               {ptr_view}")

            # Update Display (MAX7219)
            if hasattr(self.hw, 'display_text'):
                # Show current cell + next cell
                v1 = self.tape[self.ptr]
                v2 = self.tape[(self.ptr+1)%self.tape_length]
                disp_str = f"{v1:03d} {v2:03d}"
                self.hw.display_text(disp_str)

            # Tape View (Physical - Shows Code)
            if hasattr(self.hw, 'print_tape'):
                reverse_map = {v: k for k, v in self.cmd_map.items()}
                self.hw.print_tape(color_map=None, reverse_map=reverse_map)

            pc += 1
            time.sleep(0.5)

        self.logger.info("Brainfuck execution finished.")
