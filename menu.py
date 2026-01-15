#!/usr/bin/env python3
"""✨ SIXMINUTES DEMO COLLECTION ✨ - Interactive Menu"""

import os
import sys
import tty
import termios
import subprocess

CLEAR = '\033[2J\033[H'
HIDE_CURSOR = '\033[?25l'
SHOW_CURSOR = '\033[?25h'
RESET = '\033[0m'

DEMOS = [
    ('fireworks.py', '🎆 Fireworks', 'Real-time particle physics fireworks show'),
    ('donut.py', '🍩 Spinning Donut', 'Classic 3D ASCII torus renderer'),
    ('fluid.py', '🔥 Fluid Simulation', 'Real-time fire/smoke physics'),
    ('matrix.py', '💊 Matrix Rain', 'The iconic digital rain effect'),
    ('mandelbrot.py', '🌀 Mandelbrot Explorer', 'Interactive fractal zoom (WASD/+/-)'),
    ('snake.py', '🐍 Snake Game', 'Classic snake with neon graphics'),
    ('waves.py', '🌊 Wave Interference', 'Psychedelic wave patterns'),
    ('plasma.py', '🎨 Plasma Effect', 'Old-school demoscene plasma'),
    ('life.py', '🧬 Game of Life', 'Conway\'s cellular automata'),
    ('stars.py', '✨ Starfield', '3D flying through space'),
    ('tunnel.py', '🕳️ Tunnel', 'Hypnotic infinite tunnel'),
    ('bouncing.py', '📀 DVD Bounce', 'Will it hit the corner?'),
]

BANNER = """
\033[38;5;201m╔═══════════════════════════════════════════════════════════════╗
║\033[38;5;226m  ███████╗██╗██╗  ██╗    ███╗   ███╗██╗███╗   ██╗███████╗    \033[38;5;201m║
║\033[38;5;226m  ██╔════╝██║╚██╗██╔╝    ████╗ ████║██║████╗  ██║██╔════╝    \033[38;5;201m║
║\033[38;5;46m  ███████╗██║ ╚███╔╝     ██╔████╔██║██║██╔██╗ ██║███████╗    \033[38;5;201m║
║\033[38;5;46m  ╚════██║██║ ██╔██╗     ██║╚██╔╝██║██║██║╚██╗██║╚════██║    \033[38;5;201m║
║\033[38;5;51m  ███████║██║██╔╝ ██╗    ██║ ╚═╝ ██║██║██║ ╚████║███████║    \033[38;5;201m║
║\033[38;5;51m  ╚══════╝╚═╝╚═╝  ╚═╝    ╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚══════╝    \033[38;5;201m║
╚═══════════════════════════════════════════════════════════════╝\033[0m

           \033[38;5;244m✨ Built in 6 minutes with Claude ✨\033[0m
"""

def draw_menu(selected):
    print(CLEAR)
    print(BANNER)
    print()

    for i, (_, name, desc) in enumerate(DEMOS):
        if i == selected:
            print(f'  \033[7m  {name.ljust(25)} \033[0m \033[38;5;244m{desc}\033[0m')
        else:
            print(f'     {name.ljust(25)} \033[38;5;240m{desc}\033[0m')

    print()
    print('  \033[38;5;244m[↑/↓] Navigate   [Enter] Run   [Q] Quit\033[0m')

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))

    old_settings = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    print(HIDE_CURSOR, end='')

    selected = 0

    try:
        while True:
            draw_menu(selected)

            key = sys.stdin.read(1)

            if key == '\x1b':
                key2 = sys.stdin.read(1)
                if key2 == '[':
                    key3 = sys.stdin.read(1)
                    if key3 == 'A':  # Up
                        selected = (selected - 1) % len(DEMOS)
                    elif key3 == 'B':  # Down
                        selected = (selected + 1) % len(DEMOS)
            elif key == '\n' or key == '\r':
                # Run selected demo
                demo_file = os.path.join(script_dir, DEMOS[selected][0])
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
                print(SHOW_CURSOR + CLEAR, end='')
                subprocess.run(['python3', demo_file])
                tty.setcbreak(sys.stdin.fileno())
                print(HIDE_CURSOR, end='')
            elif key.lower() == 'q':
                break

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print(SHOW_CURSOR + RESET + CLEAR)
        print("Thanks for checking out SIXMINUTES!")

if __name__ == '__main__':
    main()
