"""ЛР1: діаграми IDEF0 (A-0, A0), UML use case, життєвий цикл MSF з віхами (matplotlib)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_tools"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle
import project as P

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
FS = 8.5


def new_ax(w, h, xlim, ylim):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("auto")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, facecolor="white")
    plt.close(fig)


def arrow(ax, pts, lw=1.1, color="black", dashed=False, head="-|>", z=2, ms=10):
    xs, ys = zip(*pts)
    ls = (0, (4, 3)) if dashed else "-"
    ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=z,
                arrowprops=dict(arrowstyle=head, lw=lw, color=color, ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=ms))


def txt(ax, x, y, s, ha="center", va="center", fs=FS, bold=False, bbox=False, **kw):
    b = dict(boxstyle="square,pad=0.12", fc="white", ec="none") if bbox else None
    return ax.text(x, y, s, ha=ha, va=va, fontsize=fs, fontweight="bold" if bold else "normal",
                   bbox=b, zorder=6, linespacing=1.15, **kw)


# ----------------------------------------------------------------------------- IDEF0 A-0
def idef0_a_minus0():
    fig, ax = new_ax(10, 6.4, (0, 20), (0, 12.8))
    bx, by, bw, bh = 7.0, 4.2, 6.0, 4.4          # лівий-нижній кут і розміри
    ax.add_patch(Rectangle((bx, by), bw, bh, fc="white", ec="black", lw=1.8, zorder=3))
    txt(ax, bx + bw / 2, by + bh / 2 + 0.2, "Управляти\nбібліотечним\nфондом", fs=12, bold=True)
    txt(ax, bx + bw - 0.35, by + 0.3, "A0", fs=10, bold=True, ha="right")
    cy = by + bh / 2
    # входи (зліва)
    for y, s in ((cy + 0.9, "Запити читачів"), (cy - 0.9, "Нові видання")):
        arrow(ax, [(0.2, y), (bx, y)])
        txt(ax, 0.3, y + 0.15, s, ha="left", va="bottom", fs=9.5)
    # керування (зверху)
    for x, s in ((bx + 1.7, "Правила\nбібліотеки"), (bx + 4.3, "Класифікатори\nУДК / ББК")):
        arrow(ax, [(x, 11.0), (x, by + bh)])
        txt(ax, x, 11.15, s, va="bottom", fs=9.5)
    # виходи (справа)
    for y, s in ((cy + 1.2, "Видані книги"), (cy, "Звіти"), (cy - 1.2, "Довідки пошуку")):
        arrow(ax, [(bx + bw, y), (19.8, y)])
        txt(ax, bx + bw + 0.3, y + 0.15, s, ha="left", va="bottom", fs=9.5)
    # механізми (знизу)
    for x, s in ((bx + 1.7, "Бібліотекар"), (bx + 4.3, "ІС «Бібліотека»")):
        arrow(ax, [(x, 1.9), (x, by)])
        txt(ax, x, 1.75, s, va="top", fs=9.5)
    # підпис ICOM
    txt(ax, 0.3, 12.5, "NODE: A-0     TITLE: Управління бібліотечним фондом (контекст)", ha="left", fs=9.5, bold=True)
    ax.add_patch(Rectangle((0.1, 0.1), 19.8, 12.6, fc="none", ec="black", lw=0.8))
    txt(ax, 0.3, 0.45, "I – входи (ліворуч)   C – керування (зверху)   O – виходи (праворуч)   M – механізми (знизу)",
        ha="left", fs=8, color="dimgray")
    save(fig, "idef0_a-0.png")


# ----------------------------------------------------------------------------- IDEF0 A0
def idef0_a0():
    fig, ax = new_ax(12.5, 9.0, (0, 25), (-0.8, 17.2))
    W, H = 3.2, 2.0
    lefts = [2.8, 7.8, 12.8, 17.8]
    cys = [12.6, 9.4, 6.2, 3.0]
    names = ["Вести облік\nвидань", "Вести облік\nчитачів і видачі", "Здійснювати\nпошук видань",
             "Формувати\nзвітність"]
    for i, (l, cy, n) in enumerate(zip(lefts, cys, names)):
        ax.add_patch(Rectangle((l, cy - H / 2), W, H, fc="white", ec="black", lw=1.6, zorder=3))
        txt(ax, l + W / 2, cy + 0.1, n, fs=10, bold=True)
        txt(ax, l + W - 0.2, cy - H / 2 + 0.25, f"A{i + 1}", fs=9, bold=True, ha="right")
    R = [l + W for l in lefts]
    top = lambda i: cys[i] + H / 2
    bot = lambda i: cys[i] - H / 2
    # --- зовнішні входи
    arrow(ax, [(0.1, 12.6), (lefts[0], 12.6)])
    txt(ax, 0.2, 12.75, "Нові видання", ha="left", va="bottom")
    arrow(ax, [(0.1, 8.75), (lefts[1], 8.75)])
    txt(ax, 0.2, 8.9, "Запити читачів\n(видача, повернення)", ha="left", va="bottom")
    arrow(ax, [(0.1, 5.55), (lefts[2], 5.55)])
    txt(ax, 0.2, 5.7, "Запити\nна пошук", ha="left", va="bottom")
    # --- керування
    ctrl = [(0, 3.4, "Правила\nбібліотеки"), (0, 5.4, "Класифікатори\nУДК / ББК"),
            (1, 9.4, "Правила\nбібліотеки"), (2, 14.4, "Класифікатори\nУДК / ББК, ISBN"),
            (3, 19.4, "Правила\nзвітності")]
    for i, x, s in ctrl:
        arrow(ax, [(x, 15.0), (x, top(i))])
        txt(ax, x, 15.1, s, va="bottom")
    # --- механізми
    mech = [(0, "Бібліотекар,\nІС «Бібліотека»"), (1, "Бібліотекар,\nІС «Бібліотека»"),
            (2, "Читач, бібліотекар,\nІС «Бібліотека»"), (3, "Бібліотекар,\nІС «Бібліотека»")]
    for i, s in mech:
        x = lefts[i] + W / 2
        arrow(ax, [(x, 0.2), (x, bot(i))])
        txt(ax, x, 0.05, s, va="top")
    # --- внутрішні зв'язки
    # L1: A1 -> A2 «Картки видань»
    arrow(ax, [(R[0], 13.25), (7.0, 13.25), (7.0, 10.05), (lefts[1], 10.05)])
    txt(ax, 7.12, 12.0, "Картки\nвидань", ha="left")
    # L3: A1 -> A3 «Каталог видань» (+ відгалуження до A4)
    arrow(ax, [(R[0], 12.0), (6.4, 12.0), (6.4, 6.2), (lefts[2], 6.2)])
    txt(ax, 6.52, 7.45, "Каталог\nвидань", ha="left")
    arrow(ax, [(12.3, 6.2), (12.3, 3.6), (lefts[3], 3.6)])
    ax.plot([12.3], [6.2], "ko", ms=3.5, zorder=5)
    # L2: A2 -> A3 «Стан видачі»
    arrow(ax, [(R[1], 9.4), (11.9, 9.4), (11.9, 6.8), (lefts[2], 6.8)])
    txt(ax, 12.0, 8.15, "Стан видачі\nекземплярів", ha="left")
    # L4: A2 -> A4 «Дані про видачі»
    arrow(ax, [(R[1], 8.75), (11.5, 8.75), (11.5, 2.4), (lefts[3], 2.4)])
    txt(ax, 11.65, 2.55, "Дані про видачі", ha="left", va="bottom")
    # --- зовнішні виходи
    for y, s in ((10.05, "Видані книги"), (6.8, "Довідки пошуку"), (3.6, "Звіти")):
        i = {10.05: 1, 6.8: 2, 3.6: 3}[y]
        arrow(ax, [(R[i], y), (24.9, y)])
        txt(ax, 21.6, y + 0.15, s, ha="left", va="bottom")
    ax.add_patch(Rectangle((0.05, -0.75), 24.9, 17.9, fc="none", ec="black", lw=0.8))
    txt(ax, 0.3, 16.75, "NODE: A0     TITLE: Декомпозиція «Управляти бібліотечним фондом»", ha="left", fs=9.5, bold=True)
    save(fig, "idef0_a0.png")


# ----------------------------------------------------------------------------- UML use case
def _edge(c, a, b, target):
    dx, dy = target[0] - c[0], target[1] - c[1]
    k = math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    return (c[0] + dx / k, c[1] + dy / k)


def actor(ax, x, y, label):
    ax.add_patch(Circle((x, y + 1.0), 0.38, fc="white", ec="black", lw=1.3, zorder=3))
    ax.plot([x, x], [y + 0.62, y - 0.3], "k", lw=1.3)
    ax.plot([x - 0.6, x + 0.6], [y + 0.3, y + 0.3], "k", lw=1.3)
    ax.plot([x, x - 0.5], [y - 0.3, y - 1.0], "k", lw=1.3)
    ax.plot([x, x + 0.5], [y - 0.3, y - 1.0], "k", lw=1.3)
    txt(ax, x, y - 1.3, label, va="top", fs=9.5, bold=True)


def usecase():
    fig, ax = new_ax(11, 8.9, (-0.2, 22.2), (-1.2, 16.6))
    ax.add_patch(Rectangle((3.6, 0.1), 15.0, 16.0, fc="#fafafa", ec="black", lw=1.4, zorder=0))
    txt(ax, 11.1, 15.6, "Система: ІС «Бібліотека»", bold=True, fs=10.5)
    A_, B_ = 7.6, 14.8
    w, h = 5.8, 1.5
    uc = {  # id: (x, y, текст)
        "U1": (A_, 13.6, "Пошук видань за автором,\nназвою, роком, видавництвом"),
        "U2": (A_, 10.9, "Переглянути кількість\nневиданих примірників"),
        "U3": (A_, 8.4, "Показати останнього читача"),
        "V3": (A_, 5.9, "Знайти картку читача"),
        "V2": (A_, 3.4, "Перевірити наявність\nпримірників"),
        "U8": (B_, 13.6, "Пошук за УДК, ББК, ISBN,\nсторінками + місце зберігання"),
        "U4": (B_, 11.5, "Керувати картками\nвидань"),
        "U5": (B_, 9.4, "Керувати картками\nчитачів"),
        "U7": (B_, 7.3, "Прийняти повернення"),
        "U6": (B_, 5.2, "Видати книгу читачеві"),
        "U9": (B_, 3.1, "Сформувати звіт"),
        "AU": (B_, 1.1, "Авторизуватися"),
    }
    for k, (x, y, s) in uc.items():
        ax.add_patch(Ellipse((x, y), w, h, fc="white", ec="black", lw=1.2, zorder=3))
        txt(ax, x, y, s, fs=8.3)

    def link(a, b, **kw):
        (xa, ya, _), (xb, yb, _) = uc[a], uc[b]
        pa = _edge((xa, ya), w / 2, h / 2, (xb, yb))
        pb = _edge((xb, yb), w / 2, h / 2, (xa, ya))
        arrow(ax, [pa, pb], **kw)
        return (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2

    # актори
    rx, ry = 1.6, 12.3
    ax_, ay = 20.7, 7.6
    actor(ax, rx, ry, "Читач")
    actor(ax, ax_, ay, "Адміністратор\n(бібліотекар)")
    for k in ("U1", "U2"):
        x, y, _ = uc[k]
        ax.plot([rx + 0.6, _edge((x, y), w / 2, h / 2, (rx, ry))[0]],
                [ry + 0.3, _edge((x, y), w / 2, h / 2, (rx, ry))[1]], "k", lw=1.0, zorder=2)
    TX = 19.6
    for k in ("U8", "U4", "U5", "U7", "U6", "U9", "AU"):
        x, y, _ = uc[k]
        ax.plot([x + w / 2, TX], [y, y], "k", lw=1.0, zorder=2)
    ax.plot([TX, TX], [uc["AU"][1], uc["U8"][1]], "k", lw=1.0, zorder=2)
    ax.plot([TX, ax_ - 0.6], [ay + 0.3, ay + 0.3], "k", lw=1.0, zorder=2)
    # узагальнення Адміністратор -> Читач (порожній трикутник), обхід під межею системи
    gy = -0.55
    ax.plot([ax_, ax_, rx], [ay - 2.3, gy, gy], "k", lw=1.1)
    ax.plot([rx, rx], [gy, ry - 2.65], "k", lw=1.1)
    ax.add_patch(Polygon([[rx, ry - 2.0], [rx - 0.32, ry - 2.65], [rx + 0.32, ry - 2.65]],
                         fc="white", ec="black", lw=1.1, zorder=4))
    txt(ax, 11.1, gy + 0.3, "узагальнення: Адміністратор успадковує можливості Читача", fs=8, bbox=False)
    # include
    for a, b in (("U6", "V2"), ("U6", "V3"), ("U7", "V3")):
        m = link(a, b, dashed=True)
        # зсув мітки, щоб не накладалась
        off = {("U6", "V2"): (0.0, -0.45), ("U6", "V3"): (0.0, 0.35), ("U7", "V3"): (0.0, 0.35)}[(a, b)]
        txt(ax, m[0] + off[0], m[1] + off[1], "«include»", fs=7.8, bbox=True, style="italic")
    # extend
    m = link("U3", "U2", dashed=True)
    txt(ax, m[0] + 0.1, m[1], "«extend»", fs=7.8, bbox=True, style="italic")
    txt(ax, m[0] + 0.7, m[1], "[видання зараз на руках]", fs=7.8, ha="left", color="dimgray")
    m = link("U8", "U1", dashed=True)
    txt(ax, m[0], m[1] + 0.42, "«extend»", fs=7.8, bbox=True, style="italic")
    save(fig, "usecase.png")


# ----------------------------------------------------------------------------- MSF
def msf_lifecycle():
    res = P.cpm(P.DUR)
    t = res["tasks"]
    mx = lambda ids: max(t[i]["EF"] for i in ids)
    ids = lambda ph: [x["id"] for x in P.TASKS if x["phase"] == ph]
    bounds = [0, t["1.1"]["EF"], mx(["1.2", "2.1", "2.2", "2.3", "2.4"]), mx(ids("3")), mx(ids("4")), res["duration"]]
    names = [("Бачення", "Envisioning", "1.1"), ("Планування", "Planning", "1.2, 2.1–2.4"),
             ("Розробка", "Developing", "3.1–3.7"), ("Стабілізація", "Stabilizing", "4.1–4.3"),
             ("Впровадження", "Deploying", "5.1–5.3*")]
    ms = [("Vision/Scope Approved", "бачення та межі\nпроєкту затверджено"),
          ("Project Plans Approved", "ТЗ, архітектура, план\nтестування затверджено"),
          ("Scope Complete", "увесь функціонал\nреалізовано"),
          ("Release Readiness Approved", "приймальне тестування\nпройдено"),
          ("Deployment Complete", "система розгорнута,\nпроєкт закрито")]
    colors = P.PHASE_COLORS
    X0, K = 0.8, 0.85
    X = lambda d: X0 + d * K
    fig, ax = new_ax(12.5, 5.7, (0, 19.5), (0, 9.0))
    y0, hh = 6.0, 1.5
    for i in range(5):
        a, b = X(bounds[i]), X(bounds[i + 1])
        pt = 0.3
        poly = [(a, y0), (b - pt, y0), (b, y0 + hh / 2), (b - pt, y0 + hh), (a, y0 + hh)]
        if i > 0:
            poly.append((a + pt, y0 + hh / 2))
        ax.add_patch(Polygon(poly, fc=colors[i], ec="white", lw=2, zorder=3))
        cx = (a + b) / 2 + (0.1 if i else 0)
        d1 = int(round(bounds[i] + 1)); d2 = int(round(bounds[i + 1]))
        txt(ax, cx, y0 + hh / 2 + 0.2, f"{i + 1}\n" + names[i][0] if False else names[i][0], fs=7.0 if i == 4 else (8.3 if i == 1 else 9), bold=True, color="white")
        txt(ax, cx, y0 + hh / 2 - 0.2, f"({names[i][1]})", fs=7.6, color="white")
        txt(ax, cx, y0 + hh / 2 - 0.55, f"дні {d1}–{d2}", fs=7.6, color="white")
        txt(ax, cx, y0 + hh + 0.3, "роботи: " + names[i][2], fs=8, color="black")
    # вісь днів
    ay = 5.3
    ax.plot([X(0), X(20)], [ay, ay], "k", lw=1.2)
    for d in range(0, 21):
        ax.plot([X(d), X(d)], [ay - 0.12, ay + 0.12], "k", lw=0.9)
        if d:
            txt(ax, X(d) - K / 2, ay + 0.35, str(d), fs=7.3, color="dimgray")
    for w_ in range(4):
        d = w_ * 5
        txt(ax, X(d + 2.5), ay - 0.45, f"тиждень {w_ + 1}  ({P.fmt_date(P.workday(d + 1))} – {P.fmt_date(P.workday(d + 5))})",
            fs=7.6, color="dimgray", bbox=True)
        if w_:
            ax.plot([X(d), X(d)], [ay - 0.12, ay - 0.7], color="dimgray", lw=0.8)
    # віхи (ромби)
    levels = [3.5, 1.7, 3.5, 3.5, 1.7]
    for i, (b, (en, ua)) in enumerate(zip(bounds[1:], ms)):
        x = X(b)
        ax.add_patch(Polygon([(x, ay + 0.22), (x + 0.22, ay), (x, ay - 0.22), (x - 0.22, ay)],
                             fc="#d62728", ec="black", lw=0.8, zorder=5))
        ly = levels[i]
        ax.plot([x, x], [ay - 0.22 if ly > 0 else 0, ly + 0.55], color="#d62728", lw=0.9, ls=":", zorder=1)
        date = P.fmt_date(P.workday(b))
        cx = min(x, 19.5 - 1.7) - (0.9 if i == 3 else 0)
        txt(ax, cx, ly + 0.25, f"M{i + 1}: {en}", fs=8, bold=True, bbox=True)
        txt(ax, cx, ly - 0.3, f"{ua}\n(кінець дня {int(round(b))}, {date})", fs=7.6, bbox=True)
    txt(ax, 0.2, 8.6, "Життєвий цикл проєкту «Бібліотека» за MSF (фази та віхи)", ha="left", fs=10.5, bold=True)
    txt(ax, 0.2, 0.3, "* робота 5.2 (документація, навчання) виконується паралельно зі стабілізацією (дні 16–17).",
        ha="left", fs=7.8, color="dimgray")
    ax.add_patch(Polygon([(18.2, 8.85), (18.4, 8.65), (18.2, 8.45), (18.0, 8.65)], fc="#d62728", ec="black", lw=0.8))
    txt(ax, 18.5, 8.65, "віха", ha="left", fs=8)
    save(fig, "msf_lifecycle.png")


if __name__ == "__main__":
    idef0_a_minus0()
    idef0_a0()
    usecase()
    msf_lifecycle()
    print("OK", sorted(os.listdir(OUT)))
