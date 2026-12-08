"""Збірка звіту ЛР2 -> ../submission/ЛР2_Ковальчук_ПІ-23.docx
Запуск: ../../.venv/bin/python build_report.py (з теки src). Усі стани й числа беруться з submission/output/*."""
import collections
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path.insert(0, str(LAB.parent / "_tools"))
sys.path.insert(0, str(HERE))
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.shared import Cm, Pt  # noqa: E402
from docfmt import (L, _no_split_row, add_runs, code_block, heading, item, new_document,  # noqa: E402
                    page_break, para, question, subheading, table, title_page)
import resolve  # noqa: E402

OUTD = LAB / "submission" / "output"
CASES, COV, REQS = resolve.build()
SUITES = resolve.SUITES
COURSE = Path.home() / "Projects" / "adaptive-learning"

# ---------- git status курсової до/після ----------
def decode_git(txt):
    def f(m):
        return bytes(int(x, 8) for x in re.findall(r"\\(\d{3})", m.group(0))).decode("utf-8")
    return re.sub(r"(?:\\\d{3})+", f, txt)


before = (OUTD / "git_status_before.txt").read_text(encoding="utf-8")
after = subprocess.run(["git", "-C", str(COURSE), "status", "--short"], capture_output=True, text=True).stdout
(OUTD / "git_status_after.txt").write_text(after, encoding="utf-8")
GIT_SAME = before == after
assert GIT_SAME, "git status курсової змінився!"

# ---------- числа прогонів ----------
cnt = {k: collections.Counter(v.values()) for k, v in SUITES.items()}
py_total, api_total, web_total = (sum(cnt[k].values()) for k in ("py", "api", "web"))
web_files = len({k[0] for k in SUITES["web"]})
api_files = len({k[0] for k in SUITES["api"]})
py_files_run = len({k[0] for k, v in SUITES["py"].items() if v == "PASSED"})
py_files_err = len({k[0] for k, v in SUITES["py"].items() if v == "ERROR"})
py_files_all = len({k[0] for k in SUITES["py"]})
py_err_files_only = len({k[0] for k, v in SUITES["py"].items() if v == "ERROR"} - {k[0] for k, v in SUITES["py"].items() if v == "PASSED"})
pyout = (OUTD / "knowledge_pytest.txt").read_text(encoding="utf-8")
PY_SUMMARY = [l for l in pyout.splitlines() if " passed" in l and " error" in l][-1].strip("= ")
PY_ERR_CONN = sum(1 for l in pyout.splitlines() if l.startswith("E ") and "OperationalError" in l and "connection failed" in l)
webout = (OUTD / "web_vitest.txt").read_text(encoding="utf-8")
WEB_FILES_LINE = re.search(r"Test Files .*", webout).group(0).strip()
WEB_TESTS_LINE = re.search(r"^\s*Tests .*", webout, re.M).group(0).strip()
pest_xml = (OUTD / "api_pest_junit.xml").read_text(encoding="utf-8")
PEST_LINE = re.search(r'<testsuite name="[^"]*phpunit.xml" tests="(\d+)" assertions="(\d+)" errors="(\d+)" failures="(\d+)" skipped="(\d+)"', pest_xml).groups()

st = collections.Counter(c["state"] for c in CASES)
N = len(CASES)
na = st["N/A"]
planned_exec = N - na
executed = st["Passed"] + st["Failed"]
pct_exec = executed / planned_exec * 100
pct_pass = st["Passed"] / executed * 100 if executed else 0
kinds = collections.Counter(c["kind"] for c in CASES)
req_status = {r[0]: r[6] for r in REQS}
impl_reqs = [r[0] for r in REQS if r[6] == "реалізовано"]
req_cov_pass = [r for r in impl_reqs if any(c["state"] == "Passed" for c in COV[r])]
req_norun = [r for r in impl_reqs if not any(c["state"] == "Passed" for c in COV[r])]
n_pos = sum(1 for c in CASES if c["kind"] == "+")
n_neg = sum(1 for c in CASES if c["kind"] == "-")
reqs_with_both = [r for r in impl_reqs if {"+", "-"} <= {c["kind"] for c in COV[r]}]
# перевірка по-тестового покриття
used_tests = collections.defaultdict(set)
for c in CASES:
    for s, f, n, _ in c["tests"]:
        used_tests[s].add((f, n))
