"""Lingkungan grid: zona cuaca, no-fly zone, dan biaya terrain. Koordinat = (baris, kolom)."""
import json

CLEAR, DRIZZLE, STORM = "clear", "drizzle", "storm"
# Tambahan biaya maksimum (saat penalty fuzzy = 10) per jenis cuaca.
SENSITIVITY = {CLEAR: 0.0, DRIZZLE: 5.0, STORM: 10.0}


class Grid:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rows, self.cols = cfg["rows"], cfg["cols"]
        if self.rows < 15 or self.cols < 15:
            raise ValueError("Grid minimal 15x15")
        self.costs = cfg["costs"]
        self.penalty = 0.0  # keluaran fuzzy 0..10
        self.terrain = [[CLEAR] * self.cols for _ in range(self.rows)]
        self.blocked = set()
        for kind in (DRIZZLE, STORM):
            for rect in cfg["zones"].get(kind, []):
                for r, c in self._cells(rect):
                    self.terrain[r][c] = kind
        for rect in cfg["obstacles"]:
            self.blocked.update(self._cells(rect))
        self.start = tuple(cfg["start"])
        self.goals = [tuple(g) for g in cfg["goals"]]
        for p in [self.start] + self.goals:
            if not self.inside(p) or p in self.blocked:
                raise ValueError(f"Titik {p} di luar grid atau berada di no-fly zone")

    @classmethod
    def load(cls, path="config.json"):
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))

    def _cells(self, rect):
        r1, c1, r2, c2 = rect
        return [(r, c) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)
                if self.inside((r, c))]

    def inside(self, p):
        return 0 <= p[0] < self.rows and 0 <= p[1] < self.cols

    def cost(self, p):
        """Biaya masuk ke sel p. Penalty hanya MENAMBAH biaya cuaca buruk."""
        kind = self.terrain[p[0]][p[1]]
        return self.costs[kind] + SENSITIVITY[kind] * self.penalty / 10.0

    @property
    def min_cost(self):
        return min(self.costs.values())

    def neighbors(self, p):
        r, c = p
        for n in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if self.inside(n) and n not in self.blocked:
                yield n

    def toggle(self, p):
        self.blocked.symmetric_difference_update({p})

    def copy(self):
        """Salinan independen agar benchmark di thread lain tidak terganggu klik."""
        g = Grid(self.cfg)
        g.blocked, g.penalty = set(self.blocked), self.penalty
        return g
