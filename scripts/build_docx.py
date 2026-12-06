"""Convierte docs/paper/Paper_IEEE_final.md en un .docx con formato IEEE (dos columnas).

Uso: python scripts/build_docx.py  →  docs/paper/Paper_IEEE_final.docx
Convenciones del .md: "# " sección, "## " subsección, "TABLA ..." título de tabla, tablas con "|",
"[FIGURA: ruta]" seguido de la línea "Fig. N. ..." como pie, listas "- " y "1. ".
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "paper" / "Paper_IEEE_final.md"
OUT = ROOT / "docs" / "paper" / "Paper_IEEE_final.docx"
FONT = "Times New Roman"
COL_W = Inches(3.45)
ROMAN = re.compile(r"^([IVX]+)\. (.*)")


def set_columns(section, n: int) -> None:
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        section._sectPr.append(cols)
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), "360")


def add_runs(par, text: str, size: float = 10, bold=False, italic=False) -> None:
    """Interpreta **negrita**, *cursiva* y `código` dentro de un texto."""
    for tok in re.split(r"(\*\*\*.+?\*\*\*|\*\*.+?\*\*|\*.+?\*|`.+?`)", text):
        if not tok:
            continue
        b, i, mono = bold, italic, False
        if tok.startswith("***"):
            tok, b, i = tok[3:-3], True, True
        elif tok.startswith("**"):
            tok, b = tok[2:-2], True
        elif tok.startswith("*") and len(tok) > 2:
            tok, i = tok[1:-1], True
        elif tok.startswith("`"):
            tok, mono = tok[1:-1], True
        run = par.add_run(tok)
        run.bold, run.italic = b, i
        run.font.size = Pt(size - 1 if mono else size)
        run.font.name = "Courier New" if mono else FONT


def para(doc, text="", size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False,
         before=0, after=2, indent=True):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = 1.0
    if indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        pf.first_line_indent = Inches(0.14)
    add_runs(p, text, size, bold, italic)
    return p


def heading(doc, text: str) -> None:
    m = ROMAN.match(text)
    label = f"{m.group(1)}. {m.group(2)}" if m else text
    p = para(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, indent=False)
    r = p.add_run(label.upper() if not m else f"{m.group(1)}. {m.group(2).upper()}")
    r.font.name, r.font.size, r.font.small_caps = FONT, Pt(10), True


def subheading(doc, text: str) -> None:
    p = para(doc, "", align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, indent=False)
    add_runs(p, text, 10, italic=True)


def table(doc, rows: list[list[str]], width) -> None:
    """Tabla de ancho fijo = ancho de columna; cada columna proporcional a su contenido."""
    ncols = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); tblPr.append(layout)
    def weight(c):
        cells = [r[c].strip().replace("*", "") for r in rows]
        longest_word = max(len(w) for x in cells for w in (x.split() or [""]))
        body = sorted(len(x) for x in cells[1:]) or [0]
        return max(5, longest_word, min(35, body[len(body) // 2]))
    weights = [weight(c) for c in range(ncols)]
    total = sum(weights)
    widths = [int(width * w / total) for w in weights]
    for c, w in enumerate(widths):
        t.columns[c].width = w
    for r, row in enumerate(rows):
        for c, cell_text in enumerate(row):
            cell = t.cell(r, c)
            cell.width = widths[c]
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if c else WD_ALIGN_PARAGRAPH.LEFT
            add_runs(cp, cell_text.strip(), size=6.5, bold=(r == 0))
            cp.paragraph_format.space_after = Pt(0)
            cp.paragraph_format.first_line_indent = Inches(0)
    para(doc, "", after=2, indent=False)


def figure(doc, path: Path, caption: str, width) -> None:
    p = para(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=2, indent=False)
    p.add_run().add_picture(str(path), width=width)
    cap = para(doc, "", size=8, align=WD_ALIGN_PARAGRAPH.LEFT, after=6, indent=False)
    m = re.match(r"(Fig\. \d+)\. (.*)", caption)
    if m:
        add_runs(cap, m.group(1) + ". ", 8)
        add_runs(cap, m.group(2), 8)
    else:
        add_runs(cap, caption, 8)


def main() -> None:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)  # A4
    sec.left_margin = sec.right_margin = Inches(0.7)
    sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1.0)

    # Encabezado (una columna): título, autores, afiliación, correos.
    para(doc, lines[0], size=22, align=WD_ALIGN_PARAGRAPH.CENTER, after=10, indent=False)
    i = 1
    while not lines[i].startswith("**Resumen"):
        if lines[i].strip():
            para(doc, lines[i], size=10, align=WD_ALIGN_PARAGRAPH.CENTER, after=2, indent=False)
        i += 1
    para(doc, "", after=6, indent=False)

    # Cuerpo a dos columnas.
    body = doc.add_section(WD_SECTION.CONTINUOUS)
    set_columns(body, 2)
    width = COL_W
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln:
            i += 1
            continue
        if ln.startswith("**Resumen"):
            p = para(doc, "", size=9, after=4, indent=False)
            add_runs(p, ln.strip("*"), 9, bold=True)
        elif ln.startswith("***Palabras"):
            p = para(doc, "", size=9, after=6, indent=False)
            add_runs(p, ln.strip("*"), 9, bold=True, italic=True)
        elif ln.startswith("# "):
            title = ln[2:]
            if title.startswith("APÉNDICE"):  # apéndice a una columna (capturas anchas)
                apx = doc.add_section(WD_SECTION.CONTINUOUS)
                set_columns(apx, 1)
                width = Inches(5.6)
            elif title.startswith("REFERENCIAS") and width != COL_W:
                refs = doc.add_section(WD_SECTION.CONTINUOUS)
                set_columns(refs, 2)
                width = COL_W
            heading(doc, title)
        elif ln.startswith("## "):
            subheading(doc, ln[3:])
        elif ln.startswith("TABLA "):
            p = para(doc, "", size=8, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=3, indent=False)
            num, _, rest = ln.partition(". ")
            r = p.add_run(num + "\n"); r.font.size, r.font.name = Pt(8), FONT
            r = p.add_run(rest); r.font.size, r.font.name, r.font.small_caps = Pt(8), FONT, True
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = lines[i].strip().strip("|").split("|")
                if not all(re.fullmatch(r"\s*-+\s*", c) for c in cells):
                    rows.append(cells)
                i += 1
            table(doc, rows, width)
            continue
        elif ln.startswith("[FIGURA:"):
            path = ROOT / ln[len("[FIGURA:"):-1].strip()
            j = i + 1
            while not lines[j].strip():
                j += 1
            figure(doc, path, lines[j].strip(), width)
            i = j + 1
            continue
        elif ln.startswith("- "):
            p = para(doc, "", after=1, indent=False)
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.first_line_indent = Inches(-0.12)
            add_runs(p, "• " + ln[2:])
        elif re.match(r"^\d+\. ", ln):
            p = para(doc, "", after=1, indent=False)
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.first_line_indent = Inches(-0.16)
            add_runs(p, ln)
        elif ln.startswith("\\*"):
            para(doc, ln[1:], size=7, align=WD_ALIGN_PARAGRAPH.LEFT, after=4, indent=False)
        elif re.match(r"^\[\d+\] ", ln):
            p = para(doc, "", size=8, align=WD_ALIGN_PARAGRAPH.LEFT, after=1, indent=False)
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.first_line_indent = Inches(-0.3)
            add_runs(p, ln, 8)
        else:
            para(doc, ln)
        i += 1
    doc.save(OUT)
    print("ok", OUT)


if __name__ == "__main__":
    main()
