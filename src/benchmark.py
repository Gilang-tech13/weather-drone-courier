"""Eksperimen: python3 -m src.benchmark"""
import csv
import os
from matplotlib.figure import Figure
from .grid import Grid
from .search import search, ALGORITHMS
from .fuzzy_ctrl import evaluate, export_membership

FUZZY_CASES = [(0, 0), (0, 100), (100, 0), (100, 100), (50, 50), (90, 15), (15, 85)]


def _nx_cost(grid, start, goal):
    """Validasi opsional memakai NetworkX; kosong bila tidak terpasang."""
    try:
        import networkx as nx
    except ImportError:
        return ""
    g = nx.DiGraph()
    for r in range(grid.rows):
        for c in range(grid.cols):
            if (r, c) not in grid.blocked:
                for n in grid.neighbors((r, c)):
                    g.add_edge((r, c), n, weight=grid.cost(n))
    try:
        return round(nx.dijkstra_path_length(g, start, goal), 2)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return ""


def _write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def run_paths(grid, out):
    cfg = grid.cfg["benchmark"]
    runs = max(10, cfg["runs"])
    rows = []
    for key, preset in grid.cfg["presets"].items():
        g = grid.copy()
        g.penalty = evaluate(preset["battery"], preset["weather"])
        for i, (s, t) in enumerate(cfg["pairs"], 1):
            s, t = tuple(s), tuple(t)
            optimal = search(g, s, t, "astar")["cost"]
            for algo in ALGORITHMS:
                results = [search(g, s, t, algo) for _ in range(runs)]
                res = results[0]
                found = bool(res["path"])
                gap = (res["cost"] - optimal) / optimal * 100 if found and optimal else 0.0
                rows.append({
                    "preset": key, "pair": i, "start": s, "goal": t, "algorithm": algo,
                    "found": found, "steps": res["steps"],
                    "cost": round(res["cost"], 2) if found else "",
                    "expanded": res["expanded"],
                    "time_ms_avg": round(sum(r["time_ms"] for r in results) / runs, 4),
                    "runs": runs, "gap_pct": round(gap, 2), "suboptimal": gap > 0.01,
                    "nx_optimal_cost": _nx_cost(g, s, t),
                })
    _write_csv(os.path.join(out, "path_benchmark.csv"), rows)
    return rows


def report_suboptimal(rows, out):
    bad = [r for r in rows if r["suboptimal"]]
    if not bad:
        text = "Tidak ada kasus suboptimal. Ubah pairs/zona di config.json.\n"
    else:
        w = max(bad, key=lambda r: r["gap_pct"])
        why = {"bfs": "BFS hanya meminimalkan jumlah langkah dan mengabaikan biaya cuaca, "
                      "sehingga jalur pendeknya bisa menembus zona mahal.",
               "greedy": "Greedy hanya melihat h(n) (jarak ke tujuan) dan mengabaikan g(n), "
                         "sehingga tertarik lurus ke tujuan walau melewati zona mahal."}
        text = (f"Kasus terburuk: preset {w['preset']}, pair {w['pair']} {w['start']} -> {w['goal']}\n"
                f"Algoritma {w['algorithm']}: biaya {w['cost']}, {w['gap_pct']}% di atas A*.\n"
                f"Penjelasan: {why.get(w['algorithm'], '')}\n")
    with open(os.path.join(out, "suboptimal_case.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    return text


def plot_costs(rows, out):
    fig = Figure(figsize=(10, 7))
    presets = sorted({r["preset"] for r in rows})
    for ax, key in zip(fig.subplots(len(presets), 1, squeeze=False)[:, 0], presets):
        for i, algo in enumerate(ALGORITHMS):
            data = [r for r in rows if r["preset"] == key and r["algorithm"] == algo]
            ax.bar([r["pair"] + (i - 1) * 0.27 for r in data],
                   [r["cost"] or 0 for r in data], 0.27, label=algo)
        ax.set(title=f"Biaya jalur - preset {key}", xlabel="pasangan titik", ylabel="total biaya")
        ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out, "algo_comparison.png"), dpi=130)


def run_fuzzy(out):
    rows = [{"battery": b, "weather": w, "penalty": round(evaluate(b, w), 3)} for b, w in FUZZY_CASES]
    _write_csv(os.path.join(out, "fuzzy_tests.csv"), rows)
    return rows


def run_all(grid=None, out="reports"):
    grid = grid or Grid.load()
    os.makedirs(out, exist_ok=True)
    rows = run_paths(grid, out)
    plot_costs(rows, out)
    run_fuzzy(out)
    export_membership(os.path.join(out, "fuzzy_membership.png"))
    return report_suboptimal(rows, out)


if __name__ == "__main__":
    print(run_all())
    print("Selesai. Hasil ada di folder reports/")