for s in used_tests:
    pass

# ---------- документ ----------
doc = new_document()
title_page(
    doc,
    ["Міжнародний економіко-гуманітарний університет", "імені академіка Степана Дем'янчука"],
    [("Лабораторна робота № 2", 16, True),
     ("з дисципліни «Якість та тестування програмного забезпечення»", 14, False),
     ("Тема: «Розробка та оформлення тестових випадків»", 14, False)],
    ["Виконав: студент групи ПІ-23", "Ковальчук Дмитро Олексійович", "Перевірив: к.т.н., доц. Шпортько О. В."],
)

TS = 11  # розмір шрифту в таблицях тест-кейсів


def cell_text(cell, text, bold=False, size=TS, align=L):
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = pf.space_after = Pt(1)
    add_runs(p, text, bold=bold, size=size)
    return p


def cell_more(cell, text, size=TS, bold=False):
    p = cell.add_paragraph()
    p.alignment = L
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = pf.space_after = Pt(1)
    add_runs(p, text, size=size, bold=bold)
    return p


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", "clear")
    shd.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fill", color)
    tcPr.append(shd)


def keep(cell):
    for p in cell.paragraphs:
        p.paragraph_format.keep_with_next = True


SUITE_SHORT = {"api": "Pest", "py": "pytest", "web": "Vitest"}


def short_test(t):
    s, f, n, stt = t
    fn = f.replace("tests/", "").replace("src/", "")
    n = n.replace("it ", "", 1) if s == "api" else n
    if len(n) > 78:
        n = n[:76] + "…"
    return f"[{SUITE_SHORT[s]}] {fn} :: {n} — {resolve.STATUS_UA[stt]}"


def tc_table(c):
    W = (8.5, 8.5)
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    def row():
        r = t.add_row()
        _no_split_row(r)
        for i, cc in enumerate(r.cells):
            cc.width = Cm(W[i])
        return r

    r = row()
    m = r.cells[0].merge(r.cells[1])
    cell_text(m, f"{c['id']} :: {c['name']}", bold=True)
    shade(m, "D9D9D9")
    keep(m)
    r = row()
    m = r.cells[0].merge(r.cells[1])
    cell_text(m, "**Summary:** " + c["summary"])
    keep(m)
    pri = "; ".join(c["reqs"])
    kind = {"+": "позитивний", "-": "негативний", "NA": "запланована вимога", "?": "позитивний"}[c["kind"]]
    r = row()
    m = r.cells[0].merge(r.cells[1])
    cell_text(m, f"**Вимоги:** {pri}. **Вид:** {kind}.")
    keep(m)
    r = row()
    cell_text(r.cells[0], "Steps (Кроки/дії)", bold=True)
    cell_text(r.cells[1], "Expected Results (Очікувані результати)", bold=True)
    shade(r.cells[0], "F2F2F2")
    shade(r.cells[1], "F2F2F2")
    keep(r.cells[0])
    keep(r.cells[1])
    for i, (s, e) in enumerate(c["steps"], 1):
        r = row()
        cell_text(r.cells[0], f"{i}. {s}")
        cell_text(r.cells[1], f"{i}. {e}")
        keep(r.cells[0])
        keep(r.cells[1])
    r = row()
    m = r.cells[0].merge(r.cells[1])
    cell_text(m, f"**Стан (резолюція): {c['state']}**")
    if c["tests"]:
        cell_more(m, "Виконано автотестами курсової:", size=9, bold=True)
        for tt in c["tests"]:
            cell_more(m, "• " + short_test(tt), size=9)
    elif c["state"] == "N/A":
        cell_more(m, "Вимога запланована, функціональності в курсовій немає — тест недоступний.", size=9)
    else:
        cell_more(m, "Відповідного автотесту немає, ручний прогін не проводився.", size=9)
    if c["extras"]:
        names = collections.Counter(resolve.STATUS_UA[e[3]] for e in c["extras"])
        cell_more(m, "Додатково (не впливає на стан): " + "; ".join(f"{k} — {v}" for k, v in names.items())
                  + " (" + ", ".join(sorted({e[1].replace('tests/', '') for e in c["extras"]})) + ").", size=9)
    if c.get("note"):
        cell_more(m, "Примітка: " + c["note"], size=9)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = 1.0


