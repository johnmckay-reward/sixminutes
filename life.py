#!/usr/bin/env python3
"""Conway's Game of Life - With cool patterns and neon colors!"""

import os
import sys
import tty
import termios
import select
import random
import time

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Age-based coloring - cells get brighter as they survive longer
COLORS = [
    '\033[38;5;22m',   # Newborn - dark
    '\033[38;5;28m',
    '\033[38;5;34m',
    '\033[38;5;40m',
    '\033[38;5;46m',   # Mature - bright green
    '\033[38;5;118m',
    '\033[38;5;154m',
    '\033[38;5;190m',
    '\033[38;5;226m',  # Ancient - gold
    '\033[38;5;231m',  # Elder - white
]
RESET = '\033[0m'

# Famous patterns
PATTERNS = {
    'glider': [(0, 0), (1, 0), (2, 0), (2, 1), (1, 2)],
    'blinker': [(0, 0), (1, 0), (2, 0)],
    'toad': [(1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1)],
    'beacon': [(0, 0), (1, 0), (0, 1), (3, 2), (2, 3), (3, 3)],
    'pulsar': [
        (2, 0), (3, 0), (4, 0), (8, 0), (9, 0), (10, 0),
        (0, 2), (5, 2), (7, 2), (12, 2),
        (0, 3), (5, 3), (7, 3), (12, 3),
        (0, 4), (5, 4), (7, 4), (12, 4),
        (2, 5), (3, 5), (4, 5), (8, 5), (9, 5), (10, 5),
        (2, 7), (3, 7), (4, 7), (8, 7), (9, 7), (10, 7),
        (0, 8), (5, 8), (7, 8), (12, 8),
        (0, 9), (5, 9), (7, 9), (12, 9),
        (0, 10), (5, 10), (7, 10), (12, 10),
        (2, 12), (3, 12), (4, 12), (8, 12), (9, 12), (10, 12),
    ],
    'glider_gun': [
        (0, 4), (0, 5), (1, 4), (1, 5),
        (10, 4), (10, 5), (10, 6), (11, 3), (11, 7), (12, 2), (12, 8),
        (13, 2), (13, 8), (14, 5), (15, 3), (15, 7),
        (16, 4), (16, 5), (16, 6), (17, 5),
        (20, 2), (20, 3), (20, 4), (21, 2), (21, 3), (21, 4),
        (22, 1), (22, 5), (24, 0), (24, 1), (24, 5), (24, 6),
        (34, 2), (34, 3), (35, 2), (35, 3),
    ],
    'spaceship': [(0, 1), (0, 3), (1, 0), (2, 0), (3, 0), (3, 3), (4, 0), (4, 1), (4, 2)],
}

class GameOfLife:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.generation = 0
        self.population = 0

    def randomize(self, density=0.3):
        for y in range(self.height):
            for x in range(self.width):
                self.grid[y][x] = 1 if random.random() < density else 0

    def add_pattern(self, pattern_name, offset_x=None, offset_y=None):
        if pattern_name not in PATTERNS:
            return

        pattern = PATTERNS[pattern_name]

        if offset_x is None:
            offset_x = self.width // 2 - 5
        if offset_y is None:
            offset_y = self.height // 2 - 5

        for dx, dy in pattern:
            x, y = offset_x + dx, offset_y + dy
            if 0 <= x < self.width and 0 <= y < self.height:
                self.grid[y][x] = 1

    def count_neighbors(self, x, y):
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx = (x + dx) % self.width
                ny = (y + dy) % self.height
                if self.grid[ny][nx] > 0:
                    count += 1
        return count

    def step(self):
        new_grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.population = 0

        for y in range(self.height):
            for x in range(self.width):
                neighbors = self.count_neighbors(x, y)
                cell = self.grid[y][x]

                if cell > 0:
                    # Alive cell
                    if neighbors in [2, 3]:
                        new_grid[y][x] = min(cell + 1, 100)  # Age increases
                        self.population += 1
                    # else dies
                else:
                    # Dead cell
                    if neighbors == 3:
                        new_grid[y][x] = 1  # Born
                        self.population += 1

        self.grid = new_grid
        self.generation += 1

    def render(self):
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                age = self.grid[y][x]
                if age > 0:
                    color_idx = min(age, len(COLORS) - 1)
                    char = '█' if age > 5 else '▓' if age > 2 else '▒'
                    line += COLORS[color_idx] + char + RESET
                else:
                    line += ' '
            lines.append(line)

        return CLEAR + '\n'.join(lines)

def get_key():
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 3

    game = GameOfLife(width, height)

    # Start with some cool patterns
    game.add_pattern('glider_gun', 5, 5)
    game.add_pattern('pulsar', width - 20, height // 2 - 6)

    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    print(HIDE_CURSOR, end='')

    paused = False

    try:
        while True:
            key = get_key()
            if key:
                if key.lower() == 'q':
                    break
                elif key == ' ':
                    paused = not paused
                elif key.lower() == 'r':
                    game = GameOfLife(width, height)
                    game.randomize()
                elif key.lower() == 'c':
                    game = GameOfLife(width, height)
                elif key.lower() == 'g':
                    game.add_pattern('glider', random.randint(0, width - 5), random.randint(0, height - 5))
                elif key.lower() == 'p':
                    game.add_pattern('pulsar', random.randint(0, width - 15), random.randint(0, height - 15))
                elif key.lower() == 's':
                    game.add_pattern('spaceship', random.randint(0, width - 10), random.randint(0, height - 5))

            if not paused:
                game.step()

            output = game.render()
            info = f' Gen: {game.generation} | Pop: {game.population} | [SPACE] pause [R] random [C] clear [G] glider [P] pulsar [Q] quit '
            print(output + '\n' + f'\033[7m{info[:width].ljust(width)}\033[0m', end='', flush=True)

            time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print(SHOW_CURSOR + RESET + CLEAR)
        print(f"Simulation ended at generation {game.generation}")

if __name__ == '__main__':
    main()
