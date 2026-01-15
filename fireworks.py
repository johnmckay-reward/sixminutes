#!/usr/bin/env python3
"""Terminal Fireworks - A real-time particle physics simulation"""

import random
import time
import math
import os
import sys

# ANSI color codes for beautiful explosions
COLORS = [
    '\033[91m',  # Red
    '\033[93m',  # Yellow
    '\033[92m',  # Green
    '\033[96m',  # Cyan
    '\033[94m',  # Blue
    '\033[95m',  # Magenta
    '\033[97m',  # White
    '\033[38;5;208m',  # Orange
    '\033[38;5;213m',  # Pink
    '\033[38;5;226m',  # Gold
]
RESET = '\033[0m'
CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

class Particle:
    def __init__(self, x, y, vx, vy, char, color, life, gravity=0.1, trail=False):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.char = char
        self.color = color
        self.life = life
        self.max_life = life
        self.gravity = gravity
        self.trail = trail
        self.trail_positions = []

    def update(self):
        if self.trail:
            self.trail_positions.append((self.x, self.y))
            if len(self.trail_positions) > 5:
                self.trail_positions.pop(0)

        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life -= 1

        # Fade character based on life
        if self.life < self.max_life * 0.3:
            self.char = '.'
        elif self.life < self.max_life * 0.6:
            self.char = '°'

    def is_alive(self):
        return self.life > 0

class Firework:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.particles = []
        self.rockets = []

    def launch_rocket(self):
        x = random.randint(int(self.width * 0.2), int(self.width * 0.8))
        target_height = random.randint(int(self.height * 0.2), int(self.height * 0.5))
        vy = -math.sqrt(2 * 0.15 * (self.height - target_height))

        rocket = {
            'x': x,
            'y': self.height - 1,
            'vy': vy,
            'target_height': target_height,
            'color': random.choice(COLORS),
            'trail': []
        }
        self.rockets.append(rocket)

    def explode(self, x, y, color):
        explosion_type = random.choice(['circular', 'star', 'willow', 'double', 'spiral'])
        num_particles = random.randint(40, 80)

        if explosion_type == 'circular':
            for _ in range(num_particles):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(0.5, 2.5)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed
                life = random.randint(20, 40)
                char = random.choice(['*', '✦', '✧', '◦', '•', '○'])
                self.particles.append(Particle(x, y, vx, vy, char, color, life))

        elif explosion_type == 'star':
            points = random.randint(5, 8)
            for i in range(num_particles):
                angle = (i / num_particles) * 2 * math.pi
                is_point = (i % (num_particles // points)) < 3
                speed = 2.5 if is_point else random.uniform(0.5, 1.5)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed
                life = random.randint(25, 45)
                char = '✦' if is_point else '·'
                self.particles.append(Particle(x, y, vx, vy, char, color, life))

        elif explosion_type == 'willow':
            for _ in range(num_particles):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(1, 3)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed - 0.5
                life = random.randint(40, 70)
                self.particles.append(Particle(x, y, vx, vy, '|', color, life, gravity=0.15, trail=True))

        elif explosion_type == 'double':
            colors = [color, random.choice(COLORS)]
            for ring in range(2):
                for _ in range(num_particles // 2):
                    angle = random.uniform(0, 2 * math.pi)
                    speed = 1.5 + ring * 1.2
                    vx = math.cos(angle) * speed
                    vy = math.sin(angle) * speed
                    life = random.randint(20, 35) + ring * 10
                    self.particles.append(Particle(x, y, vx, vy, '●' if ring == 0 else '○', colors[ring], life))

        elif explosion_type == 'spiral':
            for i in range(num_particles):
                angle = (i / num_particles) * 4 * math.pi
                speed = 0.5 + (i / num_particles) * 2
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed
                life = random.randint(30, 50)
                self.particles.append(Particle(x, y, vx, vy, '✴', color, life))

    def update(self):
        # Update rockets
        for rocket in self.rockets[:]:
            rocket['trail'].append((rocket['x'], rocket['y']))
            if len(rocket['trail']) > 8:
                rocket['trail'].pop(0)

            rocket['y'] += rocket['vy']
            rocket['vy'] += 0.15

            if rocket['vy'] >= 0 or rocket['y'] <= rocket['target_height']:
                self.explode(rocket['x'], rocket['y'], rocket['color'])
                self.rockets.remove(rocket)

        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive() or particle.y >= self.height or particle.x < 0 or particle.x >= self.width:
                self.particles.remove(particle)

    def render(self):
        # Create empty buffer
        buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        color_buffer = [[RESET for _ in range(self.width)] for _ in range(self.height)]

        # Draw rocket trails
        for rocket in self.rockets:
            for i, (tx, ty) in enumerate(rocket['trail']):
                if 0 <= int(ty) < self.height and 0 <= int(tx) < self.width:
                    intensity = i / len(rocket['trail'])
                    char = '│' if intensity > 0.5 else '┊'
                    buffer[int(ty)][int(tx)] = char
                    color_buffer[int(ty)][int(tx)] = rocket['color']

            # Draw rocket head
            if 0 <= int(rocket['y']) < self.height and 0 <= int(rocket['x']) < self.width:
                buffer[int(rocket['y'])][int(rocket['x'])] = '▲'
                color_buffer[int(rocket['y'])][int(rocket['x'])] = rocket['color']

        # Draw particle trails
        for particle in self.particles:
            if particle.trail:
                for i, (tx, ty) in enumerate(particle.trail_positions):
                    if 0 <= int(ty) < self.height and 0 <= int(tx) < self.width:
                        buffer[int(ty)][int(tx)] = '·'
                        color_buffer[int(ty)][int(tx)] = particle.color

        # Draw particles
        for particle in self.particles:
            px, py = int(particle.x), int(particle.y)
            if 0 <= py < self.height and 0 <= px < self.width:
                buffer[py][px] = particle.char
                color_buffer[py][px] = particle.color

        # Build output string
        lines = []
        for y in range(self.height):
            line = ''
            for x in range(self.width):
                line += color_buffer[y][x] + buffer[y][x]
            lines.append(line + RESET)

        return CLEAR + '\n'.join(lines)

def main():
    # Get terminal size
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    # Leave some margin
    width = cols - 1
    height = rows - 2

    firework = Firework(width, height)

    print(HIDE_CURSOR, end='')

    try:
        frame = 0
        while True:
            # Launch rockets at random intervals
            if random.random() < 0.08:
                firework.launch_rocket()

            # Sometimes launch multiple rockets together
            if frame % 60 == 0:
                for _ in range(random.randint(2, 4)):
                    firework.launch_rocket()

            firework.update()
            print(firework.render(), end='', flush=True)

            time.sleep(0.05)
            frame += 1

    except KeyboardInterrupt:
        pass
    finally:
        print(SHOW_CURSOR + RESET + CLEAR)
        print("Thanks for watching the show!")

if __name__ == '__main__':
    main()