# ======================= Мета =======================
heading(doc, "Мета роботи", space_before=0)
para(doc, "Освоїти основні принципи проєктування та оформлення тестових випадків: скласти тестові випадки (test cases) за "
          "шаблоном методички для програмної реалізації та за вимогами, виконати їх і проставити стани за результатами "
          "реального прогону.")

heading(doc, "Хід роботи")
subheading(doc, "1. Об'єкт тестування і вимоги")
para(doc, "Об'єктом тестування (завдання 1 методички — програмна реалізація) є вебзастосунок «Adaptive Learning» — "
          "курсова робота студента: Vue 3 SPA (apps/web), Laravel API (apps/api) та Python-сервіс знань "
          "(services/knowledge). Основою для тестових випадків слугують вимоги ЛР1 (SRS): 36 вимог REQ-01…REQ-36, з "
          f"яких реалізовано {len(impl_reqs)}, заплановано 4 (REQ-25…REQ-28). Згідно з методичкою, тестові випадки "
          "складено за вимогами, а не за кодом: кожен тест-кейс описує кроки й очікувані результати, що випливають з "
          "формулювання вимоги. Код курсової використано лише для зіставлення тест-кейсів з її власними автотестами та "
          "для запуску цих автотестів.")
para(doc, "Репозиторій курсової використовувався строго «лише для читання»: нічого не змінювалось і не створювалось "
          "у ньому; кеші вимкнено або перенаправлено; змінні середовища передавались із командного рядка, файл .env не "
          "створювався й не змінювався. Підтвердження — розділ 7 (git status до й після прогонів).")

subheading(doc, "2. Шаблон тестового випадку та правила проставлення стану")
para(doc, "Кожен тест-кейс оформлено за шаблоном методички: заголовок «ID № :: TestCase name», поле Summary, "
          "таблиця «Steps (Кроки/дії) — Expected Results (Очікувані результати)» з однаковою нумерацією кроків і "
          "результатів. Додатково вказано вимоги, які кейс перевіряє, вид кейса (позитивний/негативний) і поле стану. "
          "Стани за методичкою наведено в таблиці 1.")
para(doc, "Таблиця 1 – Стани тестових випадків", align=L, indent=False, keep_next=True)
table(doc, ["Стан", "Значення", "Коли ставиться в цій роботі"],
      [["No run", "не запускався", "відповідного автотесту немає або він не міг виконатись у середовищі (причину вказано)"],
       ["Passed", "пройшов", "усі автотести курсової, що відповідають кейсу, виконались і пройшли"],
       ["Failed", "не пройшов", "хоч один відповідний автотест упав (оформлюється звіт про помилку)"],
       ["N/A", "недоступний", "вимога запланована, функціональності ще немає"]],
      [2.2, 3.6, 11.2])
para(doc, "Стан не вигадується, а визначається автоматично скриптом збірки звіту за реальним виводом прогонів автотестів "
          "(файли у теці output): кожен тест-кейс має список основних автотестів; ім'я кожного автотесту "
          "перевіряється на наявність у виводі, а стан обчислюється за результатами. Автотести, що лише дотичні до кейса "
          "й не виконувались, наведено окремим рядком «Додатково» і на стан не впливають. Кроки кейса — це "
          "формулювання сценарію за вимогою; автотести можуть перевіряти його ширше або вужче, тому стан Passed "
          "означає, що перелічені автотести курсової пройшли, а не що проведено окреме ручне випробування. Ручне "
          "тестування інтерфейсу в цій роботі не проводилось.")

subheading(doc, "3. Прогін автотестів курсової")
para(doc, "У курсовій є три набори автотестів. Їх запущено без змін у репозиторії; виводи збережено у "
          "submission/output (таблиця 2).")
