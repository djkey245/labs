"""Діаграми для Додатка B: діаграма прецедентів і потік даних (matplotlib)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

OUT = Path(__file__).parent / "out"


def usecase():
    fig, ax = plt.subplots(figsize=(10, 7.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 72); ax.axis("off")
    ax.add_patch(Rectangle((22, 2), 56, 68, fill=False, lw=1.5))
    ax.text(50, 67, "Система «Adaptive Learning»", ha="center", fontsize=12, weight="bold")
    cases = [
        ("Вхід за кодом з пошти (REQ-01..03)", 60),
        ("Завантажити книгу (REQ-05, 06)", 52),
        ("Керувати бібліотекою (REQ-07)", 44),
        ("Задати ціль і пройти тест рівня (REQ-13..16)", 36),
        ("Переглянути та правити план (REQ-17..22)", 28),
        ("Читати теми й проходити квіз (REQ-23, 24)", 20),
        ("Обробити книгу (REQ-08..12)", 11),
    ]
    pos = {}
    for t, y in cases:
        ax.add_patch(Ellipse((50, y), 48, 6.4, fill=True, fc="#eef3fb", ec="#33507a"))
        ax.text(50, y, t, ha="center", va="center", fontsize=9.5)
        pos[t] = y
    # актор Користувач
    def actor(x, y, label):
        ax.add_patch(plt.Circle((x, y + 5), 1.6, fill=False, lw=1.5))
        ax.plot([x, x], [y + 3.4, y - 1.5], "k", lw=1.5)
        ax.plot([x - 3, x + 3], [y + 2, y + 2], "k", lw=1.5)
        ax.plot([x, x - 2.5], [y - 1.5, y - 6], "k", lw=1.5)
        ax.plot([x, x + 2.5], [y - 1.5, y - 6], "k", lw=1.5)
        ax.text(x, y - 9, label, ha="center", fontsize=10)
    actor(9, 38, "Користувач\n(учень)")
    actor(91, 11, "Мовна модель\n(Gemini)")
    for t, y in cases[:-1]:
        ax.plot([12, 26], [38, y], color="#555", lw=0.9)
    ax.plot([88, 74], [11, 11], color="#555", lw=0.9)
    ax.plot([88, 70], [13, 36], color="#555", lw=0.9)
    fig.savefig(OUT / "diag_usecase.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def dataflow():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis("off")
    def box(x, y, w, h, t, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec="#33507a"))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9.5)
    box(1, 17, 18, 12, "Vue 3 SPA\n(планшет, nginx)", "#eef3fb")
    box(31, 17, 18, 12, "Laravel API\n(акаунти, проєкти,\nплан, тест)", "#eef3fb")
    box(61, 17, 18, 12, "Python-сервіс\nзнань (FastAPI +\nворкер)", "#eef3fb")
    box(84, 17, 15, 12, "Мовна модель\n(Gemini)", "#fdf1e3")
    box(31, 2, 48, 8, "PostgreSQL + pgvector (схеми app і knowledge)", "#e9f5e9")
    box(31, 35, 18, 8, "Reverb\n(WebSocket)", "#eef3fb")
    def arr(x1, y1, x2, y2, t="", dy=1.5):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="<->", color="#333"))
        if t: ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, t, ha="center", fontsize=8)
    arr(19.8, 23, 30.2, 23, "REST")
    arr(49.8, 23, 60.2, 23, "HTTP / вебхук")
    arr(79.8, 23, 83.2, 23)
    arr(40, 16.3, 40, 10.6)
    arr(70, 16.3, 62, 10.6)
    arr(40, 34.2, 40, 29.8)
    arr(10, 29.8, 31, 36, "WebSocket", dy=2.5)
    fig.savefig(OUT / "diag_dataflow.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    usecase(); dataflow()
