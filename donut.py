#!/usr/bin/env python3
"""Spinning 3D ASCII Donut - The classic demoscene effect"""

import math
import time
import os

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Gradient characters from dark to bright
LUMINANCE = '.,-~:;=!*#$@'

# Colors for extra flair
COLORS = [
    '\033[38;5;201m',  # Magenta
    '\033[38;5;200m',
    '\033[38;5;199m',
    '\033[38;5;198m',
    '\033[38;5;197m',
    '\033[38;5;196m',  # Red
    '\033[38;5;202m',
    '\033[38;5;208m',  # Orange
    '\033[38;5;214m',
    '\033[38;5;220m',
    '\033[38;5;226m',  # Yellow
    '\033[38;5;190m',
]
RESET = '\033[0m'

def render_donut(A, B, width, height):
    """Render a frame of the spinning donut"""
    output = [[' ' for _ in range(width)] for _ in range(height)]
    zbuffer = [[0 for _ in range(width)] for _ in range(height)]

    cos_A, sin_A = math.cos(A), math.sin(A)
    cos_B, sin_B = math.cos(B), math.sin(B)

    # Donut parameters
    R1 = 1      # Radius of the tube
    R2 = 2      # Distance from center of torus to center of tube
    K2 = 5      # Distance from viewer
    K1 = width * K2 * 3 / (8 * (R1 + R2))  # Scale factor

    # Sample the surface of the torus
    theta = 0
    while theta < 2 * math.pi:
        cos_theta, sin_theta = math.cos(theta), math.sin(theta)

        phi = 0
        while phi < 2 * math.pi:
            cos_phi, sin_phi = math.cos(phi), math.sin(phi)

            # 3D coordinates of a point on the torus
            circle_x = R2 + R1 * cos_theta
            circle_y = R1 * sin_theta

            # Apply rotations
            x = circle_x * (cos_B * cos_phi + sin_A * sin_B * sin_phi) - circle_y * cos_A * sin_B
            y = circle_x * (sin_B * cos_phi - sin_A * cos_B * sin_phi) + circle_y * cos_A * cos_B
            z = K2 + cos_A * circle_x * sin_phi + circle_y * sin_A
            ooz = 1 / z  # One over z (for depth)

            # Project to 2D
            xp = int(width / 2 + K1 * ooz * x)
            yp = int(height / 2 - K1 * ooz * y * 0.5)  # 0.5 for aspect ratio

            # Calculate luminance (normal dot light direction)
            L = cos_phi * cos_theta * sin_B - cos_A * cos_theta * sin_phi - sin_A * sin_theta + cos_B * (cos_A * sin_theta - cos_theta * sin_A * sin_phi)

            if 0 <= xp < width and 0 <= yp < height:
                if ooz > zbuffer[yp][xp]:
                    zbuffer[yp][xp] = ooz
                    luminance_index = int(L * 8)
                    if luminance_index > 0:
                        luminance_index = min(luminance_index, len(LUMINANCE) - 1)
                        output[yp][xp] = (LUMINANCE[luminance_index], luminance_index)

            phi += 0.02
        theta += 0.07

    return output

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 2

    print(HIDE_CURSOR, end='')

    A = 0  # Rotation around X
    B = 0  # Rotation around Z

    try:
        while True:
            frame = render_donut(A, B, width, height)

            # Build output with colors
            lines = []
            for row in frame:
                line = ''
                for cell in row:
                    if isinstance(cell, tuple):
                        char, idx = cell
                        color = COLORS[idx % len(COLORS)]
                        line += color + char
                    else:
                        line += cell
                lines.append(line + RESET)

            print(CLEAR + '\n'.join(lines), end='', flush=True)

            A += 0.07
            B += 0.03
            time.sleep(0.03)

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)

if __name__ == '__main__':
    main()