para(doc, "Таблиця 2 – Прогони автотестів курсової", align=L, indent=False, keep_next=True)
table(doc, ["Набір", "Команда (з теки набору)", "Результат", "Файл виводу"],
      [["apps/api (Pest/PHPUnit)",
        "DB_CONNECTION=sqlite DB_DATABASE=:memory: DB_SEARCH_PATH= APP_KEY=<фіктивний> vendor/bin/pest --log-junit /tmp/…",
        f"{PEST_LINE[0]} тестів, {PEST_LINE[1]} перевірок, помилок {PEST_LINE[2]}, збоїв {PEST_LINE[3]}, пропущено {PEST_LINE[4]}: усі пройшли",
        "api_pest.txt, api_pest_junit.xml"],
       ["apps/web (Vitest)", "npx vitest run --cache=false --reporter=verbose",
        f"{WEB_FILES_LINE}; {WEB_TESTS_LINE}", "web_vitest.txt"],
       ["services/knowledge (pytest)", "PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -v -rs",
        f"{cnt['py']['PASSED']} пройшли, {cnt['py']['ERROR']} помилок налаштування (ERROR) з {py_total} обраних; 3 тести live-маркера не обирались",
        "knowledge_pytest.txt"]],
      [3.0, 5.6, 5.6, 2.8])
subheading(doc, "3.1. Службові рядки виводу")
code_block(doc, "apps/web:  " + WEB_FILES_LINE + "\n           " + WEB_TESTS_LINE + "\n"
           f"apps/api:  <testsuite tests=\"{PEST_LINE[0]}\" assertions=\"{PEST_LINE[1]}\" errors=\"{PEST_LINE[2]}\" "
           f"failures=\"{PEST_LINE[3]}\" skipped=\"{PEST_LINE[4]}\">\n"
           f"knowledge: {PY_SUMMARY}")
subheading(doc, "3.2. Обмеження прогонів (зафіксовано чесно, без обхідних шляхів)")
item(doc, f"**pytest, {cnt['py']['ERROR']} помилок із {py_total}.** Усі вони — помилки налаштування (ERROR) через відсутність "
          "PostgreSQL на 127.0.0.1:5433: у виводі psycopg.OperationalError «connection failed … Connection refused». "
          "Тести, що потребують БД (кроки конвеєра, воркер, журнал викликів моделі, API Python-сервісу), не виконувались. "
          "Це не збої коду курсової: перевірку не було здійснено. Піднімати Docker-БД чи змінювати середовище не "
          "дозволялося умовою, тому такі автотести вважаються «не виконано», а пов'язані кейси — «No run».", marker="1)")
item(doc, "**Pest замість PostgreSQL використовує SQLite у пам'яті.** У phpunit.xml задано pgsql (схема app), але змінні "
          "середовища процесу мають пріоритет, тому підставлено sqlite::memory:. Тести проходять, але перевіряють "
          "поведінку на SQLite, а не на PostgreSQL; відмінності діалектів цим прогоном не перевірено.", marker="2)")
item(doc, "**Ключ застосунку.** У каталозі apps/api немає файлу .env (лише .env.example), тому без APP_KEY перший прогін "
          "дав 1 помилку «No application encryption key has been specified» (змінні середовища). Далі APP_KEY передано змінною "
          "процесу (фіктивне значення з нулів); файл .env не створювався. Також усі 187 тестів супроводжуються "
          "попередженням PHP про відсутній .env (phpdotenv); у JUnit-звіті це не помилка (помилок 0, збоїв 0). "
          "Тому як джерело станів використано JUnit-звіт (api_pest_junit.xml), а не текстовий вивід у консолі.", marker="3)")
item(doc, "**Vitest** виконано повністю (32 файли). Тестів, що перевіряють адаптивність (REQ-29) чи Docker-розгортання "
          "(REQ-35), у курсовій немає.", marker="4)")
item(doc, "**Живі виклики моделі** (tests/llm/test_gemini_live.py, маркер live) за конфігурацією курсової не обираються: "
          "потрібен ключ GEMINI_API_KEY і мережа; їх не запускали.", marker="5)")

