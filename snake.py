#!/usr/bin/env python3
"""Classic Snake Game with a twist - Neon style!"""

import os
import sys
import tty
import termios
import select
import random
import time
from collections import deque

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'

# Neon colors
SNAKE_HEAD = '\033[38;5;46m'   # Bright green
SNAKE_BODY = '\033[38;5;40m'   # Green
SNAKE_TAIL = '\033[38;5;34m'   # Dark green
FOOD = '\033[38;5;196m'        # Red
WALL = '\033[38;5;51m'         # Cyan
RESET = '\033[0m'
BLINK = '\033[5m'

class Snake:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        start_x = width // 2
        start_y = height // 2
        self.body = deque([(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)])
        self.direction = (1, 0)  # Moving right
        self.grow = False
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False
        self.speed = 0.1

    def spawn_food(self):
        while True:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            if (x, y) not in self.body:
                return (x, y)

    def change_direction(self, new_dir):
        # Prevent 180-degree turns
        if (new_dir[0] + self.direction[0], new_dir[1] + self.direction[1]) != (0, 0):
            self.direction = new_dir

    def update(self):
        if self.game_over:
            return

        # Calculate new head position
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        # Check wall collision
        if new_head[0] <= 0 or new_head[0] >= self.width - 1:
            self.game_over = True
            return
        if new_head[1] <= 0 or new_head[1] >= self.height - 1:
            self.game_over = True
            return

        # Check self collision
        if new_head in self.body:
            self.game_over = True
            return

        # Move snake
        self.body.appendleft(new_head)

        # Check food collision
        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
            # Speed up slightly
            self.speed = max(0.03, self.speed - 0.002)
        else:
            self.body.pop()

    def render(self):
        # Create buffer
        buffer = [[' ' for _ in range(self.width)] for _ in range(self.height)]

        # Draw walls
        for x in range(self.width):
            buffer[0][x] = WALL + '═' + RESET
            buffer[self.height - 1][x] = WALL + '═' + RESET
        for y in range(self.height):
            buffer[y][0] = WALL + '║' + RESET
            buffer[y][self.width - 1] = WALL + '║' + RESET
        buffer[0][0] = WALL + '╔' + RESET
        buffer[0][self.width - 1] = WALL + '╗' + RESET
        buffer[self.height - 1][0] = WALL + '╚' + RESET
        buffer[self.height - 1][self.width - 1] = WALL + '╝' + RESET

        # Draw food (pulsing)
        fx, fy = self.food
        pulse = '◆' if int(time.time() * 5) % 2 == 0 else '◇'
        buffer[fy][fx] = FOOD + BLINK + pulse + RESET

        # Draw snake
        for i, (x, y) in enumerate(self.body):
            if i == 0:
                # Head
                heads = {'(1, 0)': '▶', '(-1, 0)': '◀', '(0, 1)': '▼', '(0, -1)': '▲'}
                char = heads.get(str(self.direction), '●')
                buffer[y][x] = SNAKE_HEAD + char + RESET
            elif i < len(self.body) // 2:
                buffer[y][x] = SNAKE_BODY + '█' + RESET
            else:
                buffer[y][x] = SNAKE_TAIL + '▓' + RESET

        # Build output
        lines = [CLEAR]
        for row in buffer:
            lines.append(''.join(row))

        # Score bar
        score_text = f' Score: {self.score} | Length: {len(self.body)} | [WASD/Arrows] Move [Q] Quit '
        lines.append(f'\033[7m{score_text.ljust(self.width)}\033[0m')

        if self.game_over:
            # Game over overlay
            msg = f'  GAME OVER! Score: {self.score}  Press R to restart  '
            mid_y = self.height // 2
            lines[mid_y] = lines[mid_y][:self.width//2 - len(msg)//2] + '\033[41;97m' + msg + RESET

        return '\n'.join(lines)

def get_key():
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None

def main():
    try:
        cols, rows = os.get_terminal_size()
    except:
        cols, rows = 80, 24

    width = min(cols - 1, 60)
    height = min(rows - 3, 25)

    game = Snake(width, height)

    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    print(HIDE_CURSOR, end='')

    try:
        last_update = time.time()

        while True:
            # Handle input
            key = get_key()
            if key:
                if key == '\x1b':  # Escape sequence
                    key2 = get_key()
                    if key2 == '[':
                        key3 = get_key()
                        if key3 == 'A': game.change_direction((0, -1))  # Up
                        elif key3 == 'B': game.change_direction((0, 1))  # Down
                        elif key3 == 'C': game.change_direction((1, 0))  # Right
                        elif key3 == 'D': game.change_direction((-1, 0))  # Left
                elif key.lower() == 'w': game.change_direction((0, -1))
                elif key.lower() == 's': game.change_direction((0, 1))
                elif key.lower() == 'd': game.change_direction((1, 0))
                elif key.lower() == 'a': game.change_direction((-1, 0))
                elif key.lower() == 'q': break
                elif key.lower() == 'r':
                    game = Snake(width, height)

            # Update game at fixed rate
            current_time = time.time()
            if current_time - last_update >= game.speed:
                game.update()
                last_update = current_time

            print(game.render(), end='', flush=True)
            time.sleep(0.02)

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print(SHOW_CURSOR + RESET + CLEAR)
        print(f"Thanks for playing! Final score: {game.score}")

if __name__ == '__main__':
    main()
