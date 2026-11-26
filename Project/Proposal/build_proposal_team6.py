"""Generate the short Team 6 final project proposal (ProposalTeam6.docx).

Usage (from this folder):
    python3 build_proposal_team6.py

Layout follows HEAMVisal_Internship_Proposal.pdf: cover page, project
description, then methodology, technology and advisor approval (3 pages, A4,
Times New Roman 12 pt).
"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "ProposalTeam6.docx"
LOGO = HERE / "figures" / "ams_logo.png"

FONT = "Times New Roman"
SIZE = Pt(12)

COVER_FIELDS = [
    ("Course:", "Advanced Programming for Data Science"),
    ("Project Title:", "Intelligent Music Recommendation System Using Hybrid Filtering"),
    ("Application Name:", "MusicMatch AI"),
    ("Group:", "Team 6"),
    ("Group Members:", "Heam Visal\nChho SengMeng\nKong Sattha\nChoub Botumraksa\nChea Sophaktra"),
    ("Lecturer's Name:", "VANN Visal"),
    ("Submission Date:", "26/11/2026"),
]

OBJECTIVES = [
    ("Flexible user input", "accept a favorite song, artist, genre, listening history or "
     "general preferences, without requiring every input."),
    ("Recommendation models", "build popularity-based, collaborative filtering, ALS, "
     "content-based and hybrid recommenders."),
    ("Model evaluation", "compare the models with Precision@K, Recall@K and NDCG@K."),
    ("Web application", "provide a React.js interface backed by a FastAPI service and a "
     "PostgreSQL database."),
    ("Docker deployment", "package the full system with Docker and Docker Compose."),
]

BENEFITS = [
    "Personalized music discovery from whatever information the user provides",
    "Useful recommendations for new users through popularity-based results",
    "Practical experience with real listening data and recommender models",
    "Clear model comparison using standard ranking metrics",
    "Reproducible deployment that runs the same way on any machine",
]

ACTIVITIES = [
    ("Requirement Analysis",
     "Define the user inputs, main features, project scope and task split within the team."),
    ("Dataset Collection and Preprocessing",
     "Use the Last.fm 1K dataset (about 19 million listening events). Clean the records, "
     "build user–song and user–artist interaction data, and split it for training and testing."),
    ("Model Training",
     "Train popularity-based, collaborative filtering, ALS, content-based and hybrid models. "
     "Content-based and genre recommendations depend on available music metadata."),
    ("Model Evaluation",
     "Measure Precision@K, Recall@K and NDCG@K on held-out data and select the best approach."),
    ("Frontend and Backend Development",
     "Build the React.js interface and FastAPI endpoints, and store data in PostgreSQL."),
    ("System Integration",
     "Connect the trained models to the API so the frontend can request recommendations."),
    ("Docker Deployment",
     "Containerize the frontend, backend and database and run them with Docker Compose."),
    ("Testing and Refinement",
     "Test features and different input combinations, fix problems and improve results."),
]

TECHNOLOGY = [
    ("Frontend", "React.js"),
    ("Backend", "FastAPI"),
    ("Database", "PostgreSQL"),
    ("Machine Learning", "Python, Scikit-learn, Implicit"),
    ("Dataset", "Last.fm 1K"),
    ("Version Control", "Git and GitHub"),
    ("Deployment", "Docker and Docker Compose"),
]


def set_run_font(run, bold=False, size=SIZE, underline=False):
    run.bold = bold
    run.underline = underline
    run.font.size = size
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)


def para(doc, text="", bold=False, align=None, after=0, before=0, style=None,
         underline=False, keep_next=False):
    p = doc.add_paragraph(style=style)
    if text:
        set_run_font(p.add_run(text), bold=bold, underline=underline)
    fmt = p.paragraph_format
    fmt.space_after = Pt(after)
    fmt.space_before = Pt(before)
    fmt.line_spacing = 1.0
    fmt.keep_with_next = keep_next
    if align is not None:
        p.alignment = align
    return p


def heading(doc, text, before=10):
    return para(doc, text, bold=True, before=before, after=4, keep_next=True)


def label_item(doc, label, text, style="List Bullet", after=2):
    p = para(doc, style=style, after=after)
    set_run_font(p.add_run(label + ": "), bold=True)
    set_run_font(p.add_run(text))
    return p


def page_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_break(WD_BREAK.PAGE)


def remove_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def key_value_table(doc, rows, widths):
    table = doc.add_table(rows=len(rows), cols=2)
    remove_borders(table)
    table.autofit = False
    for col, width in zip(table.columns, widths):
        col.width = width
    for row, (key, value) in zip(table.rows, rows):
        for cell, width, text, bold in ((row.cells[0], widths[0], key, True),
                                        (row.cells[1], widths[1], value, False)):
            cell.width = width
            lines = text.split("\n")
            p = cell.paragraphs[0]
            for i, line in enumerate(lines):
                if i:
                    p = cell.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                set_run_font(p.add_run(line), bold=bold)
            p.paragraph_format.space_after = Pt(4)
    return table


def build_cover(doc):
    if LOGO.exists():
        p = para(doc, before=36)
        p.add_run().add_picture(str(LOGO), width=Cm(4.2))
    para(doc, "Department of Applied Mathematics and Statistics (AMS)", after=0)
    para(doc, "Institute of Technology of Cambodia (ITC)", after=0)
    para(doc, "Final Project Proposal", bold=True, underline=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, before=48, after=24).runs[0].font.size = Pt(16)
    key_value_table(doc, COVER_FIELDS, (Cm(4.5), Cm(11.5)))


def build_description(doc):
    heading(doc, "Project Description", before=0).runs[0].font.size = Pt(14)

    heading(doc, "Problem Statement")
    para(doc, "Music platforms hold millions of songs, which makes it hard for listeners to "
         "find new music they will enjoy. Many simple recommenders need a full listening "
         "history or a user account before they give useful results, so new users or users "
         "who only know one favorite song or artist receive generic suggestions. A system "
         "that can work with whatever information the user provides would make music "
         "discovery easier.", after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    heading(doc, "Project Goal")
    para(doc, "To develop MusicMatch AI, a web-based music recommendation application that "
         "suggests songs using hybrid filtering. The application will combine "
         "popularity-based, collaborative and content-based methods, will be trained on the "
         "Last.fm 1K listening dataset, and will be deployed with Docker.",
         after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    heading(doc, "Objectives")
    for label, text in OBJECTIVES:
        label_item(doc, label, text)

    heading(doc, "Benefits")
    for text in BENEFITS:
        p = para(doc, text, style="List Number", after=2)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT


def build_methodology(doc):
    heading(doc, "Methodology / Activities", before=0).runs[0].font.size = Pt(14)
    para(doc, "The team will carry out the following planned activities:", after=4)
    for label, text in ACTIVITIES:
        label_item(doc, label, text, after=3)

    heading(doc, "Technology")
    for label, text in TECHNOLOGY:
        label_item(doc, label, text, after=0)

    para(doc, "Seen and Approved by Advisor", bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, before=30, after=0, keep_next=True)
    for _ in range(3):
        para(doc, "", after=0, keep_next=True)
    para(doc, "______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, keep_next=True)
    para(doc, "VANN Visal", align=WD_ALIGN_PARAGRAPH.RIGHT)


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Cm(2.54))

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = SIZE
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for name in ("List Bullet", "List Number"):
        doc.styles[name].font.name = FONT
        doc.styles[name].font.size = SIZE

    build_cover(doc)
    page_break(doc)
    build_description(doc)
    page_break(doc)
    build_methodology(doc)

    assert doc.sections[0].start_type in (WD_SECTION.NEW_PAGE, None)
    doc.core_properties.title = "MusicMatch AI – Final Project Proposal"
    doc.core_properties.author = "Team 6"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
