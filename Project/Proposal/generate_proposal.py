"""Generate the MusicMatch AI final project proposal as a Word document.

Usage (from this folder):
    python3 generate_proposal.py

Requirements: python-docx, lxml (installed with python-docx), matplotlib.

The script draws the system architecture diagram into ``figures/`` and writes
``MusicMatch_AI_Project_Proposal.docx`` next to this file. Edit the text in the
``build_*`` functions and run the script again to regenerate the document.

Inline markup understood by ``add_text``:
    **bold**        bold text
    *italic*        italic text
    $...$           inline equation (small LaTeX subset, converted to Word math)
    [@key]          IEEE citation; numbers are assigned in order of first use
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.section import WD_ORIENT  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402
from lxml import etree  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent
OUTPUT_DOCX = OUTPUT_DIR / "MusicMatch_AI_Project_Proposal.docx"
FIGURE_PATH = OUTPUT_DIR / "figures" / "system_architecture.png"

BODY_FONT = "Times New Roman"
MATH_FONT = "Cambria Math"
BODY_SIZE = Pt(12)
TABLE_SIZE = Pt(10)
TEXT_WIDTH_CM = 21.0 - 2 * 2.54  # A4 width minus left and right margins
HEADER_SHADE = "D9D9D9"

# ---------------------------------------------------------------------------
# References (IEEE style). Numbers are assigned in order of first citation.
# ---------------------------------------------------------------------------
REFERENCES = {
    "lastfm1k": 'Ò. Celma, "lastfm Music Recommendation Dataset (LASTFM-1K)," '
    "version 1.2, Zenodo, 2010, doi: 10.5281/zenodo.6090214. [Online]. "
    "Available: https://zenodo.org/records/6090214",
    "celma2010": "Ò. Celma, *Music Recommendation and Discovery: The Long Tail, "
    "Long Fail, and Long Play in the Digital Music Space*. Berlin, Germany: "
    "Springer, 2010.",
    "sarwar2001": 'B. Sarwar, G. Karypis, J. Konstan, and J. Riedl, "Item-based '
    'collaborative filtering recommendation algorithms," in *Proc. 10th Int. '
    "Conf. World Wide Web (WWW)*, Hong Kong, 2001, pp. 285–295.",
    "hu2008": 'Y. Hu, Y. Koren, and C. Volinsky, "Collaborative filtering for '
    'implicit feedback datasets," in *Proc. 8th IEEE Int. Conf. Data Mining '
    "(ICDM)*, Pisa, Italy, 2008, pp. 263–272.",
    "burke2002": 'R. Burke, "Hybrid recommender systems: Survey and experiments," '
    "*User Modeling and User-Adapted Interaction*, vol. 12, no. 4, "
    "pp. 331–370, 2002.",
    "hetrec2011": 'I. Cantador, P. Brusilovsky, and T. Kuflik, "Second workshop on '
    'information heterogeneity and fusion in recommender systems (HetRec 2011)," '
    "in *Proc. 5th ACM Conf. Recommender Systems (RecSys)*, Chicago, IL, USA, "
    "2011, pp. 387–388. Dataset: https://grouplens.org/datasets/hetrec-2011/",
    "msd2011": 'T. Bertin-Mahieux, D. P. W. Ellis, B. Whitman, and P. Lamere, "The '
    'Million Song Dataset," in *Proc. 12th Int. Society for Music Information '
    "Retrieval Conf. (ISMIR)*, Miami, FL, USA, 2011, pp. 591–596. Dataset: "
    "http://millionsongdataset.com/",
    "fma2017": 'M. Defferrard, K. Benzi, P. Vandergheynst, and X. Bresson, "FMA: A '
    'dataset for music analysis," in *Proc. 18th Int. Society for Music '
    "Information Retrieval Conf. (ISMIR)*, Suzhou, China, 2017, pp. 316–323. "
    "Dataset: https://github.com/mdeff/fma",
    "koren2009": 'Y. Koren, R. Bell, and C. Volinsky, "Matrix factorization '
    'techniques for recommender systems," *Computer*, vol. 42, no. 8, '
    "pp. 30–37, Aug. 2009.",
    "implicit": 'B. Frederickson, "Implicit: Fast Python collaborative filtering '
    'for implicit feedback datasets," GitHub repository. [Online]. Available: '
    "https://github.com/benfred/implicit (accessed Nov. 26, 2026).",
    "kula2015": 'M. Kula, "Metadata embeddings for user and item cold-start '
    'recommendations," in *Proc. 2nd Workshop New Trends in Content-Based '
    "Recommender Systems (CBRecSys), CEUR Workshop Proc.*, vol. 1448, 2015, "
    "pp. 14–21. Library: https://github.com/lyst/lightfm",
    "jarvelin2002": 'K. Järvelin and J. Kekäläinen, "Cumulated gain-based '
    'evaluation of IR techniques," *ACM Trans. Inf. Syst.*, vol. 20, no. 4, '
    "pp. 422–446, 2002.",
    "ziegler2005": 'C.-N. Ziegler, S. M. McNee, J. A. Konstan, and G. Lausen, '
    '"Improving recommendation lists through topic diversification," in *Proc. '
    "14th Int. Conf. World Wide Web (WWW)*, Chiba, Japan, 2005, pp. 22–32.",
    "react": 'Meta Open Source, "React documentation." [Online]. Available: '
    "https://react.dev/ (accessed Nov. 26, 2026).",
    "vite": '"Vite documentation." [Online]. Available: https://vite.dev/ '
    "(accessed Nov. 26, 2026).",
    "fastapi": 'S. Ramírez, "FastAPI documentation." [Online]. Available: '
    "https://fastapi.tiangolo.com/ (accessed Nov. 26, 2026).",
    "postgres": 'The PostgreSQL Global Development Group, "PostgreSQL '
    'documentation." [Online]. Available: https://www.postgresql.org/docs/ '
    "(accessed Nov. 26, 2026).",
    "compose": 'Docker Inc., "Docker Compose documentation." [Online]. '
    "Available: https://docs.docker.com/compose/ (accessed Nov. 26, 2026).",
    "sklearn": 'F. Pedregosa *et al.*, "Scikit-learn: Machine learning in Python," '
    "*J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.",
    "progit": "S. Chacon and B. Straub, *Pro Git*, 2nd ed. New York, NY, USA: "
    "Apress, 2014. [Online]. Available: https://git-scm.com/book",
    "boswell2011": "D. Boswell and T. Foucher, *The Art of Readable Code*. "
    "Sebastopol, CA, USA: O'Reilly Media, 2011.",
    "schein2002": 'A. I. Schein, A. Popescul, L. H. Ungar, and D. M. Pennock, '
    '"Methods and metrics for cold-start recommendations," in *Proc. 25th Annu. '
    "Int. ACM SIGIR Conf. Research and Development in Information Retrieval*, "
    "Tampere, Finland, 2002, pp. 253–260.",
    "abdollahpouri2017": 'H. Abdollahpouri, R. Burke, and B. Mobasher, '
    '"Controlling popularity bias in learning-to-rank recommendation," in '
    "*Proc. 11th ACM Conf. Recommender Systems (RecSys)*, Como, Italy, 2017, "
    "pp. 42–46.",
}
citation_order: list[str] = []


def cite_numbers(match: re.Match) -> str:
    keys = [k.strip().lstrip("@") for k in match.group(1).split(",")]
    numbers = []
    for key in keys:
        if key not in REFERENCES:
            raise KeyError(f"Unknown reference key: {key}")
        if key not in citation_order:
            citation_order.append(key)
        numbers.append(citation_order.index(key) + 1)
    return ", ".join(f"[{n}]" for n in numbers)


# ---------------------------------------------------------------------------
# Minimal LaTeX-to-OMML converter (enough for the equations in this proposal)
# ---------------------------------------------------------------------------
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"

SYMBOLS = {
    r"\alpha": "α", r"\beta": "β", r"\lambda": "λ", r"\mu": "μ",
    r"\in": "∈", r"\cdot": "⋅", r"\times": "×", r"\cap": "∩", r"\cup": "∪",
    r"\le": "≤", r"\ge": "≥", r"\top": "⊤", r"\ll": "≪", r"\neq": "≠",
    r"\lVert": "‖", r"\rVert": "‖", r"\ldots": "…", r"\mid": "|",
    r"\,": " ", r"\;": " ", r"\quad": " ", r"\qquad": "  ",
}
FUNCTIONS = {r"\min": "min", r"\max": "max", r"\log": "log"}
BLACKBOARD = {"R": "ℝ", "N": "ℕ"}


def m_el(tag: str, *children, **attrs):
    element = etree.Element(f"{{{M_NS}}}{tag}")
    for key, value in attrs.items():
        element.set(f"{{{M_NS}}}{key}", value)
    for child in children:
        if isinstance(child, list):
            element.extend(child)
        elif child is not None:
            element.append(child)
    return element


class LatexToOmml:
    """Recursive-descent parser for a small, predictable subset of LaTeX."""

    TOKEN = re.compile(r"\\[a-zA-Z]+|\\[,;!]|\\\\|[{}_^]|\s+|.")

    def __init__(self, latex: str, size_half_points: int | None = None):
        self.tokens = [t for t in self.TOKEN.findall(latex) if not t.isspace()]
        self.pos = 0
        self.size = size_half_points

    def run(self, text: str, style: str | None = None):
        r = m_el("r")
        if style:
            r_pr = m_el("rPr")
            r_pr.append(m_el("sty", val=style))
            r.append(r_pr)
        w_rpr = etree.SubElement(r, f"{{{W_NS}}}rPr")
        fonts = etree.SubElement(w_rpr, f"{{{W_NS}}}rFonts")
        fonts.set(f"{{{W_NS}}}ascii", MATH_FONT)
        fonts.set(f"{{{W_NS}}}hAnsi", MATH_FONT)
        if self.size:
            sz = etree.SubElement(w_rpr, f"{{{W_NS}}}sz")
            sz.set(f"{{{W_NS}}}val", str(self.size))
        t = m_el("t")
        t.text = text
        t.set(f"{{{XML_NS}}}space", "preserve")
        r.append(t)
        return r

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        token = self.peek()
        self.pos += 1
        return token

    def raw_group(self) -> str:
        """Return the literal text of the next {...} group."""
        assert self.take() == "{"
        depth, text = 1, ""
        while True:
            token = self.take()
            if token == "{":
                depth += 1
            elif token == "}":
                depth -= 1
                if depth == 0:
                    return text
            text += token

    def parse_sequence(self, stop=None) -> list:
        items = []
        while self.peek() is not None and self.peek() not in (stop or ()):
            items.extend(self.parse_with_scripts())
        return items

    def parse_group_or_atom(self) -> list:
        if self.peek() == "{":
            self.take()
            items = self.parse_sequence(stop=("}",))
            self.take()
            return items
        return self.parse_with_scripts(allow_scripts=False)

    def parse_scripts(self):
        sub = sup = None
        while self.peek() in ("_", "^"):
            marker = self.take()
            content = self.parse_group_or_atom()
            if marker == "_":
                sub = content
            else:
                sup = content
        return sub, sup

    def attach(self, base: list, sub, sup) -> list:
        if sub is None and sup is None:
            return base
        e = m_el("e", base)
        if sub is not None and sup is not None:
            return [m_el("sSubSup", e, m_el("sub", sub), m_el("sup", sup))]
        if sub is not None:
            return [m_el("sSub", e, m_el("sub", sub))]
        return [m_el("sSup", e, m_el("sup", sup))]

    def parse_with_scripts(self, allow_scripts=True) -> list:
        token = self.take()
        if token == r"\sum":
            sub, sup = self.parse_scripts()
            body = self.parse_group_or_atom()
            props = m_el("naryPr", m_el("chr", val="∑"), m_el("limLoc", val="undOvr"))
            if sub is None:
                props.append(m_el("subHide", val="1"))
            if sup is None:
                props.append(m_el("supHide", val="1"))
            return [m_el("nary", props, m_el("sub", sub or []),
                         m_el("sup", sup or []), m_el("e", body))]
        if token in (r"\min", r"\max") and self.peek() == "_":
            self.take()
            limit = self.parse_group_or_atom()
            return [m_el("limLow", m_el("e", self.run(FUNCTIONS[token], "p")),
                         m_el("lim", limit))]
        base = self.parse_atom(token)
        if not allow_scripts:
            return base
        sub, sup = self.parse_scripts()
        return self.attach(base, sub, sup)

    def parse_atom(self, token) -> list:
        if token == "{":
            items = self.parse_sequence(stop=("}",))
            self.take()
            return items
        if token == r"\frac":
            num = self.parse_group_or_atom()
            den = self.parse_group_or_atom()
            return [m_el("f", m_el("num", num), m_el("den", den))]
        if token in (r"\hat", r"\tilde"):
            accent = "̂" if token == r"\hat" else "̃"
            body = self.parse_group_or_atom()
            return [m_el("acc", m_el("accPr", m_el("chr", val=accent)), m_el("e", body))]
        if token == r"\mathbf":
            return [self.run(self.raw_group(), "b")]
        if token in (r"\mathrm", r"\operatorname", r"\text"):
            return [self.run(self.raw_group(), "p")]
        if token == r"\mathbb":
            text = self.raw_group()
            return [self.run("".join(BLACKBOARD.get(c, c) for c in text), "p")]
        if token == r"\left":
            open_chr = self.take()
            inner = self.parse_sequence(stop=(r"\right",))
            self.take()
            close_chr = self.take()
            props = m_el("dPr", m_el("begChr", val=open_chr), m_el("endChr", val=close_chr))
            return [m_el("d", props, m_el("e", inner))]
        if token == r"\cases":
            rows = [self.parse_group_or_atom(), self.parse_group_or_atom()]
            arr = m_el("eqArr", *[m_el("e", row) for row in rows])
            props = m_el("dPr", m_el("begChr", val="{"), m_el("endChr", val=""))
            return [m_el("d", props, m_el("e", arr))]
        if token in FUNCTIONS:
            return [self.run(FUNCTIONS[token], "p")]
        if token in SYMBOLS:
            return [self.run(SYMBOLS[token], "p")]
        if token.startswith("\\"):
            raise ValueError(f"Unsupported LaTeX command: {token}")
        if token.isalpha():
            return [self.run(token)]
        return [self.run("−" if token == "-" else token, "p")]

    def omath(self):
        return m_el("oMath", self.parse_sequence())


def latex_to_omath(latex: str, size_pt: float | None = None):
    size = int(size_pt * 2) if size_pt else None
    return LatexToOmml(latex, size).omath()


# ---------------------------------------------------------------------------
# Document helpers
# ---------------------------------------------------------------------------
INLINE = re.compile(r"(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*)")


def add_text(paragraph, text: str, size=None, bold=False, italic=False):
    """Append text with inline markup (bold, italic, math, citations)."""
    text = re.sub(r"\[(@[^\]]+)\]", cite_numbers, text)
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("$"):
            paragraph._p.append(
                latex_to_omath(part[1:-1], size.pt if size else None))
            continue
        run_bold, run_italic, content = bold, italic, part
        if part.startswith("**"):
            run_bold, content = True, part[2:-2]
        elif part.startswith("*") and len(part) > 2:
            run_italic, content = True, part[1:-1]
        run = paragraph.add_run(content)
        run.bold = run_bold or None
        run.italic = run_italic or None
        if size:
            run.font.size = size
    return paragraph


def para(doc, text="", style=None, align=None, size=None, bold=False,
         italic=False, space_after=None, space_before=None, keep_next=False):
    p = doc.add_paragraph(style=style)
    add_text(p, text, size=size, bold=bold, italic=italic)
    fmt = p.paragraph_format
    if align is not None:
        p.alignment = align
    if space_after is not None:
        fmt.space_after = Pt(space_after)
    if space_before is not None:
        fmt.space_before = Pt(space_before)
    if keep_next:
        fmt.keep_with_next = True
    return p


def bullets(doc, items):
    for item in items:
        p = para(doc, item, style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_after = Pt(6)


def numbered(doc, items):
    """Numbered list with a hanging indent (each list restarts at 1)."""
    for index, item in enumerate(items, start=1):
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.left_indent = Cm(0.75)
        fmt.first_line_indent = Cm(-0.75)
        fmt.tab_stops.add_tab_stop(Cm(0.75))
        fmt.space_after = Pt(2)
        add_text(p, f"{index}.\t{item}")
    fmt.space_after = Pt(6)


def equation(doc, *formulas: str):
    """Display one or more formulas, each centered on its own line."""
    for index, latex in enumerate(formulas):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt = p.paragraph_format
        fmt.space_before = Pt(2 if index == 0 else 0)
        fmt.space_after = Pt(6 if index == len(formulas) - 1 else 2)
        fmt.keep_with_next = index < len(formulas) - 1
        p._p.append(m_el("oMathPara", latex_to_omath(latex)))
    return p


def add_field(paragraph, instruction: str, cached: str, size=None):
    def make_run():
        run = paragraph.add_run()
        if size:
            run.font.size = size
        return run

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    make_run()._r.append(begin)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    make_run()._r.append(instr)
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    make_run()._r.append(separate)
    result = make_run()
    result.text = cached
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    make_run()._r.append(end)


caption_counters = {"Table": 0, "Figure": 0}


def caption(doc, label: str, text: str, keep_next: bool):
    caption_counters[label] += 1
    p = doc.add_paragraph(style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{label} ")
    run.bold = True
    add_field(p, f"SEQ {label} \\* ARABIC", str(caption_counters[label]))
    for r in p.runs[1:]:
        r.bold = True
    bold_dot = p.add_run(". ")
    bold_dot.bold = True
    add_text(p, text)
    p.paragraph_format.keep_with_next = keep_next
    p.paragraph_format.space_before = Pt(6 if label == "Table" else 2)
    p.paragraph_format.space_after = Pt(4 if label == "Table" else 10)
    return p


def shade_cell(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    # Schema order: shd must precede noWrap, tcMar, textDirection, vAlign, ...
    later = tc_pr.find(qn("w:vAlign"))
    if later is not None:
        later.addprevious(shd)
    else:
        tc_pr.append(shd)


def set_row_flags(row, header=False):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)
    if header:
        tbl_header = OxmlElement("w:tblHeader")
        tr_pr.append(tbl_header)


def write_cell(cell, text: str, bold=False, size=TABLE_SIZE, align=None):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    lines = text.split("\n")
    for index, line in enumerate(lines):
        p = cell.paragraphs[0] if index == 0 else cell.add_paragraph()
        p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
        fmt = p.paragraph_format
        fmt.space_after = Pt(0)
        fmt.space_before = Pt(0)
        fmt.line_spacing = 1.0
        add_text(p, line, size=size, bold=bold)


def insert_before_tbl_look(tbl, element):
    """Insert a tblPr child before tblLook to keep the schema order valid."""
    tbl_pr = tbl._tbl.tblPr
    look = tbl_pr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(element)
    else:
        tbl_pr.append(element)


def table(doc, headers, rows, widths_cm, caption_text=None, size=TABLE_SIZE,
          center_cols=()):
    if caption_text:
        caption(doc, "Table", caption_text, keep_next=True)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False  # writes <w:tblLayout w:type="fixed"/>
    scale = TEXT_WIDTH_CM / sum(widths_cm)
    widths = [Cm(w * scale) for w in widths_cm]
    set_row_flags(t.rows[0], header=True)
    for i, header in enumerate(headers):
        cell = t.rows[0].cells[i]
        write_cell(cell, header, bold=True, size=size)
        shade_cell(cell, HEADER_SHADE)
    for row_values in rows:
        row = t.add_row()
        set_row_flags(row)
        for i, value in enumerate(row_values):
            align = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else None
            write_cell(row.cells[i], value, size=size, align=align)
    for row in t.rows:
        for i, cell in enumerate(row.cells):
            cell.width = widths[i]
    for i, column in enumerate(t.columns):
        column.width = widths[i]
    # Small cell margins keep text readable without wasting width.
    margins = OxmlElement("w:tblCellMar")
    for side, value in (("top", 30), ("left", 85), ("bottom", 30), ("right", 85)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        margins.append(el)
    insert_before_tbl_look(t, margins)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0
    return t


def heading(doc, text: str, level: int):
    return doc.add_heading(text, level=level)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------------------------------------------------------------------
# Styles and page setup
# ---------------------------------------------------------------------------
def set_style_font(style, size, bold=None):
    style.font.name = BODY_FONT
    style.font.size = size
    style.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        style.font.bold = bold
    r_pr = style.element.get_or_add_rPr()
    fonts = r_pr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, fonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        fonts.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), BODY_FONT)


def configure_document(doc):
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Cm(2.54))
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    normal = doc.styles["Normal"]
    set_style_font(normal, BODY_SIZE)
    fmt = normal.paragraph_format
    fmt.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt.line_spacing = 1.15
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(6)

    for name, size, before, after in (("Heading 1", Pt(14), 14, 6),
                                      ("Heading 2", Pt(12), 8, 4)):
        style = doc.styles[name]
        set_style_font(style, size, bold=True)
        style.font.italic = False
        pf = style.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
        pf.line_spacing = 1.15
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    cap = doc.styles["Caption"]
    set_style_font(cap, Pt(11), bold=False)
    cap.font.italic = False

    set_style_font(doc.styles["List Bullet"], BODY_SIZE)
    set_style_font(doc.styles["Title"], Pt(22), bold=True)

    # Page numbers in the footer, hidden on the cover page.
    section.different_first_page_header_footer = True
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(footer_p, "PAGE", "2", size=Pt(11))

    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and zoom.get(qn("w:percent")) is None:
        zoom.set(qn("w:percent"), "100")

    core = doc.core_properties
    core.title = "MusicMatch AI – Final Project Proposal"
    core.subject = "Advanced Programming for Data Science – Group Final Project"
    core.author = "MusicMatch AI project group"
    core.keywords = "music recommendation, collaborative filtering, ALS, hybrid, Docker"


# ---------------------------------------------------------------------------
# Architecture diagram
# ---------------------------------------------------------------------------
def draw_architecture(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")

    edge, fill, fill_alt, note = "#222222", "#F2F2F2", "#FFFFFF", "#333333"
    title_size, sub_size, label_size = 8.2, 6.9, 6.6

    def box(x, y, w, h, title, subtitle="", face=fill):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                    linewidth=1.0, edgecolor=edge, facecolor=face))
        if subtitle:
            ax.text(x + w / 2, y + h * 0.70, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold")
            ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                    fontsize=sub_size, linespacing=1.2)
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold")

    def arrow(start, end, both=False, style="-|>"):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="<|-|>" if both else style,
                                     mutation_scale=9, linewidth=1.0, color=edge,
                                     shrinkA=0, shrinkB=0))

    def label(x, y, text, ha="center"):
        ax.text(x, y, text, ha=ha, va="center", fontsize=label_size, style="italic",
                color=note, linespacing=1.1)

    def region(x, y, w, h, text):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.5",
                                    linewidth=0.9, edgecolor="#555555", facecolor="none",
                                    linestyle=(0, (4, 3))))
        ax.text(x + 1.2, y + h - 2.2, text, ha="left", va="center", fontsize=7.0,
                fontweight="bold", color=note)

    region(14.0, 21.0, 85.5, 38.5, "Docker Compose deployment (CPU only, no paid APIs)")
    region(14.0, 0.5, 85.5, 17.0, "Offline training pipeline (run separately from deployment)")

    row_y, row_h = 35.0, 13.0
    mid = row_y + row_h / 2
    box(0.5, row_y, 9.5, row_h, "User", "web\nbrowser", face=fill_alt)
    box(16.0, row_y, 14.5, row_h, "Frontend", "React + Vite\n(Nginx)")
    box(36.5, row_y, 15.0, row_h, "Backend API", "FastAPI\n(Python)")
    box(57.5, row_y, 20.5, row_h, "Recommendation\nengine", "")
    ax.text(67.75, row_y + 2.6, "popularity · item-CF · ALS\ncontent-based · hybrid",
            ha="center", va="center", fontsize=6.0, linespacing=1.15)
    box(82.5, 44.0, 16.0, 11.5, "PostgreSQL", "catalog, users,\nfeedback")
    box(82.5, 24.0, 16.0, 11.5, "Model files", "trained artifacts,\nread-only volume")

    arrow((10.0, mid), (16.0, mid))
    label(13.0, mid + 3.0, "inputs")
    arrow((30.5, mid), (36.5, mid), both=True)
    label(33.5, mid + 3.6, "REST\nJSON")
    arrow((51.5, mid), (57.5, mid), both=True)
    label(54.5, mid + 3.0, "call")
    arrow((78.0, mid + 3.0), (82.5, 49.75), both=True)
    arrow((82.5, 29.75), (78.0, mid - 3.0))

    # Return path: ranked recommendations back to the user.
    ret_y = 26.0
    ax.plot([67.75, 67.75], [row_y, ret_y], color=edge, linewidth=1.0)
    ax.plot([67.75, 5.25], [ret_y, ret_y], color=edge, linewidth=1.0)
    arrow((5.25, ret_y), (5.25, row_y))
    label(40.0, ret_y + 2.3, "Ranked Top-K recommendations (track, artist, score, reason)")

    steps = [("Raw data", "Last.fm 1K,\nmetadata"),
             ("Preprocess", "clean, map IDs,\nsparse matrix"),
             ("Train", "fit and tune\n(validation)"),
             ("Evaluate", "test split,\nTop-K metrics"),
             ("Artifacts", "factors,\nsimilarities")]
    x, w, gap = 16.0, 14.4, 2.4
    for index, (title, subtitle) in enumerate(steps):
        box(x, 2.0, w, 11.5, title, subtitle, face=fill_alt if index == 4 else fill)
        if index < len(steps) - 1:
            arrow((x + w, 7.75), (x + w + gap, 7.75))
        x += w + gap
    last_center = 16.0 + 4 * (w + gap) + w / 2
    arrow((last_center, 13.5), (last_center, 24.0))
    label(last_center - 1.2, 19.2, "export to\nvolume", ha="right")

    fig.savefig(path, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
GROUP_MEMBERS = [
    "Heam Visal",
    "Chho SengMeng",
    "Kong Sattha",
    "Choub Botumraksa",
    "Chea Sophaktra",
]


def build_cover(doc):
    center = WD_ALIGN_PARAGRAPH.CENTER
    para(doc, "INSTITUTE OF TECHNOLOGY OF CAMBODIA", align=center, size=Pt(15),
         bold=True, space_after=2, space_before=6)
    para(doc, "Department of Applied Mathematics and Statistics (AMS)", align=center,
         size=Pt(13), space_after=2)
    para(doc, "Advanced Programming for Data Science", align=center, size=Pt(13),
         italic=True, space_after=40)
    para(doc, "GROUP FINAL PROJECT PROPOSAL", align=center, size=Pt(14), bold=True,
         space_after=18)
    para(doc, "Intelligent Music Recommendation System Using Hybrid Collaborative "
         "and Content-Based Filtering", align=center, size=Pt(22), bold=True,
         space_after=14)
    para(doc, "MusicMatch AI", align=center, size=Pt(16), bold=True, space_after=4)
    para(doc, "Domain: Machine Learning, Data Science, and Mathematical Optimization",
         align=center, size=Pt(12), italic=True, space_after=36)

    info = [("Lecturer", "Mr. VANN Visal"),
            ("Project type", "Group Final Project"),
            ("Group", "[Group number / name]"),
            ("Academic year", "2026–2027"),
            ("Submission date", "[DD Month YYYY]")]
    info_table = doc.add_table(rows=0, cols=2)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for label, value in info:
        row = info_table.add_row()
        write_cell(row.cells[0], f"{label}:", bold=True, size=Pt(12),
                   align=WD_ALIGN_PARAGRAPH.RIGHT)
        write_cell(row.cells[1], value, size=Pt(12))
        row.cells[0].width, row.cells[1].width = Cm(5.0), Cm(7.5)
    for column, width in zip(info_table.columns, (Cm(5.0), Cm(7.5))):
        column.width = width

    para(doc, "", space_after=14)
    para(doc, "Group Members", align=center, size=Pt(12), bold=True, space_after=4,
         keep_next=True)
    members = doc.add_table(rows=1, cols=3)
    members.style = "Table Grid"
    members.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, text in zip(members.rows[0].cells, ("No.", "Name", "Student ID")):
        write_cell(cell, text, bold=True, size=Pt(11.5), align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(cell, HEADER_SHADE)
    for number, name in enumerate(GROUP_MEMBERS, start=1):
        row = members.add_row()
        write_cell(row.cells[0], str(number), size=Pt(11.5), align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(row.cells[1], name, size=Pt(11.5))
        write_cell(row.cells[2], "[Student ID]", size=Pt(11.5),
                   align=WD_ALIGN_PARAGRAPH.CENTER)
    widths = (Cm(1.5), Cm(7.0), Cm(4.0))
    for row in members.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = width
    page_break(doc)


def build_overview_to_scope(doc):
    heading(doc, "1. Project Overview", 1)
    para(doc, "MusicMatch AI is a planned web application that will recommend music "
         "from whatever preference information a user chooses to give: a favorite "
         "song, a favorite artist, a favorite genre, a listening history, or explicit "
         "likes and dislikes. None of these inputs will be mandatory. The "
         "recommendation engine will combine collaborative filtering, which learns "
         "from the listening behavior of many users, with content-based filtering, "
         "which uses artist, tag, and genre metadata, and it will return a ranked "
         "Top-K list of tracks.")
    para(doc, "The models will be trained and evaluated offline on the public Last.fm "
         "1K listening dataset [@lastfm1k]. The application will then be packaged as "
         "containers (React frontend, FastAPI backend, and PostgreSQL database) that "
         "start with one Docker Compose command on an ordinary CPU-only computer, "
         "without paid AI APIs. This document describes planned work only; no model "
         "has been trained yet and no results are reported.")

    heading(doc, "2. Background and Motivation", 1)
    para(doc, "Digital music catalogs contain millions of tracks, far more than a "
         "listener can browse. Recommender systems rank items so that each user sees "
         "a short list of relevant options. Music is a well-studied case because "
         "listening logs are large, feedback is mostly implicit (users play or skip "
         "songs rather than rate them), and consumption is concentrated on a small "
         "number of popular artists, the so-called long tail [@celma2010].")
    para(doc, "Two families of methods are common. **Collaborative filtering (CF)** "
         "assumes that users with similar histories enjoy similar items "
         "[@sarwar2001, @hu2008]; it needs no item descriptions but cannot handle "
         "items or users without history. **Content-based filtering** compares item "
         "attributes such as artist or genre; it works for new items but tends to "
         "produce narrow, predictable lists. **Hybrid** methods combine both to "
         "reduce the weaknesses of each [@burke2002].")
    para(doc, "Working with about 19 million listening events also makes the project "
         "a realistic exercise in the skills of this course: efficient sparse-matrix "
         "programming, careful evaluation, team version control, readable code, and "
         "reproducible deployment.")

    heading(doc, "3. Problem Statement", 1)
    para(doc, "Given partial and often sparse information about a user's taste, the "
         "system must produce a ranked list of tracks the user is likely to enjoy, "
         "quickly enough for an interactive web page and on modest hardware. The "
         "project must address five specific difficulties:")
    bullets(doc, [
        "**Implicit feedback:** play counts indicate interest, but an unplayed track "
        "is not necessarily disliked.",
        "**Sparsity:** each user has listened to only a tiny fraction of the catalog.",
        "**Cold start:** new web-application users and rarely played tracks have "
        "little or no interaction history.",
        "**Popularity bias:** accurate-looking models may repeatedly recommend the "
        "same popular artists.",
        "**Limited metadata:** Last.fm 1K provides artist and track names with "
        "optional MusicBrainz identifiers, but no genre labels.",
    ])

    heading(doc, "4. Project Objectives", 1)
    heading(doc, "4.1 General Objective", 2)
    para(doc, "To design, implement, evaluate, and deploy with Docker a hybrid music "
         "recommendation web application that produces personalized Top-K "
         "recommendations from flexible user inputs.")
    heading(doc, "4.2 Specific Objectives", 2)
    numbered(doc, [
        "Build a reproducible pipeline that cleans the Last.fm 1K data and converts "
        "it into a sparse user–item interaction matrix with a chronological split.",
        "Implement popularity, item-based CF, ALS, content-based, and weighted "
        "hybrid recommenders, with LightFM as an optional extension.",
        "Compare all models under one evaluation protocol using Precision@K, "
        "Recall@K, NDCG@K, Hit Rate@K, catalog coverage, diversity, and latency.",
        "Develop a FastAPI REST API and a React interface for search, "
        "recommendations, preference management, and like/dislike feedback.",
        "Deliver the system as Docker containers with automated Pytest tests and a "
        "documented Git workflow.",
    ])

    heading(doc, "5. Project Scope", 1)
    table(doc, ["In scope", "Out of scope"], [
        ["Offline training and evaluation on freely available public datasets",
         "Audio playback, audio storage, or music streaming"],
        ["Track and artist recommendations from songs, artists, genres, history, "
         "and likes/dislikes",
         "Live integration with Spotify, Last.fm, or other third-party music APIs"],
        ["Catalog search and storage of preferences and feedback in PostgreSQL",
         "Deep learning on raw audio signals"],
        ["Updating a user's recommendations from new likes without full retraining",
         "Automatic online retraining in production"],
        ["Simple local user profiles for demonstration",
         "Production-grade authentication, payments, or a mobile application"],
        ["Deployment with Docker Compose on a CPU-only machine",
         "Commercial use of the datasets"],
    ], [8, 8], caption_text="Project scope")


def build_methodology(doc):
    heading(doc, "6. Proposed Methodology", 1)
    heading(doc, "6.1 Dataset Description", 2)
    para(doc, "The project will rely on freely accessible datasets intended for "
         "academic and noncommercial use. Table 2 summarizes their planned roles.")
    table(doc, ["Dataset", "Content", "Planned role", "Usage terms"], [
        ["Last.fm 1K (primary) [@lastfm1k]",
         "19,150,868 listening events from 992 users up to May 2009: user, "
         "timestamp, artist, track, and optional MusicBrainz IDs",
         "Training and evaluation; timestamps allow a chronological split",
         "Noncommercial use; Last.fm must be acknowledged"],
        ["Last.fm 2K, HetRec 2011 [@hetrec2011]",
         "1,892 users, 17,632 artists, 92,834 user–artist play counts, and "
         "user-assigned artist tags",
         "Candidate source of artist tags for content features",
         "Research use; terms to be confirmed before use"],
        ["Million Song Dataset [@msd2011]",
         "Metadata and precomputed audio features for one million tracks (no "
         "audio); a 10,000-track subset exists",
         "Optional track metadata if identifiers can be matched",
         "Free for research; terms to be reviewed"],
        ["Free Music Archive [@fma2017]",
         "106,574 Creative Commons tracks with metadata and a 161-genre hierarchy",
         "Optional genre taxonomy and genre-based demonstration",
         "Metadata CC BY 4.0; audio licensed per track"],
    ], [3.2, 5.6, 4.2, 3.4], caption_text="Candidate datasets and their planned roles")
    para(doc, "These datasets come from different sources and use different "
         "identifiers, so they will not be assumed to be compatible. Last.fm 1K and "
         "2K users cannot be linked. Artist-level links will be attempted with "
         "MusicBrainz IDs where present and normalized artist names otherwise; the "
         "match rate will be measured and reported, and unmatched artists will "
         "simply have no content features. FMA mainly contains independent artists, "
         "so it will only be used if the measured overlap is useful. The repository "
         "will provide download scripts rather than redistribute raw data.")

    heading(doc, "6.2 Data Preprocessing", 2)
    para(doc, "The planned pipeline will be implemented as reusable Python modules "
         "and run in the following order:", keep_next=True)
    numbered(doc, [
        "**Collection:** download the archives with scripts and verify the "
        "published MD5 checksums.",
        "**Cleaning:** parse the TSV files, report malformed lines, convert "
        "timestamps to UTC, and normalize Unicode, case, and whitespace in names.",
        "**Missing values:** about 69,000 artists in Last.fm 1K have no "
        "MusicBrainz ID, so a fallback key will be built from the normalized artist "
        "and track names; events without a user, timestamp, or track name will be "
        "removed. Demographic fields will not be used as features.",
        "**Duplicates and identifiers:** remove exact duplicate events, merge "
        "repeated plays of the same track logged within a short window (threshold "
        "to be validated), and map string identifiers to contiguous integer "
        "indices saved as lookup tables.",
        "**Feature engineering:** aggregate events into user–track play counts, "
        "convert them into confidence weights, and build TF-IDF vectors from "
        "artist tags and genres.",
        "**Sparse matrix:** store interactions in a SciPy CSR matrix, keeping "
        "tracks and users above minimum-activity thresholds treated as "
        "hyperparameters.",
        "**Chronological split:** use two global cut-off dates so that the oldest "
        "events form the training set, the next period the validation set, and the "
        "latest period the test set. Targets will be tracks that are new to each "
        "user, because predicting songs already played is trivial.",
        "**Training, evaluation, and saving:** tune on validation, retrain the "
        "selected configuration on training plus validation data, evaluate once on "
        "the test period, and save the artifacts with their metadata.",
    ])
    para(doc, "**Data leakage prevention.** The time-based split ensures that no "
         "future listening is used to predict the past. Popularity counts, IDF "
         "weights, activity filters, and score-normalization ranges will be computed "
         "from training data only. Hyperparameters will be selected on validation "
         "data, and the test period will be used once for the final comparison. "
         "Test tracks unknown at training time will count as misses rather than "
         "being added to the model.")

    heading(doc, "6.3 Recommendation Algorithms", 2)
    para(doc, "**Interaction matrix.** For $m$ users and $n$ tracks, the "
         "interaction matrix stores play counts $r_{ui}$. Following Hu et al. "
         "[@hu2008], play counts are converted into a binary preference $p_{ui}$ and "
         "a confidence weight $c_{ui}$ controlled by $\\alpha$:", keep_next=True)
    equation(doc, r"R=\left[r_{ui}\right]\in\mathbb{R}^{m\times n}",
             r"p_{ui}=\cases{1\;\text{if}\;r_{ui}>0}{0\;\text{otherwise}}",
             r"c_{ui}=1+\alpha r_{ui}")
    para(doc, "**Model 1 – Popularity baseline.** Each track is scored by the number "
         "of distinct training users who played it, and every user receives the "
         "same list minus already-played or disliked tracks. Any personalized model "
         "should outperform it, and it also serves as the cold-start fallback.")
    para(doc, "**Model 2 – Item-based collaborative filtering** [@sarwar2001]. Two "
         "tracks are similar when the same users listen to them. With "
         "$\\mathbf{r}_i$ the column of $R$ for track $i$, cosine similarity and "
         "the score for user $u$ are:", keep_next=True)
    equation(doc, r"\operatorname{sim}(i,j)=\frac{\mathbf{r}_i\cdot\mathbf{r}_j}"
             r"{\lVert\mathbf{r}_i\rVert\,\lVert\mathbf{r}_j\rVert}",
             r"\hat{s}^{\mathrm{CF}}_{ui}=\sum_{j\in N_k(i)\cap I(u)}"
             r"{\operatorname{sim}(i,j)\,c_{uj}}")
    para(doc, "where $I(u)$ is the set of tracks played or liked by $u$ and $N_k(i)$ "
         "the $k$ most similar tracks to $i$. A single seed song is sufficient, so "
         "this model directly supports song-based recommendation and similar-song "
         "discovery.")
    para(doc, "**Model 3 – Alternating Least Squares (ALS)** [@hu2008, @koren2009]. "
         "Matrix factorization represents each user and track by vectors "
         "$\\mathbf{x}_u, \\mathbf{y}_i \\in \\mathbb{R}^f$ with $f \\ll n$, and "
         "predicts $\\hat{p}_{ui}=\\mathbf{x}_u^{\\top}\\mathbf{y}_i$. The factors "
         "minimize a confidence-weighted squared error with L2 regularization "
         "$\\lambda$:", keep_next=True)
    equation(doc, r"\min_{X,Y}\sum_{u,i}{c_{ui}\left(p_{ui}-\mathbf{x}_u^{\top}"
             r"\mathbf{y}_i\right)^2}+\lambda\left(\sum_u{\lVert\mathbf{x}_u"
             r"\rVert^2}+\sum_i{\lVert\mathbf{y}_i\rVert^2}\right)")
    para(doc, "The objective is not jointly convex, but it becomes a least-squares "
         "problem when one factor matrix is fixed. ALS therefore alternates between "
         "closed-form updates of users and items, where $C^u$ is the diagonal "
         "matrix of confidences of user $u$:", keep_next=True)
    equation(doc, r"\mathbf{x}_u=\left(Y^{\top}C^uY+\lambda I\right)^{-1}"
             r"Y^{\top}C^u\mathbf{p}(u)")
    para(doc, "The same update, with $Y$ fixed, computes a vector for a new web user "
         "from their first likes without retraining. The Implicit library "
         "[@implicit] provides a CPU implementation.")
    para(doc, "**Model 4 – Content-based filtering.** Each track receives a feature "
         "vector $\\mathbf{g}_i$ (TF-IDF of artist tags and genres plus an artist "
         "indicator). A user profile is the mean vector of liked tracks $L_u$, "
         "minus a weighted mean of disliked tracks $D_u$:", keep_next=True)
    equation(doc, r"\mathbf{q}_u=\frac{1}{|L_u|}\sum_{i\in L_u}{\mathbf{g}_i}-"
             r"\frac{\beta}{|D_u|}\sum_{j\in D_u}{\mathbf{g}_j}",
             r"\hat{s}^{\mathrm{CB}}_{ui}=\operatorname{sim}(\mathbf{q}_u,\mathbf{g}_i)")
    para(doc, "This model works from a favorite artist or genre alone, but its "
         "coverage depends on the metadata match rate described in Section 6.1.")
    para(doc, "**Model 5 – Weighted hybrid** [@burke2002]. CF and content scores are "
         "min–max normalized over the candidate set and combined with a weight "
         "$w\\in[0,1]$ tuned on validation data. A planned experiment will give "
         "more weight to content for users with little history. Disliked and "
         "already-played tracks are removed before taking the Top-K list.",
         keep_next=True)
    equation(doc, r"s_{ui}=w\,\tilde{s}^{\mathrm{CF}}_{ui}+(1-w)\,"
             r"\tilde{s}^{\mathrm{CB}}_{ui}",
             r"\tilde{s}_{ui}="
             r"\frac{\hat{s}_{ui}-\min_j\hat{s}_{uj}}{\max_j\hat{s}_{uj}-"
             r"\min_j\hat{s}_{uj}}")
    para(doc, "**Model 6 – LightFM (optional)** [@kula2015]. LightFM learns user and "
         "item embeddings as sums of feature embeddings, so metadata enters the "
         "factorization directly. It is optional because the library's "
         "compatibility with current Python versions must be checked first.")

    heading(doc, "6.4 Model Training", 2)
    para(doc, "Training scripts will run separately from the web application. Each "
         "model will follow a common `fit` and `recommend` interface, use fixed "
         "random seeds, and log its parameters and validation metrics to a results "
         "file. Hyperparameters will be tuned with a small grid search on "
         "validation NDCG@10 (Table 3; candidate values will be refined during "
         "exploration). The selected configurations will be saved with the dataset "
         "version, parameters, and Git commit hash.")
    table(doc, ["Model", "Input data", "Purpose", "Key hyperparameters"], [
        ["Popularity", "Training play counts", "Baseline and cold-start fallback",
         "None"],
        ["Item-based CF", "User–item matrix", "Similar songs from listening patterns",
         "Neighbors $k$, minimum co-listeners"],
        ["ALS", "Confidence-weighted matrix", "Personalized latent-factor ranking",
         "Factors $f$, $\\lambda$, $\\alpha$, iterations"],
        ["Content-based", "Artist, tag, genre features", "Metadata similarity; new "
         "items", "Feature set, dislike weight $\\beta$"],
        ["Weighted hybrid", "CF and content scores", "Combine both signals",
         "Weight $w$, candidate-set size"],
        ["LightFM (optional)", "Matrix and features", "Alternative hybrid model",
         "Loss (BPR or WARP), dimensions, epochs"],
    ], [3.0, 3.8, 5.0, 4.6], caption_text="Proposed models and planned tuning")

    heading(doc, "6.5 Model Evaluation", 2)
    para(doc, "All models will be evaluated on the same users, split, candidate "
         "tracks, and cut-off values ($K = 10$ and $K = 20$). For each test user "
         "$u$, the relevant set $\\mathrm{Rel}_u$ contains tracks first played in "
         "the test period. Accuracy metrics will be averaged over users and "
         "compared with the popularity baseline; a paired Wilcoxon signed-rank test "
         "on per-user NDCG will indicate whether differences are consistent.")
    table(doc, ["Metric", "Definition", "What it shows"], [
        ["Precision@K", "$|\\mathrm{Top}_K(u)\\cap\\mathrm{Rel}_u|/K$",
         "Share of recommended tracks that are relevant"],
        ["Recall@K", "$|\\mathrm{Top}_K(u)\\cap\\mathrm{Rel}_u|/|\\mathrm{Rel}_u|$",
         "Share of relevant tracks that are recovered"],
        ["NDCG@K [@jarvelin2002]", "DCG@K divided by its ideal value (equation below)",
         "Ranking quality; rewards hits near the top"],
        ["Hit Rate@K", "Share of users with at least one relevant track in Top-K",
         "Whether each user receives anything useful"],
        ["Catalog coverage", "Distinct tracks recommended to all users divided by $n$",
         "How much of the catalog is used"],
        ["Diversity [@ziegler2005]", "1 minus the mean pairwise content similarity "
         "within a list", "Variety inside a recommendation list"],
        ["Inference latency", "Median and 95th-percentile API response time on CPU",
         "Suitability for interactive use"],
    ], [3.4, 7.0, 6.0], caption_text="Planned evaluation metrics")
    equation(doc, r"\mathrm{DCG@}K=\sum_{k=1}^{K}{\frac{\mathrm{rel}_k}{\log_2(k+1)}}",
             r"\mathrm{NDCG@}K=\frac{\mathrm{DCG@}K}{\mathrm{IDCG@}K}")
    para(doc, "Here $\\mathrm{rel}_k$ is 1 if the track at rank $k$ is relevant and 0 "
         "otherwise. Results will be presented in the final report only after the "
         "experiments are completed.")


def build_architecture_and_requirements(doc):
    heading(doc, "7. System Architecture", 1)
    para(doc, "Figure 1 shows the planned architecture. The online part runs as "
         "Docker containers; the offline training pipeline runs separately and only "
         "passes saved model artifacts to the application.")
    bullets(doc, [
        "**Frontend:** a React application built with Vite [@react, @vite] and "
        "served by Nginx. It sends user inputs as JSON over HTTP, for example "
        "`GET /api/search`, `POST /api/recommendations`, and `POST /api/feedback`.",
        "**Backend API:** FastAPI [@fastapi] validates requests with Pydantic "
        "schemas, reads and writes PostgreSQL, and calls the recommendation engine.",
        "**Recommendation engine:** a Python package loaded once at start-up. It "
        "reads the artifacts (ALS factors, sparse similarity matrix, feature "
        "matrix, and ID mappings) from a read-only volume, scores candidates, "
        "filters disliked and already-played tracks, and returns ranked results "
        "with scores and short reasons.",
        "**Database:** PostgreSQL [@postgres] stores the track and artist catalog, "
        "tags, user profiles, preferences, feedback, and request logs.",
    ])
    picture_p = doc.add_paragraph()
    picture_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture_p.paragraph_format.keep_with_next = True
    picture_p.paragraph_format.space_after = Pt(0)
    picture_p.add_run().add_picture(str(FIGURE_PATH), width=Cm(TEXT_WIDTH_CM - 0.2))
    caption(doc, "Figure", "Proposed system architecture of MusicMatch AI",
            keep_next=False)
    para(doc, "Because training is separate, updating the models only requires "
         "rerunning the pipeline, replacing the artifact files, and restarting the "
         "backend container. This keeps the deployed images small and allows the "
         "application to run without a GPU or paid AI services.")

    heading(doc, "8. Functional Requirements", 1)
    para(doc, "Core requirements define the minimum working system; optional "
         "requirements will be implemented only after all core requirements pass "
         "their tests.")
    core = "Core"
    optional = "Optional"
    table(doc, ["ID", "Requirement", "Description", "Priority"], [
        ["FR-01", "Music search", "Find tracks and artists by full or partial name",
         core],
        ["FR-02", "Song-based recommendations", "Top-K tracks from one or more seed "
         "songs", core],
        ["FR-03", "Artist-based recommendations", "Top-K tracks from one or more "
         "favorite artists", core],
        ["FR-04", "Personalized recommendations", "Use stored history and feedback "
         "(ALS or hybrid), with popularity as fallback", core],
        ["FR-05", "Preference management", "Add or remove favorite songs, artists, "
         "and genres; no input is mandatory", core],
        ["FR-06", "Like and dislike feedback", "Store feedback; liked tracks "
         "influence new results and disliked tracks are excluded", core],
        ["FR-07", "Top-K ranked results", "Selectable K; show rank, track, artist, "
         "and score", core],
        ["FR-08", "Similar song discovery", "“More like this” for any "
         "track in the catalog", core],
        ["FR-09", "Genre-based recommendations", "Depends on tag or genre coverage "
         "after matching", optional],
        ["FR-10", "Listening analytics", "Charts of top artists and tags with "
         "Plotly or Recharts", optional],
        ["FR-11", "Playlist generation", "Ordered playlist from seeds, exported as "
         "CSV or JSON", optional],
        ["FR-12", "Recommendation explanations", "Short reasons such as shared "
         "listeners or tags", optional],
        ["FR-13", "Model performance dashboard", "Display of offline evaluation "
         "results", optional],
    ], [1.6, 4.6, 8.0, 2.2], caption_text="Functional requirements",
        center_cols=(0, 3))
    para(doc, "Non-functional targets include starting the full system with "
         "`docker compose up`, keeping typical recommendation requests under about "
         "half a second on a laptop CPU (a target to be measured, not a result), "
         "and covering preprocessing, metrics, and API endpoints with Pytest tests.")

    heading(doc, "9. Technology Stack", 1)
    table(doc, ["Layer", "Technology", "Role in the project"], [
        ["Language", "Python", "Data processing, models, API, and tests"],
        ["Frontend", "React and Vite", "User interface and fast development builds"],
        ["Backend", "FastAPI with Uvicorn", "REST API, validation, and documentation"],
        ["Database", "PostgreSQL", "Catalog, users, preferences, and feedback"],
        ["Data and ML", "Pandas, NumPy, SciPy, Scikit-learn [@sklearn], Implicit; "
         "LightFM (optional)", "Cleaning, sparse matrices, TF-IDF, similarity, ALS"],
        ["Visualization", "Plotly or Recharts", "Analytics and evaluation charts"],
        ["Testing and versioning", "Pytest, Git, and GitHub", "Unit and API tests; "
         "branches, pull requests, and reviews"],
        ["Deployment", "Docker and Docker Compose [@compose]",
         "Reproducible multi-container deployment"],
    ], [3.4, 5.0, 8.0], caption_text="Proposed technology stack")


def build_course_to_conclusion(doc):
    heading(doc, "10. Application of Course Knowledge", 1)
    para(doc, "Table 7 maps each part of the course to concrete project activities.")
    table(doc, ["Course topic", "Application in MusicMatch AI"], [
        ["Chapter 1 – Introduction to Git [@progit]",
         "Shared GitHub repository with a protected `main` branch; one feature "
         "branch per module (for example `feature/als-model`); short, meaningful "
         "commit messages; pull requests reviewed by another member; merge "
         "conflicts resolved locally and re-tested; issues used to assign tasks."],
        ["Chapter 2 – The Art of Readable Code [@boswell2011]",
         "Descriptive names such as `build_interaction_matrix` and "
         "`recommend_similar_tracks`; separate `data`, `models`, `evaluation`, "
         "`api`, and `frontend` modules; small reusable functions shared by "
         "training and serving; one recommender interface for all models; Ruff "
         "for style checks; Pytest for maintainability."],
        ["Chapter 3 – Model training and fine-tuning concepts",
         "Model selection from baseline to hybrid; data preparation; "
         "training/validation/test splits; hyperparameter optimization; "
         "performance evaluation; saving and loading versioned model artifacts."],
        ["Docker deployment",
         "Separate Dockerfiles for frontend and backend, an official PostgreSQL "
         "image, pinned dependencies (`requirements.txt`, `package-lock.json`), "
         "environment files for configuration, and one Compose file that "
         "reproduces the same setup on every member's computer."],
    ], [4.4, 12.0], caption_text="Mapping of course knowledge to project activities")
    para(doc, "Chapter 3 of the course focuses on supervised fine-tuning of large "
         "language models, including LoRA, PEFT, and quantization. The proposed "
         "recommenders are trained from interaction data and do not use LLMs, so "
         "these techniques will not be implemented and are not claimed. The "
         "project applies the general training principles of that chapter instead.")

    heading(doc, "11. Expected Outcomes and Deliverables", 1)
    para(doc, "The expected outcome is a working, reproducible recommendation "
         "application together with a fair, documented comparison of the proposed "
         "models, including their limitations. The planned deliverables are:")
    bullets(doc, [
        "**Cleaned and processed dataset**, generated by scripts from the original "
        "files, with ID mappings and split files.",
        "**Model training and evaluation scripts** for preprocessing, models, "
        "metrics, and tuning.",
        "**Trained recommendation models** saved with version and parameter "
        "metadata.",
        "**Functional web application** (React frontend and FastAPI backend) "
        "implementing all core requirements.",
        "**Dockerfiles and a Docker Compose configuration** for the frontend, "
        "backend, and database.",
        "**GitHub repository** with source code, tests, branch history, and pull "
        "requests.",
        "**Project documentation and final report**, including a README, API "
        "description, and evaluation results.",
    ])

    heading(doc, "12. Project Development Timeline", 1)
    para(doc, "The four-week plan below is an editable planning assumption; dates "
         "and responsibilities will be confirmed by the group.")
    table(doc, ["Week", "Main tasks", "Milestone", "Lead"], [
        ["Week 1\n[dates]", "Repository and branch rules; data download and "
         "exploration; cleaning pipeline; interaction matrix and chronological "
         "split; Docker skeleton", "Processed dataset and exploration notebook",
         "[Member]"],
        ["Week 2\n[dates]", "Popularity, item-CF, ALS, and content-based models; "
         "evaluation module with tested metrics", "Validation results for all "
         "baseline models", "[Member]"],
        ["Week 3\n[dates]", "Hybrid tuning, optional LightFM, final test "
         "evaluation; FastAPI endpoints, database schema, and React pages",
         "End-to-end working prototype", "[Member]"],
        ["Week 4\n[dates]", "Docker Compose integration, tests, latency "
         "measurement, optional features if time allows, documentation and final "
         "report", "Final submission and presentation", "[Member]"],
    ], [2.2, 8.2, 4.0, 2.0], caption_text="Proposed four-week development timeline",
        center_cols=(0, 3))

    heading(doc, "13. Risks and Limitations", 1)
    table(doc, ["Risk", "Impact", "Planned mitigation"], [
        ["Cold start [@schein2002]", "New users and rarely played tracks have no "
         "CF signal", "Popularity fallback, content-based scores from favorite "
         "artists or genres, and ALS fold-in from first likes"],
        ["Data sparsity", "Noisy similarities and weak factors",
         "Minimum-activity filters, confidence weighting, and regularization"],
        ["Popularity bias [@abdollahpouri2017]", "Lists dominated by famous "
         "artists; little discovery", "Report coverage and diversity alongside "
         "accuracy; optional re-ranking penalty"],
        ["Outdated catalog", "Data ends in May 2009; no recent releases",
         "State the limitation clearly; keep the pipeline reusable for newer data"],
        ["Metadata compatibility", "Different identifiers and naming across "
         "datasets", "Match by MusicBrainz ID first, then normalized names; report "
         "match rates; never link users across datasets"],
        ["Audio copyright", "No rights to play or store Last.fm audio",
         "Use metadata only; no playback; follow noncommercial terms; do not "
         "redistribute raw data"],
        ["Limited Khmer music", "Datasets are mostly Western; Cambodian listeners "
         "are poorly served", "Acknowledge the gap; a properly licensed local "
         "dataset is possible future work"],
        ["Schedule and libraries", "Four weeks is short; LightFM may not install",
         "Finish core features first; keep LightFM optional; pin versions"],
    ], [3.6, 5.4, 7.4], caption_text="Main risks and planned mitigations")
    para(doc, "Offline metrics measure how well a model predicts historical "
         "listening, not how satisfied real users are, and the 992 users of "
         "Last.fm 1K are not representative of all listeners. No user study is "
         "planned within the four-week schedule.")

    heading(doc, "14. Conclusion", 1)
    para(doc, "MusicMatch AI proposes a practical and realistic hybrid music "
         "recommender that accepts flexible user inputs and runs as a Dockerized "
         "web application on ordinary hardware. The project will compare a "
         "popularity baseline, item-based CF, ALS, content-based filtering, and a "
         "weighted hybrid under one leakage-free evaluation protocol, and it will "
         "apply the course's Git, readable-code, model-training, and deployment "
         "practices throughout. The final report will present the measured results "
         "and an honest assessment of the system's limitations.")


def build_references(doc):
    heading(doc, "15. References", 1)
    for number, key in enumerate(citation_order, start=1):
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.left_indent = Cm(0.9)
        fmt.first_line_indent = Cm(-0.9)
        fmt.tab_stops.add_tab_stop(Cm(0.9))
        fmt.space_after = Pt(2)
        fmt.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_text(p, f"[{number}]\t{REFERENCES[key]}", size=Pt(10.5))
    unused = sorted(set(REFERENCES) - set(citation_order))
    if unused:
        raise ValueError(f"References never cited: {unused}")


def apply_code_font(doc):
    """Render `inline code` spans in a monospace font (after the build)."""
    for paragraph in iter_paragraphs(doc):
        for run in list(paragraph.runs):
            if "`" not in run.text:
                continue
            pieces = run.text.split("`")
            run.text = pieces[0]
            anchor = run
            for index, piece in enumerate(pieces[1:], start=1):
                new_run = paragraph.add_run(piece)
                new_run.bold, new_run.italic = run.bold, run.italic
                new_run.font.size = run.font.size
                if index % 2 == 1:
                    new_run.font.name = "Courier New"
                    if run.font.size:
                        new_run.font.size = Pt(run.font.size.pt - 1)
                    else:
                        new_run.font.size = Pt(11)
                anchor._r.addnext(new_run._r)
                anchor = new_run


def iter_paragraphs(doc):
    yield from doc.paragraphs
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                yield from cell.paragraphs


def main():
    draw_architecture(FIGURE_PATH)
    doc = Document()
    configure_document(doc)
    build_cover(doc)
    build_overview_to_scope(doc)
    build_methodology(doc)
    build_architecture_and_requirements(doc)
    build_course_to_conclusion(doc)
    build_references(doc)
    apply_code_font(doc)
    doc.save(OUTPUT_DOCX)
    print(f"Saved {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
