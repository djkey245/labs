"""ІЗ1: рисунки (ER-діаграма, 3-рівнева архітектура, wireframe-и) — matplotlib."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
DPI = 200


def _save(fig, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ------------------------------------------------------------------------------------ ER
ENT_W = 4.6
ROW = 0.46
HEAD = 0.62

ENTITIES = {
    "Author": ("Автор (author)", 0.3, 14.6, [("PK", "author_id"), ("", "full_name"), ("", "birth_year")]),
    "PubAuthor": ("Видання–Автор (pub_author)", 0.3, 9.2,
                  [("PK,FK", "publication_id"), ("PK,FK", "author_id"), ("", "author_order")]),
    "User": ("Обліковий запис (app_user)", 0.3, 4.6,
             [("PK", "user_id"), ("", "login"), ("", "password_hash"), ("", "role"), ("FK", "reader_id (0..1)")]),
    "Publication": ("Видання (publication)", 6.8, 14.6,
                    [("PK", "publication_id"), ("", "kind (друк./електр.)"), ("", "title"), ("", "udc (УДК)"),
                     ("", "bbk (ББК)"), ("", "isbn"), ("", "pub_year"), ("", "pages"),
                     ("FK", "publisher_id"), ("", "file_url (електр.)")]),
    "Copy": ("Примірник (copy)", 6.8, 8.0,
             [("PK", "copy_id"), ("FK", "publication_id"), ("", "inventory_no"), ("FK", "location_id"),
              ("", "status (стан примірника)")]),
    "Loan": ("Видача (loan)", 6.8, 3.7,
             [("PK", "loan_id"), ("FK", "copy_id"), ("FK", "reader_id"), ("FK", "issued_by"),
              ("", "issued_at"), ("", "due_at"), ("", "returned_at (NULL = видана)")]),
    "Publisher": ("Видавництво (publisher)", 13.3, 14.6,
                  [("PK", "publisher_id"), ("", "name"), ("", "city")]),
    "Location": ("Місце зберігання (storage_location)", 13.3, 9.2,
                 [("PK", "location_id"), ("", "storage (книгосховище)"), ("", "rack (стелаж)"),
                  ("", "shelf (полиця)")]),
    "Reader": ("Читач (reader)", 13.3, 4.9,
               [("PK", "reader_id"), ("", "ticket_no (квиток)"), ("", "full_name"), ("", "phone / email"),
                ("", "registered_at")]),
}


def _box(ax, key):
    title, x, ytop, attrs = ENTITIES[key]
    h = HEAD + ROW * len(attrs) + 0.15
    ax.add_patch(Rectangle((x, ytop - h), ENT_W, h, fc="white", ec="#333", lw=1.4, zorder=2))
    ax.add_patch(Rectangle((x, ytop - HEAD), ENT_W, HEAD, fc="#4c78a8", ec="#333", lw=1.4, zorder=3))
    ax.text(x + ENT_W / 2, ytop - HEAD / 2, title, ha="center", va="center", color="white",
            fontsize=7.2, fontweight="bold", zorder=4)
    rows = {}
    for i, (k, name) in enumerate(attrs):
        y = ytop - HEAD - ROW * (i + 0.5) - 0.05
        rows[name.split(" ")[0]] = y
        if k:
            ax.text(x + 0.1, y, k, ha="left", va="center", fontsize=6.6, color="#b03030",
                    fontweight="bold", zorder=4)
        ax.text(x + 1.05, y, name, ha="left", va="center", fontsize=7.2,
                fontweight="bold" if "PK" in k and "FK" not in k else "normal", zorder=4)
    return dict(x=x, ytop=ytop, ybot=ytop - h, rows=rows)


def _line(ax, pts, lab_from, lab_to, off_from=(0, 0), off_to=(0, 0)):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#222", lw=1.1, zorder=1)
    ax.text(pts[0][0] + off_from[0], pts[0][1] + off_from[1], lab_from, fontsize=8, fontweight="bold",
            color="#a03000", ha="center", va="center", zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.6))
    ax.text(pts[-1][0] + off_to[0], pts[-1][1] + off_to[1], lab_to, fontsize=8, fontweight="bold",
            color="#a03000", ha="center", va="center", zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.6))


def draw_er(path):
    fig, ax = plt.subplots(figsize=(11.5, 9.2))
    ax.set_xlim(-0.3, 18.5)
    ax.set_ylim(-1.0, 15.2)
    ax.axis("off")
    b = {k: _box(ax, k) for k in ENTITIES}
    R = ENT_W
    # Author 1 — N PubAuthor (вертикаль)
    xa = b["Author"]["x"] + 1.0
    _line(ax, [(xa, b["Author"]["ybot"]), (xa, b["PubAuthor"]["ytop"])], "1", "N",
          (0.25, -0.3), (0.25, 0.3))
    # PubAuthor N — 1 Publication
    y1 = b["PubAuthor"]["rows"]["publication_id"]
    y2 = b["Publication"]["rows"]["publication_id"]
    xa_r, xb_l = b["PubAuthor"]["x"] + R, b["Publication"]["x"]
    _line(ax, [(xa_r, y1), (6.0, y1), (6.0, y2), (xb_l, y2)], "N", "1", (0.3, 0.25), (-0.3, 0.25))
    # Publisher 1 — N Publication
    y1 = b["Publisher"]["rows"]["publisher_id"]
    y2 = b["Publication"]["rows"]["publisher_id"]
    _line(ax, [(b["Publisher"]["x"], y1), (12.5, y1), (12.5, y2), (b["Publication"]["x"] + R, y2)],
          "1", "N", (-0.3, 0.25), (0.3, 0.25))
    # Publication 1 — N Copy (вертикаль)
    xv = b["Publication"]["x"] + 1.0
    _line(ax, [(xv, b["Publication"]["ybot"]), (xv, b["Copy"]["ytop"])], "1", "N", (0.25, -0.3), (0.25, 0.3))
    # Location 1 — N Copy
    y1 = b["Location"]["rows"]["location_id"]
    y2 = b["Copy"]["rows"]["location_id"]
    _line(ax, [(b["Location"]["x"], y1), (12.2, y1), (12.2, y2), (b["Copy"]["x"] + R, y2)],
          "1", "N", (-0.3, 0.25), (0.3, 0.25))
    # Copy 1 — N Loan (вертикаль)
    xv = b["Copy"]["x"] + 1.0
    _line(ax, [(xv, b["Copy"]["ybot"]), (xv, b["Loan"]["ytop"])], "1", "N", (0.25, -0.3), (0.25, 0.3))
    # Reader 1 — N Loan
    y1 = b["Reader"]["rows"]["reader_id"]
    y2 = b["Loan"]["rows"]["reader_id"]
    _line(ax, [(b["Reader"]["x"], y1), (12.2, y1), (12.2, y2), (b["Loan"]["x"] + R, y2)],
          "1", "N", (-0.3, 0.25), (0.3, 0.25))
    # User 1 — N Loan (issued_by)
    y1 = b["User"]["rows"]["user_id"]
    y2 = b["Loan"]["rows"]["issued_by"]
    _line(ax, [(b["User"]["x"] + R, y1), (5.9, y1), (5.9, y2), (b["Loan"]["x"], y2)],
          "1", "N", (0.3, 0.25), (-0.3, 0.25))
    # User 0..1 — 1 Reader (знизу)
    y1 = b["User"]["rows"]["reader_id"]
    yb = -0.5
    xu = b["User"]["x"] + 1.2
    xr = b["Reader"]["x"] + 1.2
    _line(ax, [(xu, b["User"]["ybot"]), (xu, yb), (xr, yb), (xr, b["Reader"]["ybot"])], "0..1", "1",
          (0.45, -0.3), (0.25, -0.3))
    ax.text(9.0, -0.8, "app_user.reader_id → reader.reader_id", ha="center", fontsize=7, color="#555")
    ax.text(9.2, 15.15, "ER-діаграма БД ІС «Бібліотека» (нотація: PK – первинний ключ, FK – зовнішній ключ, "
            "1 / N – кратність зв'язку)", ha="center", fontsize=8.2, color="#333")
    return _save(fig, path)


# ------------------------------------------------------------------------------------ 3-рівнева архітектура
def _rbox(ax, x, y, w, h, text, fc="#e8eef6", ec="#333", fs=8.5, bold=False, color="black"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec,
                                lw=1.2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=color, zorder=3)


def _arrow(ax, p1, p2, text=None, both=True, tx=0.2, ty=0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if both else "-|>", mutation_scale=14,
                                 lw=1.5, color="#333", zorder=1))
    if text:
        ax.text((p1[0] + p2[0]) / 2 + tx, (p1[1] + p2[1]) / 2 + ty, text, fontsize=8, ha="left",
                va="center", color="#a03000", fontweight="bold")


def draw_architecture(path):
    fig, ax = plt.subplots(figsize=(10, 8.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11.6)
    ax.axis("off")
    tiers = [
        (8.6, 2.8, "#dce9f7", "Рівень 1. Клієнт (презентація)"),
        (4.4, 3.2, "#e2f2df", "Рівень 2. Сервер застосунку (бізнес-логіка)"),
        (0.2, 2.8, "#fbe9d2", "Рівень 3. Рівень даних"),
    ]
    for y, h, fc, t in tiers:
        ax.add_patch(Rectangle((0.2, y), 9.6, h, fc=fc, ec="#555", lw=1.3, zorder=0))
        ax.text(0.4, y + h - 0.28, t, fontsize=10, fontweight="bold", va="center")
    # рівень 1
    _rbox(ax, 0.6, 9.2, 4.0, 1.3, "Веб-інтерфейс читача\n(пошук, перегляд наявності,\nособистий кабінет)", fs=8.5)
    _rbox(ax, 5.4, 9.2, 4.0, 1.3, "Веб-інтерфейс адміністратора\n(картки видань і читачів,\nвидача/повернення, довідники)",
          fs=8.5)
    ax.text(5.0, 8.85, "Браузер (HTML5 / CSS / JavaScript): Chrome, Firefox, Edge, Safari", ha="center",
            fontsize=7.6, color="#444", style="italic")
    # рівень 2
    _rbox(ax, 0.6, 6.0, 8.8, 0.7, "Веб-сервер (Nginx) + WSGI (gunicorn) + Django/Flask", fc="#cfe6c9", fs=8.5,
          bold=True)
    mods = ["Автентифікація\nта ролі", "Модуль\nкарток видань", "Модуль читачів\nі видачі", "Модуль\nпошуку",
            "Журнал\nоперацій"]
    for i, m in enumerate(mods):
        _rbox(ax, 0.6 + i * 1.78, 4.8, 1.65, 0.8, m, fs=7.2)
    # рівень 3
    _rbox(ax, 0.6, 1.0, 4.0, 1.2, "СУБД PostgreSQL\n(таблиці, обмеження, повнотекстові\nіндекси УДК/ББК/автор/назва)",
          fc="#f7d9ae", fs=8.3)
    _rbox(ax, 5.4, 1.0, 4.0, 1.2, "Файлове сховище електронних\nвидань та резервні копії БД\n(щоденно)",
          fc="#f7d9ae", fs=8.3)
    ax.text(5.0, 0.5, "Сервер: Linux + Docker; клієнт-серверна взаємодія за протоколом HTTP(S)", ha="center",
            fontsize=8, style="italic", color="#444")
    # стрілки в проміжках між рівнями
    _arrow(ax, (2.6, 8.6), (2.6, 7.6), "HTTPS", ty=0)
    _arrow(ax, (7.4, 8.6), (7.4, 7.6), "HTTPS", ty=0)
    _arrow(ax, (2.6, 4.4), (2.6, 3.0), "SQL (ORM)", ty=0)
    _arrow(ax, (7.4, 4.4), (7.4, 3.0), "файловий I/O", ty=0)
    return _save(fig, path)


# ------------------------------------------------------------------------------------ wireframe-и
GRAY = "#d9d9d9"
DARK = "#8c8c8c"
LIGHT = "#f2f2f2"


def _wf_frame(ax, w, h, title, user):
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="white", ec="#444", lw=1.6))
    ax.add_patch(Rectangle((0, h - 0.9), w, 0.9, fc=DARK, ec="#444", lw=1.2))
    ax.text(0.3, h - 0.45, "ІС «Бібліотека» — " + title, color="white", fontsize=9, fontweight="bold",
            va="center")
    ax.text(w - 0.3, h - 0.45, user, color="white", fontsize=8, va="center", ha="right")


def _field(ax, x, y, w, label, value="", h=0.55):
    ax.text(x, y + h + 0.18, label, fontsize=7.5, va="center")
    ax.add_patch(Rectangle((x, y), w, h, fc=LIGHT, ec="#555", lw=1))
    if value:
        ax.text(x + 0.1, y + h / 2, value, fontsize=7.2, va="center", color="#666")


def _btn(ax, x, y, w, text, h=0.55, dark=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=DARK if dark else GRAY, ec="#444", lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.5,
            fontweight="bold", color="white" if dark else "black")


def _table(ax, x, y_top, widths, header, rows, rh=0.5):
    cx = x
    for w, hd in zip(widths, header):
        ax.add_patch(Rectangle((cx, y_top - rh), w, rh, fc=GRAY, ec="#555", lw=1))
        ax.text(cx + 0.08, y_top - rh / 2, hd, fontsize=6.8, va="center", fontweight="bold")
        cx += w
    for ri, row in enumerate(rows):
        cx = x
        yy = y_top - rh * (ri + 2)
        for w, v in zip(widths, row):
            ax.add_patch(Rectangle((cx, yy), w, rh, fc="white", ec="#777", lw=0.8))
            ax.text(cx + 0.08, yy + rh / 2, v, fontsize=6.6, va="center", color="#444")
            cx += w


def draw_wf_search(path):
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    W, H = 14, 10.4
    _wf_frame(ax, W, H, "Пошук видань", "Гість / Читач ▾")
    ax.text(0.4, 8.7, "Пошук видань", fontsize=11, fontweight="bold")
    _field(ax, 0.4, 7.4, 3.0, "Автор", "Шевченко")
    _field(ax, 3.7, 7.4, 3.0, "Назва", "Кобзар")
    _field(ax, 7.0, 7.4, 1.6, "Рік", "")
    _field(ax, 8.9, 7.4, 2.4, "Видавництво", "")
    _field(ax, 0.4, 5.95, 2.4, "УДК", "")
    _field(ax, 3.1, 5.95, 2.4, "ББК", "")
    _field(ax, 5.8, 5.95, 2.6, "ISBN", "")
    _field(ax, 8.7, 5.95, 2.6, "Сторінок (від–до)", "")
    _btn(ax, 11.8, 7.4, 1.9, "Знайти", dark=True)
    _btn(ax, 11.8, 5.95, 1.9, "Очистити")
    ax.text(0.4, 5.1, "Знайдено видань: 3; всього примірників: 7", fontsize=8.5, fontweight="bold")
    _table(ax, 0.4, 4.8, [3.3, 3.1, 1.2, 2.3, 1.7, 1.6],
           ["Назва", "Автор", "Рік", "Видавництво", "Наявно", "Всього"],
           [["Кобзар", "Шевченко Т. Г.", "2014", "Каменяр", "2", "3"],
            ["Кобзар (електр.)", "Шевченко Т. Г.", "2019", "Фоліо", "—", "—"],
            ["Кобзар. Вибране", "Шевченко Т. Г.", "2008", "Дніпро", "0", "4"]])
    ax.text(0.4, 1.6, "[ ◄ 1  2  3  ► ]", fontsize=8)
    ax.text(0.4, 0.9, "Клік по рядку відкриває картку видання. Читач бачить лише кількість,\nбез даних інших читачів.",
            fontsize=7, color="#555", style="italic")
    return _save(fig, path)


def draw_wf_card(path):
    fig, ax = plt.subplots(figsize=(8.6, 6.8))
    W, H = 14, 11
    _wf_frame(ax, W, H, "Картка видання", "Адміністратор: О. Петренко ▾")
    ax.text(0.4, 9.3, "Картка видання № 1024", fontsize=11, fontweight="bold")
    _field(ax, 0.4, 8.0, 5.2, "Назва *", "Кобзар")
    _field(ax, 5.9, 8.0, 3.8, "Автор(и) *", "Шевченко Т. Г.")
    _field(ax, 10.0, 8.0, 3.6, "Тип *", "друковане ▾")
    _field(ax, 0.4, 6.6, 2.6, "УДК", "821.161.2")
    _field(ax, 3.3, 6.6, 2.6, "ББК", "84(4Укр)")
    _field(ax, 6.2, 6.6, 3.4, "ISBN", "978-966-03-1234-0")
    _field(ax, 9.9, 6.6, 1.7, "Рік", "2014")
    _field(ax, 11.9, 6.6, 1.7, "Сторінок", "720")
    _field(ax, 0.4, 5.2, 4.0, "Видавництво", "Каменяр ▾")
    _field(ax, 4.7, 5.2, 8.9, "Посилання на файл (для електронних видань)", "")
    ax.text(0.4, 4.4, "Примірники (всього: 3, наявно: 2)", fontsize=8.5, fontweight="bold")
    _table(ax, 0.4, 4.15, [2.2, 2.6, 2.0, 2.0, 2.4, 1.9],
           ["Інв. №", "Книгосховище", "Стелаж", "Полиця", "Статус", "Дія"],
           [["000145", "Основне", "12", "3", "на полиці", "[ред.]"],
            ["000146", "Основне", "12", "3", "видана", "[ред.]"],
            ["000147", "Читальна зала", "2", "1", "на полиці", "[ред.]"]])
    _btn(ax, 0.4, 0.4, 2.2, "Зберегти", dark=True)
    _btn(ax, 2.9, 0.4, 2.9, "Додати примірник")
    _btn(ax, 6.1, 0.4, 2.2, "Скасувати")
    _btn(ax, 11.0, 0.4, 2.6, "Архівувати")
    return _save(fig, path)


def draw_wf_loan(path):
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    W, H = 14, 10.4
    _wf_frame(ax, W, H, "Видача і повернення", "Адміністратор: О. Петренко ▾")
    ax.text(0.4, 8.7, "Видача / повернення книги", fontsize=11, fontweight="bold")
    # ліва: читач
    ax.add_patch(Rectangle((0.4, 4.6), 6.3, 3.6, fc="white", ec="#777", lw=1.1))
    ax.text(0.6, 7.9, "1. Читач", fontsize=9, fontweight="bold")
    _field(ax, 0.6, 6.7, 3.5, "№ читацького квитка", "ЧК-000231")
    _btn(ax, 4.3, 6.7, 2.2, "Знайти")
    ax.text(0.6, 6.15, "Ковальчук Д. О.; видано на руках: 2 з 5", fontsize=7.6)
    ax.text(0.6, 5.65, "Прострочень: немає", fontsize=7.6, color="#555")
    # права: примірник
    ax.add_patch(Rectangle((7.1, 4.6), 6.5, 3.6, fc="white", ec="#777", lw=1.1))
    ax.text(7.3, 7.9, "2. Примірник", fontsize=9, fontweight="bold")
    _field(ax, 7.3, 6.7, 3.5, "Інвентарний номер", "000145")
    _btn(ax, 11.0, 6.7, 2.4, "Знайти")
    ax.text(7.3, 6.15, "«Кобзар», Каменяр, 2014; статус: на полиці", fontsize=7.6)
    ax.text(7.3, 5.65, "Місце: Основне / стелаж 12 / полиця 3", fontsize=7.6, color="#555")
    _field(ax, 0.4, 3.3, 3.0, "Термін повернення", "02.03.2026")
    _btn(ax, 3.7, 3.3, 2.2, "Видати", dark=True)
    _btn(ax, 6.2, 3.3, 3.6, "Прийняти повернення")
    ax.text(0.4, 2.5, "Останні операції", fontsize=8.5, fontweight="bold")
    _table(ax, 0.4, 2.25, [3.0, 3.8, 3.4, 3.0],
           ["Дата", "Примірник", "Читач", "Операція"],
           [["09.02.2026", "000146", "ЧК-000118", "видача"],
            ["09.02.2026", "000102", "ЧК-000044", "повернення"]], rh=0.45)
    return _save(fig, path)


def draw_wf_reader(path):
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    W, H = 14, 10.4
    _wf_frame(ax, W, H, "Картка читача", "Адміністратор: О. Петренко ▾")
    ax.text(0.4, 8.7, "Картка читача ЧК-000231", fontsize=11, fontweight="bold")
    _field(ax, 0.4, 7.4, 5.0, "ПІБ *", "Ковальчук Дмитро Олексійович")
    _field(ax, 5.7, 7.4, 3.2, "Телефон", "+380 ...")
    _field(ax, 9.2, 7.4, 4.4, "Email", "reader@example.com")
    _field(ax, 0.4, 6.0, 3.0, "№ квитка *", "ЧК-000231")
    _field(ax, 3.7, 6.0, 3.0, "Дата реєстрації", "01.02.2026")
    _btn(ax, 7.0, 6.0, 2.2, "Зберегти", dark=True)
    _btn(ax, 9.5, 6.0, 2.2, "Скасувати")
    ax.text(0.4, 5.3, "Видані книги та історія", fontsize=8.5, fontweight="bold")
    _table(ax, 0.4, 5.0, [3.6, 2.2, 2.2, 2.2, 3.0],
           ["Видання (інв. №)", "Видано", "Строк", "Повернуто", "Дія"],
           [["Кобзар (000145)", "09.02", "02.03", "—", "[повернути]"],
            ["Intro to DB (000310)", "03.02", "03.03", "—", "[повернути]"],
            ["Алгоритми (000077)", "20.01", "20.02", "28.01", ""]])
    ax.text(0.4, 2.6, "Історія видач зберігається повністю: останній читач кожного примірника\nвизначається за найновішим записом видачі.",
            fontsize=7.2, color="#555", style="italic")
    return _save(fig, path)


if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).resolve().parent / "out"
    draw_er(out / "fig_er.png")
    draw_architecture(out / "fig_arch.png")
    draw_wf_search(out / "fig_wf_search.png")
    draw_wf_card(out / "fig_wf_card.png")
    draw_wf_loan(out / "fig_wf_loan.png")
    draw_wf_reader(out / "fig_wf_reader.png")
    print("ok")
