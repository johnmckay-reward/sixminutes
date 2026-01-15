#!/usr/bin/env python3
"""Interactive Mandelbrot Fractal Explorer - Zoom into infinity!"""

import os
import sys
import tty
import termios
import select

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Beautiful color gradient for the fractal
PALETTE = [
    '\033[38;5;16m',   # Black (inside set)
    '\033[38;5;17m',   # Deep blue
    '\033[38;5;18m',
    '\033[38;5;19m',
    '\033[38;5;20m',
    '\033[38;5;21m',   # Blue
    '\033[38;5;27m',
    '\033[38;5;33m',
    '\033[38;5;39m',
    '\033[38;5;45m',   # Cyan
    '\033[38;5;51m',
    '\033[38;5;50m',
    '\033[38;5;49m',
    '\033[38;5;48m',
    '\033[38;5;47m',   # Green
    '\033[38;5;46m',
    '\033[38;5;82m',
    '\033[38;5;118m',
    '\033[38;5;154m',
    '\033[38;5;190m',  # Yellow
    '\033[38;5;226m',
    '\033[38;5;220m',
    '\033[38;5;214m',
    '\033[38;5;208m',  # Orange
    '\033[38;5;202m',
    '\033[38;5;196m',  # Red
    '\033[38;5;197m',
    '\033[38;5;198m',
    '\033[38;5;199m',
    '\033[38;5;200m',  # Magenta
    '\033[38;5;201m',
    '\033[38;5;165m',
]
RESET = '\033[0m'

CHARS = ' ·∴∷░▒▓█'

def mandelbrot(c_real, c_imag, max_iter):
    """Calculate escape time for a point in the Mandelbrot set"""
    z_real, z_imag = 0, 0
    for i in range(max_iter):
        if z_real * z_real + z_imag * z_imag > 4:
            # Smooth coloring
            log_zn = (z_real * z_real + z_imag * z_imag) / 2
            nu = i + 1 - (log_zn / 2) if log_zn > 0 else i
            return nu
        z_real, z_imag = z_real * z_real - z_imag * z_imag + c_real, 2 * z_real * z_imag + c_imag
    return max_iter

def render_mandelbrot(width, height, x_center, y_center, zoom, max_iter):
    """Render the Mandelbrot set to a string"""
    x_range = 3.5 / zoom
    y_range = 2.0 / zoom

    x_min = x_center - x_range / 2
    y_min = y_center - y_range / 2

    lines = []
    for py in range(height):
        line = ''
        for px in range(width):
            # Map pixel to complex plane
            c_real = x_min + (px / width) * x_range
            c_imag = y_min + (py / height) * y_range

            # Calculate iterations
            n = mandelbrot(c_real, c_imag, max_iter)

            if n >= max_iter:
                line += PALETTE[0] + '█'
            else:
                color_idx = int(n % len(PALETTE))
                char_idx = int((n % (len(CHARS) - 1))) + 1
                line += PALETTE[color_idx] + CHARS[char_idx]

        lines.append(line + RESET)

    return CLEAR + '\n'.join(lines)

def get_key():
    """Non-blocking key read"""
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

    # Starting view
    x_center = -0.5
    y_center = 0.0
    zoom = 1.0
    max_iter = 50

    # Interesting locations to auto-tour
    locations = [
        (-0.5, 0.0, 1),
        (-0.75, 0.1, 10),
        (-0.7463, 0.1102, 50),
        (-0.7453, 0.1127, 200),
        (-0.74529, 0.113075, 1000),
        (-0.745428, 0.113009, 5000),
        (-0.16, 1.0405, 100),
        (-0.160001, 1.04053, 500),
        (0.42884, -0.231345, 500),
        (-1.25066, 0.02012, 1000),
    ]
    loc_idx = 0
    auto_mode = True
    zoom_speed = 1.05

    # Terminal raw mode for keyboard input
    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    print(HIDE_CURSOR, end='')

    try:
        frame = 0
        while True:
            # Render current view
            output = render_mandelbrot(width, height, x_center, y_center, zoom, max_iter)

            # Add info bar
            info = f" Zoom: {zoom:.2e} | Center: ({x_center:.6f}, {y_center:.6f}) | [WASD] move [+/-] zoom [SPACE] auto [Q] quit "
            info_line = f'\033[7m{info[:width].ljust(width)}\033[0m'

            print(output + '\n' + info_line, end='', flush=True)

            # Handle input
            key = get_key()
            if key:
                key = key.lower()
                if key == 'q':
                    break
                elif key == ' ':
                    auto_mode = not auto_mode
                    if auto_mode:
                        loc_idx = (loc_idx + 1) % len(locations)
                elif key == 'w':
                    y_center -= 0.1 / zoom
                    auto_mode = False
                elif key == 's':
                    y_center += 0.1 / zoom
                    auto_mode = False
                elif key == 'a':
                    x_center -= 0.1 / zoom
                    auto_mode = False
                elif key == 'd':
                    x_center += 0.1 / zoom
                    auto_mode = False
                elif key in ['+', '=']:
                    zoom *= 1.5
                    auto_mode = False
                elif key == '-':
                    zoom /= 1.5
                    auto_mode = False

            # Auto mode: smoothly zoom into interesting locations
            if auto_mode:
                target_x, target_y, target_zoom = locations[loc_idx]

                # Smoothly interpolate
                x_center += (target_x - x_center) * 0.02
                y_center += (target_y - y_center) * 0.02
                zoom *= zoom_speed

                # Increase iteration count as we zoom
                max_iter = min(200, 50 + int(zoom ** 0.3))

                # Move to next location when zoomed in enough
                if zoom > target_zoom * 0.9:
                    loc_idx = (loc_idx + 1) % len(locations)
                    zoom = 1.0

            frame += 1

            import time
            time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print(SHOW_CURSOR + RESET + CLEAR)
        print("Fractal exploration complete!")

if __name__ == '__main__':
    main()
