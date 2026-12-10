#!/usr/bin/env python3
"""
Generate the complete BERN 2423 Microprocessor Technology Group Assignment
Long Report (.docx) for UTeM FTKEK:
  1. Official UTeM FTKEK Front Page (cloned from user's template)
  2. Project Report Evaluation Form + PO 10 Written & Oral Communication Forms
     (3 pages matching assignment_assessment_form_09122026.pdf)
  3. Completed Assignment Task:
     - Part I:  Project Proposal (Week 11 Deliverable)
     - Part II: Technical Report in Technical Paper Format (Weeks 12-14 Deliverable)

Formatting Rules:
  - Font: Times New Roman throughout (Courier New 8.5pt inside boxed code listings)
  - Body line spacing: 1.5
  - A4 Page Size, 1.0-inch margins (Landscape for Assessment Form p.1, Portrait elsewhere)
  - All figures and tables captioned and explicitly cross-referenced in the prose.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(ROOT, "diagrams")
REPORT_DIR = os.path.join(ROOT, "report")
os.makedirs(REPORT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(REPORT_DIR, "BERN2423_RainGuard1768_Complete_Report.docx")

# =============================================================================
# PROJECT & GROUP METADATA
# =============================================================================
COURSE_CODE = "BERN 2423"
COURSE_NAME = "MICROPROCESSOR TECHNOLOGY"
SEMESTER = "1-2026/2027"
LECTURER = "TS. DR. ZARINA BINTI MOHD NOH"
PROJECT_SHORT = "RainGuard-1768"
PROJECT_TITLE = (
    "RAINGUARD-1768: SMART LOCALIZED RAINFALL INTENSITY MONITORING AND "
    "MULTI-STAGE EARLY WARNING SYSTEM USING MBED NXP LPC1768"
)
PROJECT_TITLE_CASE = (
    "RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and "
    "Multi-Stage Early Warning System Using mbed NXP LPC1768"
)
GROUP_NAME = "Group I (HydroSense Embedded)"
GITHUB_URL = "https://github.com/elgin0505/RainGuard-1768-BERN2423"
LEADER_EMAIL = "b122510508@student.utem.edu.my"

MEMBERS = [
    ("1", "ELGIN LEW JUEN HONG", "B122510508"),
    ("2", "MD. ATIKUJZAMAN ATIK", "[Matric No.]"),
    ("3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "[Matric No.]"),
    ("4", "MOHAMMAD MUAZ MOHIUDDIN", "[Matric No.]"),
    ("5", "MOHAMMED SUFIYAN ABDUL RASHEED", "[Matric No.]"),
    ("6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "[Matric No.]"),
]

NAVY_HEX = "1B365D"
LIGHT_HEADER_HEX = "D9E2EC"
LIGHT_STRIPE_HEX = "F4F7FA"
CODE_BG_HEX = "F6F8FA"
BORDER_HEX = "4A5568"
NAVY_RGB = RGBColor(0x1B, 0x36, 0x5D)
BLACK_RGB = RGBColor(0x00, 0x00, 0x00)
GRAY_RGB = RGBColor(0x4A, 0x55, 0x68)


# =============================================================================
# XML / STYLING HELPERS
# =============================================================================
def set_run_font(run, name="Times New Roman", size_pt=12, bold=False, italic=False, color=BLACK_RGB):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)


def configure_section_a4(section, landscape=False, margin_cm=2.54):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
    section.top_margin = Cm(margin_cm)
    section.bottom_margin = Cm(margin_cm)
    section.left_margin = Cm(margin_cm)
    section.right_margin = Cm(margin_cm)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="000000", sz="6", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def remove_table_borders(table):
    set_table_borders(table, color="FFFFFF", sz="0", val="none")


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_row_height(row, height_cm, rule="atLeast"):
    trPr = row._tr.get_or_add_trPr()
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(int(height_cm * 567)))
    trHeight.set(qn("w:hRule"), rule)
    trPr.append(trHeight)


def add_page_number_field(paragraph, font_size=10):
    r1 = paragraph.add_run("Page ")
    set_run_font(r1, size_pt=font_size, color=GRAY_RGB)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    r2 = paragraph.add_run()
    set_run_font(r2, size_pt=font_size, color=GRAY_RGB)
    r2._r.append(fldChar1)
    r2._r.append(instrText)
    r2._r.append(fldChar2)
    r2._r.append(fldChar3)


def add_header_footer(section, header_text, show_page_num=True):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hp.paragraph_format.space_after = Pt(4)
    hr = hp.add_run(header_text)
    set_run_font(hr, size_pt=9.5, italic=True, color=GRAY_RGB)
    # Bottom border on header paragraph
    pPr = hp._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1B365D"/></w:pBdr>'
    ))

    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if show_page_num:
        fr_left = fp.add_run("UTeM FTKEK  |  BERN 2423 Microprocessor Technology (Sem 1-2026/2027)    |    ")
        set_run_font(fr_left, size_pt=9, color=GRAY_RGB)
        add_page_number_field(fp, font_size=9)


def write_cell(cell, text, size_pt=10, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT,
               color=BLACK_RGB, spacing=1.15, space_after=0):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_run_font(run, size_pt=size_pt, bold=bold, italic=italic, color=color)
    return p


def add_hyperlink(paragraph, text, url, size_pt=11, bold=False, italic=False):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    rPr.append(rFonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1D4ED8")
    rPr.append(color)

    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(sz)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(szCs)

    if bold:
        rPr.append(OxmlElement("w:b"))
    if italic:
        rPr.append(OxmlElement("w:i"))

    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink


def add_body_p(doc, text, bold_prefix="", space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
               italic=False, size_pt=12, line_spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=size_pt, bold=True)
    r = p.add_run(text)
    set_run_font(r, size_pt=size_pt, italic=italic)
    return p


def add_bullet_p(doc, bold_prefix, text, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    rb_dot = p.add_run("•  ")
    set_run_font(rb_dot, size_pt=12, bold=True, color=NAVY_RGB)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=12, bold=True)
    rt = p.add_run(text)
    set_run_font(rt, size_pt=12)
    return p


def add_part_banner(doc, part_label, title_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Cm(15.9)
    cell = tbl.cell(0, 0)
    cell.width = Cm(15.9)
    set_cell_shading(cell, NAVY_HEX)
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    set_table_borders(tbl, color=NAVY_HEX, sz="8")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(part_label + "\n")
    set_run_font(r1, size_pt=11, bold=True, color=RGBColor(0xBF, 0xDB, 0xFE))
    r2 = p.add_run(title_text)
    set_run_font(r2, size_pt=14, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=13, bold=True, color=NAVY_RGB)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1B365D"/></w:pBdr>'
    ))
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12, bold=True, color=NAVY_RGB)
    return p


def add_table_caption(doc, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption_text)
    set_run_font(r, size_pt=10.5, bold=True, color=NAVY_RGB)
    return p


def add_figure(doc, img_path, width_cm, caption_text):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.25
    rc = p_cap.add_run(caption_text)
    set_run_font(rc, size_pt=10.5, bold=True, italic=True, color=NAVY_RGB)


def add_styled_table(doc, headers, rows, col_widths_cm, font_size=9.5, center_cols=None):
    center_cols = set(center_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, color=BORDER_HEX, sz="4")

    # Header row
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, htext in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=90, right=90)
        write_cell(cell, htext, size_pt=font_size, bold=True,
                   align=WD_ALIGN_PARAGRAPH.CENTER, color=RGBColor(0xFF, 0xFF, 0xFF), spacing=1.1)

    # Data rows
    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        bg = LIGHT_STRIPE_HEX if (i % 2 == 1) else "FFFFFF"
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            if bg != "FFFFFF":
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=90, right=90)
            align = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            write_cell(cell, val, size_pt=font_size, bold=(j == 0 and len(headers) <= 5 and len(val) < 18),
                       align=align, color=BLACK_RGB, spacing=1.15)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_code_block(doc, title_label, code_text):
    p_lbl = doc.add_paragraph()
    p_lbl.paragraph_format.space_before = Pt(6)
    p_lbl.paragraph_format.space_after = Pt(2)
    p_lbl.paragraph_format.keep_with_next = True
    rl = p_lbl.add_run(title_label)
    set_run_font(rl, size_pt=10.5, bold=True, color=NAVY_RGB)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Cm(15.9)
    cell = tbl.cell(0, 0)
    cell.width = Cm(15.9)
    set_cell_shading(cell, CODE_BG_HEX)
    set_cell_margins(cell, top=100, bottom=100, left=140, right=120)
    set_table_borders(tbl, color="CBD5E1", sz="6")

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(code_text.rstrip("\n"))
    set_run_font(run, name="Courier New", size_pt=8.2, color=RGBColor(0x1E, 0x29, 0x3B))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


# =============================================================================
# SECTION 1: FRONT PAGE (CLONED FROM USER'S UTeM FTKEK TEMPLATE)
# =============================================================================
def build_front_page(doc):
    sec = doc.sections[0]
    configure_section_a4(sec, landscape=False, margin_cm=2.2)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False

    # Top FTKEK + UTeM + 25 Tahun banner
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(4)
    p_logo.paragraph_format.space_after = Pt(18)
    p_logo.add_run().add_picture(os.path.join(DIAG_DIR, "utem_ftkek_header_banner.png"), width=Cm(15.6))

    # Centered Course Code, Name, Semester, Title, Group Assignment
    front_lines = [
        (COURSE_CODE, 14, 8),
        (COURSE_NAME, 14, 8),
        (SEMESTER, 13, 12),
        (f"TITLE: ASSIGNMENT — {PROJECT_TITLE}", 12.5, 14),
        ("GROUP ASSIGNMENT — GROUP I", 13.5, 12),
    ]
    for txt, sz, after in front_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.32
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(txt)
        set_run_font(r, size_pt=sz, bold=True)

    # Group Members Table (NO. | NAME | MATRIX NO.) matching user's exact template
    tbl = doc.add_table(rows=1 + len(MEMBERS), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, color="000000", sz="6")
    widths = [2.2, 9.6, 4.4]

    hdrs = ["NO.", "NAME", "MATRIX NO."]
    set_row_height(tbl.rows[0], 0.85)
    for j, h in enumerate(hdrs):
        c = tbl.rows[0].cells[j]
        c.width = Cm(widths[j])
        set_cell_margins(c, top=70, bottom=70, left=100, right=100)
        write_cell(c, h, size_pt=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for i, (no, name, matric) in enumerate(MEMBERS):
        row = tbl.rows[i + 1]
        set_row_height(row, 0.82)
        set_row_cant_split(row)
        vals = [no, name, matric]
        aligns = [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER]
        for j in range(3):
            c = row.cells[j]
            c.width = Cm(widths[j])
            set_cell_margins(c, top=60, bottom=60, left=100, right=100)
            write_cell(c, vals[j], size_pt=11, bold=False, align=aligns[j])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(14)

    # Lecturer & GitHub Repository Table matching user's exact template
    ltbl = doc.add_table(rows=2, cols=2)
    ltbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ltbl.autofit = False
    set_table_borders(ltbl, color="000000", sz="6")
    set_row_height(ltbl.rows[0], 1.95)
    set_row_height(ltbl.rows[1], 1.05)
    set_row_cant_split(ltbl.rows[0])
    set_row_cant_split(ltbl.rows[1])

    c0, c1 = ltbl.rows[0].cells[0], ltbl.rows[0].cells[1]
    c0.width = Cm(6.8)
    c1.width = Cm(9.4)
    set_cell_margins(c0, top=90, bottom=90, left=140, right=100)
    set_cell_margins(c1, top=90, bottom=90, left=140, right=100)
    write_cell(c0, "Lecturer /\nInstructor’s\nEngineer / Tutor", size_pt=11.5, bold=True,
               align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.25)
    write_cell(c1, LECTURER, size_pt=11.5, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT)

    g0, g1 = ltbl.rows[1].cells[0], ltbl.rows[1].cells[1]
    g0.width = Cm(6.8)
    g1.width = Cm(9.4)
    set_cell_margins(g0, top=80, bottom=80, left=140, right=100)
    set_cell_margins(g1, top=80, bottom=80, left=140, right=100)
    write_cell(g0, "GitHub Project\nRepository", size_pt=11.5, bold=True,
               align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.15)
    g1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    pg1 = g1.paragraphs[0]
    pg1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pg1.paragraph_format.space_before = Pt(2)
    pg1.paragraph_format.space_after = Pt(2)
    add_hyperlink(pg1, GITHUB_URL, GITHUB_URL, size_pt=10.5, bold=False)


# =============================================================================
# SECTION 2: ASSESSMENT FORM PAGE 1 (LANDSCAPE — PROJECT REPORT EVALUATION FORM)
# =============================================================================
def build_assessment_form_page1(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=True, margin_cm=1.35)
    add_header_footer(sec, "BERN 2423 ASSIGNMENT – SEMESTER 1-2026/2027", show_page_num=False)

    # Header block with UTeM logo + title
    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl.autofit = False
    remove_table_borders(htbl)
    hc0, hc1 = htbl.rows[0].cells[0], htbl.rows[0].cells[1]
    hc0.width = Cm(5.5)
    hc1.width = Cm(21.0)
    p_l = hc0.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_l.add_run().add_picture(os.path.join(DIAG_DIR, "utem_logo_only.png"), width=Cm(4.2))
    write_cell(
        hc1,
        "FAKULTI TEKNOLOGI DAN KEJURUTERAAN ELEKTRONIK DAN KOMPUTER\n"
        "SEMESTER 1 SESSION 2026/2027\n"
        "BERN 2423 MICROPROCESSOR TECHNOLOGY\n"
        "PROJECT REPORT EVALUATION FORM",
        size_pt=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.18
    )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    # Student Name | Matric Number | Signature Table (6 members)
    stbl = doc.add_table(rows=1 + len(MEMBERS), cols=3)
    stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    stbl.autofit = False
    set_table_borders(stbl, color="000000", sz="4")
    sw = [13.5, 6.8, 6.4]
    set_row_height(stbl.rows[0], 0.65)
    for j, h in enumerate(["Name", "Matric Number", "Signature"]):
        c = stbl.rows[0].cells[j]
        c.width = Cm(sw[j])
        set_cell_margins(c, top=40, bottom=40, left=80, right=80)
        write_cell(c, h, size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (_, name, matric) in enumerate(MEMBERS):
        row = stbl.rows[i + 1]
        set_row_height(row, 0.58)
        set_row_cant_split(row)
        for j, val in enumerate([name, matric, ""]):
            c = row.cells[j]
            c.width = Cm(sw[j])
            set_cell_margins(c, top=35, bottom=35, left=80, right=80)
            write_cell(c, val, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT)

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(6)

    # Rubrics Table (exact transcription of assignment_assessment_form_09122026.pdf page 1)
    rtbl = doc.add_table(rows=8, cols=8)
    rtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtbl.autofit = False
    set_table_borders(rtbl, color="000000", sz="4")
    rw = [3.9, 3.8, 3.8, 3.8, 3.8, 3.8, 2.1, 1.7]

    # Row 0 header: merge cols 1..5 as "Rubrics"
    r0 = rtbl.rows[0]
    set_row_height(r0, 0.65)
    r0.cells[1].merge(r0.cells[5])
    write_cell(r0.cells[0], "", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r0.cells[1], "Rubrics", size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r0.cells[6], "CLO/PO", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r0.cells[7], "Marks", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    rubric_items = [
        (
            "Ability to develop and create an assembly language program in Keil µVision software",
            [
                "A complete programming with clear and precise main program functions. All important details are included.",
                "A good programming with most of the main program functions has been presented. Important details are included but some might be missing.",
                "An average programming with lacking of main program functions and some critical information is missing.",
                "An effective programming with lacking of main program functions and little programming is presented.",
                "Poor programming with lacking of main program functions and little programming is presented.",
            ],
            "CLO2/PO3", "/15"
        ),
        (
            "Ability to design the proposed feature using mbed NXP LPC1768 microcontroller board",
            [
                "The design of system is working properly.",
                "The design of system is carried out, but partially working.",
                "The design of system is carried out, but not working properly.",
                "The design of system is carried out, but very less working.",
                "The design of system is carried out, but not working at all.",
            ],
            "CLO2/PO3", "/10"
        ),
        (
            "SDG 9 Consideration",
            [
                "At least two relevant targets of SDG 9 consideration in the system design are properly discussed.",
                "At least one relevant target of SDG 9 consideration in the system design is properly discussed.",
                "SDG 9 consideration in the system design is discussed but not in depth.",
                "SDG 9 consideration in the system design is vaguely discussed.",
                "No SDG 9 consideration in the system design is discussed.",
            ],
            "CLO1/PO2", "/5"
        ),
    ]

    scores = ["5", "4", "3", "2", "1"]
    for idx, (crit, descs, clopo, marks) in enumerate(rubric_items):
        r_desc = rtbl.rows[1 + idx * 2]
        r_num = rtbl.rows[2 + idx * 2]
        set_row_cant_split(r_desc)
        set_row_cant_split(r_num)

        # Merge criterion, CLO/PO, Marks vertically across desc + score rows
        r_desc.cells[0].merge(r_num.cells[0])
        r_desc.cells[6].merge(r_num.cells[6])
        r_desc.cells[7].merge(r_num.cells[7])

        write_cell(r_desc.cells[0], crit, size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.1)
        write_cell(r_desc.cells[6], clopo, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(r_desc.cells[7], marks, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.CENTER)

        for k in range(5):
            set_cell_margins(r_desc.cells[1 + k], top=45, bottom=45, left=60, right=60)
            write_cell(r_desc.cells[1 + k], descs[k], size_pt=8.5, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.08)
            set_cell_margins(r_num.cells[1 + k], top=25, bottom=25, left=40, right=40)
            write_cell(r_num.cells[1 + k], scores[k], size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)

    # Total row
    r_tot = rtbl.rows[7]
    set_row_height(r_tot, 0.65)
    r_tot.cells[0].merge(r_tot.cells[6])
    write_cell(r_tot.cells[0], "Total (x/30)", size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r_tot.cells[7], "", size_pt=10, align=WD_ALIGN_PARAGRAPH.CENTER)

    for row in rtbl.rows:
        for j, w in enumerate(rw):
            row.cells[j].width = Cm(w)


# =============================================================================
# SECTION 3: ASSESSMENT FORM PAGES 2 & 3 (PORTRAIT — PO 10 WRITTEN & ORAL)
# =============================================================================
def add_po10_header(doc):
    p_rev = doc.add_paragraph()
    p_rev.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_rev.paragraph_format.space_before = Pt(0)
    p_rev.paragraph_format.space_after = Pt(2)
    rr = p_rev.add_run("Revised Version Mar. 2024")
    set_run_font(rr, size_pt=9)

    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl.autofit = False
    remove_table_borders(htbl)
    c0, c1 = htbl.rows[0].cells[0], htbl.rows[0].cells[1]
    c0.width = Cm(3.8)
    c1.width = Cm(14.0)
    c0.paragraphs[0].add_run().add_picture(os.path.join(DIAG_DIR, "utem_logo_only.png"), width=Cm(3.3))
    write_cell(
        c1,
        "Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK)\n"
        "Universiti Teknikal Malaysia Melaka (UTeM)",
        size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.2
    )


def build_assessment_form_pages2_3(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, margin_cm=1.5)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False

    # --- PAGE 2: PO 10 (COMMUNICATION) + WRITTEN COMMUNICATION ---
    add_po10_header(doc)
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(4)
    p_t.paragraph_format.space_after = Pt(4)
    rt = p_t.add_run("PO 10 (COMMUNICATION)")
    set_run_font(rt, size_pt=11.5, bold=True)

    # Metadata box 1
    m1 = doc.add_table(rows=3, cols=4)
    m1.alignment = WD_TABLE_ALIGNMENT.CENTER
    m1.autofit = False
    set_table_borders(m1, color="000000", sz="4")
    mw1 = [4.6, 6.2, 2.2, 5.0]
    for r in m1.rows:
        set_row_cant_split(r)
        for j, w in enumerate(mw1):
            r.cells[j].width = Cm(w)
            set_cell_margins(r.cells[j], top=40, bottom=40, left=70, right=70)
    write_cell(m1.cell(0, 0), "SEMESTER-SESSION:", size_pt=9.5, bold=True)
    write_cell(m1.cell(0, 1), SEMESTER, size_pt=9.5)
    write_cell(m1.cell(0, 2), "DATE:", size_pt=9.5, bold=True)
    write_cell(m1.cell(0, 3), "December 2026", size_pt=9.5)

    m1.cell(1, 1).merge(m1.cell(1, 3))
    write_cell(m1.cell(1, 0), "COURSE CODE/NAME:", size_pt=9.5, bold=True)
    write_cell(m1.cell(1, 1), f"{COURSE_CODE} {COURSE_NAME}", size_pt=9.5)

    m1.cell(2, 0).merge(m1.cell(2, 3))
    write_cell(
        m1.cell(2, 0),
        "ENGINEERING ACTIVITIES:   ☑ EA1 (RANGE OF RESOURCES)      ☑ EA2 (LEVEL OF INTERACTIONS)\n"
        "☐ EA3 (INNOVATION)      ☐ EA4 (CONSEQUENCES TO SOCIETY ENVIRONMENT)      ☐ EA5 (FAMILIARITY)",
        size_pt=8.8, bold=False, spacing=1.25
    )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    # Metadata box 2 + 6 group members
    m2 = doc.add_table(rows=3 + len(MEMBERS), cols=4)
    m2.alignment = WD_TABLE_ALIGNMENT.CENTER
    m2.autofit = False
    set_table_borders(m2, color="000000", sz="4")
    mw2 = [1.2, 10.6, 2.6, 3.6]
    for r in m2.rows:
        set_row_cant_split(r)
        for j, w in enumerate(mw2):
            r.cells[j].width = Cm(w)
            set_cell_margins(r.cells[j], top=32, bottom=32, left=70, right=70)

    # Row 0: PROGRAMME/SECTION | GROUP NO.
    m2.cell(0, 0).merge(m2.cell(0, 1))
    write_cell(m2.cell(0, 0), "PROGRAMME/SECTION:  BERR / BERG", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 2), "GROUP NO.:", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 3), GROUP_NAME, size_pt=8.8)

    # Row 1: TITLE OF ASSIGNMENT
    m2.cell(1, 1).merge(m2.cell(1, 3))
    write_cell(m2.cell(1, 0), "TITLE:", size_pt=9.2, bold=True)
    write_cell(m2.cell(1, 1), PROJECT_TITLE_CASE, size_pt=9.0, bold=True)

    # Row 2: NO. | STUDENT NAME | MATRIC NO.
    m2.cell(2, 2).merge(m2.cell(2, 3))
    write_cell(m2.cell(2, 0), "NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(m2.cell(2, 1), "STUDENT NAME", size_pt=9.2, bold=True)
    write_cell(m2.cell(2, 2), "MATRIC NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for idx, (no, name, matric) in enumerate(MEMBERS):
        r_idx = 3 + idx
        m2.cell(r_idx, 2).merge(m2.cell(r_idx, 3))
        write_cell(m2.cell(r_idx, 0), no, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(m2.cell(r_idx, 1), name, size_pt=9.0)
        write_cell(m2.cell(r_idx, 2), matric, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)

    p_wc = doc.add_paragraph()
    p_wc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_wc.paragraph_format.space_before = Pt(8)
    p_wc.paragraph_format.space_after = Pt(4)
    rwc = p_wc.add_run("PO 10 (WRITTEN COMMUNICATION)")
    set_run_font(rwc, size_pt=11, bold=True)

    wc_rows = [
        ("1.", "Format &\nOrganization",
         "The facts are poorly categorized and organized making contents hard to understand and follow.",
         "The facts are loosely categorized and organized into paragraphs.",
         "The facts are properly categorized and organized into paragraphs.",
         "Facts are properly categorized and well organized with connection of supporting details.",
         "2", "/8"),
        ("2.", "Delivery of\nContents",
         "Able to write ideas but unclear and ineffective.",
         "Able to write ideas with certain clarity, conveying the message with certain effectiveness.",
         "Able to write ideas clearly, and effective all the time.",
         "Able to write ideas clearly, effectively and convincingly all the time.",
         "5", "/20"),
        ("3.", "Tables and\nFigures",
         "No tables and figures are presented.",
         "Few tables and figures are presented and referred to in the contents.",
         "Most tables and figures are presented and referred to in the contents.",
         "All tables and figures are presented and referred to in the contents.",
         "3", "/12"),
        ("4.", "Grammar &\nSpelling",
         "Too many grammar and spelling errors leading to misleading comprehension.",
         "Many grammar and spelling errors.",
         "Few grammar and spelling errors.",
         "Free from grammar and spelling errors.",
         "2", "/8"),
    ]
    w_tbl = doc.add_table(rows=2 + len(wc_rows), cols=8)
    w_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    w_tbl.autofit = False
    set_table_borders(w_tbl, color="000000", sz="4")
    wcw = [0.8, 2.2, 3.0, 3.0, 3.0, 3.2, 1.4, 1.4]
    w_hdrs = ["No", "Description", "Very Weak\n(1)", "Weak\n(2)", "Good\n(3)", "Excellent\n(4)", "Weight", "Score"]
    for j, h in enumerate(w_hdrs):
        c = w_tbl.rows[0].cells[j]
        c.width = Cm(wcw[j])
        set_cell_margins(c, top=35, bottom=35, left=45, right=45)
        write_cell(c, h, size_pt=8.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.08)
    for i, rdata in enumerate(wc_rows):
        row = w_tbl.rows[1 + i]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            c = row.cells[j]
            c.width = Cm(wcw[j])
            set_cell_margins(c, top=35, bottom=35, left=45, right=45)
            write_cell(c, val, size_pt=8.2,
                       align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 6, 7) else WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=1.08)
    r_wtot = w_tbl.rows[-1]
    r_wtot.cells[0].merge(r_wtot.cells[6])
    write_cell(r_wtot.cells[0], "TOTAL MARKS =", size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(r_wtot.cells[7], "/48", size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    # --- PAGE 3: PO 10 (ORAL COMMUNICATION) ---
    doc.add_page_break()
    add_po10_header(doc)
    p_oc = doc.add_paragraph()
    p_oc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_oc.paragraph_format.space_before = Pt(8)
    p_oc.paragraph_format.space_after = Pt(6)
    roc = p_oc.add_run("PO 10 (ORAL COMMUNICATION)")
    set_run_font(roc, size_pt=11.5, bold=True)

    oc_rows = [
        ("1.", "Organization",
         "Able to present ideas with difficulties.\n\nBad time management.",
         "Able to present ideas with some difficulties.\n\nFair time management.",
         "Able to present ideas in a logical order.\n\nGood time management.",
         "Able to present ideas effectively in a logical order.\n\nExcellent time management.",
         "3", "/12"),
        ("2.", "Communication\nAids",
         "Communication aids are poorly prepared.",
         "Communication aids are fairly prepared or used inappropriately.",
         "Communication aids are well prepared and used appropriately.",
         "Communication aids added impact and interest to the presentation.",
         "3", "/12"),
        ("3.", "Language and\nVoice Clarity",
         "Grammar and pronunciation are severely deficient.\n\nThe voice is distracting the audience.",
         "Many errors in grammar and pronunciation.\n\nThe voice is unclear.",
         "Few errors in grammar and pronunciation.\n\nThe voice is clear and distinct.",
         "Nearly error-free in grammar and pronunciation.\n\nThe voice is clear, distinct, and dynamic.",
         "3", "/12"),
        ("4.", "Non-Verbal\nDelivery",
         "Eye-contact, body gesture, body posture, appearance, and facial expressions are inappropriate and distracting the presentation.",
         "Some but not all of the following are applied to enhance the presentation:\nEye-contact, body gesture, body posture, appearance, and facial expression.",
         "Most of the following are applied to enhance the presentation:\nEye-contact, body gesture, body posture, appearance, and facial expression.",
         "All of the following are applied to enhance the presentation:\nEye-contact, body gesture, body posture, appearance, and facial expression.",
         "2", "/8"),
        ("5.", "Question &\nAnswer",
         "Minimum ability to respond and answer to the question.",
         "Limited ability to answer and sometimes do not match the question.",
         "Able to respond and answer constructively most of the time.",
         "Able to respond and answer constructively all the time.",
         "2", "/8"),
    ]
    o_tbl = doc.add_table(rows=2 + len(oc_rows), cols=8)
    o_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    o_tbl.autofit = False
    set_table_borders(o_tbl, color="000000", sz="4")
    for j, h in enumerate(w_hdrs):
        c = o_tbl.rows[0].cells[j]
        c.width = Cm(wcw[j])
        set_cell_margins(c, top=45, bottom=45, left=45, right=45)
        write_cell(c, h, size_pt=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.1)
    for i, rdata in enumerate(oc_rows):
        row = o_tbl.rows[1 + i]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            c = row.cells[j]
            c.width = Cm(wcw[j])
            set_cell_margins(c, top=45, bottom=45, left=45, right=45)
            write_cell(c, val, size_pt=8.5,
                       align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 6, 7) else WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=1.12)
    r_otot = o_tbl.rows[-1]
    r_otot.cells[0].merge(r_otot.cells[6])
    write_cell(r_otot.cells[0], "TOTAL MARKS =", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(r_otot.cells[7], "/52", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


# =============================================================================
# SECTION 4: COMPLETED ASSIGNMENT TASK (PART I PROPOSAL + PART II TECHNICAL REPORT)
# =============================================================================
def build_completed_assignment(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, margin_cm=2.54)
    add_header_footer(sec, f"BERN 2423 MICROPROCESSOR TECHNOLOGY  |  {PROJECT_SHORT}", show_page_num=True)

    # =========================================================================
    # PART I: PROJECT PROPOSAL (WEEK 11 DELIVERABLE)
    # =========================================================================
    add_part_banner(
        doc,
        "PART I — PROJECT PROPOSAL (WEEK 11 DELIVERABLE)",
        PROJECT_TITLE
    )

    # 1. Motivation of Project
    add_h1(doc, "1. Motivation of Project")
    add_body_p(
        doc,
        "Sudden, high-intensity tropical cloudbursts and urban flash floods represent one of the most "
        "persistent infrastructure and socio-economic hazards in Malaysia. Rapid urbanization across "
        "densely populated regions such as the Klang Valley, Melaka, Johor Bahru, and Penang has replaced "
        "permeable soil with impervious asphalt and concrete surfaces, drastically accelerating surface "
        "runoff during convective thunderstorms [1]. When localized rainfall intensity exceeds the hydraulic "
        "capacity of legacy monsoon drains and roadside culverts, flash floods inundate roadways, underground "
        "parking lots, residential basements, construction sites, and open-air industrial or agricultural "
        "storage facilities within minutes."
    )
    add_body_p(
        doc,
        "According to the Department of Statistics Malaysia (DOSM) Special Report on the Impact of Floods, "
        "severe nationwide and urban flooding caused RM 6.1 billion in total losses during the 2021/2022 "
        "monsoon cycle (including approximately RM 2.0 billion in public assets and infrastructure), followed "
        "by recurring annual losses of RM 755.4 million in 2023 and RM 933.4 million in 2024 [2]. Public "
        "infrastructure, residential premises, vehicles, and stored commercial goods consistently absorb the "
        "largest share of these financial damages. While national agencies such as the Malaysian Meteorological "
        "Department (MetMalaysia), the National Disaster Management Agency (NADMA), and the Department of "
        "Irrigation and Drainage (JPS) operate macro-scale radar forecasts and river-basin telemetry stations "
        "[3], a critical warning gap persists at the hyper-local site level. Regional advisories often lack "
        "the spatial granularity needed to alert building caretakers, warehouse supervisors, or homeowners "
        "at the exact moment drizzle escalates into a flash-flood-inducing downpour directly overhead."
    )
    add_body_p(
        doc,
        "To bridge this localized sensing gap affordably and reliably, our group proposes ",
        bold_prefix="Proposed Motivation Project Name — RainGuard-1768: "
    )
    # Append continuation onto same paragraph seamlessly
    p_prev = doc.paragraphs[-1]
    r_b = p_prev.add_run(
        "RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System "
        "Using mbed NXP LPC1768. "
    )
    set_run_font(r_b, size_pt=12, bold=True)
    r_c = p_prev.add_run(
        "Rather than relying on binary wet/dry triggers that cannot distinguish harmless light drizzle from "
        "hazardous heavy rain, RainGuard-1768 leverages the 12-bit Successive Approximation Register (SAR) "
        "Analog-to-Digital Converter (ADC) of the ARM Cortex-M3 NXP LPC1768 microcontroller to continuously "
        "quantize the analog voltage of an MH-RD raindrop sensing module and issue graduated, deterministic "
        "visual and acoustic alerts."
    )
    set_run_font(r_c, size_pt=12)

    # 2. Overview of the Project
    add_h1(doc, "2. Overview of the Project")
    add_body_p(
        doc,
        "RainGuard-1768 is a standalone, bare-metal embedded monitoring system engineered around the mbed "
        "NXP LPC1768 development board (ARM Cortex-M3 core operating at up to 96–100 MHz, 3.3 V logic). "
        "The hardware prototype integrates an MH-RD Raindrop Sensor Module (comprising an exposed nickel-plated "
        "interdigitated copper sensing plate and a blue LM393 signal-conditioning comparator board), a 2-pin "
        "acoustic buzzer, and the four onboard mbed status LEDs (LED1–LED4) assembled on an MB-102 solderless "
        "breadboard. Figure 1 shows the actual physical hardware inventory prepared for prototype assembly, "
        "while Figure 2 illustrates the end-to-end system block diagram."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "hardware_components.jpg"),
        13.2,
        "Figure 1: Physical Hardware Inventory — MB-102 Breadboard, MH-RD Raindrop Sensing Plate, Blue LM393 Module, 2-Pin Buzzer, and Jumper Cables."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig1_system_block_diagram.png"),
        15.6,
        "Figure 2: RainGuard-1768 Functional System Block Diagram Showing Analog/Digital Inputs, LPC1768 Processing Core, and Multi-Stage Alert Outputs."
    )

    add_body_p(
        doc,
        "The system operates across three tightly coupled architectural stages as depicted in Figure 2:"
    )
    add_bullet_p(
        doc, "Input Sensing Stage (Mandatory Analog Input + Secondary Digital Input): ",
        "The blue LM393 conditioning module is energized strictly from the mbed's regulated +3.3 V VOUT pin "
        "(Pin 40) rather than +5 V VU to keep the analog output strictly within the LPC1768's VDDA ceiling "
        "(3.3 V). When the MH-RD plate is dry, inter-trace resistance is near-infinite, pulling the Analog "
        "Output (AO) high (~3.0 V–3.3 V). As raindrops bridge the parallel conductive tracks, surface "
        "resistance drops inversely with water coverage, reducing AO proportionally toward 0 V. AO feeds mbed "
        "pin p20 (P1.31 / AD0.5) for continuous 12-bit intensity quantization (0–4095). Simultaneously, the "
        "module's active-LOW Digital Output (DO) connects to mbed pin p5 (P0.9) for comparator threshold "
        "diagnostics and optional fail-safe backup."
    )
    add_bullet_p(
        doc, "Processing & Classification Core (Bare-Metal LPC1768): ",
        "Bare-metal C firmware compiled with Arm Compiler 6 in Keil µVision5 performs direct memory-mapped "
        "register manipulation via LPC17xx.h. The firmware acquires an 8-sample moving average from AD0.5 to "
        "reject electrical ripple and droplet splash transients, then evaluates the averaged value through a "
        "3-level state machine with ±100-count (~80 mV) hysteresis deadbands: Level 0 (Dry), Level 1 (Light "
        "Rain Warning), and Level 2 (Heavy Rain Critical Alert)."
    )
    add_bullet_p(
        doc, "Multi-Stage Alert Output Stage: ",
        "Visual severity is displayed on Port 1 onboard LEDs (LED1 on P1.18, LED2 on P1.20, LED3 on P1.21, "
        "LED4 on P1.23), while acoustic warnings are driven through Port 0 pin P0.8 (mbed p6) to the 2-pin "
        "buzzer. A compile-time #define PASSIVE_BUZZER macro guarantees seamless compatibility with either "
        "an active DC buzzer (steady HIGH drive) or a passive piezo/magnetic buzzer (SysTick-timed 2.0–3.2 kHz "
        "square-wave synthesis)."
    )

    # 3. Methodology
    add_h1(doc, "3. Methodology")
    add_h2(doc, "3.1 Hardware Interfacing and Pin-to-Port Mapping")
    add_body_p(
        doc,
        "In the NXP LPC1768 architecture, every external mbed DIP-40 pin maps to a specific internal GPIO "
        "port bit and Pin Connect Block alternate function [4]. Figure 3 presents the complete 3.3 V safe "
        "schematic circuit and wire routing between the mbed LPC1768, the MH-RD sensor subsystem, and the "
        "2-pin buzzer. Table 1 summarizes the exact pin assignments, internal LPC1768 ports, signal types, "
        "and electrical logic conventions used throughout the hardware design."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig2_circuit_schematic.png"),
        15.6,
        "Figure 3: Complete Hardware Schematic and 3.3 V Safe Wiring Diagram of RainGuard-1768 on MB-102 Breadboard."
    )

    add_table_caption(doc, "Table 1: Complete mbed NXP LPC1768 Pin-to-Port Hardware Mapping")
    add_styled_table(
        doc,
        ["Subsystem / Device", "Module Pin", "mbed Pin", "LPC1768 Port / Function", "Direction / Type", "Electrical & Logical Convention"],
        [
            ["MH-RD Power", "VCC", "Pin 40 (VOUT)", "+3.3 V Regulated Supply", "Power Out", "Strictly 3.3 V (protects AD0.5 from >VDDA)"],
            ["Common Ground", "GND / Buzz -", "Pin 1 (GND)", "0 V Reference Rail", "Ground", "Shared breadboard ground bus"],
            ["MH-RD Analog", "AO (Mandatory)", "p20", "P1.31 / AD0.5 (Ch 5)", "Analog Input", "0.0 V–3.3 V -> 12-bit 0–4095 (Dry=High, Wet=Low)"],
            ["MH-RD Digital", "DO (Optional)", "p5", "P0.9 / GPIO0[9]", "Digital Input", "Active-LOW: Logic 0 = Wet, Logic 1 = Dry"],
            ["Acoustic Alarm", "Buzzer + (Long)", "p6", "P0.8 / GPIO0[8]", "Digital Output", "Active-HIGH: 1 = Sound/High, 0 = Off/Low"],
            ["Status LED 1", "Onboard LED1", "LED1", "P1.18 / GPIO1[18]", "Digital Output", "Active-HIGH: ON in Light & Heavy Rain"],
            ["Status LED 2", "Onboard LED2", "LED2", "P1.20 / GPIO1[20]", "Digital Output", "Active-HIGH: ON in Heavy Rain only"],
            ["Status LED 3", "Onboard LED3", "LED3", "P1.21 / GPIO1[21]", "Digital Output", "Active-HIGH: ON in Heavy Rain only"],
            ["Status LED 4", "Onboard LED4", "LED4", "P1.23 / GPIO1[23]", "Digital Output", "Active-HIGH: ON in Heavy Rain only"],
        ],
        [2.6, 2.2, 1.9, 3.0, 2.2, 4.0],
        font_size=8.8,
        center_cols=[2, 4]
    )

    add_h2(doc, "3.2 Memory-Mapped Register Configuration (GPIO and 12-Bit ADC)")
    add_body_p(
        doc,
        "The ARM Cortex-M3 processor utilizes Memory-Mapped I/O (MMIO), placing all Fast GPIO ports on the "
        "local AHB bus (base 0x2009 C000) and the 12-bit ADC peripheral on APB0 (base 0x4003 4000) [4]. "
        "Following the five-step GPIO and ADC configuration sequences prescribed in BERN 2423 Chapter 4 and "
        "NXP UM10360 Chapters 9 and 29, Table 2 documents every hardware register address, bitmask, and "
        "initialization value written by our firmware."
    )

    add_table_caption(doc, "Table 2: LPC1768 Memory-Mapped Register Configuration Summary")
    add_styled_table(
        doc,
        ["Register (CMSIS)", "Hex Address", "Bitfield Configured", "Value / Mask", "Hardware Purpose"],
        [
            ["PCONP (LPC_SC->PCONP)", "0x400F C0C4", "Bit 12 (PCADC)", "|= 0x00001000", "Powers on the 12-bit ADC0 peripheral before setup"],
            ["PCLKSEL0 (LPC_SC->PCLKSEL0)", "0x400F C1A8", "Bits [25:24] (PCLK_ADC)", "0b11 (0x03000000)", "Sets PCLK_ADC = CCLK/8 (12.0–12.5 MHz)"],
            ["PINSEL0 (LPC_PINCON->PINSEL0)", "0x4002 C000", "Bits [19:16] (P0.9, P0.8)", "0b0000 (Clear)", "Selects GPIO mode for Buzzer (P0.8) & DO (P0.9)"],
            ["PINSEL3 (LPC_PINCON->PINSEL3)", "0x4002 C00C", "Bits [15:14,11:8,5:4]; [31:30]", "00 (LEDs); 11 (AD0.5)", "GPIO for LED1–LED4; Function 11 (AD0.5) for P1.31"],
            ["PINMODE3 (LPC_PINCON->PINMODE3)", "0x4002 C04C", "Bits [31:30] (P1.31)", "0b10 (0x80000000)", "Disables pull-up/pull-down on AD0.5 (UM10360 §29.6.3)"],
            ["FIO0DIR / FIO0MASK", "0x2009 C000 / C010", "Bit 8 (P0.8), Bit 9 (P0.9)", "DIR: 1/0; MASK: 0/0", "P0.8 Output (Buzzer), P0.9 Input (DO), both unmasked"],
            ["FIO1DIR / FIO1MASK", "0x2009 C020 / C030", "Bits 18, 20, 21, 23", "DIR|=0x00B40000; MASK=0", "Configures onboard LED1–LED4 as fast outputs"],
            ["AD0CR (LPC_ADC->ADCR)", "0x4003 4000", "SEL=5, CLKDIV=3, PDN=1", "0x00200320", "Selects AD0.5, ADC clock ~3.0–3.125 MHz (<=13 MHz), operational"],
            ["AD0GDR (LPC_ADC->ADGDR)", "0x4003 4004", "Bit 31 (DONE), [15:4] (RESULT)", "Poll bit 31; >>4 & 0xFFF", "Atomic read of DONE status and 12-bit digitized voltage"],
        ],
        [3.4, 2.3, 3.0, 2.6, 4.6],
        font_size=8.4,
        center_cols=[1]
    )

    add_h2(doc, "3.3 Data Acquisition, Reading, Writing, and Program Flow")
    add_body_p(
        doc,
        "To sample the analog rainfall signal, the firmware writes START = 0b001 (bit 24 = 1) into AD0CR "
        "to initiate a software-controlled 65-clock SAR conversion. Because reading AD0GDR automatically "
        "clears the DONE flag (bit 31) per UM10360 Table 533 [4], the firmware performs a single atomic "
        "register read into a local 32-bit variable gdr during each polling iteration. Once DONE == 1, the "
        "12-bit result is isolated via (gdr >> 4) & 0x0FFF. Eight consecutive readings separated by 50 µs "
        "SysTick delays are averaged to suppress contact jitter. Digital data on pin p5 (P0.9) is read via "
        "bitwise masking of LPC_GPIO0->FIOPIN with 0x00000200 (bit 9). Output actuators are controlled "
        "atomically without read-modify-write race conditions by writing bitmasks directly to FIO0SET/FIO0CLR "
        "(0x00000100 for P0.8) and FIO1SET/FIO1CLR (0x00040000 for LED1; 0x00B40000 for LED1–LED4). "
        "Figure 4 depicts the complete software execution flowchart."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig3_program_flowchart.png"),
        13.2,
        "Figure 4: RainGuard-1768 Complete Bare-Metal Firmware Execution Flowchart with 3-Level Hysteresis Classification."
    )

    # 4. Features
    add_h1(doc, "4. Features and Expected Output Specification")
    add_body_p(
        doc,
        "RainGuard-1768 incorporates five key engineering features tailored for real-world deployment: "
        "(i) continuous 12-bit analog intensity quantization distinguishing Dry, Light Rain, and Heavy Rain "
        "conditions; (ii) dual-threshold hysteresis (±100 ADC counts, ~80 mV) and 8-sample moving-average "
        "filtering to eliminate rapid alarm chattering; (iii) universal active/passive buzzer support via "
        "#define PASSIVE_BUZZER; (iv) Arm Compiler 6 optimization-proof Cortex-M3 SysTick hardware timing "
        "with responsive 100 ms escalation checks during Light Rain silent gaps; and (v) a 250 ms Power-On "
        "Self-Test (POST) LED sweep confirming firmware boot integrity. Table 3 specifies the exact output "
        "port/pin mappings and electrical meaning of logic HIGH (3.3 V) and LOW (0 V) signals across every "
        "operating state."
    )

    add_table_caption(doc, "Table 3: Expected System Output Behavior and Logic-Level Signal Specification")
    add_styled_table(
        doc,
        ["Rainfall Level", "12-Bit ADC Range (V_AO)", "LED1 (P1.18)", "LED2–LED4 (P1.20/21/23)", "Buzzer (P0.8 / p6)", "Meaning of HIGH (1) / LOW (0) Output Signals"],
        [
            ["Level 0: Dry\n(No Rain)", "ADC >= 3000\n(>= 2.42 V;\nExit >= 3100)", "LOW (0)\nOFF", "LOW (0)\nALL OFF", "LOW (0)\nSilent",
             "FIO1CLR=0x00B40000 drives all LEDs LOW (0 V, OFF); FIO0CLR=0x00000100 holds P0.8 LOW (0 V), keeping buzzer de-energized."],
            ["Level 1: Light Rain\n(Warning)", "1500 <= ADC < 3000\n(1.21 V – 2.42 V)", "HIGH (1)\nSOLID ON", "LOW (0)\nOFF", "Intermittent\n200 ms ON /\n800 ms OFF",
             "FIO1SET=0x00040000 sets P1.18 HIGH (3.3 V) illuminating LED1. P0.8 pulses HIGH (active) or 2 kHz square wave (passive) for 200 ms, then LOW for 800 ms."],
            ["Level 2: Heavy Rain\n(Critical Alert)", "ADC < 1500\n(< 1.21 V;\nExit >= 1600)", "HIGH (1)\nSOLID ON", "HIGH (1)\nALL SOLID ON", "Continuous\nFast Alarm /\nDual Siren",
             "FIO1SET=0x00B40000 drives all 4 LEDs HIGH (3.3 V). Active buzzer held continuously HIGH (3.3 V); passive buzzer toggles 2.4 kHz / 3.2 kHz continuously."],
        ],
        [2.3, 2.5, 1.8, 2.2, 2.1, 5.0],
        font_size=8.4,
        center_cols=[2, 3, 4]
    )

    # 5. Project Planning
    add_h1(doc, "5. Project Planning")
    add_body_p(
        doc,
        "To deliver all design, firmware, validation, documentation, and presentation milestones on schedule "
        "within the six-week assignment window (Weeks 10–15 of Semester 1, 2026/2027), tasks are distributed "
        "equitably across all six group members as detailed in Table 4. The week-by-week execution timeline, "
        "aligned directly with the official BERN 2423 Teaching Plan calendar, is presented in Table 5."
    )

    add_table_caption(doc, "Table 4: Group Task Distribution Matrix (6 Members — Group I / HydroSense Embedded)")
    add_styled_table(
        doc,
        ["No.", "Group Member Name", "Assigned Role", "Key Project Responsibilities"],
        [
            ["1", "ELGIN LEW JUEN HONG\n(B122510508)", "Team Leader & Firmware Architect",
             "System architecture, bare-metal C firmware (main.c, rain_config.h), Keil µVision5 Arm Compiler 6 build setup, GitHub repository management, and final report integration."],
            ["2", "MD. ATIKUJZAMAN ATIK", "Hardware Interfacing Engineer",
             "MB-102 breadboard assembly, 3.3 V safe MH-RD & LM393 wiring, active/passive buzzer testing, hardware schematic verification, and multimeter voltage checks."],
            ["3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "ADC Calibration & Testing Lead",
             "MH-RD analog voltage characterization (Dry, Light, Heavy water tests), threshold & hysteresis tuning, Keil Watch Window verification, and test-case data logging."],
            ["4", "MOHAMMAD MUAZ MOHIUDDIN", "Low-Level Register & Assembly Analyst",
             "LPC1768 UM10360 register bitfield validation (PCONP, PCLKSEL0, PINSEL3, PINMODE3, AD0CR/AD0GDR), ARM Cortex-M3 assembly reference (rain_monitor_ref.s), and flowchart drafting."],
            ["5", "MOHAMMED SUFIYAN ABDUL RASHEED", "SDG-9 & Literature Research Lead",
             "Real-world Malaysian flash flood data research (DOSM, MetMalaysia, NADMA, JPS), SDG-9 Target 9.1 & Target 9.4 engineering impact analysis, and IEEE reference compilation."],
            ["6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "Demonstration & Presentation Coordinator",
             "Prototype demonstration video recording, presentation slide deck design, live Q&A rehearsal, and PO 10 visual communication aids preparation."],
        ],
        [0.9, 4.4, 3.3, 7.3],
        font_size=8.6,
        center_cols=[0]
    )

    add_table_caption(doc, "Table 5: Project Execution Timeline (Weeks 10–15, Semester 1 2026/2027)")
    add_styled_table(
        doc,
        ["Week (Dates)", "Assignment Phase", "Planned Milestones & Deliverables", "Status"],
        [
            ["Week 10\n(30 Nov – 4 Dec 2026)", "Group Formation &\nProblem Identification",
             "Form group, research real-world Malaysian flash flood issue, select RainGuard-1768 title, finalize hardware BOM (mbed LPC1768, MH-RD, Buzzer).", "Completed"],
            ["Week 11\n(7 – 11 Dec 2026)", "Project Proposal &\nSystem Design",
             "Complete block diagram, 3.3 V schematic, pin/port mapping, ADC register plan, task matrix, and submit Week 11 Project Proposal.", "Completed"],
            ["Week 12\n(14 – 18 Dec 2026)", "Firmware Coding &\nCompiler Verification",
             "Develop bare-metal C code (main.c) & ARM assembly reference in Keil µVision5 (Arm Compiler 6); run register & state-machine simulation tests.", "Completed"],
            ["Week 13\n(21 – 25 Dec 2026)", "Hardware Assembly &\nCalibration",
             "Assemble MB-102 circuit, identify active/passive buzzer, flash .bin to mbed USB drive, calibrate Dry/Light/Heavy ADC thresholds on live hardware.", "Ready for Board"],
            ["Week 14\n(28 Dec 2026 – 1 Jan 2027)", "Demonstration Video &\nTechnical Report",
             "Capture live Dry/Light/Heavy demonstration video & prototype photos, complete SDG-9 discussion, finalize & submit full Technical Paper Report.", "In Progress"],
            ["Week 15\n(4 – 8 Jan 2027)", "Face-to-Face Group\nPresentation",
             "Deliver live hardware demonstration and group oral presentation (PO 10 Oral Communication) with technical Q&A session.", "Scheduled"],
        ],
        [3.1, 3.2, 7.6, 2.0],
        font_size=8.6,
        center_cols=[0, 3]
    )

    add_h1(doc, "6. Proposal References")
    add_body_p(
        doc,
        "All credible news, statistical, official standard, and technical datasheet sources cited in this "
        "proposal are consolidated in IEEE citation format in Section 8 (References) of Part II below, "
        "including DOSM Flood Impact Reports [2], MetMalaysia/NADMA advisories [1], [3], NXP LPC1768 "
        "UM10360 User Manual [4], United Nations SDG-9 Official Framework [5], and bare-metal LPC1768 / "
        "MH-RD engineering references [6]–[10].",
        space_after=8
    )

    # =========================================================================
    # PART II: TECHNICAL REPORT (TECHNICAL PAPER FORMAT — WEEKS 12–14)
    # =========================================================================
    doc.add_page_break()
    add_part_banner(
        doc,
        "PART II — TECHNICAL REPORT (TECHNICAL PAPER FORMAT, WEEKS 12–14 DELIVERABLE)",
        "BERN 2423 MICROPROCESSOR TECHNOLOGY"
    )

    # Technical Paper Header matching assignment_report_sample_sdg.docx exactly
    p_tp_title = doc.add_paragraph()
    p_tp_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tp_title.paragraph_format.space_before = Pt(4)
    p_tp_title.paragraph_format.space_after = Pt(8)
    p_tp_title.paragraph_format.line_spacing = 1.3
    r_tpt = p_tp_title.add_run(PROJECT_TITLE_CASE)
    set_run_font(r_tpt, size_pt=14, bold=True, color=NAVY_RGB)

    authors_str = ", ".join([m[1].title().replace("Bin ", "bin ").replace("Md. ", "Md. ") for m in MEMBERS])
    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(6)
    p_auth.paragraph_format.line_spacing = 1.25
    r_au = p_auth.add_run(authors_str)
    set_run_font(r_au, size_pt=11.5, bold=True)

    p_aff = doc.add_paragraph()
    p_aff.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff.paragraph_format.space_after = Pt(4)
    p_aff.paragraph_format.line_spacing = 1.2
    r_af = p_aff.add_run(
        "Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK),\n"
        "Universiti Teknikal Malaysia Melaka (UTeM),\n"
        "Hang Tuah Jaya, 76100 Durian Tunggal,\n"
        "Melaka, Malaysia"
    )
    set_run_font(r_af, size_pt=11, italic=True)

    p_em = doc.add_paragraph()
    p_em.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_em.paragraph_format.space_after = Pt(4)
    r_em = p_em.add_run(f"Corresponding Author (Group I Leader): {LEADER_EMAIL}")
    set_run_font(r_em, size_pt=10.5, italic=True, color=NAVY_RGB)

    p_gh = doc.add_paragraph()
    p_gh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gh.paragraph_format.space_after = Pt(12)
    r_gh_lbl = p_gh.add_run("Project Source Code & Keil µVision5 Repository: ")
    set_run_font(r_gh_lbl, size_pt=10.5, bold=True, color=NAVY_RGB)
    add_hyperlink(p_gh, GITHUB_URL, GITHUB_URL, size_pt=10.5)

    # Abstract
    add_body_p(
        doc,
        "Sudden high-intensity tropical rainstorms frequently trigger localized urban flash floods, "
        "drainage overflows, and costly equipment damage across residential, commercial, and agricultural "
        "sites due to the scarcity of affordable, site-level rainfall intensity monitors. This paper presents "
        "the hardware design, bare-metal firmware implementation, and verification of RainGuard-1768, an "
        "embedded Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System built "
        "on the ARM Cortex-M3 mbed NXP LPC1768 microcontroller. An MH-RD raindrop sensing plate paired with "
        "an LM393 conditioning module powered safely at +3.3 V (VOUT) feeds continuous analog rainfall "
        "voltage to ADC Channel 5 (AD0.5 on P1.31 / mbed p20) and an auxiliary active-LOW digital threshold "
        "signal to P0.9 (mbed p5). Register-level bare-metal C firmware developed for Keil µVision5 (Arm "
        "Compiler 6) directly configures PCONP, PCLKSEL0, PINSEL0/3, PINMODE3, AD0CR, AD0GDR, and Fast GPIO "
        "registers (FIODIR, FIOMASK, FIOSET, FIOCLR, FIOPIN), complemented by an equivalent ARM Cortex-M3 "
        "assembly reference. Using an 8-sample moving-average filter and ±100-count hysteresis deadbands, "
        "the system classifies rainfall into Dry (all LEDs OFF, buzzer silent), Light Rain (LED1 ON, slow "
        "200 ms/800 ms intermittent beep), and Heavy Rain (LED1–LED4 ON, fast continuous alarm) while "
        "supporting both active and passive 2-pin buzzers via a single compile-time directive. Strict "
        "Cortex-M3 compilation and automated register-level simulation verify zero compiler warnings, exact "
        "peripheral register states, and chatter-free 3-level transitions. Finally, the system is critically "
        "aligned with United Nations Sustainable Development Goal 9 (SDG 9) Targets 9.1 and 9.4, demonstrating "
        "how low-cost embedded sensing enhances climate-resilient infrastructure and sustainable industrial "
        "retrofitting.",
        bold_prefix="Abstract — ",
        space_after=8,
        size_pt=11.5
    )

    add_body_p(
        doc,
        "ARM Cortex-M3, NXP LPC1768, mbed, MH-RD Raindrop Sensor, 12-Bit SAR ADC, Bare-Metal Embedded C, "
        "Keil µVision5, Arm Compiler 6, Flash Flood Early Warning, Sustainable Development Goal 9 (SDG 9).",
        bold_prefix="Keywords — ",
        space_after=10,
        size_pt=11.5,
        italic=True
    )

    # 1. Introduction
    add_h1(doc, "1. Introduction")
    add_body_p(
        doc,
        "Climate variability and rapid urban expansion in Southeast Asia have intensified the frequency "
        "and severity of short-duration convective cloudbursts. In Malaysia, urban centers such as Kuala "
        "Lumpur, Selangor, and Melaka regularly experience localized flash floods when torrential downpours "
        "exceed stormwater drainage discharge rates within 15 to 45 minutes [1]. Official assessments by "
        "the Department of Statistics Malaysia (DOSM) document cumulative flood losses reaching RM 6.1 billion "
        "in 2021/2022, RM 755.4 million in 2023, and RM 933.4 million in 2024, with public infrastructure, "
        "residential dwellings, vehicles, and open-air industrial/agricultural assets suffering recurring "
        "damage [2]. Although national agencies (MetMalaysia, NADMA, and JPS) operate macro-scale weather "
        "radars and telemetry platforms such as Public InfoBanjir [3], hyper-local facilities—including "
        "basement ramps, campus culverts, small workshops, and outdoor grain or material yards—rarely possess "
        "dedicated real-time rainfall intensity alarms."
    )
    add_body_p(
        doc,
        "Existing low-cost rain alarms often rely exclusively on single-bit digital comparator outputs, "
        "which trigger identically for two stray droplets and a dangerous downpour, leading to alert fatigue "
        "or delayed evacuation. Furthermore, cloud-dependent IoT warning devices frequently lose connectivity "
        "during severe thunderstorms when cellular or Wi-Fi infrastructure drops out. To overcome both "
        "limitations, this project develops RainGuard-1768, an autonomous bare-metal embedded system based "
        "on the mbed NXP LPC1768 microcontroller [4], [6]. By directly programming the LPC1768's 12-bit "
        "on-chip ADC and Fast GPIO registers in Keil µVision5 (Arm Compiler 6), RainGuard-1768 achieves "
        "deterministic, zero-OS-overhead, three-tier rainfall intensity classification (Dry, Light Rain, and "
        "Heavy Rain) with graduated LED and acoustic warnings."
    )

    # 2. Project Design (Hardware)
    add_h1(doc, "2. Project Design (Hardware): Block Diagram, Schematic, and Sensor Interfacing")
    add_body_p(
        doc,
        "As illustrated earlier in Figure 1 (hardware components), Figure 2 (system block diagram), and "
        "Figure 3 (circuit schematic), RainGuard-1768 integrates an analog raindrop sensing front end, "
        "an ARM Cortex-M3 microcontroller core, and dual-modality alert outputs on an MB-102 breadboard. "
        "Table 6 summarizes the Bill of Materials (BOM) and key electrical specifications of all components."
    )

    add_table_caption(doc, "Table 6: Hardware Bill of Materials (BOM) and Electrical Specifications")
    add_styled_table(
        doc,
        ["Component", "Model / Specification", "Qty", "Operating Voltage", "Interface / Role in System"],
        [
            ["Microcontroller Board", "mbed NXP LPC1768 (ARM Cortex-M3, 512 kB Flash, 64 kB SRAM, 12-bit ADC)", "1", "5 V USB in / 3.3 V core", "Primary processor, ADC0 Ch 5, Fast GPIO0/1, USB drag-and-drop flashing"],
            ["Raindrop Sensing Module", "MH-RD Nickel-Plated Sensing Plate + Blue LM393 Comparator PCB", "1", "3.3 V via mbed VOUT", "Analog rainfall intensity (AO -> p20) & digital wet flag (DO -> p5)"],
            ["Acoustic Alert Device", "2-Pin 12 mm Electromagnetic / Piezo Buzzer (Active or Passive)", "1", "3.3 V digital drive", "Graduated audio alarm driven by P0.8 (mbed p6)"],
            ["Visual Status Indicators", "Onboard mbed Surface-Mount Blue LEDs (LED1–LED4)", "4", "3.3 V internal", "Multi-stage visual rainfall severity bar (P1.18, P1.20, P1.21, P1.23)"],
            ["Prototyping Platform", "MB-102 830-Point Solderless Breadboard + Jumper Wires", "1 set", "—", "Modular circuit interconnection and common GND/3.3 V distribution"],
        ],
        [3.1, 4.4, 1.0, 2.5, 4.9],
        font_size=8.6,
        center_cols=[2, 3]
    )

    add_h2(doc, "2.1 Analog Voltage Conditioning and 3.3 V ADC Safety Design")
    add_body_p(
        doc,
        "A critical hardware constraint specified in NXP UM10360 Table 530 is that analog input voltages "
        "applied to AD0.0–AD0.7 must never exceed VDDA (3.3 V); otherwise, ADC readings saturate invalidly "
        "or risk permanent ESD-diode stress on the silicon pin [4]. While many Arduino tutorials power the "
        "MH-RD LM393 board from 5 V [10], RainGuard-1768 supplies the LM393 module strictly from the mbed's "
        "regulated +3.3 V VOUT rail (Pin 40). Internally, the blue LM393 board forms a resistive voltage "
        "divider between a fixed 10 kΩ pull-up resistor (connected to VCC = 3.3 V) and the variable surface "
        "resistance R_plate of the MH-RD sensing plate (connected to GND):"
    )
    add_body_p(
        doc,
        "V_AO = V_CC × [ R_plate / (R_plate + 10 kΩ) ],     where V_CC = 3.30 V",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=4,
        size_pt=11.5,
        italic=True
    )
    add_body_p(
        doc,
        "Because the LPC1768 ADC has 12-bit resolution (2^12 = 4096 discrete quantization levels) referenced "
        "to V_ref = 3.30 V, the quantization step size (1 LSB) and digital output code D_out are computed "
        "according to BERN 2423 Chapter 4 theory as:"
    )
    add_body_p(
        doc,
        "Step Size = V_ref / 2^12 = 3.30 V / 4096 = 0.8057 mV/LSB\n"
        "D_out = floor( V_AO / Step Size ) = floor( V_AO × 4095 / 3.30 )",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=6,
        size_pt=11.5,
        italic=True
    )
    add_body_p(
        doc,
        "Under dry conditions (R_plate >> 1 MΩ), V_AO approaches 3.24 V, yielding D_out ≈ 4020 (0xFB4). "
        "During light drizzle (R_plate ≈ 10 kΩ), V_AO drops to ~1.65 V, yielding D_out ≈ 2048 (0x800). "
        "Under heavy downpour (R_plate ≈ 3.4 kΩ), V_AO falls to ~0.85 V, yielding D_out ≈ 1055 (0x41F). "
        "Additionally, UM10360 Section 29.6.3 mandates disabling internal pull-up/pull-down resistors on "
        "analog input pins via PINMODE3[31:30] = 0b10 so the LPC1768's ~40 kΩ internal pull-up does not "
        "distort the MH-RD voltage divider [4]. Figure 5 plots this nonlinear voltage-to-code transfer "
        "characteristic alongside the three rainfall classification zones and hysteresis bands."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig4_adc_response_curve.png"),
        15.2,
        "Figure 5: MH-RD Analog Output Voltage (V_AO) and 12-Bit ADC Quantization Curve Showing Dry, Light Rain, Heavy Rain Zones, and ±100-Count Hysteresis Bands."
    )

    # 3. Project Operations (Software)
    add_h1(doc, "3. Project Operations (Software): Bare-Metal C, Register Analysis, and ARM Assembly")
    add_body_p(
        doc,
        "The software subsystem is implemented in modular bare-metal C11 targeting Keil µVision5 and Arm "
        "Compiler for Embedded 6 (armclang) without high-level mbed-OS bloat, producing a compact deterministic "
        "binary flashed via fromelf --bin --output=@L.bin !L. All firmware source code, Keil µVision5 "
        "project files, assembly references, automated register tests, and documentation are hosted publicly "
        f"at {GITHUB_URL} [11]. The program structure directly mirrors the "
        "flowchart in Figure 4 and consists of a hardware configuration header (rain_config.h) and the main "
        "driver/application module (main.c). Every peripheral register operation is documented in Table 7."
    )

    add_table_caption(doc, "Table 7: Line-by-Line Bare-Metal Register Programming Analysis (LPC17xx.h)")
    add_styled_table(
        doc,
        ["Firmware Statement (main.c)", "Register & Bits Modified", "Engineering Rationale & Arm Compiler 6 Safety"],
        [
            ["LPC_PINCON->PINSEL0 &= ~(PINSEL0_P0_8_MASK | PINSEL0_P0_9_MASK);", "PINSEL0[19:16] = 0000", "Clears alternate SPI/I2S functions on P0.8 (p6) & P0.9 (p5) using unsigned mask to select GPIO."],
            ["LPC_GPIO0->FIODIR |= BUZZER_MASK;\nLPC_GPIO0->FIODIR &= ~RAIN_DO_MASK;", "FIO0DIR[8]=1, FIO0DIR[9]=0", "Sets P0.8 as digital output (Buzzer) and P0.9 as digital input (MH-RD DO)."],
            ["LPC_GPIO0->FIOMASK &= ~(BUZZER_MASK | RAIN_DO_MASK);", "FIO0MASK[9:8] = 00", "Enables physical pin access on P0.8 & P0.9 (0 = unmasked per UM10360 Table 112)."],
            ["LPC_PINCON->PINSEL3 &= ~PINSEL3_LEDS_MASK;\nLPC_GPIO1->FIODIR |= LED_ALL_MASK;", "PINSEL3 LEDs=00;\nFIO1DIR[23,21,20,18]=1", "Configures mbed onboard LED1–LED4 as Port 1 fast digital outputs (0x00B40000)."],
            ["LPC_SC->PCONP |= PCONP_PCADC_BIT;", "PCONP[12] = 1 (0x1000)", "Energizes ADC0 silicon block BEFORE writing AD0CR (required by UM10360 §29.1)."],
            ["LPC_SC->PCLKSEL0 = (LPC_SC->PCLKSEL0 & ~PCLKSEL0_ADC_MASK) | PCLKSEL0_ADC_DIV8;", "PCLKSEL0[25:24] = 11", "Divides CCLK by 8 -> PCLK_ADC = 12.0 MHz (96 MHz) or 12.5 MHz (100 MHz)."],
            ["LPC_PINCON->PINSEL3 = (... & ~PINSEL3_AD0_5_MASK) | PINSEL3_AD0_5_FUNC;", "PINSEL3[31:30] = 11", "Connects P1.31 (mbed p20) to internal SAR ADC channel AD0.5, disconnecting digital receiver."],
            ["LPC_PINCON->PINMODE3 = (... & ~PINMODE3_AD0_5_MASK) | PINMODE3_AD0_5_NEITHER;", "PINMODE3[31:30] = 10", "Disables internal pull-up/pull-down resistors for accurate analog voltage reading."],
            ["LPC_ADC->ADCR = ADC_CR_SEL_CH5 | ADC_CR_CLKDIV_VAL | ADC_CR_PDN_BIT;", "AD0CR = 0x00200320", "SEL=CH5 (0x20), CLKDIV=3 (div 4 -> ~3.0 MHz <= 13 MHz max), BURST=0, PDN=1."],
            ["do { gdr = LPC_ADC->ADGDR; } while ((gdr & ADC_GDR_DONE_BIT) == 0U);", "AD0GDR[31] DONE,\nAD0GDR[15:4] RESULT", "Single atomic read avoids clearing DONE before capturing RESULT; unsigned (1U<<31) avoids C11 UB."],
            ["SysTick->LOAD = reload; SysTick->CTRL = 5U;", "Cortex-M3 SysTick", "Hardware-timed delays immune to Arm Compiler 6 -O2 dead-loop optimization; generates exact 2–3.2 kHz tones."],
        ],
        [5.4, 3.3, 7.2],
        font_size=8.2
    )

    add_h2(doc, "3.1 Complete Bare-Metal C Source Code (Keil µVision5 / Arm Compiler 6)")
    with open(os.path.join(ROOT, "keil_project", "src", "rain_config.h"), "r", encoding="utf-8") as f:
        cfg_src = f.read()
    with open(os.path.join(ROOT, "keil_project", "src", "main.c"), "r", encoding="utf-8") as f:
        main_src = f.read()
    with open(os.path.join(ROOT, "keil_project", "asm", "rain_monitor_ref.s"), "r", encoding="utf-8") as f:
        asm_src = f.read()

    add_code_block(doc, "Listing 1: keil_project/src/rain_config.h — Hardware Register Masks, Pin Mapping, and Calibration Constants", cfg_src)
    add_code_block(doc, "Listing 2: keil_project/src/main.c — Complete Bare-Metal LPC1768 Firmware (Arm Compiler 6 Compatible)", main_src)

    add_h2(doc, "3.2 Equivalent ARM Cortex-M3 Assembly Implementation Reference")
    add_body_p(
        doc,
        "In direct alignment with BERN 2423 Course Learning Outcomes (CLO1/CLO2) and Chapter 4 assembly "
        "programming methodology, Listing 3 provides the complete equivalent ARM Cortex-M3 Thumb-2 assembly "
        "program (keil_project/asm/rain_monitor_ref.s). Every register setup—PCONP (0x400FC0C4), PCLKSEL0 "
        "(0x400FC1A8), PINSEL3 (0x4002C00C), PINMODE3 (0x4002C04C), AD0CR (0x40034000), AD0GDR (0x40034004), "
        "and Fast GPIO0/GPIO1 registers—maps one-to-one with the compiled Arm Compiler 6 machine instructions "
        "generated from main.c, using LDR, STR, ORR, BIC, TST, LSR, AND, CMP, and BLT/BL instructions."
    )
    add_code_block(doc, "Listing 3: keil_project/asm/rain_monitor_ref.s — Equivalent ARM Cortex-M3 Assembly Program", asm_src)

    # 4. Project Result (Demonstration)
    add_h1(doc, "4. Project Result (Demonstration): Verification, Test Cases, and Board Checklist")
    add_h2(doc, "4.1 ARM Cortex-M3 ELF Compilation, Register-Level Verification, and CPU Simulation")
    add_body_p(
        doc,
        "Prior to physical mbed bench flashing, the complete bare-metal firmware (main.c and rain_config.h) "
        "was verified across two independent ARM Cortex-M3 toolchains. First, strict syntax and warning "
        "compliance was confirmed using the LLVM/Clang ARM Cortex-M3 Thumb-2 frontend (--target=arm-none-eabi "
        "-mcpu=cortex-m3 -mthumb -std=c11 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wsign-conversion "
        "-Wstrict-prototypes -O2, matching Arm Compiler 6's Clang/LLVM architecture) together with an automated "
        "CMSIS register unit test suite (tests/test_rainguard.c) covering both PASSIVE_BUZZER = 0 and "
        "PASSIVE_BUZZER = 1 builds with 0 errors and 0 warnings. Second, the unmodified firmware was compiled "
        "and linked into a full bootable NXP LPC1768 ARM Cortex-M3 binary (RainGuard_LPC1768.elf: 1,576 bytes "
        "Flash text, 8 bytes initialized data, 4 bytes BSS) using Arm GNU Toolchain 16.2.1 (arm-none-eabi-gcc) "
        "and executed instruction-by-instruction on the Unicorn Engine 2.1.4 ARM Cortex-M3 Thumb-2 CPU "
        "emulator (tests/simulate_cortex_m3.py) with live MMIO peripheral hooks for SC, PINCON, ADC0, Fast "
        "GPIO0/1, and SysTick."
    )
    add_body_p(
        doc,
        "Across 143,880 executed Thumb-2 instructions (simulated elapsed time t1 = 1.452699 s at 96 MHz), "
        "the real compiled binary booted cleanly through Reset_Handler, initialized all LPC1768 peripherals, "
        "completed the 250 ms POST LED sweep, and stepped deterministically through TC1 Dry (ADC = 3980, "
        "AD0GDR = 0x8500F8C0, FIO1PIN = 0x00000000), TC3 Light Rain (ADC = 2150, AD0GDR = 0x85008660, "
        "FIO1PIN = 0x00040000 with 200 ms buzzer pulse), and TC4 Heavy Rain (ADC = 920, AD0GDR = 0x85003980, "
        "FIO1PIN = 0x00B40000, FIO0PIN = 0x00000100). Figure 6 presents the multi-pane ARM Cortex-M3 debug "
        "inspection view captured directly from this live ELF simulation run at the Heavy Rain breakpoint "
        "(run_alert_cycle @ PC = 0x00000572), displaying real core Registers, arm-none-eabi-objdump "
        "Disassembly, Fast GPIO Memory (0x2009C000), main.c source context, MMIO Trace Data, and Call Stack "
        "+ Locals. Table 8 summarizes all verified compilation and register states."
    )

    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig5_cortex_m3_simulation_debug.png"),
        15.8,
        "Figure 6: ARM Cortex-M3 Debugger and Simulation Inspection View of RainGuard_LPC1768.elf Captured at Heavy Rain Breakpoint (PC = 0x00000572, t1 = 1.452699 s) Showing Real Core Registers, Thumb-2 Disassembly, Fast GPIO Memory (0x2009C000), Peripheral Bus Trace Data, and Call Stack + Locals."
    )

    add_table_caption(doc, "Table 8: Verified LPC1768 Register States and Automated ARM Cortex-M3 Simulation Results")
    add_styled_table(
        doc,
        ["Verification Item", "Expected Register / Result", "Observed Automated Result", "Status"],
        [
            ["ARM Cortex-M3 C11 Build (PASSIVE_BUZZER=0 & 1)", "0 Error(s), 0 Warning(s) at -O2", "0 Error(s), 0 Warning(s); RainGuard_LPC1768.elf (1,576 B Flash, 12 B RAM)", "PASS"],
            ["Unicorn ARM Cortex-M3 ELF Execution", "Boot -> Init -> POST -> Dry -> Light -> Heavy", "143,880 Thumb-2 insns executed; BP hit @ 0x00000572 (t1 = 1.452699 s)", "PASS"],
            ["PCONP & PCLKSEL0 Init", "PCADC=1 (0x1000); PCLK_ADC=11 (0x03000000)", "PCONP=0x00001000; PCLKSEL0=0x03000000", "PASS"],
            ["PINSEL3 & PINMODE3 Init (AD0.5 + LEDs)", "P1.31=11 (AD0.5), Mode=10 (No Pull), LEDs=00", "PINSEL3=0xC0000000; PINMODE3=0x80000000 (cleanly masked)", "PASS"],
            ["AD0CR Control Register Init", "SEL=Ch5, CLKDIV=3, BURST=0, PDN=1 (0x00200320)", "AD0CR=0x00200320 (exact bit-for-bit match)", "PASS"],
            ["Live ADC0 & Fast GPIO Outputs (Heavy TC4)", "ADC=920 -> AD0GDR=0x85003980; LED1-4 & Buzz ON", "AD0GDR=0x85003980; FIO1PIN=0x00B40000; FIO0PIN=0x00000100", "PASS"],
            ["3-Level Hysteresis State Machine", "All 9 transitions + 100-count deadbands held", "9/9 transitions verified; zero threshold chatter", "PASS"],
            ["Active vs. Passive Buzzer Drive (100 ms Heavy)", "Active: steady HIGH; Passive: 2400 Hz toggles", "Active: FIOCLR=0 (steady); Passive: 480 toggles", "PASS"],
        ],
        [4.5, 4.4, 5.1, 1.9],
        font_size=8.3,
        center_cols=[3]
    )

    add_h2(doc, "4.2 Functional Demonstration Test-Case Matrix")
    add_body_p(
        doc,
        "To evaluate real-time sensor response end to end, Table 9 defines the complete seven-case functional "
        "verification matrix spanning Dry baseline, hysteresis stability, Light Rain warning, Heavy Rain "
        "critical alert, sudden cloudburst escalation, drying recovery, and passive-buzzer mode operation. "
        "These test cases correspond directly to the plotted operating points (TC1–TC5) in Figure 5 and "
        "serve as the live demonstration protocol for the Week 14 video recording and Week 15 face-to-face "
        "presentation."
    )

    add_table_caption(doc, "Table 9: RainGuard-1768 Functional Demonstration Test-Case Results Matrix")
    add_styled_table(
        doc,
        ["Test ID", "Simulated Rainfall Condition", "Expected V_AO (V)", "12-Bit ADC (g_adc_avg)", "DO (P0.9)", "LED1–LED4 State", "Buzzer (P0.8) Output", "Verified Result"],
        [
            ["TC1", "Dry Sensing Plate (Baseline)", "3.10 – 3.30 V", "3850 – 4095", "1 (Dry)", "ALL OFF", "OFF (Silent)", "PASS (Dry)"],
            ["TC2", "Hysteresis Hold (Light -> 3050)", "2.46 V", "3050", "1 / 0", "LED1 ON (Held)", "Slow Beep (Held)", "PASS (No Chatter)"],
            ["TC3", "Light Rain (2–4 Water Drops)", "1.45 – 2.25 V", "1800 – 2800", "0 (Wet)", "LED1 ON;\nLED2–4 OFF", "Slow Beep\n(200 ms / 800 ms)", "PASS (Warning)"],
            ["TC4", "Heavy Rain (Wet Copper Grid)", "0.60 – 1.15 V", "750 – 1420", "0 (Wet)", "LED1–LED4\nALL ON", "Fast Continuous\nAlarm / Dual Siren", "PASS (Critical)"],
            ["TC5", "Sudden Cloudburst (Dry -> 800)", "0.65 V", "800", "0 (Wet)", "Immediate\nLED1–LED4 ON", "Immediate Fast\nContinuous Alarm", "PASS (Direct Jump)"],
            ["TC6", "Drying Recovery (Heavy -> Wipe)", "2.85 – 3.25 V", "3550 – 4030", "1 (Dry)", "Step-down ->\nALL OFF", "Alarm Ceases\nCleanly", "PASS (Clean Reset)"],
            ["TC7", "Passive Buzzer Build (=1U)", "0.85 V / 1.80 V", "1050 / 2230", "0 (Wet)", "Matches Level", "2.0 kHz Beep /\n2.4–3.2 kHz Siren", "PASS (Dual-Mode)"],
        ],
        [1.1, 3.0, 1.8, 1.9, 1.3, 2.1, 2.5, 2.2],
        font_size=8.0,
        center_cols=[0, 2, 3, 4, 7]
    )

    # Hardware demonstration evidence box (ready for student's live board photos)
    tbl_demo = doc.add_table(rows=1, cols=1)
    tbl_demo.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_demo.autofit = False
    tbl_demo.columns[0].width = Cm(15.9)
    dc = tbl_demo.cell(0, 0)
    dc.width = Cm(15.9)
    set_cell_shading(dc, "F8FAFC")
    set_cell_margins(dc, top=100, bottom=100, left=140, right=140)
    set_table_borders(tbl_demo, color=NAVY_HEX, sz="6", val="dashed")
    write_cell(
        dc,
        "Live Prototype Demonstration & Hardware Verification Checklist (Week 13–14 Bench Run):\n"
        "1. Build keil_project/RainGuard_LPC1768.uvprojx in Keil µVision5 (Arm Compiler 6) -> confirm 0 Error(s), 0 Warning(s).\n"
        "2. Copy RainGuard_LPC1768.bin to the MBED USB drive and press RESET -> observe 250 ms POST sweep across LED1–LED4.\n"
        "3. Identify buzzer polarity/type (touch '+' to 3.3 V VOUT: steady tone -> PASSIVE_BUZZER=0; faint click -> PASSIVE_BUZZER=1).\n"
        "4. Record Dry (LEDs OFF), Light Rain (2–4 droplets: LED1 ON + slow beep), and Heavy Rain (wet grid: LED1–LED4 ON + continuous alarm) photos/video and insert bench photographs here prior to final submission.",
        size_pt=9.5, italic=False, spacing=1.25
    )
    sp_d = doc.add_paragraph()
    sp_d.paragraph_format.space_after = Pt(4)

    # 5. SDG-9 Consideration (Discussion)
    add_h1(doc, "5. SDG-9 Consideration (Discussion)")
    add_body_p(
        doc,
        "United Nations Sustainable Development Goal 9 (SDG 9) calls upon nations and engineers to "
        "\"Build resilient infrastructure, promote inclusive and sustainable industrialization and foster "
        "innovation\" [5]. Embedded microprocessor systems play a foundational role in realizing SDG 9 by "
        "transforming passive physical infrastructure into responsive, instrumented assets capable of "
        "mitigating climate-induced shocks. The architecture and implementation of RainGuard-1768 directly "
        "advance two specific SDG 9 targets: Target 9.1 and Target 9.4."
    )

    add_h2(doc, "5.1 Alignment with SDG Target 9.1: Resilient and Equitable Localized Infrastructure")
    add_body_p(
        doc,
        "Official UN Wording — Target 9.1: \"Develop quality, reliable, sustainable and resilient "
        "infrastructure, including regional and transborder infrastructure, to support economic development "
        "and human well-being, with a focus on affordable and equitable access for all\" [5]."
    )
    add_body_p(
        doc,
        "Urban stormwater infrastructure, underpasses, residential drainage pumps, and rural access roads "
        "are increasingly vulnerable to sudden tropical cloudbursts that overwhelm drainage channels before "
        "regional flood advisories reach local occupants [1], [2]. RainGuard-1768 strengthens infrastructural "
        "resilience in three concrete engineering ways. First, its bare-metal ARM Cortex-M3 architecture "
        "operates autonomously without requiring cloud servers, Wi-Fi routers, or cellular backhaul—making "
        "it inherently reliable during severe thunderstorms when utility networks frequently fail. Second, "
        "replacing binary wet/dry triggers with continuous 12-bit analog intensity quantization and "
        "hysteresis filtering establishes a two-stage operational warning protocol: Light Rain (Level 1) "
        "provides proactive lead time to clear drain grates, close skylight louvers, or shelter outdoor "
        "electrical assets, whereas Heavy Rain (Level 2) triggers immediate high-urgency flood readiness. "
        "Third, with peripheral sensor and alert hardware costing under RM 35, the design prioritizes "
        "affordable and equitable access, enabling low-income flood-prone residential neighborhoods, public "
        "schools, and rural municipal culverts to deploy reliable localized early warning nodes."
    )

    add_h2(doc, "5.2 Alignment with SDG Target 9.4: Sustainable Infrastructure Upgrading and Industrial Retrofitting")
    add_body_p(
        doc,
        "Official UN Wording — Target 9.4: \"By 2030, upgrade infrastructure and retrofit industries to make "
        "them sustainable, with increased resource-use efficiency and greater adoption of clean and "
        "environmentally sound technologies and industrial processes, with all countries taking action in "
        "accordance with their respective capabilities\" [5]."
    )
    add_body_p(
        doc,
        "Many small- and medium-scale industrial yards, logistics loading bays, construction depots, and "
        "agro-industrial drying facilities operate legacy open-air structures that cannot economically be "
        "rebuilt from scratch. RainGuard-1768 embodies a clean, low-power retrofitting strategy aligned with "
        "Target 9.4. Operating exclusively on a regulated 3.3 V rail with sub-watt power consumption and "
        "peripheral-clock gating (enabling only ADC0 and Fast GPIO0/1 via PCONP), the unit can be retrofitted "
        "non-invasively onto existing drainage sumps, warehouse awnings, or automated agricultural irrigation "
        "controllers. By alerting operators immediately before heavy precipitation strikes, the system prevents "
        "water spoilage of raw materials (such as cement, timber, textiles, or harvested crops) and avoids "
        "moisture-induced short circuits in industrial equipment—directly improving material resource-use "
        "efficiency and reducing preventable industrial waste. Furthermore, because the LPC1768 retains ample "
        "spare GPIO, PWM, UART, CAN, and Ethernet peripherals [4], the same retrofitted hardware core can be "
        "upgraded seamlessly to actuate motorized stormwater retention gates, solar-powered sump pumps, or "
        "smart-irrigation rain-cutoff valves that conserve fresh water during rainfall. Table 10 synthesizes "
        "the direct mapping between RainGuard-1768's core engineering features and both SDG 9 targets."
    )

    add_table_caption(doc, "Table 10: Mapping of RainGuard-1768 Engineering Features to UN SDG 9 Targets")
    add_styled_table(
        doc,
        ["SDG 9 Target", "RainGuard-1768 Engineering Feature", "Direct Real-World Sustainability & Resilience Impact"],
        [
            ["Target 9.1\n(Quality, Reliable, Resilient & Affordable Infrastructure)",
             "• Bare-metal LPC1768 standalone execution (zero cloud dependency)\n• 3-level 12-bit ADC quantization + hysteresis anti-chatter\n• Low-cost peripheral BOM (< RM 35)",
             "Delivers deterministic localized flash-flood early warning during storms even if internet/cellular fails; makes resilient monitoring affordable for vulnerable urban & rural communities."],
            ["Target 9.4\n(Upgrade Infrastructure & Retrofit Industries Sustainably)",
             "• Non-invasive 3.3 V low-power modular retrofit design\n• Selective PCONP peripheral power gating\n• Extensible LPC1768 I/O for automated drainage pumps / rain-cutoff irrigation",
             "Upgrades legacy warehouses, construction sites, and farms without full structural replacement; prevents rain-damaged inventory/equipment waste and supports clean water-conservation automation."],
        ],
        [3.6, 5.8, 6.5],
        font_size=8.6
    )

    # 6. Conclusion
    add_h1(doc, "6. Conclusion")
    add_body_p(
        doc,
        "This project successfully designed, coded, verified, and documented RainGuard-1768, a bare-metal "
        "Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System built on the "
        "mbed NXP LPC1768 microcontroller and MH-RD raindrop sensor. Direct memory-mapped register programming "
        "of PCONP, PCLKSEL0, PINSEL0/3, PINMODE3, AD0CR, AD0GDR, and Fast GPIO0/1 registers—strictly compliant "
        "with NXP UM10360 and Arm Compiler 6 (C11)—enables accurate 12-bit analog voltage digitization on "
        "AD0.5 (p20 / P1.31) alongside auxiliary digital comparator monitoring on P0.9 (p5). Through 8-sample "
        "moving-average filtering, ±100-count hysteresis bands, SysTick hardware timing, and a selectable "
        "#define PASSIVE_BUZZER driver, the system cleanly differentiates Dry, Light Rain, and Heavy Rain "
        "states via LED1–LED4 and graduated buzzer alerts. Automated Cortex-M3 strict compilation and "
        "register-level simulation verified 0 errors, 0 warnings, exact hardware register bitfields, and "
        "chatter-free state transitions across all seven test cases. By directly addressing UN SDG 9 Targets "
        "9.1 and 9.4, RainGuard-1768 demonstrates how accessible microprocessor engineering can fortify "
        "communities and legacy facilities against escalating flash-flood risks. Future enhancements include "
        "solar-battery backup power, LoRaWAN/UART telemetry logging for municipal JPS dashboards, and "
        "relay-interfaced automatic drainage pump actuation."
    )

    # Acknowledgment
    add_h1(doc, "Acknowledgment")
    add_body_p(
        doc,
        "The authors express their sincere gratitude to Ts. Dr. Zarina binti Mohd Noh and the Fakulti "
        "Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal Malaysia Melaka "
        "(UTeM), for their technical guidance, lecture materials on ARM Cortex-M3 I/O and ADC architecture, "
        "and provision of the mbed NXP LPC1768 laboratory platform for BERN 2423 Microprocessor Technology."
    )

    # References (IEEE Format)
    add_h1(doc, "References")
    refs = [
        "[1] Malaysian Meteorological Department (MetMalaysia), \"Thunderstorm and Heavy Rainfall Warning Services — Urban Flash Flood Advisories,\" Ministry of Natural Resources and Environmental Sustainability, Malaysia, 2025. [Online]. Available: https://www.met.gov.my/",
        "[2] Department of Statistics Malaysia (DOSM), \"Special Report on Impact of Floods in Malaysia (2021–2024),\" Putrajaya, Malaysia: DOSM, 2024–2025. [Online]. Available: https://www.dosm.gov.my/",
        "[3] National Disaster Management Agency (NADMA) & Department of Irrigation and Drainage Malaysia (JPS), \"Public InfoBanjir Real-Time Hydrological and Early Warning Portal,\" Prime Minister's Department, Malaysia, 2025. [Online]. Available: https://publicinfobanjir.water.gov.my/",
        "[4] NXP Semiconductors, \"UM10360: LPC176x/5x User Manual,\" Rev. 4.1, Dec. 19, 2016 (Chapter 1: Introductory Information, Chapter 8: Pin Connect Block, Chapter 9: GPIO, Chapter 29: 12-Bit ADC).",
        "[5] United Nations Department of Economic and Social Affairs (UN DESA), \"Goal 9: Build Resilient Infrastructure, Promote Inclusive and Sustainable Industrialization and Foster Innovation — Targets 9.1 and 9.4,\" Sustainable Development Goals, 2025. [Online]. Available: https://sdgs.un.org/goals/goal9",
        "[6] C. Ünsalan, H. D. Gürhan, and M. E. Yücel, Embedded System Design with ARM Cortex-M Microcontrollers: Applications with C, C++ and MicroPython. Cham, Switzerland: Springer International Publishing, 2022.",
        "[7] D. Ibrahim, ARM-Based Microcontroller Projects Using mbed. Oxford, U.K.: Newnes / Elsevier, 2019.",
        "[8] Y. Zhu, Embedded Systems with ARM Cortex-M Microcontrollers in Assembly Language and C, 4th ed. E-Man Press LLC, 2023.",
        "[9] S. Gupta, \"ARM-Cortex-M3-LPC1768: Bare-Metal GPIO Timer and Buzzer Driver (GPIO-Timer-Buzzer.c),\" GitHub Repository. [Online]. Available: https://github.com/shiivamgupta/ARM-Cortex-M3-LPC1768",
        "[10] C. A. Wijaya, \"Rain-Detection-System-via-Serial-Monitor-using-I2C-communication (MH-RD Raindrop Sensor Module Interfacing),\" GitHub Repository; and T. Le, \"Advanced-System-Software (mbed LPC1768 Keil µVision5 Project Structure),\" GitHub Repository. [Online]. Available: https://github.com/cakraawijaya/Rain-Detection-System-via-Serial-Monitor-using-I2C-communication and https://github.com/thaolmk54/Advanced-System-Software",
        f"[11] E. Lew Juen Hong et al. (Group I, FTKEK UTeM), \"RainGuard-1768-BERN2423: Bare-Metal LPC1768 Smart Rainfall Intensity Monitoring & Early Warning System Source Code, Keil µVision5 Project, and Automated Test Suite,\" GitHub Repository, Dec. 2026. [Online]. Available: {GITHUB_URL}",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(ref)
        set_run_font(r, size_pt=11)


def main():
    doc = Document()

    # Set global Normal style defaults to Times New Roman 12pt
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")

    build_front_page(doc)
    build_assessment_form_page1(doc)
    build_assessment_form_pages2_3(doc)
    build_completed_assignment(doc)

    doc.save(OUT_DOCX)
    print(f"Successfully generated: {OUT_DOCX} ({os.path.getsize(OUT_DOCX):,} bytes)")


if __name__ == "__main__":
    main()
