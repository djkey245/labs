"""Спільні хелпери форматування .docx (Times New Roman 14, поля 2 см, інтервал 1.5, відступ 1 см, uk-UA)."""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
SIZE = 14
J = WD_ALIGN_PARAGRAPH.JUSTIFY
C = WD_ALIGN_PARAGRAPH.CENTER
L = WD_ALIGN_PARAGRAPH.LEFT


def _set_run_font(run, size=SIZE, bold=None, italic=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), FONT)
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rpr.append(lang)
    lang.set(qn("w:val"), "uk-UA")
    lang.set(qn("w:eastAsia"), "uk-UA")
    lang.set(qn("w:bidi"), "uk-UA")


def new_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(2))
    sec.footer_distance = Cm(1.0)
    sec.different_first_page_header_footer = True  # титул без номера
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(SIZE)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), FONT)
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "uk-UA")
    lang.set(qn("w:eastAsia"), "uk-UA")
    rpr.append(lang)
    pf = st.paragraph_format
    pf.space_before = pf.space_after = Pt(0)
    pf.line_spacing = 1.5
    _page_number_footer(sec)
    return doc


def _page_number_footer(sec):
    p = sec.footer.paragraphs[0]
    p.alignment = C
    r = p.add_run()
    _set_run_font(r)
    for t, txt in (("begin", None), (None, " PAGE "), ("end", None)):
        if t:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), t)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        r._r.append(el)


def para(doc, text="", align=J, indent=True, bold=False, italic=False, size=SIZE,
         space_after=0, space_before=0, keep_next=False, left=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1) if indent else Cm(0)
    if left is not None:
        pf.left_indent = Cm(left)
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.keep_with_next = keep_next
    pf.widow_control = True
    if text:
        add_runs(p, text, bold=bold, italic=italic, size=size)
    return p


def add_runs(p, text, bold=False, italic=False, size=SIZE):
    """Підтримує **жирний** фрагмент усередині тексту."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        _set_run_font(r, size=size, bold=bold or (i % 2 == 1), italic=italic)


def heading(doc, text, space_before=12):
    return para(doc, text, align=C, indent=False, bold=True, space_before=space_before,
                space_after=6, keep_next=True)


def subheading(doc, text, space_before=8):
    return para(doc, text, align=L, indent=False, bold=True, space_before=space_before,
                space_after=3, keep_next=True)


def question(doc, text):
    return para(doc, text, align=J, indent=True, bold=True, space_before=6, space_after=2,
                keep_next=True)


def item(doc, text, marker="•", left=1.0):
    """Елемент списку з висячим відступом (маркер/номер вручну)."""
    p = doc.add_paragraph()
    p.alignment = J
    pf = p.paragraph_format
    pf.left_indent = Cm(left + 0.75)
    pf.first_line_indent = Cm(-0.75)
    pf.space_after = Pt(0)
    pf.widow_control = True
    add_runs(p, f"{marker}\t{text}")
    pf.tab_stops.add_tab_stop(Cm(left + 0.75))
    return p


def page_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run()
    _set_run_font(r)
    r.add_break(WD_BREAK.PAGE)
    return p


def _no_split_row(row):
    trpr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    trpr.append(el)


def table(doc, header, rows, widths):
    t = doc.add_table(rows=0, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    allrows = [header] + rows
    for ri, data in enumerate(allrows):
        row = t.add_row()
        _no_split_row(row)
        for ci, txt in enumerate(data):
            cell = row.cells[ci]
            cell.width = Cm(widths[ci])
            p = cell.paragraphs[0]
            p.alignment = L
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.keep_with_next = ri < len(allrows) - 1
            add_runs(p, txt, bold=(ri == 0))
        if ri == 0:
            trpr = row._tr.get_or_add_trPr()
            h = OxmlElement("w:tblHeader")
            trpr.append(h)
    # відступ після таблиці
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    return t


def title_page(doc, lines_top, work_title_lines, lines_bottom):
    """lines_top: список рядків угорі (по центру); work_title_lines — рядки (текст, size, bold)."""
    for t in lines_top:
        para(doc, t, align=C, indent=False, bold=False)
    for _ in range(6):
        para(doc, "", align=C, indent=False)
    for text, size, bold in work_title_lines:
        para(doc, text, align=C, indent=False, bold=bold, size=size, space_after=6)
    for _ in range(6):
        para(doc, "", align=C, indent=False)
    for t in lines_bottom:
        para(doc, t, align=L, indent=False, left=8.5, space_after=6)
    for _ in range(4):
        para(doc, "", align=C, indent=False)
    para(doc, "Рівне – 2026", align=C, indent=False)
    page_break(doc)


CODE_FONT = "Consolas"
CODE_SIZE = 10


def code_block(doc, text, size=CODE_SIZE):
    """Лістинг коду / консольного виводу: моноширинний шрифт, одинарний інтервал, без відступу."""
    for line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        p.alignment = L
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_before = pf.space_after = Pt(0)
        r = p.add_run(line if line else " ")
        r.font.name = CODE_FONT
        r.font.size = Pt(size)
        rpr = r._r.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(a), CODE_FONT)


def picture(doc, path, caption=None, width_cm=16):
    """Рисунок по центру з підписом «Рисунок N – ...» під ним."""
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    if caption:
        para(doc, caption, align=C, indent=False)
