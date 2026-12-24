"""A*, Greedy Best-First, dan BFS buatan sendiri pada grid 4 arah.

Heuristik h(n) = manhattan(n, goal) * min_cost ADMISSIBLE karena:
1. gerak hanya 4 arah, jadi butuh minimal manhattan(n, goal) langkah;
2. tiap langkah berbiaya >= min_cost (penalty fuzzy hanya menambah biaya).
Maka h tidak pernah melebihi biaya sebenarnya. h juga consistent, sebab satu
langkah mengubah h paling banyak min_cost, sehingga closed set aman dipakai.
"""
import heapq
import time
from collections import deque
from itertools import count


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def path_cost(grid, path):
    return sum(grid.cost(p) for p in path[1:])


def _rebuild(parent, node):
    path = []
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def _bfs(grid, start, goal):
    """FIFO: optimal dalam JUMLAH LANGKAH, mengabaikan biaya."""
    parent, queue, expanded = {start: None}, deque([start]), 0
    while queue:
        node = queue.popleft()
        expanded += 1
        if node == goal:
            return _rebuild(parent, node), expanded
        for n in grid.neighbors(node):
            if n not in parent:
                parent[n] = node
                queue.append(n)
    return [], expanded


def _greedy(grid, start, goal):
    """Prioritas h(n) saja: cepat, tetapi tidak menjamin optimal."""
    tie = count()
    parent, heap, expanded = {start: None}, [(manhattan(start, goal), next(tie), start)], 0
    while heap:
        node = heapq.heappop(heap)[2]
        expanded += 1
        if node == goal:
            return _rebuild(parent, node), expanded
        for n in grid.neighbors(node):
            if n not in parent:
                parent[n] = node
                heapq.heappush(heap, (manhattan(n, goal), next(tie), n))
    return [], expanded


def _astar(grid, start, goal):
    """Prioritas f = g + h; seri dipecah dengan h terkecil."""
    h0 = manhattan(start, goal) * grid.min_cost
    tie = count()
    parent, g, closed = {start: None}, {start: 0.0}, set()
    heap = [(h0, h0, next(tie), start)]
    while heap:
        node = heapq.heappop(heap)[3]
        if node in closed:
            continue  # entri lama di heap
        closed.add(node)
        if node == goal:
            return _rebuild(parent, node), len(closed)
        for n in grid.neighbors(node):
            new_g = g[node] + grid.cost(n)
            if n not in closed and new_g < g.get(n, float("inf")):
                g[n], parent[n] = new_g, node
                h = manhattan(n, goal) * grid.min_cost
                heapq.heappush(heap, (new_g + h, h, next(tie), n))
    return [], len(closed)


ALGORITHMS = {"astar": _astar, "greedy": _greedy, "bfs": _bfs}


def search(grid, start, goal, algo="astar"):
    """Kembalikan dict: path, steps, cost, expanded, time_ms."""
    t0 = time.perf_counter()
    path, expanded = ALGORITHMS[algo](grid, start, goal)
    ms = (time.perf_counter() - t0) * 1000
    return {"path": path,
            "steps": len(path) - 1 if path else 0,
            "cost": path_cost(grid, path) if path else float("inf"),
            "expanded": expanded, "time_ms": ms}
