"""Drone: menyusun rute multi-tujuan, bergerak, dan replanning."""
from .search import search
from .fuzzy_ctrl import evaluate


class Drone:
    def __init__(self, grid):
        self.grid = grid
        self.algo, self.preset = "astar", "A"
        self.apply_preset("A")

    def apply_preset(self, key):
        self.preset = key
        p = self.grid.cfg["presets"][key]
        self.battery, self.weather = p["battery"], p["weather"]
        self.grid.penalty = evaluate(self.battery, self.weather)
        self.reset()

    def set_algo(self, algo):
        self.algo = algo
        self.reset()

    def reset(self):
        self.pos = self.grid.start
        self.pending = list(self.grid.goals)  # dikunjungi sesuai urutan config
        self.trail, self.spent, self.done_steps = [self.pos], 0.0, 0
        self.plan()

    def plan(self):
        """Rencanakan semua leg dari posisi sekarang. Tujuan tak terjangkau dilewati."""
        self.route, self.failed = [], []
        self.expanded, self.time_ms, self.plan_cost = 0, 0.0, 0.0
        cur = self.pos
        for goal in self.pending:
            res = search(self.grid, cur, goal, self.algo)
            self.expanded += res["expanded"]
            self.time_ms += res["time_ms"]
            if not res["path"]:
                self.failed.append(goal)
                continue
            self.route += res["path"][1:]
            self.plan_cost += res["cost"]
            cur = goal

    def step(self):
        """Maju satu sel. False bila rute sudah habis."""
        if not self.route:
            return False
        self.pos = self.route.pop(0)
        cost = self.grid.cost(self.pos)
        self.spent += cost
        self.plan_cost -= cost
        self.done_steps += 1
        self.trail.append(self.pos)
        if self.pos in self.pending and self.pos not in self.failed:
            # hanya tujuan giliran saat ini yang dihitung terkirim
            first = next((g for g in self.pending if g not in self.failed), None)
            if self.pos == first:
                self.pending.remove(self.pos)
        return True

    def toggle_cell(self, cell):
        """Klik grid: ubah no-fly zone lalu replanning dari posisi drone."""
        if cell == self.pos or cell == self.grid.start or cell in self.grid.goals:
            return
        self.grid.toggle(cell)
        self.plan()
