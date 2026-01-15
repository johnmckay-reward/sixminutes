#!/usr/bin/env python3
"""Psychedelic Wave Interference Patterns"""

import math
import time
import os

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Rainbow gradient
COLORS = [
    '\033[38;5;196m',  # Red
    '\033[38;5;202m',
    '\033[38;5;208m',  # Orange
    '\033[38;5;214m',
    '\033[38;5;220m',
    '\033[38;5;226m',  # Yellow
    '\033[38;5;190m',
    '\033[38;5;154m',
    '\033[38;5;118m',  # Green
    '\033[38;5;82m',
    '\033[38;5;46m',
    '\033[38;5;47m',
    '\033[38;5;48m',   # Cyan
    '\033[38;5;49m',
    '\033[38;5;50m',
    '\033[38;5;51m',
    '\033[38;5;45m',   # Blue
    '\033[38;5;39m',
    '\033[38;5;33m',
    '\033[38;5;27m',
    '\033[38;5;21m',
    '\033[38;5;57m',   # Purple
    '\033[38;5;93m',
    '\033[38;5;129m',
    '\033[38;5;165m',
    '\033[38;5;201m',  # Magenta
    '\033[38;5;200m',
    '\033[38;5;199m',
]
RESET = '\033[0m'

CHARS = ' ·∙•◦○◎●◉'

def wave_value(x, y, t, cx, cy, freq, phase):
    """Calculate wave value from a point source"""
    dx = x - cx
    dy = y - cy
    dist = math.sqrt(dx * dx + dy * dy)
    return math.sin(dist * freq - t + phase)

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

            # Moving wave sources
            sources = [
                (width * 0.3 + math.sin(t * 0.7) * width * 0.2,
                 height * 0.5 + math.cos(t * 0.5) * height * 0.3,
                 0.3, 0),
                (width * 0.7 + math.cos(t * 0.5) * width * 0.2,
                 height * 0.5 + math.sin(t * 0.6) * height * 0.3,
                 0.35, math.pi / 3),
                (width * 0.5 + math.sin(t * 0.3) * width * 0.3,
                 height * 0.3 + math.cos(t * 0.4) * height * 0.2,
                 0.25, math.pi / 2),
            ]

            for y in range(height):
                line = ''
                for x in range(width):
                    # Sum waves from all sources
                    total = 0
                    for cx, cy, freq, phase in sources:
                        total += wave_value(x, y, t, cx, cy, freq, phase)

                    # Normalize to 0-1
                    normalized = (total / len(sources) + 1) / 2

                    # Map to character and color
                    char_idx = int(normalized * (len(CHARS) - 1))
                    color_idx = int((normalized * 3 + t * 0.1) * len(COLORS)) % len(COLORS)

                    line += COLORS[color_idx] + CHARS[char_idx]

                lines.append(line + RESET)

            print(CLEAR + '\n'.join(lines), end='', flush=True)

            t += 0.15
            time.sleep(0.03)

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)

if __name__ == '__main__':
    main()
