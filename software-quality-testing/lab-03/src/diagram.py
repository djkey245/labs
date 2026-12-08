"""Схема життя дефекту (за рис. 2–3 методички) із шляхами дефектів BUG-01…BUG-08."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

POS = {
    "New": (1.2, 3.0), "Open": (4.2, 3.0), "Assign": (7.2, 3.0), "Test": (10.2, 3.0),
    "Verified": (13.0, 3.0), "Closed": (15.6, 3.0),
    "Rejected": (2.2, 0.4), "Deferred": (5.8, 0.4), "Reopened": (8.7, 5.0),
}
W, H = 1.9, 0.8

BASE = [("New", "Open"), ("New", "Rejected"), ("Open", "Assign"), ("Open", "Deferred"),
        ("Open", "Rejected"), ("Assign", "Test"), ("Test", "Verified"), ("Test", "Reopened"),
        ("Reopened", "Assign"), ("Verified", "Closed"), ("Deferred", "Open")]

PATHS = {  # id: (колір, цикл, шлях)
    "BUG-01": ("#1f77b4", "III", ["New", "Open", "Assign", "Test", "Verified", "Closed"]),
    "BUG-02": ("#17becf", "III", ["New", "Open", "Assign", "Test", "Verified", "Closed"]),
    "BUG-03": ("#d62728", "IV", ["New", "Open", "Assign", "Test", "Reopened", "Assign", "Test", "Verified", "Closed"]),
    "BUG-04": ("#9467bd", "не завершено", ["New", "Open"]),
    "BUG-05": ("#ff7f0e", "VI", ["New", "Open", "Deferred"]),
    "BUG-06": ("#8c564b", "не завершено", ["New"]),
    "BUG-07": ("#2ca02c", "I", ["New", "Rejected"]),
    "BUG-08": ("#e377c2", "VII", ["New", "Open", "Rejected"]),
}


def edge_pts(a, b, off):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    # відступ від меж прямокутників
    def clip(ux_, uy_):
        tx = (W / 2) / abs(ux_) if abs(ux_) > 1e-9 else 1e9
        ty = (H / 2) / abs(uy_) if abs(uy_) > 1e-9 else 1e9
        return min(tx, ty) + 0.05
    s = clip(ux, uy)
    e = clip(ux, uy)
    return ((x1 + ux * s + px * off, y1 + uy * s + py * off),
            (x2 - ux * e + px * off, y2 - uy * e + py * off))


fig, ax = plt.subplots(figsize=(16, 7.6))
ax.set_xlim(0, 17)
ax.set_ylim(-1.6, 7.3)
ax.axis("off")

for a, b in BASE:
    p, q = edge_pts(a, b, 0.32 if (a, b) == ("Deferred", "Open") else 0)
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color="#999999", lw=1.4, zorder=1))

for i, (bid, (col, cyc, path)) in enumerate(PATHS.items()):
    off = (i - 3.5) * 0.1 - (0.0 if True else 0)
    for a, b in zip(path, path[1:]):
        p, q = edge_pts(a, b, off)
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, color=col, lw=2.0, zorder=3))

for name, (x, y) in POS.items():
    fc = {"Closed": "#d9ead3", "Rejected": "#f4cccc", "Deferred": "#fff2cc", "Reopened": "#fce5cd"}.get(name, "#dae8fc")
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=fc, ec="black", lw=1.4, zorder=2))
    ax.text(x, y, name, ha="center", va="center", fontsize=13, fontweight="bold", zorder=4)

# позначки поточних станів
final = {}
for bid, (_c, _cy, path) in PATHS.items():
    final.setdefault(path[-1], []).append(bid)
for st, ids in final.items():
    x, y = POS[st]
    for k, bid in enumerate(ids):
        col = PATHS[bid][0]
        above = st in ("New", "Open")
        ty = (y + H / 2 + 0.3 + 0.28 * k) if above else (y - H / 2 - 0.28 - 0.26 * k)
        ax.text(x - W / 2 + 0.05, ty, "● " + bid, color=col, fontsize=9.5,
                fontweight="bold", ha="left", va="center", zorder=5)

# легенда
ly = 7.0
ax.text(0.1, ly, "Шляхи дефектів (● — поточний стан):", fontsize=11, fontweight="bold", va="center")
for i, (bid, (col, cyc, path)) in enumerate(PATHS.items()):
    r, c = divmod(i, 4)
    x0 = 0.1 + c * 4.2
    y0 = ly - 0.5 - r * 0.45
    ax.plot([x0, x0 + 0.5], [y0, y0], color=col, lw=3)
    ax.text(x0 + 0.65, y0, (f"{bid}, цикл {cyc}" if cyc[0] in "IV" else f"{bid}, {cyc}"), fontsize=10.5, va="center")

ax.text(8.5, -1.45, "Сірі стрілки — допустимі переходи схеми (рис. 2–3 методички); кольорові — реальні шляхи дефектів звіту.",
        ha="center", fontsize=10, color="#444444")
fig.savefig(OUT / "fig_lifecycle.png", dpi=170, bbox_inches="tight")
print(OUT / "fig_lifecycle.png")
