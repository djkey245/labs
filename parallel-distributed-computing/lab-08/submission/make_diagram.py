"""Малює діаграму архітектури ЛР8 -> architecture.png (matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

fig, ax = plt.subplots(figsize=(11, 6))
ax.set_xlim(0, 110); ax.set_ylim(0, 60); ax.axis("off")


def box(x, y, w, h, text, fc, ec="black", fs=10, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", fc=fc, ec=ec, ls=ls, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(x1, y1, x2, y2, label=None, both=True):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="<->" if both else "->", lw=1.3))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, label, ha="center", fontsize=8)


ax.add_patch(Rectangle((1, 1), 108, 57, fc="#f4f8ff", ec="#1f5fbf", lw=1.5, ls="--"))
ax.text(3, 55.5, "Docker-мережа lab08net (bridge), DNS-ім'я сервера: server", fontsize=10, color="#1f5fbf")

clients_y = [42, 34, 26, 18, 10]
for i, y in enumerate(clients_y, 1):
    ax.add_patch(FancyBboxPatch((5, y), 20, 5, boxstyle="round,pad=0.2", fc="#fff2cc", ec="black"))
    ax.text(15, y + 2.5, f"client-{i}  (потік)", ha="center", va="center", fontsize=9)
    arrow(25, y + 2.5, 45, 30, None)
ax.add_patch(Rectangle((3.5, 7.5), 24, 44, fc="none", ec="#bf8f00", lw=1.2, ls=":"))
ax.text(15.5, 52, "Контейнер lab08-client", ha="center", fontsize=9, color="#7f6000")
ax.text(35, 48, "TCP :5000\nтекстовий протокол", ha="center", fontsize=9)

ax.add_patch(Rectangle((44, 7.5), 62, 44, fc="none", ec="#38761d", lw=1.2, ls=":"))
ax.text(75, 52, "Контейнер lab08-server (Server.java)", ha="center", fontsize=9, color="#274e13")
box(47, 26, 14, 8, "ServerSocket\naccept()\nпорт 5000", "#d9ead3")
box(68, 38, 34, 9, "FixedThreadPool (4 потоки)\npool-1-thread-1 ... 4\nобробка команд клієнтів", "#d9ead3")
box(68, 22, 34, 9, "Обробник команд\nPING, TIME, ECHO, SUM,\nPUT/GET, STATS, QUIT", "#d9ead3")
box(68, 10, 34, 8, "ConcurrentHashMap\n(сховище в пам'яті)", "#ead1dc")
arrow(61, 30, 68, 42, "submit(handle)", both=False)
arrow(85, 38, 85, 31, None, both=False)
arrow(85, 22, 85, 18, "PUT / GET")
ax.text(55, 3, "Клієнти → TCP → сервер із пулом потоків → спільне сховище", ha="center", fontsize=10)
plt.savefig("architecture.png", dpi=150, bbox_inches="tight")
