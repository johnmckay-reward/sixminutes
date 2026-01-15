#!/usr/bin/env python3
"""Bouncing DVD Logo - The classic screensaver we all watched"""

import time
import os
import random

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

COLORS = [
    '\033[38;5;196m',  # Red
    '\033[38;5;208m',  # Orange
    '\033[38;5;226m',  # Yellow
    '\033[38;5;46m',   # Green
    '\033[38;5;51m',   # Cyan
    '\033[38;5;21m',   # Blue
    '\033[38;5;201m',  # Magenta
]
RESET = '\033[0m'

LOGO = [
    "╔═══════════════╗",
    "║  ██████╗ ██╗  ║",
    "║  ██╔══██╗██║  ║",
    "║  ██║  ██║██║  ║",
    "║  ██║  ██║╚═╝  ║",
    "║  ╚█████╔╝██╗  ║",
    "║   ╚════╝ ╚═╝  ║",
    "╚═══════════════╝",
]

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 1

    logo_width = len(LOGO[0])
    logo_height = len(LOGO)

    x = random.randint(0, width - logo_width)
    y = random.randint(0, height - logo_height)
    dx = random.choice([-1, 1])
    dy = random.choice([-1, 1])

    color_idx = 0
    corner_hits = 0

    print(HIDE_CURSOR, end='')

    try:
        while True:
            # Move
            x += dx
            y += dy

            # Bounce
            corner = False
            if x <= 0 or x >= width - logo_width:
                dx = -dx
                color_idx = (color_idx + 1) % len(COLORS)
                corner = True
            if y <= 0 or y >= height - logo_height:
                dy = -dy
                color_idx = (color_idx + 1) % len(COLORS)
                if corner:
                    corner_hits += 1

            # Render
            lines = [CLEAR]
            for row in range(height):
                line = ''
                for col in range(width):
                    if y <= row < y + logo_height and x <= col < x + logo_width:
                        logo_row = row - y
                        logo_col = col - x
                        line += COLORS[color_idx] + LOGO[logo_row][logo_col]
                    else:
                        line += ' '
                lines.append(line + RESET)

            info = f' Corner hits: {corner_hits} | {"🎉 CORNER! " if corner_hits > 0 and corner else "Waiting for corner..."}'
            print('\n'.join(lines) + f'\033[7m{info.ljust(width)}\033[0m', end='', flush=True)

            time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)
        print(f"Total corner hits: {corner_hits}")

if __name__ == '__main__':
    main()
