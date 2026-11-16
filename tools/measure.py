#to run, python tools/measure.py assets/backgrounds/convoy_background.png

import cmath, math, pygame, sys

def block_size(path):
    img = pygame.image.load(path)
    w, h = img.get_size()
    edge = [0.0] * (w - 1)
    for y in range(0, h, 4):
        prev = img.get_at((0, y))
        for x in range(1, w):
            c = img.get_at((x, y))
            edge[x - 1] += abs(c[0] - prev[0]) + abs(c[1] - prev[1]) + abs(c[2] - prev[2])
            prev = c
    best = max((abs(sum(v * cmath.exp(-2j * math.pi * i / p) for i, v in enumerate(edge))), p)
               for p in [2 + k * 0.05 for k in range(0, 200)])
    return best[1]

for path in sys.argv[1:]:
    print(path, round(block_size(path), 2))