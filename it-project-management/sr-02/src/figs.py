"""Рисунки СР2: схема управління проєктом та оргсхема матричної структури."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"


def box(ax, cx, cy, w, h, text, fc="#eef3fb", ec="#1f5fa8", fs=9, bold=False, ls="-"):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.4, ls=ls, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", zorder=3)


def arrow(ax, p1, p2, style="-|>", color="#333", ls="-", lw=1.4):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle=style, color=color, lw=lw, ls=ls,
                                                      shrinkA=0, shrinkB=0), zorder=1)


def fig_management():
    fig, ax = plt.subplots(figsize=(10, 9), dpi=200)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10.2); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.15, 0.2), 6.9, 9.8, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#fafafa", ec="#888", lw=1.2, ls="--", zorder=0))
    ax.text(0.4, 9.75, "Компанія-виконавець «LibSoft» (40 працівників)", ha="left", va="center", fontsize=9.5,
            fontweight="bold", color="#555")
    box(ax, 8.5, 8.7, 2.6, 1.0, "Замовник:\nбібліотека університету", "#fdf3e3", "#c77d12", 9.5, True)
    box(ax, 3.5, 8.7, 4.6, 0.8, "Спонсор проєкту\n(директор «LibSoft»)", "#fbeaea", "#c0392b", 10, True)
    box(ax, 3.5, 6.9, 4.6, 0.9, "Керівний комітет\n(спонсор, представник замовника,\nкерівники відділів, PM)", "#fdf3e3", "#c77d12", 9)
    box(ax, 3.5, 5.1, 3.6, 0.9, "Керівник проєкту (PM, R1)\nProgram Management", "#eaf6ea", "#2e8b3d", 10, True)
    box(ax, 8.5, 5.1, 2.6, 1.0, "Представник\nзамовника\n(приймання)", "#fdf3e3", "#c77d12", 9)
    box(ax, 6.0, 3.7, 1.6, 0.8, "Керівник PMO", "#efeafa", "#6c3fa0", 9.5)
    team = [("R2\nProduct\nMgmt", 1.0), ("R3\nDev +\nRelease", 2.25), ("R4\nDev", 3.5), ("R5\nTest", 4.75), ("R6\nUX", 6.0)]
    for t, x in team:
        box(ax, x, 1.4, 1.1, 1.3, t, "#eef3fb", "#1f5fa8", 8.5)
        arrow(ax, (3.5, 4.65), (x, 2.05), lw=0.9)
    ax.text(3.5, 3.15, "Команда проєкту (ролі MSF)", ha="center", fontsize=9.5, fontweight="bold", color="#1f5fa8",
            bbox=dict(fc="#fafafa", ec="none", pad=2), zorder=5)
    arrow(ax, (3.5, 8.3), (3.5, 7.35))
    arrow(ax, (3.5, 6.45), (3.5, 5.55))
    arrow(ax, (7.2, 8.7), (5.8, 8.7), "<|-|>", "#c77d12")
    arrow(ax, (7.2, 5.1), (5.3, 5.1), "<|-|>", "#c77d12")
    arrow(ax, (8.5, 8.2), (8.5, 5.6), "-|>", "#c77d12", "--")
    arrow(ax, (4.7, 4.65), (5.4, 4.1), "<|-|>", "#6c3fa0", "--")
    ax.text(6.4, 8.95, "договір,\nфінансування", ha="center", fontsize=7, color="#c77d12")
    ax.text(6.25, 5.3, "вимоги, зміни, приймання", ha="center", fontsize=7.5, color="#c77d12")
    ax.text(6.2, 4.4, "стандарти, звітність", ha="center", fontsize=7.5, color="#6c3fa0", rotation=0,
            bbox=dict(fc="white", ec="none", pad=1), zorder=5)
    ax.text(8.5, 7.0, "призначає", ha="left", fontsize=7.5, color="#c77d12")
    ax.text(0.45, 6.2, "звіти, ескалація ↑\nрішення ↓", ha="left", va="center", fontsize=7.5, color="#555")
    ax.text(5.0, 0.0, "Суцільні стрілки — підпорядкування та підзвітність; штрихові — взаємодія / методична підтримка.",
            ha="center", fontsize=8, color="#444")
    fig.tight_layout()
    p = OUT / "fig1_management_scheme.png"
    fig.savefig(p); plt.close(fig)
    return p


def fig_org():
    fig, ax = plt.subplots(figsize=(10, 6.6), dpi=200)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    box(ax, 6.2, 6.5, 3.6, 0.7, "Директор «LibSoft»", "#fbeaea", "#c0392b", 10, True)
    cols = [("Відділ розробки", 3.0, "#eef3fb", "#1f5fa8"), ("Відділ тестування", 4.9, "#eaf6ea", "#2e8b3d"),
            ("Відділ дизайну", 6.8, "#fdf3e3", "#c77d12"), ("PMO", 8.7, "#efeafa", "#6c3fa0")]
    for name, x, fc, ec in cols:
        box(ax, x, 5.2, 1.7, 0.9, "Керівник\n" + name, fc, ec, 8.5, True)
        arrow(ax, (6.2, 6.15), (x, 5.65), "-", "#555")
        ax.plot([x, x], [4.75, 1.65], color="#555", lw=1.2, zorder=1)
    ax.text(9.95, 4.0, "функціональна\nвертикаль", fontsize=7.5, color="#555", rotation=90, ha="center", va="center")
    # PM
    box(ax, 0.95, 3.6, 1.5, 1.6, "Керівник\nпроєкту\n(PM, R1)\nгоризонталь", "#eaf6ea", "#2e8b3d", 8.5, True)
    ax.text(0.95, 4.65, "", fontsize=1)
    rows = [(3.9, "Проєкт «Бібліотека»", True), (2.2, "Інший проєкт компанії", False)]
    for y, label, active in rows:
        ax.add_patch(FancyBboxPatch((1.85, y - 0.55), 7.85, 1.1, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc="#ffffff" if active else "#f2f2f2", ec="#999", lw=1, ls="--", zorder=0.5))
        ax.text(1.95, y + 0.4, label, fontsize=8.5, fontweight="bold", color="#333" if active else "#777", va="center",
                bbox=dict(fc="#ffffff" if active else "#f2f2f2", ec="none", pad=2), zorder=5)
    ax.plot([1.7, 1.7], [2.2, 3.9], color="#2e8b3d", lw=1.2)
    arrow(ax, (1.7, 3.9), (1.85, 3.9), "-|>", "#2e8b3d"); arrow(ax, (1.7, 2.2), (1.85, 2.2), "-|>", "#2e8b3d")
    arrow(ax, (1.7, 3.6), (1.7, 3.6), "-", "#2e8b3d")
    pos = {"R3": (2.6, 3.75), "R4": (3.4, 3.75), "R5": (4.9, 3.75), "R6": (6.8, 3.75), "R1": (8.3, 3.75), "R2": (9.1, 3.75)}
    for rc, (x, y) in pos.items():
        box(ax, x, y, 0.55, 0.45, rc, "#eef3fb", "#1f5fa8", 8.5, True)
    for x in (3.0, 4.9, 6.8, 8.7):
        box(ax, x, 2.05, 0.55, 0.45, "…", "#f2f2f2", "#bbb", 9)
    ax.text(5.0, 0.95, "Вертикаль (функціональні керівники): професійний рівень, навантаження, оцінка, навчання.",
            ha="center", fontsize=8.5, color="#444")
    ax.text(5.0, 0.55, "Горизонталь (PM): цілі, графік, бюджет, пріоритети робіт проєкту, звітність.",
            ha="center", fontsize=8.5, color="#444")
    ax.text(5.0, 0.1, "Збалансована матриця: R1, R2 — з PMO; R3, R4 — відділ розробки; R5 — тестування; R6 — дизайн.",
            ha="center", fontsize=8.5, color="#444")
    fig.tight_layout()
    p = OUT / "fig2_matrix_org.png"
    fig.savefig(p); plt.close(fig)
    return p


if __name__ == "__main__":
    print(fig_management(), fig_org())
