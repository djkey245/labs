import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "../../_tools"))
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from docfmt import new_document, title_page, add_runs, L, J, C
from docx.enum.table import WD_TABLE_ALIGNMENT

N = 3
THEME = "Протоколи мережних розподілених обчислень"
SUB = HERE.parent / "submission"
FS = 12
WIDTHS = [1, 5, 11]


def parse(path):
    rows = []
    for block in re.split(r"(?m)^## ", path.read_text(encoding="utf-8"))[1:]:
        head, _, body = block.partition("\n")
        m = re.match(r"(\d+)\.\s*(.*)", head.strip())
        rows.append((m.group(1), m.group(2).strip(), body.strip()))
    return rows


def fill(cell, text, align, bold):
    paras = [t for t in text.split("\n") if t.strip()]
    for i, t in enumerate(paras):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.alignment = align
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_before = pf.space_after = Pt(0 if i == len(paras) - 1 else 3)
        add_runs(p, t.strip(), bold=bold, size=FS)


rows = parse(HERE.parent / "answers.md")
doc = new_document()
title_page(
    doc,
    ["Міжнародний економіко-гуманітарний університет", "імені академіка Степана Дем'янчука"],
    [(f"Індивідуальна робота № {N}", 16, True),
     ("з дисципліни «Паралельні та розподілені обчислення»", 14, False),
     (f"Тема: «{THEME}»", 14, False)],
    ["Виконав: студент групи ПІ-23", "Ковальчук Дмитро Олексійович", "Перевірив: проф. Янчук П. С."],
)

t = doc.add_table(rows=0, cols=3)
t.style = "Table Grid"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
for ri, data in enumerate([("№", "Питання", "Відповідь")] + rows):
    row = t.add_row()
    if ri == 0:
        row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for ci, txt in enumerate(data):
        cell = row.cells[ci]
        cell.width = Cm(WIDTHS[ci])
        if ri == 0:
            fill(cell, txt, C, True)
        elif ci == 0:
            fill(cell, txt, C, False)
        elif ci == 1:
            fill(cell, txt, L, True)
        else:
            fill(cell, txt, J, False)

out = SUB / f"ІР{N}_Ковальчук_ПІ-23.docx"
doc.save(out)
print("saved", out)
