import random


class Life:
    def __init__(self, width: int, height: int, seed: int, density: float = 0.28):
        self.width = int(width)
        self.height = int(height)
        self.rng = random.Random(int(seed))
        self.generation = 0
        self._grid = [
            [1 if self.rng.random() < density else 0 for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def alive(self, x: int, y: int) -> bool:
        return self._grid[y % self.height][x % self.width] > 0

    def age(self, x: int, y: int) -> int:
        return self._grid[y % self.height][x % self.width]

    def _neighbors(self, x: int, y: int) -> int:
        w, h = self.width, self.height
        g = self._grid
        xm1 = (x - 1) % w
        xp1 = (x + 1) % w
        ym1 = (y - 1) % h
        yp1 = (y + 1) % h

        return (
            (1 if g[ym1][xm1] else 0)
            + (1 if g[ym1][x] else 0)
            + (1 if g[ym1][xp1] else 0)
            + (1 if g[y][xm1] else 0)
            + (1 if g[y][xp1] else 0)
            + (1 if g[yp1][xm1] else 0)
            + (1 if g[yp1][x] else 0)
            + (1 if g[yp1][xp1] else 0)
        )

    def step(self) -> None:
        w, h = self.width, self.height
        new = [[0] * w for _ in range(h)]
        g = self._grid
        for y in range(h):
            row = g[y]
            for x in range(w):
                n = self._neighbors(x, y)
                a = row[x]
                if a:
                    if n == 2 or n == 3:
                        new[y][x] = a + 1 if a < 255 else 255
                    else:
                        new[y][x] = 0
                else:
                    if n == 3:
                        new[y][x] = 1
        self._grid = new
        self.generation += 1