# ======================= Тест-кейси =======================
subheading(doc, "4. Тестові випадки")
para(doc, f"Розроблено {N} тестових випадків ({n_pos + kinds['?']} позитивних, {n_neg} негативних, {kinds['NA']} для "
          f"запланованих вимог). Кейси згруповано за основною вимогою; "
          "деякі кейси перевіряють і суміжну вимогу (рядок «Вимоги» в кожному кейсі).")
cur = None
for c in CASES:
    key = c["reqs"][0]
    if key != cur:
        cur = key
        rr = next(r for r in REQS if r[0] == key)
        subheading(doc, f"{key}. {rr[1]}", space_before=6)
    tc_table(c)

# ======================= Матриця =======================
subheading(doc, "5. Матриця трасування вимог до тестових випадків")
para(doc, "Таблиця 3 містить для кожної вимоги ЛР1 перелік тестових випадків та їхні стани. Покриття перевірено кодом: "
          "скрипт збірки завершується помилкою, якщо будь-яка реалізована вимога не має тест-кейса, а запланована — "
          "не має кейса зі станом N/A; також перевіряється, що в кейсах немає неіснуючих ідентифікаторів вимог.")
para(doc, "Таблиця 3 – Матриця трасування REQ × TC", align=L, indent=False, keep_next=True)


def short_states(lst):
    cc = collections.Counter(c["state"] for c in lst)
    return ", ".join(f"{k} ×{v}" if v > 1 else k for k, v in cc.items())


rows = []
for r in REQS:
    lst = COV[r[0]]
    ids = ", ".join(c["id"] for c in lst)
    rows.append([r[0], r[1], "реал." if r[6] == "реалізовано" else "запл.", ids, short_states(lst)])
table(doc, ["Вимога", "Назва", "Статус", "Тест-кейси", "Стани"], rows, [1.9, 5.2, 1.4, 5.1, 3.4])
para(doc, f"Усі {len(impl_reqs)} реалізованих вимог мають щонайменше один тест-кейс; для {len(reqs_with_both)} з них є і позитивний, "
          "і негативний кейс; решта (" + ", ".join(r for r in impl_reqs if r not in reqs_with_both) + ") має лише один (позитивний або негативний) кейс. "
          "Чотири заплановані вимоги REQ-25…REQ-28 мають по одному кейсу зі станом N/A.")

# ======================= Метрики =======================
subheading(doc, "6. Метрики виконання")
para(doc, "Таблиця 4 – Розподіл тестових випадків за станами", align=L, indent=False, keep_next=True)
table(doc, ["Стан", "Кількість", "Частка від усіх"],
      [[s, str(st[s]), f"{st[s] / N * 100:.1f} %"] for s in ("Passed", "Failed", "No run", "N/A")] +
      [["Усього", str(N), "100 %"]], [4, 4, 5])
para(doc, "Таблиця 5 – Похідні метрики", align=L, indent=False, keep_next=True)
table(doc, ["Метрика", "Значення"],
      [["Заплановано до виконання (усі, крім N/A)", str(planned_exec)],
       ["Виконано (Passed + Failed)", str(executed)],
       ["Відсоток виконання", f"{executed}/{planned_exec} = {pct_exec:.1f} %"],
       ["Успішних серед виконаних", f"{st['Passed']}/{executed} = {pct_pass:.1f} %"],
       ["Провалених (Failed)", str(st["Failed"])],
       ["Не виконано (No run)", f"{st['No run']} ({', '.join(c['id'] for c in CASES if c['state'] == 'No run')})"],
       ["Позитивних / негативних кейсів", f"{n_pos + kinds['?']} / {n_neg}"],
       ["Реалізованих вимог із кейсом Passed", f"{len(req_cov_pass)} з {len(impl_reqs)}"],
       ["Реалізовані вимоги без жодного Passed", ", ".join(req_norun) or "—"],
       ["Запланованих вимог (N/A)", "4 (REQ-25…REQ-28)"]],
      [8.5, 8.5])
