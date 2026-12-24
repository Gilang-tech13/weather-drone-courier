"""Fuzzy Mamdani: (battery, weather) -> penalty 0..10.

Langkah: fuzzifikasi -> AND=min -> implikasi=min -> agregasi=max -> centroid.
weather: 0 = cerah, 100 = badai parah.
"""
import os
import numpy as np
from matplotlib.figure import Figure  # tanpa pyplot agar aman di thread

# Trapesium (a, b, c, d); segitiga bila b == c.
BATTERY = {"low": (0, 0, 20, 45), "medium": (25, 50, 50, 75), "high": (55, 80, 100, 100)}
WEATHER = {"good": (0, 0, 20, 45), "moderate": (25, 50, 50, 75), "bad": (55, 80, 100, 100)}
PENALTY = {"low": (0, 0, 1, 4), "medium": (2.5, 5, 5, 7.5), "high": (6, 9, 10, 10)}

# 9 aturan = semua kombinasi 3 x 3
RULES = {
    ("high", "good"): "low",      ("high", "moderate"): "low",     ("high", "bad"): "medium",
    ("medium", "good"): "low",    ("medium", "moderate"): "medium", ("medium", "bad"): "high",
    ("low", "good"): "medium",    ("low", "moderate"): "high",     ("low", "bad"): "high",
}


def trapmf(x, abcd):
    a, b, c, d = abcd
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    y[(x >= b) & (x <= c)] = 1.0
    if b > a:
        m = (x > a) & (x < b)
        y[m] = (x[m] - a) / (b - a)
    if d > c:
        m = (x > c) & (x < d)
        y[m] = (d - x[m]) / (d - c)
    return y


def evaluate(battery, weather):
    """Kembalikan penalty (float 0..10). Input di luar rentang dipotong."""
    battery, weather = np.clip([battery, weather], 0, 100)
    z = np.linspace(0, 10, 1001)
    agg = np.zeros_like(z)
    for (b, w), out in RULES.items():
        strength = min(float(trapmf(battery, BATTERY[b])), float(trapmf(weather, WEATHER[w])))
        agg = np.maximum(agg, np.minimum(strength, trapmf(z, PENALTY[out])))
    return float((z * agg).sum() / agg.sum()) if agg.sum() > 0 else 0.0


def export_membership(path="reports/fuzzy_membership.png"):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig = Figure(figsize=(8, 9))
    specs = [("Battery (%)", BATTERY, 100), ("Weather severity", WEATHER, 100), ("Penalty", PENALTY, 10)]
    for ax, (title, sets, top) in zip(fig.subplots(3, 1), specs):
        x = np.linspace(0, top, 1001)
        for name, abcd in sets.items():
            ax.plot(x, trapmf(x, abcd), label=name)
        ax.set(title=title, ylabel="derajat keanggotaan")
        ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
