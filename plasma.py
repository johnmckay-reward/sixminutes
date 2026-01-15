#!/usr/bin/env python3
"""Old-school Plasma Effect - Pure demoscene vibes"""

import math
import time
import os

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

def create_palette():
    """Create a smooth cycling color palette"""
    palette = []
    for i in range(256):
        r = int(128 + 127 * math.sin(math.pi * i / 32))
        g = int(128 + 127 * math.sin(math.pi * i / 64 + 2))
        b = int(128 + 127 * math.sin(math.pi * i / 128 + 4))
        # Convert to 256-color ANSI
        r6 = int(r / 51)
        g6 = int(g / 51)
        b6 = int(b / 51)
        color_code = 16 + 36 * r6 + 6 * g6 + b6
        palette.append(f'\033[38;5;{color_code}m')
    return palette

PALETTE = create_palette()
RESET = '\033[0m'

CHARS = '░▒▓█▓▒░'

def plasma(x, y, t):
    """Classic plasma function combining multiple sine waves"""
    v = math.sin(x / 16.0 + t)
    v += math.sin(y / 8.0 + t)
    v += math.sin((x + y) / 16.0 + t)
    v += math.sin(math.sqrt(x * x + y * y) / 8.0 + t)
    return v

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 1

    print(HIDE_CURSOR, end='')

    t = 0
    try:
        while True:
            lines = []

            for y in range(height):
                line = ''
                for x in range(width):
                    # Calculate plasma value
                    v = plasma(x * 2, y * 4, t)  # Scale for aspect ratio

                    # Map to palette (normalize -4 to 4 range to 0-255)
                    palette_idx = int((v + 4) / 8 * 255) % 256
                    char_idx = int((v + 4) / 8 * len(CHARS)) % len(CHARS)

                    line += PALETTE[palette_idx] + CHARS[char_idx]

                lines.append(line + RESET)

            print(CLEAR + '\n'.join(lines), end='', flush=True)

            t += 0.1
            time.sleep(0.03)

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)

if __name__ == '__main__':
    main()