para(doc, "Кейси «No run» пояснюються так: TC для REQ-10, REQ-30, REQ-32 — відповідні автотести потребують PostgreSQL, "
          "якої в середовищі немає (розділ 3.2); TC для REQ-29 і REQ-35 — автотестів немає, а ручний прогін не проводився. "
          "Звітів про помилки не оформлено, оскільки кейсів зі станом Failed немає.")
para(doc, "Таблиця 6 – Використання автотестів курсової (унікальні автотести, що виконують хоч один тест-кейс)", align=L,
     indent=False, keep_next=True)
rows = []
for s, nm in (("api", "Pest (apps/api)"), ("web", "Vitest (apps/web)"), ("py", "pytest (services/knowledge)")):
    tot = len(SUITES[s])
    used = len(used_tests[s])
    ran = sum(1 for k, v in SUITES[s].items() if v == "PASSED")
    rows.append([nm, str(tot), str(ran), str(used)])
table(doc, ["Набір", "Усього автотестів", "Пройшло", "Зіставлено з кейсами"], rows, [6, 3.5, 3.2, 4.3])

# ======================= Незмінність репозиторію =======================
subheading(doc, "7. Незмінність репозиторію курсової")
para(doc, "Перед першим прогоном і після останнього виконано git status --short у ~/Projects/adaptive-learning. "
          "Виводи збігаються побайтово (git_status_before.txt, git_status_after.txt):")
code_block(doc, "до:\n" + (decode_git(before) or "(порожньо)") + "після:\n" + (decode_git(after) or "(порожньо)"))
para(doc, "Наведені два елементи (coursework/build/….docx та research/datasets/think-python-2e/) були невідстежуваними "
          "ще до початку роботи і не пов'язані з цією лабораторною: файлів у курсовій не створено й не змінено.")

# ======================= Відповіді =======================
heading(doc, "Відповіді на контрольні запитання")
QA = [
    ("1. Що таке тестовий випадок?",
     "Тестовий випадок (тест-кейс) — це набір умов і/або змінних, за допомогою яких тестувальник визначає, наскільки "
     "тестований застосунок задовольняє вимоги. Він містить відомі вхідні дані (предумови) і очікуваний результат "
     "(післяумови), що досягається після виконання. Кейс складають на основі вимог, логічних умов і досвіду, але не "
     "готового продукту. Для кожної вимоги потрібен щонайменше один кейс, а для дочірніх вимог — окремі. У цій "
    f"роботі, наприклад, {N} кейсів покривають 36 вимог ЛР1."),
    ("2. Яким вимогам повинен відповідати тестовий випадок?",
     "Тест-кейс має перевіряти вимоги, а не повторювати їх: він описує дії та результат, за яким можна зробити висновок "
     "про виконання вимоги. Він має бути однозначним: сформульованим так, щоб усі учасники розробки розуміли його "
     "однаково й не було двозначного тлумачення. Кроки мають бути конкретними й відтворюваними, з указаними "
     "вхідними даними, а очікуваний результат — спостережуваним і перевірюваним. Кейс повинен бути простежуваним до "
     "вимоги (трасування), а його стан — актуальним одразу після прогону. Бажано мати і позитивні, і негативні кейси."),
    ("3. Які стани може мати тестовий випадок?",
     "Методичка визначає чотири стани. No run — тест-кейс не запускався. Passed — пройшов, фактичний результат "
     "збігся з очікуваним. Failed — не пройшов: виявлено помилку; якщо підтверджено, що це справді дефект, "
     "оформлюється звіт про помилку. N/A — тест недоступний (наприклад, функціональності ще немає). У цій роботі "
    f"отримано: Passed — {st['Passed']}, No run — {st['No run']}, N/A — {st['N/A']}, Failed — {st['Failed']}."),
    ("4. Які є види тестових випадків?",
     "За метою розрізняють позитивні кейси (перевіряють правильну роботу за коректних даних і очікуваних сценаріїв) та "
     "негативні (перевіряють реакцію на некоректні дані, відмови, граничні умови й порушення правил). Методологія RUP "
     "радить мати щонайменше два кейси на вимогу — по одному кожного виду. За ступенем формалізації й виконанням "
     "кейси бувають ручні та автоматизовані; за рівнем — модульні, інтеграційні й системні (у роботі це відповідно "
     "тести Pest/pytest/Vitest, що виконують сценарій без участі тестувальника). За призначенням також виділяють "
     "функціональні й нефункціональні (продуктивність, безпека, зручність)."),
    ("5. Які атрибути повинен мати тестовий випадок?",
     "За шаблоном методички: ID і назва («ID № :: TestCase name»), Summary — короткий опис мети, послідовність "
     "кроків (Steps) і очікувані результати (Expected Results) для кожного кроку. До них належать також предумови "
     "(вхідні дані й стан системи) та післяумови. Практично додають посилання на вимогу, пріоритет, вид "
     "(позитивний/негативний), виконавця, дату й поточний стан (No run/Passed/Failed/N/A). У роботі кожен кейс "
     "містить ID, назву, Summary, вимоги, вид, кроки з результатами та стан з переліком автотестів, що його підтвердили."),
    ("6. Які Ви знаєте засоби обліку тестових випадків?",
     "Методичка називає системи TestLink, TestTrack, Mercury Quality Center (нині — OpenText ALM/Quality Center). "
     "Серед інших відомі TestRail, Zephyr для Jira, Xray, qTest, Azure Test Plans і Allure TestOps. Вони зберігають "
     "кейси, групують їх у набори та плани тестування, фіксують стани прогонів, зв'язують кейси з вимогами й "
     "помилками та формують метрики (відсоток виконання, кількість пройдених і провалених). У малих проєктах кейси "
     "інколи ведуть у таблицях або в самому коді автотестів; у цій роботі стани зібрано скриптом із результатів "
     "прогонів автотестів."),
]
for q, a in QA:
    question(doc, q)
    para(doc, a)

