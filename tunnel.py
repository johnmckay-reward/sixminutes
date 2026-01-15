#!/usr/bin/env python3
"""Infinite Tunnel - Hypnotic rotating tunnel effect"""

import math
import time
import os

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Trippy color palette
COLORS = []
for i in range(64):
    r = int(128 + 127 * math.sin(0.1 * i))
    g = int(128 + 127 * math.sin(0.1 * i + 2))
    b = int(128 + 127 * math.sin(0.1 * i + 4))
    r6, g6, b6 = r // 51, g // 51, b // 51
    COLORS.append(f'\033[38;5;{16 + 36*r6 + 6*g6 + b6}m')

RESET = '\033[0m'
CHARS = '·:;+=xX#@'

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 1

    center_x = width / 2
    center_y = height / 2

    print(HIDE_CURSOR, end='')

    t = 0
    try:
        while True:
            lines = []

            for y in range(height):
                line = ''
                for x in range(width):
                    # Convert to polar coordinates from center
                    dx = (x - center_x) / width * 2
                    dy = (y - center_y) / height * 2 * 2  # Aspect ratio

                    # Distance from center (for tunnel depth)
                    dist = math.sqrt(dx * dx + dy * dy) + 0.01

                    # Angle from center (for tunnel rotation)
                    angle = math.atan2(dy, dx)

                    # Tunnel coordinates
                    tunnel_z = 1.0 / dist  # Depth
                    tunnel_angle = angle + t * 0.5  # Rotation

                    # Checker pattern on tunnel walls
                    u = tunnel_z * 8 + t * 3
                    v = tunnel_angle * 8 / math.pi

                    # Create checker/stripe pattern
                    pattern = int(u) + int(v)

                    # Color based on depth and pattern
                    color_idx = int((tunnel_z * 10 + pattern + t * 2) % len(COLORS))
                    brightness = min(1, tunnel_z / 3)
                    char_idx = int(brightness * (len(CHARS) - 1))

                    if dist < 0.05:
                        line += ' '  # Center void
                    else:
                        line += COLORS[color_idx] + CHARS[char_idx]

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
