#!/usr/bin/env python3
"""Real-time ASCII Fluid/Smoke Simulation"""

import math
import time
import os
import random

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Density visualization characters
DENSITY_CHARS = ' .,:;+*#%@'

# Fire/smoke color gradient
COLORS = [
    '\033[38;5;232m',  # Near black
    '\033[38;5;52m',   # Dark red
    '\033[38;5;88m',   # Red
    '\033[38;5;124m',  # Bright red
    '\033[38;5;166m',  # Orange-red
    '\033[38;5;208m',  # Orange
    '\033[38;5;214m',  # Light orange
    '\033[38;5;220m',  # Yellow-orange
    '\033[38;5;226m',  # Yellow
    '\033[38;5;231m',  # White
]
RESET = '\033[0m'

class FluidSimulation:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.density = [[0.0 for _ in range(width)] for _ in range(height)]
        self.velocity_x = [[0.0 for _ in range(width)] for _ in range(height)]
        self.velocity_y = [[0.0 for _ in range(width)] for _ in range(height)]
        self.diffusion = 0.0001
        self.viscosity = 0.0000001

    def add_density(self, x, y, amount):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.density[y][x] += amount

    def add_velocity(self, x, y, vx, vy):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.velocity_x[y][x] += vx
            self.velocity_y[y][x] += vy

    def diffuse(self, grid, diff, dt):
        a = dt * diff * self.width * self.height
        new_grid = [[0.0 for _ in range(self.width)] for _ in range(self.height)]

        for _ in range(4):  # Gauss-Seidel iterations
            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):
                    new_grid[y][x] = (grid[y][x] + a * (
                        new_grid[y][x-1] + new_grid[y][x+1] +
                        new_grid[y-1][x] + new_grid[y+1][x]
                    )) / (1 + 4 * a)

        return new_grid

    def advect(self, grid, vx, vy, dt):
        new_grid = [[0.0 for _ in range(self.width)] for _ in range(self.height)]
        dt_x = dt * (self.width - 2)
        dt_y = dt * (self.height - 2)

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                # Trace particle back in time
                px = x - dt_x * vx[y][x]
                py = y - dt_y * vy[y][x]

                # Clamp to grid bounds
                px = max(0.5, min(self.width - 1.5, px))
                py = max(0.5, min(self.height - 1.5, py))

                # Bilinear interpolation
                x0, y0 = int(px), int(py)
                x1, y1 = x0 + 1, y0 + 1
                sx, sy = px - x0, py - y0

                new_grid[y][x] = (
                    (1 - sx) * (1 - sy) * grid[y0][x0] +
                    sx * (1 - sy) * grid[y0][x1] +
                    (1 - sx) * sy * grid[y1][x0] +
                    sx * sy * grid[y1][x1]
                )

        return new_grid

    def step(self, dt):
        # Diffuse velocity
        self.velocity_x = self.diffuse(self.velocity_x, self.viscosity, dt)
        self.velocity_y = self.diffuse(self.velocity_y, self.viscosity, dt)

        # Advect velocity
        vx_temp = self.advect(self.velocity_x, self.velocity_x, self.velocity_y, dt)
        vy_temp = self.advect(self.velocity_y, self.velocity_x, self.velocity_y, dt)
        self.velocity_x = vx_temp
        self.velocity_y = vy_temp

        # Diffuse density
        self.density = self.diffuse(self.density, self.diffusion, dt)

        # Advect density
        self.density = self.advect(self.density, self.velocity_x, self.velocity_y, dt)

        # Add buoyancy (hot air rises)
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                self.velocity_y[y][x] -= self.density[y][x] * 0.05

        # Decay
        for y in range(self.height):
            for x in range(self.width):
                self.density[y][x] *= 0.99
                self.velocity_x[y][x] *= 0.99
                self.velocity_y[y][x] *= 0.99

    def render(self):
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                d = self.density[y][x]
                # Map density to character and color
                char_idx = min(int(d * len(DENSITY_CHARS)), len(DENSITY_CHARS) - 1)
                color_idx = min(int(d * len(COLORS)), len(COLORS) - 1)

                if d > 0.01:
                    line += COLORS[color_idx] + DENSITY_CHARS[char_idx]
                else:
                    line += ' '
            lines.append(line + RESET)

        return CLEAR + '\n'.join(lines)

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = cols - 1
    height = rows - 2

    sim = FluidSimulation(width, height)

    print(HIDE_CURSOR, end='')

    frame = 0
    try:
        while True:
            # Add fire sources at the bottom
            for _ in range(3):
                x = width // 2 + random.randint(-10, 10)
                y = height - 2
                sim.add_density(x, y, random.uniform(0.8, 1.2))
                sim.add_velocity(x, y, random.uniform(-0.5, 0.5), random.uniform(-2, -1))

            # Occasionally add side bursts
            if frame % 30 == 0:
                side = random.choice([width // 4, 3 * width // 4])
                for _ in range(5):
                    sim.add_density(side + random.randint(-3, 3), height - 2, 1.0)
                    sim.add_velocity(side, height - 2, random.uniform(-1, 1), -2)

            sim.step(0.1)
            print(sim.render(), end='', flush=True)

            time.sleep(0.05)
            frame += 1

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)

if __name__ == '__main__':
    main()