# ======================= Висновки =======================
heading(doc, "Висновки")
para(doc, f"У роботі розроблено й оформлено за шаблоном методички {N} тестових випадків для вебзастосунку «Adaptive "
          f"Learning» ({n_pos + kinds['?']} позитивних і {n_neg} негативних, {kinds['NA']} для запланованих вимог). "
          f"Кожну з {len(impl_reqs)} реалізованих вимог ЛР1 покрито щонайменше одним кейсом, що підтверджено "
          "матрицею трасування REQ × TC і перевіркою кодом.")
para(doc, f"Стани кейсів визначено лише за реальним прогоном автотестів курсової: Pest — {PEST_LINE[0]} з {PEST_LINE[0]} "
          f"пройшли (на SQLite, а не PostgreSQL), Vitest — {cnt['web']['PASSED']} з {web_total}, pytest — {cnt['py']['PASSED']} пройшли "
          f"і {cnt['py']['ERROR']} не виконано через відсутність PostgreSQL. Отримано: Passed — {st['Passed']}, "
          f"Failed — {st['Failed']}, No run — {st['No run']}, N/A — {st['N/A']}; виконано {pct_exec:.1f} % запланованих "
          f"кейсів, з них успішних {pct_pass:.1f} %. Дефектів не виявлено, тому звіти про помилки не складались; "
          "це стосується лише того, що охоплюють автотести, і не доводить відсутності помилок.")
para(doc, "Виявлено прогалини тестування курсової: немає автотестів адаптивності інтерфейсу (REQ-29) і розгортання "
          "Docker (REQ-35), а частина ключових перевірок (конвеєр, воркер, журнал викликів) вимагає запущеної БД і в "
          "цьому середовищі не виконувалась. Не перевіряються автотестами також межі 255 символів для назви проєкту та "
          "2000 символів для правки плану. Формулювання REQ-12 про перезапуск «заново» ширше за реалізацію (потрібне "
          "повторне завантаження файлу). Репозиторій курсової в ході роботи не змінювався (розділ 7).")

out = LAB / "submission" / "ЛР2_Ковальчук_ПІ-23.docx"
doc.save(out)
print("saved", out, "TC:", N, dict(st), f"exec {pct_exec:.1f}% pass {pct_pass:.1f}%")
