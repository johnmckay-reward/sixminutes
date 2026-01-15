#!/usr/bin/env python3
"""The Matrix Digital Rain Effect"""

import random
import time
import os

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Matrix characters (katakana + latin + numbers + symbols)
CHARS = 'ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!@#$%^&*()+-=[]{}|;:<>?'

# Green color gradient (dark to bright)
GREENS = [
    '\033[38;5;22m',   # Darkest
    '\033[38;5;28m',
    '\033[38;5;34m',
    '\033[38;5;40m',
    '\033[38;5;46m',   # Bright green
    '\033[38;5;82m',
    '\033[38;5;118m',
    '\033[38;5;154m',
    '\033[38;5;191m',  # Yellow-green
    '\033[38;5;231m',  # White (head)
]
RESET = '\033[0m'

class Stream:
    def __init__(self, x, height):
        self.x = x
        self.height = height
        self.y = random.randint(-20, 0)
        self.speed = random.uniform(0.5, 2.0)
        self.length = random.randint(8, 25)
        self.chars = [random.choice(CHARS) for _ in range(self.length)]

    def update(self):
        self.y += self.speed
        # Randomly change characters for that flickering effect
        if random.random() < 0.3:
            idx = random.randint(0, len(self.chars) - 1)
            self.chars[idx] = random.choice(CHARS)

    def is_offscreen(self):
        return self.y - self.length > self.height

    def reset(self, height):
        self.y = random.randint(-20, -5)
        self.speed = random.uniform(0.5, 2.0)
        self.length = random.randint(8, 25)
        self.chars = [random.choice(CHARS) for _ in range(self.length)]

class MatrixRain:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        # Create streams for each column (with some gaps)
        self.streams = []
        for x in range(width):
            if random.random() < 0.7:  # 70% of columns have streams
                self.streams.append(Stream(x, height))
                # Some columns have multiple streams
                if random.random() < 0.3:
                    self.streams.append(Stream(x, height))

    def update(self):
        for stream in self.streams:
            stream.update()
            if stream.is_offscreen():
                stream.reset(self.height)

    def render(self):
        # Create buffer
        buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        color_buffer = [[RESET for _ in range(self.width)] for _ in range(self.height)]

        for stream in self.streams:
            for i, char in enumerate(stream.chars):
                y = int(stream.y) - i
                if 0 <= y < self.height:
                    # Calculate brightness based on position in stream
                    if i == 0:
                        color = GREENS[-1]  # White head
                    else:
                        brightness = max(0, len(GREENS) - 2 - int(i * len(GREENS) / stream.length))
                        color = GREENS[brightness]

                    buffer[y][stream.x] = char
                    color_buffer[y][stream.x] = color

        # Build output
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                line += color_buffer[y][x] + buffer[y][x]
            lines.append(line + RESET)

        return CLEAR + '\n'.join(lines)

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 1

    matrix = MatrixRain(width, height)

    print(HIDE_CURSOR, end='')

    try:
        while True:
            matrix.update()
            print(matrix.render(), end='', flush=True)
            time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)
        print("Wake up, Neo...")

if __name__ == '__main__':
    main()
