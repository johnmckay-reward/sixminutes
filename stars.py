#!/usr/bin/env python3
"""Starfield - Classic 3D flying through space effect"""

import random
import time
import os
import math

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Brightness gradient for depth
STAR_CHARS = ['·', '∙', '•', '○', '●', '◉', '★', '✦']
COLORS = [
    '\033[38;5;236m',  # Distant - dark
    '\033[38;5;240m',
    '\033[38;5;244m',
    '\033[38;5;248m',
    '\033[38;5;252m',
    '\033[38;5;231m',  # Close - bright white
    '\033[38;5;229m',  # Very close - slight yellow
    '\033[38;5;227m',
]
RESET = '\033[0m'

class Star:
    def __init__(self, width, height, max_depth):
        self.width = width
        self.height = height
        self.max_depth = max_depth
        self.reset()

    def reset(self):
        self.x = random.uniform(-self.width, self.width)
        self.y = random.uniform(-self.height, self.height)
        self.z = self.max_depth

    def update(self, speed):
        self.z -= speed
        if self.z <= 0:
            self.reset()

    def project(self, center_x, center_y):
        # 3D to 2D projection
        factor = 128 / self.z
        px = int(center_x + self.x * factor)
        py = int(center_y + self.y * factor)
        return px, py

    def get_brightness(self):
        # Closer = brighter
        return 1 - (self.z / self.max_depth)

class Starfield:
    def __init__(self, width, height, num_stars=200):
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        self.max_depth = 32
        self.stars = [Star(width, height, self.max_depth) for _ in range(num_stars)]
        self.speed = 0.5
        self.warp = False

    def update(self):
        current_speed = self.speed * (5 if self.warp else 1)
        for star in self.stars:
            star.update(current_speed)

    def render(self):
        buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]

        # Sort by depth (far to near) for proper overlap
        sorted_stars = sorted(self.stars, key=lambda s: -s.z)

        for star in sorted_stars:
            px, py = star.project(self.center_x, self.center_y)

            if 0 <= px < self.width and 0 <= py < self.height:
                brightness = star.get_brightness()
                char_idx = int(brightness * (len(STAR_CHARS) - 1))
                color_idx = int(brightness * (len(COLORS) - 1))

                # Draw motion blur trail when warping
                if self.warp and brightness > 0.3:
                    # Calculate trail direction
                    trail_len = int(brightness * 4)
                    dx = px - self.center_x
                    dy = py - self.center_y
                    dist = math.sqrt(dx * dx + dy * dy) + 0.01
                    dx, dy = dx / dist, dy / dist

                    for i in range(trail_len):
                        tx = int(px - dx * i * 2)
                        ty = int(py - dy * i)
                        if 0 <= tx < self.width and 0 <= ty < self.height:
                            trail_color = max(0, color_idx - i)
                            buffer[ty][tx] = COLORS[trail_color] + '─' + RESET

                buffer[py][px] = COLORS[color_idx] + STAR_CHARS[char_idx] + RESET

        lines = [CLEAR]
        for row in buffer:
            lines.append(''.join(row))

        return '\n'.join(lines)

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 2

    starfield = Starfield(width, height, num_stars=150)

    print(HIDE_CURSOR, end='')

    frame = 0
    try:
        while True:
            # Random warp bursts
            if frame % 200 == 0:
                starfield.warp = True
            elif frame % 200 == 50:
                starfield.warp = False

            starfield.update()
            output = starfield.render()

            # Info bar
            warp_indicator = '◆ WARP' if starfield.warp else '◇ CRUISE'
            info = f' {warp_indicator} | Speed: {"█" * int(starfield.speed * 10)} | Press Ctrl+C to exit '
            print(output + f'\033[7m{info.ljust(width)}\033[0m', end='', flush=True)

            time.sleep(0.03)
            frame += 1

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)
        print("Thanks for flying with us!")

if __name__ == '__main__':
    main()
