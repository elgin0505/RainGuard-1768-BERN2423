#!/usr/bin/env python3
"""
Generate the complete BERN 2423 Microprocessor Technology Group Assignment
Report (.docx) for UTeM FTKEK, incorporating all user edits from
BERN2423_RainGuard1768.docx and fixing:
  1. Complete & properly placed chapter content:
     - Part I (Project Proposal): Concise Week 11 Proposal (P.1-P.5, Tables 1-5)
       with compact boxed architecture & flowchart summaries pointing to full
       engineering diagrams in Chapters 2 & 3 (no misplaced photos or duplicate refs).
     - Chapter 1: Introduction, Theory & Background, Objectives.
     - Chapter 2 (Project Design, Block Diagram & Schematic Circuit):
       NOW contains System Block Diagram (Fig 1), Hardware Inventory (Fig 2),
       BOM (Table 6), Complete Circuit Schematic (Fig 3), ADC Transfer Curve (Fig 4),
       and Physical Lab Prototype Bench Photo (Fig 5).
     - Chapter 3 (Project Coding, Program & Flowchart):
       NOW contains Complete Software Flowchart (Fig 6), Register Analysis (Table 7),
       and Lab-Verified Keil uVision5 ARM Assembly RainGuard1.s (Listing 1) rendered as
       a continuous multi-page bordered code paragraph with exact line height.
     - Chapter 4 (Project Demonstration & Results):
       Real lab Keil uVision5 debug capture (Fig 7), MBED (F:) RainGuard1.bin flash
       capture (Fig 8), Verified Build & Register Summary (Table 8), 5 Resolved Lab
       Integration Issues (Table 9), 3-Stage Extracted Video Frames (Fig 9), Real
       Passive Buzzer Acoustic FFT Verification (Fig 10), and Test Matrix (Table 10).
     - Chapter 5: SDG-9 Consideration & Discussion (Targets 9.1 & 9.4, Table 11).
     - Chapter 6: Conclusion, Future Work & Recommendations, References (6.3).
  2. Top-of-page vertical flow guaranteed:
     - Explicit vAlign="top" on every section.
     - ZERO blank spacer paragraphs before headings or after tables.
     - True page_break_before=True (never stray empty page-break paragraphs) and
       space_before=0 on every new-page heading.
  3. Two-pass TrueType font-metrics A4 pagination engine that calculates exact
     section page numbers and writes them into every TOC PAGEREF field.
"""

import os
import re
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from PIL import ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(ROOT, "diagrams")
EVID_PHOTO_DIR = os.path.join(ROOT, "evidence", "lab_photos")
REPORT_DIR = os.path.join(ROOT, "report")
os.makedirs(REPORT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(REPORT_DIR, "BERN2423_RainGuard1768_Complete_Report.docx")
OUT_DOCX_ALT = os.path.join(REPORT_DIR, "BERN2423_RainGuard1768.docx")
OUT_DOCX_V3 = os.path.join(REPORT_DIR, "BERN2423_RainGuard1768(3).docx")

# =============================================================================
# PROJECT & GROUP METADATA (PRESERVING ALL USER EDITS)
# =============================================================================
COURSE_CODE = "BERN 2423"
COURSE_NAME = "MICROPROCESSOR TECHNOLOGY"
SEMESTER = "1-2026/2027"
SUBMISSION_DATE = "20 December 2026"
SUBMISSION_DATE_SHORT = "20/12/2026"
LECTURER = "TS. DR. ZARINA BINTI MOHD NOH"
PROJECT_SHORT = "RainGuard-1768"
PROJECT_TITLE_CASE = (
    "RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and "
    "Multi-Stage Early Warning System Using mbed NXP LPC1768"
)
GROUP_NAME = "Group I"
GITHUB_URL = "https://github.com/elgin0505/RainGuard-1768-BERN2423"
LEADER_EMAIL = "b122510508@student.utem.edu.my"

MEMBERS = [
    ("1", "ELGIN LEW JUEN HONG", "B122510508", LEADER_EMAIL),
    ("2", "MD. ATIKUJZAMAN ATIK", "[Matric No.]", ""),
    ("3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "[Matric No.]", ""),
    ("4", "MOHAMMAD MUAZ MOHIUDDIN", "[Matric No.]", ""),
    ("5", "MOHAMMED SUFIYAN ABDUL RASHEED", "[Matric No.]", ""),
    ("6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "[Matric No.]", ""),
]

BLACK_RGB = RGBColor(0x00, 0x00, 0x00)
CHAPTER_BLUE_RGB = RGBColor(0x00, 0x00, 0xFF)  # Matches user's exact #0000FF in Screenshot 1
TOC_BLUE_RGB = RGBColor(0x2F, 0x55, 0x97)
LINK_BLUE_HEX = "1D4ED8"
TABLE_HDR_FILL = "F2F4F8"
CODE_BG_HEX = "FAFAFA"
MUTED_RGB = RGBColor(0x33, 0x33, 0x33)

_BOOKMARK_ID = 100

TNR_PATH = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
TNR_B_PATH = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
COUR_PATH = "/System/Library/Fonts/Supplemental/Courier New.ttf"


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
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)


def configure_section_a4(section, landscape=False, top_cm=2.54, bottom_cm=2.54, left_cm=2.8, right_cm=2.8):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
    section.top_margin = Cm(top_cm)
    section.bottom_margin = Cm(bottom_cm)
    section.left_margin = Cm(left_cm)
    section.right_margin = Cm(right_cm)
    # Explicitly force vertical alignment = top so content always begins from the top margin!
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:vAlign")):
        sectPr.remove(old)
    va = OxmlElement("w:vAlign")
    va.set(qn("w:val"), "top")
    sectPr.append(va)


def set_section_page_numbering(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)


def add_field(paragraph, instr_text, fallback_text="", size_pt=10.5, bold=False, color=BLACK_RGB):
    r_begin = paragraph.add_run()
    set_run_font(r_begin, size_pt=size_pt, bold=bold, color=color)
    r_begin._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))

    r_instr = paragraph.add_run()
    set_run_font(r_instr, size_pt=size_pt, bold=bold, color=color)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instr_text} "
    r_instr._r.append(instr)

    r_sep = paragraph.add_run()
    set_run_font(r_sep, size_pt=size_pt, bold=bold, color=color)
    r_sep._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))

    r_val = paragraph.add_run(fallback_text)
    set_run_font(r_val, size_pt=size_pt, bold=bold, color=color)

    r_end = paragraph.add_run()
    set_run_font(r_end, size_pt=size_pt, bold=bold, color=color)
    r_end._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def add_bookmark(paragraph, bm_name):
    global _BOOKMARK_ID
    _BOOKMARK_ID += 1
    bm_id = str(_BOOKMARK_ID)
    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bm_id)
    bm_start.set(qn("w:name"), bm_name)
    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bm_id)
    paragraph._p.insert(0, bm_start)
    paragraph._p.append(bm_end)


def setup_utem_header_footer(section, show_page_num=True, show_utem_footer=False):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    hp = section.header.paragraphs[0]
    hp.text = ""
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    if show_page_num:
        add_field(hp, "PAGE", fallback_text="", size_pt=10.5, bold=False, color=BLACK_RGB)

    fp = section.footer.paragraphs[0]
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    if show_utem_footer:
        fr = fp.add_run("@Universiti Teknikal Malaysia Melaka")
        set_run_font(fr, size_pt=10, color=BLACK_RGB)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=65, bottom=65, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_fixed_widths(table, col_widths_cm):
    total_dxa = int(round(sum(col_widths_cm) * 566.929))
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        for old in tblPr.findall(qn(tag)):
            tblPr.remove(old)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total_dxa))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)

    for old_grid in table._tbl.findall(qn("w:tblGrid")):
        table._tbl.remove(old_grid)
    tblGrid = OxmlElement("w:tblGrid")
    for w_cm in col_widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w_cm * 566.929))))
        tblGrid.append(gc)
    tblPr.addnext(tblGrid)


def set_cell_width_dxa(cell, width_cm):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcW")):
        tcPr.remove(old)
    tcW = OxmlElement("w:tcW")
    tcW.set(qn("w:w"), str(int(round(width_cm * 566.929))))
    tcW.set(qn("w:type"), "dxa")
    tcPr.append(tcW)


def set_table_borders(table, color="000000", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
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


def write_cell(cell, text, size_pt=10.0, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT,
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
    color.set(qn("w:val"), LINK_BLUE_HEX)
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


# =============================================================================
# CLEAN TOP-ALIGNED UTeM LONG-REPORT TYPOGRAPHY PRIMITIVES
# =============================================================================
def add_prelim_title(doc, title_text, bm_name=None, new_page=False):
    """Centered bold 14pt ALL-CAPS preliminary heading starting flush at top margin."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if new_page:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(18)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title_text)
    set_run_font(r, size_pt=14, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_chapter_heading(doc, chapter_label, chapter_title, bm_name=None, new_page=True):
    """Centered ALL-CAPS chapter opener starting flush at the top margin (blue CHAPTER X)."""
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if new_page:
        p1.paragraph_format.page_break_before = True
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(10)
    p1.paragraph_format.line_spacing = 1.5
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(chapter_label)
    set_run_font(r1, size_pt=14, bold=True, color=CHAPTER_BLUE_RGB)
    if bm_name:
        add_bookmark(p1, bm_name)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(16)
    p2.paragraph_format.line_spacing = 1.5
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(chapter_title)
    set_run_font(r2, size_pt=14, bold=True, color=BLACK_RGB)
    return p1


def add_h1(doc, text, bm_name=None, new_page=False, space_before=12):
    """Sub-chapter heading: bold 13pt black left-aligned; flush top if new_page=True."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if new_page:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before = Pt(0 if new_page else space_before)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=13, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_h2(doc, text, bm_name=None, new_page=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if new_page:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before = Pt(0 if new_page else 10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_body_p(doc, text, bold_prefix="", space_before=0, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
               italic=False, size_pt=12, line_spacing=1.5, first_line_indent=True):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.widow_control = True
    if first_line_indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=size_pt, bold=True)
    r = p.add_run(text)
    set_run_font(r, size_pt=size_pt, italic=italic)
    return p


def add_bullet_p(doc, bold_prefix, text, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.40)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.widow_control = True
    rb_dot = p.add_run("•  ")
    set_run_font(rb_dot, size_pt=12, bold=True, color=BLACK_RGB)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=12, bold=True)
    rt = p.add_run(text)
    set_run_font(rt, size_pt=12)
    return p


def add_table_caption(doc, caption_text, space_before=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption_text)
    set_run_font(r, size_pt=11, bold=True, color=BLACK_RGB)
    return p


def add_figure(doc, img_path, width_cm, caption_text, space_before=6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(space_before)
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
    set_run_font(rc, size_pt=10.5, bold=True, color=BLACK_RGB)


def add_utem_table(doc, headers, rows, col_widths_cm, font_size=9.5, center_cols=None, cell_pad_v=55, line_spacing=1.12):
    """Clean black-bordered UTeM table with ZERO trailing empty spacer paragraph."""
    center_cols = set(center_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_fixed_widths(tbl, col_widths_cm)
    set_table_borders(tbl, color="000000", sz="4")

    hdr_pad = max(cell_pad_v + 6, 32)
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, htext in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_width_dxa(cell, col_widths_cm[j])
        set_cell_shading(cell, TABLE_HDR_FILL)
        set_cell_margins(cell, top=hdr_pad, bottom=hdr_pad, left=80, right=80)
        write_cell(cell, htext, size_pt=font_size, bold=True,
                   align=WD_ALIGN_PARAGRAPH.CENTER, color=BLACK_RGB, spacing=line_spacing)

    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            set_cell_width_dxa(cell, col_widths_cm[j])
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=80, right=80)
            align = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            is_bold = (j == 0 and len(headers) <= 5 and len(val) < 22)
            write_cell(cell, val, size_pt=font_size, bold=is_bold,
                       align=align, color=BLACK_RGB, spacing=line_spacing)
    return tbl


def add_code_block(doc, title_label, code_text, font_pt=7.0, exact_line_pt=9.0):
    """
    Flowing multi-paragraph bordered code box using Word <w:pBdr> + <w:shd>.
    Adjacent paragraphs with identical borders + <w:between w:val="none"/>
    seamlessly form one continuous box that flows cleanly across page breaks
    and ALWAYS starts flush at the top margin with ZERO wrapped code lines!
    """
    p_lbl = doc.add_paragraph()
    p_lbl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_lbl.paragraph_format.space_before = Pt(8)
    p_lbl.paragraph_format.space_after = Pt(3)
    p_lbl.paragraph_format.keep_with_next = True
    rl = p_lbl.add_run(title_label)
    set_run_font(rl, size_pt=11, bold=True, color=BLACK_RGB)

    lines = code_text.rstrip("\n").split("\n")
    total = len(lines)
    for idx, line in enumerate(lines):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.15)
        p.paragraph_format.right_indent = Cm(0.15)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(exact_line_pt)
        p.paragraph_format.space_before = Pt(3 if idx == 0 else 0)
        p.paragraph_format.space_after = Pt(6 if idx == total - 1 else 0)

        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{CODE_BG_HEX}"/>'))
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="4" w:color="000000"/>'
            f'<w:left w:val="single" w:sz="4" w:space="6" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="4" w:color="000000"/>'
            f'<w:right w:val="single" w:sz="4" w:space="6" w:color="000000"/>'
            f'<w:between w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'</w:pBdr>'
        ))
        r = p.add_run(line if line else " ")
        set_run_font(r, name="Courier New", size_pt=font_pt, color=BLACK_RGB)


def add_apa_reference_list(doc, refs):
    """Render an APA 7th edition reference list (alphabetical, italicized titles, 0.5-in hanging indent)."""
    for pre_italic, italic_title, post_italic, url in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.widow_control = True
        if pre_italic:
            r0 = p.add_run(pre_italic)
            set_run_font(r0, size_pt=11)
        if italic_title:
            r1 = p.add_run(italic_title)
            set_run_font(r1, size_pt=11, italic=True)
        if post_italic:
            r2 = p.add_run(post_italic)
            set_run_font(r2, size_pt=11)
        if url:
            add_hyperlink(p, url, url, size_pt=11)


APA_REFS = [
    ("Department of Statistics Malaysia. (2024–2025). ",
     "Special report on impact of floods in Malaysia (2021–2024)",
     ". ",
     "https://www.dosm.gov.my/"),
    ("Gupta, S. (n.d.). ",
     "ARM-Cortex-M3-LPC1768: Bare-metal GPIO timer and buzzer driver (GPIO-Timer-Buzzer.c)",
     " [Computer software]. GitHub. ",
     "https://github.com/shiivamgupta/ARM-Cortex-M3-LPC1768"),
    ("Ibrahim, D. (2019). ",
     "ARM-based microcontroller projects using mbed",
     ". Newnes/Elsevier.",
     ""),
    ("Lew, E. J. H., Atik, M. A., Azli, M. A. A., Mohiuddin, M. M., Rasheed, M. S. A., & Marzuki, T. M. A. I. (2026, December). ",
     "RainGuard-1768-BERN2423: Bare-metal LPC1768 smart rainfall intensity monitoring & early warning system source code, Keil µVision5 project, 3D breadboard view, and verified lab evidence",
     " [Computer software]. GitHub. ",
     GITHUB_URL),
    ("Malaysian Meteorological Department. (2025). ",
     "Thunderstorm and heavy rainfall warning services — Urban flash flood advisories",
     ". Ministry of Natural Resources and Environmental Sustainability, Malaysia. Retrieved December 12, 2026, from ",
     "https://www.met.gov.my/"),
    ("National Disaster Management Agency, & Department of Irrigation and Drainage Malaysia. (2025). ",
     "Public InfoBanjir real-time hydrological and early warning portal",
     ". Prime Minister's Department, Malaysia. Retrieved December 12, 2026, from ",
     "https://publicinfobanjir.water.gov.my/"),
    ("NXP Semiconductors. (2016, December 19). ",
     "UM10360: LPC176x/5x user manual",
     " (Rev. 4.1).",
     ""),
    ("United Nations Department of Economic and Social Affairs. (2025). ",
     "Goal 9: Build resilient infrastructure, promote inclusive and sustainable industrialization and foster innovation — Targets 9.1 and 9.4",
     ". Sustainable Development Goals. ",
     "https://sdgs.un.org/goals/goal9"),
    ("Ünsalan, C., Gürhan, H. D., & Yücel, M. E. (2022). ",
     "Embedded system design with ARM Cortex-M microcontrollers: Applications with C, C++ and MicroPython",
     ". Springer International Publishing.",
     ""),
    ("Wijaya, C. A. (n.d.). ",
     "Rain-Detection-System-via-Serial-Monitor-using-I2C-communication (MH-RD raindrop sensor module interfacing)",
     " [Computer software]. GitHub. ",
     "https://github.com/cakraawijaya/Rain-Detection-System-via-Serial-Monitor-using-I2C-communication"),
    ("Zhu, Y. (2023). ",
     "Embedded systems with ARM Cortex-M microcontrollers in assembly language and C",
     " (4th ed.). E-Man Press.",
     ""),
]


# =============================================================================
# SECTION 1: FRONT PAGE (MATCHING USER'S EXACT EDITS)
# =============================================================================
def build_front_page(doc):
    sec = doc.sections[0]
    configure_section_a4(sec, landscape=False, top_cm=2.0, bottom_cm=2.0, left_cm=2.4, right_cm=2.4)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(0)
    p_logo.paragraph_format.space_after = Pt(14)
    p_logo.add_run().add_picture(os.path.join(DIAG_DIR, "utem_ftkek_header_banner.png"), width=Cm(15.2))

    # User edited "Long Report" -> "Assignment"
    p_lr = doc.add_paragraph()
    p_lr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lr.paragraph_format.space_before = Pt(0)
    p_lr.paragraph_format.space_after = Pt(8)
    r_lr = p_lr.add_run("Assignment")
    set_run_font(r_lr, size_pt=24, bold=True)

    front_lines = [
        (COURSE_CODE, 13.5, 4),
        (COURSE_NAME, 13.5, 4),
        (SEMESTER, 12.5, 10),
        ("TITLE:", 12.5, 4),
        (PROJECT_TITLE_CASE, 12.5, 10),
        ("GROUP ASSIGNMENT — GROUP I", 12.0, 12),
    ]
    for txt, sz, after in front_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(txt)
        set_run_font(r, size_pt=sz, bold=True)

    # Group Members Table (NO. | NAME | MATRIX NO.) — Email beside Elgin's name ONLY here!
    tbl = doc.add_table(rows=1 + len(MEMBERS), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = [1.4, 11.4, 3.4]
    set_table_fixed_widths(tbl, widths)
    set_table_borders(tbl, color="000000", sz="6")

    set_row_height(tbl.rows[0], 0.80)
    for j, h in enumerate(["NO.", "NAME", "MATRIX NO."]):
        c = tbl.rows[0].cells[j]
        set_cell_width_dxa(c, widths[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=55, bottom=55, left=85, right=85)
        write_cell(c, h, size_pt=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for i, (no, name, matric, email) in enumerate(MEMBERS):
        row = tbl.rows[i + 1]
        set_row_height(row, 0.80)
        set_row_cant_split(row)
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_width_dxa(c0, widths[0])
        set_cell_width_dxa(c1, widths[1])
        set_cell_width_dxa(c2, widths[2])
        for c in (c0, c1, c2):
            set_cell_margins(c, top=52, bottom=52, left=85, right=85)

        write_cell(c0, no, size_pt=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)

        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.space_before = Pt(1)
        p1.paragraph_format.space_after = Pt(0)
        rn = p1.add_run(name)
        set_run_font(rn, size_pt=10.2, bold=(i == 0))
        if email:
            r_sep = p1.add_run(" — ")
            set_run_font(r_sep, size_pt=9.6)
            add_hyperlink(p1, email, f"mailto:{email}", size_pt=9.6)

        write_cell(c2, matric, size_pt=10.5, bold=(i == 0), align=WD_ALIGN_PARAGRAPH.CENTER)

    # Small controlled visual separation paragraph between the two cover tables
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(8)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(6)

    ltbl = doc.add_table(rows=3, cols=2)
    ltbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ltbl.autofit = False
    l_widths = [5.8, 10.4]
    set_table_fixed_widths(ltbl, l_widths)
    set_table_borders(ltbl, color="000000", sz="6")

    for row in ltbl.rows:
        set_row_cant_split(row)
        set_cell_width_dxa(row.cells[0], l_widths[0])
        set_cell_width_dxa(row.cells[1], l_widths[1])
        set_cell_margins(row.cells[0], top=65, bottom=65, left=110, right=85)
        set_cell_margins(row.cells[1], top=65, bottom=65, left=110, right=85)
        set_cell_shading(row.cells[0], TABLE_HDR_FILL)

    set_row_height(ltbl.rows[0], 1.10)
    set_row_height(ltbl.rows[1], 0.88)
    set_row_height(ltbl.rows[2], 0.78)

    write_cell(ltbl.rows[0].cells[0], "Lecturer / Instructor’s Engineer / Tutor", size_pt=11, bold=True)
    write_cell(ltbl.rows[0].cells[1], LECTURER, size_pt=11, bold=True)

    write_cell(ltbl.rows[1].cells[0], "GitHub Project Repository", size_pt=11, bold=True)
    g1 = ltbl.rows[1].cells[1]
    g1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    pg1 = g1.paragraphs[0]
    pg1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_hyperlink(pg1, GITHUB_URL, GITHUB_URL, size_pt=10.5)

    write_cell(ltbl.rows[2].cells[0], "Submission Date", size_pt=11, bold=True)
    write_cell(ltbl.rows[2].cells[1], SUBMISSION_DATE, size_pt=11)


# =============================================================================
# SECTION 2: OFFICIAL BERN 2423 ASSESSMENT FORMS (3 PAGES)
# =============================================================================
def build_assessment_form_page1(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=True, top_cm=1.3, bottom_cm=1.3, left_cm=1.4, right_cm=1.4)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl.autofit = False
    set_table_fixed_widths(htbl, [5.5, 21.0])
    remove_table_borders(htbl)
    hc0, hc1 = htbl.rows[0].cells[0], htbl.rows[0].cells[1]
    set_cell_width_dxa(hc0, 5.5)
    set_cell_width_dxa(hc1, 21.0)
    p_l = hc0.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_l.add_run().add_picture(os.path.join(DIAG_DIR, "utem_logo_only.png"), width=Cm(4.0))
    write_cell(
        hc1,
        "FAKULTI TEKNOLOGI DAN KEJURUTERAAN ELEKTRONIK DAN KOMPUTER\n"
        "SEMESTER 1 SESSION 2026/2027\n"
        "BERN 2423 MICROPROCESSOR TECHNOLOGY\n"
        "PROJECT REPORT EVALUATION FORM",
        size_pt=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.16
    )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(4)

    stbl = doc.add_table(rows=1 + len(MEMBERS), cols=3)
    stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    stbl.autofit = False
    sw = [14.0, 6.4, 6.4]
    set_table_fixed_widths(stbl, sw)
    set_table_borders(stbl, color="000000", sz="4")
    set_row_height(stbl.rows[0], 0.58)
    for j, h in enumerate(["Name", "Matric Number", "Signature"]):
        c = stbl.rows[0].cells[j]
        set_cell_width_dxa(c, sw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=32, bottom=32, left=80, right=80)
        write_cell(c, h, size_pt=9.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (_, name, matric, _) in enumerate(MEMBERS):
        row = stbl.rows[i + 1]
        set_row_height(row, 0.52)
        set_row_cant_split(row)
        for j, val in enumerate([name, matric, ""]):
            c = row.cells[j]
            set_cell_width_dxa(c, sw[j])
            set_cell_margins(c, top=28, bottom=28, left=80, right=80)
            write_cell(c, val, size_pt=9.4, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT)

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(3)
    sp2.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp2.paragraph_format.line_spacing = Pt(4)

    rtbl = doc.add_table(rows=8, cols=8)
    rtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtbl.autofit = False
    rw = [3.9, 3.8, 3.8, 3.8, 3.8, 3.8, 2.2, 1.7]
    set_table_fixed_widths(rtbl, rw)
    set_table_borders(rtbl, color="000000", sz="4")

    r0 = rtbl.rows[0]
    set_row_height(r0, 0.58)
    r0.cells[1].merge(r0.cells[5])
    for c_idx in (0, 1, 6, 7):
        set_cell_shading(r0.cells[c_idx], TABLE_HDR_FILL)
    write_cell(r0.cells[0], "Criteria", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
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
        r_desc.cells[0].merge(r_num.cells[0])
        r_desc.cells[6].merge(r_num.cells[6])
        r_desc.cells[7].merge(r_num.cells[7])
        write_cell(r_desc.cells[0], crit, size_pt=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.08)
        write_cell(r_desc.cells[6], clopo, size_pt=8.8, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(r_desc.cells[7], marks, size_pt=9.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        for k in range(5):
            set_cell_margins(r_desc.cells[1 + k], top=38, bottom=38, left=55, right=55)
            write_cell(r_desc.cells[1 + k], descs[k], size_pt=8.3, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.06)
            set_cell_margins(r_num.cells[1 + k], top=20, bottom=20, left=40, right=40)
            write_cell(r_num.cells[1 + k], scores[k], size_pt=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    r_tot = rtbl.rows[7]
    set_row_height(r_tot, 0.56)
    r_tot.cells[0].merge(r_tot.cells[6])
    write_cell(r_tot.cells[0], "Total (x/30)", size_pt=9.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r_tot.cells[7], "", size_pt=9.8, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in rtbl.rows:
        for j, w in enumerate(rw):
            set_cell_width_dxa(row.cells[j], w)


def add_po10_header(doc, new_page=False):
    p_rev = doc.add_paragraph()
    p_rev.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_rev.paragraph_format.page_break_before = new_page
    p_rev.paragraph_format.space_before = Pt(0)
    p_rev.paragraph_format.space_after = Pt(2)
    rr = p_rev.add_run("Revised Version Mar. 2024")
    set_run_font(rr, size_pt=9)

    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl.autofit = False
    set_table_fixed_widths(htbl, [3.8, 14.0])
    remove_table_borders(htbl)
    c0, c1 = htbl.rows[0].cells[0], htbl.rows[0].cells[1]
    set_cell_width_dxa(c0, 3.8)
    set_cell_width_dxa(c1, 14.0)
    c0.paragraphs[0].add_run().add_picture(os.path.join(DIAG_DIR, "utem_logo_only.png"), width=Cm(3.2))
    write_cell(
        c1,
        "Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK)\n"
        "Universiti Teknikal Malaysia Melaka (UTeM)",
        size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.18
    )


def build_assessment_form_pages2_3(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, top_cm=1.5, bottom_cm=1.5, left_cm=1.5, right_cm=1.5)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

    # --- PO 10 WRITTEN COMMUNICATION ---
    add_po10_header(doc, new_page=False)
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(4)
    p_t.paragraph_format.space_after = Pt(4)
    rt = p_t.add_run("PO 10 (COMMUNICATION)")
    set_run_font(rt, size_pt=11.5, bold=True)

    m1 = doc.add_table(rows=3, cols=4)
    m1.alignment = WD_TABLE_ALIGNMENT.CENTER
    m1.autofit = False
    mw1 = [4.6, 6.2, 2.2, 5.0]
    set_table_fixed_widths(m1, mw1)
    set_table_borders(m1, color="000000", sz="4")
    for r in m1.rows:
        set_row_cant_split(r)
        for j, w in enumerate(mw1):
            set_cell_width_dxa(r.cells[j], w)
            set_cell_margins(r.cells[j], top=34, bottom=34, left=65, right=65)
    write_cell(m1.cell(0, 0), "SEMESTER-SESSION:", size_pt=9.5, bold=True)
    write_cell(m1.cell(0, 1), SEMESTER, size_pt=9.5)
    write_cell(m1.cell(0, 2), "DATE:", size_pt=9.5, bold=True)
    write_cell(m1.cell(0, 3), SUBMISSION_DATE, size_pt=9.5)

    m1.cell(1, 1).merge(m1.cell(1, 3))
    write_cell(m1.cell(1, 0), "COURSE CODE/NAME:", size_pt=9.5, bold=True)
    write_cell(m1.cell(1, 1), f"{COURSE_CODE} {COURSE_NAME}", size_pt=9.5)

    m1.cell(2, 0).merge(m1.cell(2, 3))
    write_cell(
        m1.cell(2, 0),
        "ENGINEERING ACTIVITIES:   ☑ EA1 (RANGE OF RESOURCES)      ☑ EA2 (LEVEL OF INTERACTIONS)\n"
        "☐ EA3 (INNOVATION)      ☐ EA4 (CONSEQUENCES TO SOCIETY ENVIRONMENT)      ☐ EA5 (FAMILIARITY)",
        size_pt=8.7, spacing=1.2
    )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(4)

    m2 = doc.add_table(rows=3 + len(MEMBERS), cols=4)
    m2.alignment = WD_TABLE_ALIGNMENT.CENTER
    m2.autofit = False
    mw2 = [1.2, 10.6, 2.6, 3.6]
    set_table_fixed_widths(m2, mw2)
    set_table_borders(m2, color="000000", sz="4")
    for r in m2.rows:
        set_row_cant_split(r)
        for j, w in enumerate(mw2):
            set_cell_width_dxa(r.cells[j], w)
            set_cell_margins(r.cells[j], top=28, bottom=28, left=65, right=65)

    m2.cell(0, 0).merge(m2.cell(0, 1))
    write_cell(m2.cell(0, 0), "PROGRAMME/SECTION:  BERR / BERG", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 2), "GROUP NO.:", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 3), GROUP_NAME, size_pt=9.0)

    m2.cell(1, 1).merge(m2.cell(1, 3))
    write_cell(m2.cell(1, 0), "TITLE:", size_pt=9.2, bold=True)
    write_cell(m2.cell(1, 1), PROJECT_TITLE_CASE, size_pt=9.0, bold=True)

    m2.cell(2, 2).merge(m2.cell(2, 3))
    for ci in (0, 1, 2):
        set_cell_shading(m2.cell(2, ci), TABLE_HDR_FILL)
    write_cell(m2.cell(2, 0), "NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(m2.cell(2, 1), "STUDENT NAME", size_pt=9.2, bold=True)
    write_cell(m2.cell(2, 2), "MATRIC NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for idx, (no, name, matric, _) in enumerate(MEMBERS):
        r_idx = 3 + idx
        m2.cell(r_idx, 2).merge(m2.cell(r_idx, 3))
        write_cell(m2.cell(r_idx, 0), no, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(m2.cell(r_idx, 1), name, size_pt=9.0)
        write_cell(m2.cell(r_idx, 2), matric, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)

    p_wc = doc.add_paragraph()
    p_wc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_wc.paragraph_format.space_before = Pt(6)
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
    wcw = [0.8, 2.2, 3.0, 3.0, 3.0, 3.2, 1.4, 1.4]
    set_table_fixed_widths(w_tbl, wcw)
    set_table_borders(w_tbl, color="000000", sz="4")
    w_hdrs = ["No", "Description", "Very Weak\n(1)", "Weak\n(2)", "Good\n(3)", "Excellent\n(4)", "Weight", "Score"]
    for j, h in enumerate(w_hdrs):
        c = w_tbl.rows[0].cells[j]
        set_cell_width_dxa(c, wcw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=32, bottom=32, left=42, right=42)
        write_cell(c, h, size_pt=8.4, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.06)
    for i, rdata in enumerate(wc_rows):
        row = w_tbl.rows[1 + i]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            c = row.cells[j]
            set_cell_width_dxa(c, wcw[j])
            set_cell_margins(c, top=32, bottom=32, left=42, right=42)
            write_cell(c, val, size_pt=8.1,
                       align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 6, 7) else WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=1.06)
    r_wtot = w_tbl.rows[-1]
    r_wtot.cells[0].merge(r_wtot.cells[6])
    write_cell(r_wtot.cells[0], "TOTAL MARKS =", size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(r_wtot.cells[7], "/48", size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    # --- PO 10 ORAL COMMUNICATION (page_break_before=True -> flush top!) ---
    add_po10_header(doc, new_page=True)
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
    set_table_fixed_widths(o_tbl, wcw)
    set_table_borders(o_tbl, color="000000", sz="4")
    for j, h in enumerate(w_hdrs):
        c = o_tbl.rows[0].cells[j]
        set_cell_width_dxa(c, wcw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=40, bottom=40, left=42, right=42)
        write_cell(c, h, size_pt=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.08)
    for i, rdata in enumerate(oc_rows):
        row = o_tbl.rows[1 + i]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            c = row.cells[j]
            set_cell_width_dxa(c, wcw[j])
            set_cell_margins(c, top=40, bottom=40, left=42, right=42)
            write_cell(c, val, size_pt=8.5,
                       align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 6, 7) else WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=1.1)
    r_otot = o_tbl.rows[-1]
    r_otot.cells[0].merge(r_otot.cells[6])
    write_cell(r_otot.cells[0], "TOTAL MARKS =", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(r_otot.cells[7], "/52", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


# =============================================================================
# SECTION 3: PRELIMINARY PAGES (ROMAN NUMERALS i, ii, iii, iv — FLUSH TOP)
# =============================================================================
def build_preliminary_pages(doc, page_map):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, top_cm=2.54, bottom_cm=2.54, left_cm=2.8, right_cm=2.8)
    set_section_page_numbering(sec, fmt="lowerRoman", start=1)
    setup_utem_header_footer(sec, show_page_num=True, show_utem_footer=False)

    # --- Page i: DECLARATION ---
    add_prelim_title(doc, "DECLARATION", bm_name="bm_decl", new_page=False)
    add_body_p(
        doc,
        f"We declare that this group assignment report entitled “{PROJECT_TITLE_CASE}” is the result "
        "of our own engineering design, coding, hardware assembly, and laboratory verification work "
        "except as cited in the references. The project has not been accepted for any other degree "
        "and is not concurrently submitted in candidature of any other course or qualification.",
        space_after=24,
    )

    sig_tbl = doc.add_table(rows=4, cols=3)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_tbl.autofit = False
    sig_widths = [4.0, 0.8, 9.2]
    set_table_fixed_widths(sig_tbl, sig_widths)
    remove_table_borders(sig_tbl)
    sig_rows = [
        ("Signature", ":", "..................................................................."),
        ("Group Leader", ":", f"Elgin Lew Juen Hong ({MEMBERS[0][2]})"),
        ("Email Address", ":", LEADER_EMAIL),
        ("Date", ":", SUBMISSION_DATE_SHORT),
    ]
    for r_i, (k, colon, val) in enumerate(sig_rows):
        row = sig_tbl.rows[r_i]
        set_row_height(row, 0.85)
        for j, (txt, w) in enumerate(zip((k, colon, val), sig_widths)):
            c = row.cells[j]
            set_cell_width_dxa(c, w)
            write_cell(c, txt, size_pt=12, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT)

    # --- Page ii: ACKNOWLEDGEMENTS ---
    add_prelim_title(doc, "ACKNOWLEDGEMENTS", bm_name="bm_ack", new_page=True)
    add_body_p(
        doc,
        f"First and foremost, we express our deepest gratitude to our lecturer, {LECTURER}, "
        "at the Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal "
        "Malaysia Melaka (UTeM), for her continuous technical guidance, structured lectures on ARM "
        "Cortex-M3 I/O interfacing and 12-bit ADC architecture, and invaluable constructive feedback "
        "throughout the execution of this BERN 2423 Microprocessor Technology assignment."
    )
    add_body_p(
        doc,
        "We would also like to extend our appreciation to the FTKEK microprocessor laboratory staff "
        "for providing access to the Keil µVision5 workstations and mbed NXP LPC1768 development boards "
        "used to assemble, debug, flash, and validate our physical prototype. Special thanks go to every "
        "member of Group I for their teamwork across firmware design, breadboard prototyping, hardware "
        "calibration, and video verification, as well as to our families for their unwavering moral support."
    )

    # --- Page iii: ABSTRACT ---
    add_prelim_title(doc, "ABSTRACT", bm_name="bm_abs", new_page=True)
    add_body_p(
        doc,
        "Sudden high-intensity tropical rainstorms frequently trigger localized urban flash floods, "
        "drainage overflows, and avoidable damage to residential, commercial, and agricultural assets "
        "because low-cost, site-level rainfall intensity monitors remain scarce. This report documents "
        "the complete design, bare-metal programming, laboratory integration, and physical hardware "
        "verification of RainGuard-1768, an autonomous Smart Localized Rainfall Intensity Monitoring "
        "and Multi-Stage Early Warning System built on the ARM Cortex-M3 mbed NXP LPC1768 microcontroller. "
        "An MH-RD copper raindrop sensing plate paired with an LM393 signal-conditioning board energized "
        "strictly from the regulated +3.3 V VOUT pin (Pin 40) delivers continuous analog rainfall voltage "
        "to 12-bit ADC Channel 5 (AD0.5 on P1.31 / mbed p20) alongside an auxiliary active-LOW digital "
        "threshold input on P0.9 (mbed p5)."
    )
    add_body_p(
        doc,
        "Direct register-level firmware was developed and verified in Keil µVision5 as an ARM Cortex-M3 "
        "Thumb-2 assembly program (RainGuard1.s, 768 bytes) assembled with ARM Compiler V5.06 and flashed "
        "onto the physical MBED (F:) drive with a validated LPC1768 Boot ROM vector checksum (0xEFFFF8F6). "
        "Physical bench testing resolved five integration issues—including ADC START re-trigger clearing "
        "and passive-buzzer square-wave synthesis—and confirmed deterministic three-tier alerts across "
        "recorded lab clips (dry.mp4, light.mp4, and heavy.mp4): Dry (all LEDs OFF, silent), Light Rain "
        "Warning (LED1 ON, intermittent ~2 kHz warning beep), and Heavy Rain Critical Alert (LED1–LED4 all "
        "ON, rapid dual-tone siren). Finally, the design is aligned with United Nations Sustainable "
        "Development Goal 9 (SDG 9) Targets 9.1 and 9.4 for resilient infrastructure and sustainable retrofitting."
    )
    add_body_p(
        doc,
        "ARM Cortex-M3, NXP LPC1768, mbed, MH-RD Raindrop Sensor, 12-Bit SAR ADC, Keil µVision5, "
        "Passive Buzzer Square-Wave Synthesis, Bare-Metal Assembly, Flash Flood Early Warning, "
        "Sustainable Development Goal 9 (SDG 9).",
        bold_prefix="Keywords: ",
        first_line_indent=False,
        space_after=0,
    )

    # --- Page iv: TABLE OF CONTENTS (fits cleanly on 1 single page iv!) ---
    p_toc = add_prelim_title(doc, "TABLE OF CONTENTS", bm_name="bm_toc", new_page=True)
    p_toc.paragraph_format.space_after = Pt(10)

    toc_tbl = doc.add_table(rows=1, cols=3)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_tbl.autofit = False
    tw = [3.1, 10.7, 1.6]
    set_table_fixed_widths(toc_tbl, tw)
    remove_table_borders(toc_tbl)

    def pg(bm, default=""):
        return str(page_map.get(bm, default))

    def add_toc_row(left_txt, mid_txt, bm_ref=None, static_pg="", is_chapter=False,
                    is_prelim=False, top_pad=18):
        row = toc_tbl.add_row()
        set_row_cant_split(row)
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        set_cell_width_dxa(c0, tw[0])
        set_cell_width_dxa(c1, tw[1])
        set_cell_width_dxa(c2, tw[2])
        for c in (c0, c1, c2):
            set_cell_margins(c, top=top_pad, bottom=16, left=18, right=18)

        if is_prelim:
            c0.merge(c1)
            write_cell(c0, left_txt, size_pt=10.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.05)
        elif is_chapter:
            write_cell(c0, left_txt, size_pt=10.5, bold=True, color=TOC_BLUE_RGB, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.05)
            write_cell(c1, mid_txt, size_pt=10.5, bold=True, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.05)
        else:
            write_cell(c0, left_txt, size_pt=10.0, bold=True, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.05)
            write_cell(c1, mid_txt, size_pt=10.0, bold=False, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT, spacing=1.05)

        c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.space_before = Pt(1)
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.line_spacing = 1.05
        val_txt = pg(bm_ref, static_pg) if bm_ref else static_pg
        if bm_ref:
            add_field(p2, f"PAGEREF {bm_ref} \\h", fallback_text=val_txt, size_pt=10.0, bold=True)
        elif val_txt:
            r = p2.add_run(val_txt)
            set_run_font(r, size_pt=10.0, bold=True)

    hdr_r = toc_tbl.rows[0]
    hdr_r.cells[0].merge(hdr_r.cells[1])
    set_cell_width_dxa(hdr_r.cells[0], tw[0] + tw[1])
    set_cell_width_dxa(hdr_r.cells[2], tw[2])
    set_cell_margins(hdr_r.cells[0], top=16, bottom=40, left=18, right=18)
    set_cell_margins(hdr_r.cells[2], top=16, bottom=40, left=18, right=18)
    write_cell(hdr_r.cells[0], "CONTENT", size_pt=11.0, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
    write_cell(hdr_r.cells[2], "PAGE", size_pt=11.0, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)

    add_toc_row("PROJECT TITLE & ASSESSMENT FORMS", "", static_pg="—", is_prelim=True)
    add_toc_row("DECLARATION", "", bm_ref="bm_decl", static_pg="i", is_prelim=True)
    add_toc_row("ACKNOWLEDGEMENTS", "", bm_ref="bm_ack", static_pg="ii", is_prelim=True)
    add_toc_row("ABSTRACT", "", bm_ref="bm_abs", static_pg="iii", is_prelim=True)
    add_toc_row("TABLE OF CONTENTS", "", bm_ref="bm_toc", static_pg="iv", is_prelim=True)

    add_toc_row("PART I", "PROJECT PROPOSAL (WEEK 11 DELIVERABLE)", bm_ref="bm_part1", static_pg="1", is_chapter=True, top_pad=48)
    add_toc_row("P.1", "Motivation of Project", bm_ref="bm_p1", static_pg="1")
    add_toc_row("P.2", "Overview of the Project", bm_ref="bm_p2", static_pg="2")
    add_toc_row("P.3", "Methodology (Pin Mapping, I/O & ADC Registers)", bm_ref="bm_p3", static_pg="3")
    add_toc_row("P.4", "Features and Expected Output Specification", bm_ref="bm_p4", static_pg="4")
    add_toc_row("P.5", "Project Planning (Task Distribution & Timeline)", bm_ref="bm_p5", static_pg="5")

    add_toc_row("CHAPTER 1", "INTRODUCTION", bm_ref="bm_ch1", static_pg="7", is_chapter=True, top_pad=48)
    add_toc_row("1.1", "Introduction", bm_ref="bm_1_1", static_pg="7")
    add_toc_row("1.2", "Theory and Background", bm_ref="bm_1_2", static_pg="8")
    add_toc_row("1.3", "Objectives", bm_ref="bm_1_3", static_pg="9")

    add_toc_row("CHAPTER 2", "PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT", bm_ref="bm_ch2", static_pg="10", is_chapter=True, top_pad=48)
    add_toc_row("2.1", "System Block Diagram and Hardware Architecture", bm_ref="bm_2_1", static_pg="10")
    add_toc_row("2.2", "Schematic Circuit Design and 3.3 V ADC Conditioning", bm_ref="bm_2_2", static_pg="12")
    add_toc_row("2.3", "Physical Breadboard Prototype Assembly", bm_ref="bm_2_3", static_pg="14")

    add_toc_row("CHAPTER 3", "PROJECT CODING, PROGRAM AND FLOWCHART", bm_ref="bm_ch3", static_pg="15", is_chapter=True, top_pad=48)
    add_toc_row("3.1", "Software Execution Flowchart and Register Analysis", bm_ref="bm_3_1", static_pg="15")
    add_toc_row("3.2", "Keil µVision5 Assembly Language Program (RainGuard1.s)", bm_ref="bm_3_2", static_pg="17")

    add_toc_row("CHAPTER 4", "PROJECT DEMONSTRATION AND RESULTS", bm_ref="bm_ch4", static_pg="26", is_chapter=True, top_pad=48)
    add_toc_row("4.1", "Keil µVision5 Lab Assembly, Flashing & Build Verification", bm_ref="bm_4_1", static_pg="26")
    add_toc_row("4.2", "Technical Issues Identified and Resolved During Lab Integration", bm_ref="bm_4_2", static_pg="28")
    add_toc_row("4.3", "Physical Hardware Live Demonstration & Acoustic Verification", bm_ref="bm_4_3", static_pg="29")

    add_toc_row("CHAPTER 5", "SDG-9 CONSIDERATION AND DISCUSSION", bm_ref="bm_ch5", static_pg="32", is_chapter=True, top_pad=48)
    add_toc_row("5.1", "Engineering Discussion of Hardware Performance", bm_ref="bm_5_1", static_pg="32")
    add_toc_row("5.2", "Alignment with SDG Target 9.1 (Resilient Infrastructure)", bm_ref="bm_5_2", static_pg="33")
    add_toc_row("5.3", "Alignment with SDG Target 9.4 (Sustainable Retrofitting)", bm_ref="bm_5_3", static_pg="33")

    add_toc_row("CHAPTER 6", "CONCLUSION, RECOMMENDATIONS AND REFERENCES", bm_ref="bm_ch6", static_pg="35", is_chapter=True, top_pad=48)
    add_toc_row("6.1", "Conclusion", bm_ref="bm_6_1", static_pg="35")
    add_toc_row("6.2", "Future Work and Recommendations", bm_ref="bm_6_2", static_pg="35")
    add_toc_row("6.3", "References", bm_ref="bm_6_3", static_pg="37")


# =============================================================================
# SECTION 4: MAIN BODY (ARABIC PAGE 1+, FLUSH TOP ON EVERY PAGE)
# =============================================================================
def build_main_body(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, top_cm=2.54, bottom_cm=2.54, left_cm=2.8, right_cm=2.8)
    set_section_page_numbering(sec, fmt="decimal", start=1)
    setup_utem_header_footer(sec, show_page_num=True, show_utem_footer=True)

    # =========================================================================
    # PART I: PROJECT PROPOSAL (WEEK 11 DELIVERABLE — CLEAN & FOCUSED)
    # =========================================================================
    add_chapter_heading(doc, "PART I", "PROJECT PROPOSAL (WEEK 11 DELIVERABLE)", bm_name="bm_part1", new_page=False)

    # P.1 Motivation of Project
    add_h1(doc, "P.1 Motivation of Project", bm_name="bm_p1", space_before=6)
    add_body_p(
        doc,
        "Sudden, high-intensity tropical cloudbursts and urban flash floods represent one of the most "
        "persistent infrastructure and socio-economic hazards in Malaysia. Rapid urbanization across "
        "densely populated regions such as the Klang Valley, Melaka, Johor Bahru, and Penang has replaced "
        "permeable soil with impervious asphalt and concrete surfaces, drastically accelerating surface "
        "runoff during convective thunderstorms (Malaysian Meteorological Department [MetMalaysia], 2025). When localized rainfall intensity exceeds the hydraulic "
        "capacity of legacy monsoon drains and roadside culverts, flash floods inundate roadways, underground "
        "parking lots, residential basements, construction sites, and open-air industrial or agricultural "
        "storage facilities within minutes."
    )
    add_body_p(
        doc,
        "According to the Department of Statistics Malaysia (DOSM) Special Report on the Impact of Floods, "
        "severe nationwide and urban flooding caused RM 6.1 billion in total losses during the 2021/2022 "
        "monsoon cycle (including approximately RM 2.0 billion in public assets and infrastructure), followed "
        "by recurring annual losses of RM 755.4 million in 2023 and RM 933.4 million in 2024 (DOSM, 2024–2025). Public "
        "infrastructure, residential premises, vehicles, and stored commercial goods consistently absorb the "
        "largest share of these financial damages. While national agencies such as MetMalaysia, "
        "the National Disaster Management Agency (NADMA), and the Department of Irrigation and Drainage (JPS) "
        "operate macro-scale radar forecasts and river-basin telemetry stations (NADMA & JPS, 2025), "
        "a critical warning gap persists at the hyper-local site level."
    )
    add_body_p(
        doc,
        "To bridge this localized sensing gap affordably and reliably, Group I proposes RainGuard-1768: "
        "Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System Using mbed NXP "
        "LPC1768.",
        bold_prefix="Proposed Motivation Project Name — RainGuard-1768: "
    )

    # P.2 Overview of the Project (Concise proposal overview; full diagrams live cleanly in Chapter 2)
    add_h1(doc, "P.2 Overview of the Project", bm_name="bm_p2")
    add_body_p(
        doc,
        "RainGuard-1768 is a standalone, bare-metal embedded monitoring system engineered around the mbed "
        "NXP LPC1768 development board (ARM Cortex-M3 core, 3.3 V logic). The proposed system integrates "
        "an MH-RD Raindrop Sensor Module (nickel-plated sensing plate plus blue LM393 comparator board powered "
        "strictly at +3.3 V via VOUT Pin 40), a 2-pin acoustic buzzer, and the four onboard mbed status LEDs "
        "(LED1–LED4) on an MB-102 breadboard. The complete graphical System Block Diagram is presented in "
        "Chapter 2 (Figure 1), and the hardware architecture operates across three sequential stages:",
        space_after=4,
    )
    add_bullet_p(doc, "Input Sensing Stage (Mandatory Analog Input + Optional Digital Input): ",
                 "MH-RD Analog Output (AO, 0–3.3 V) connects to mbed p20 (P1.31 / AD0.5) for continuous 12-bit intensity reading, while active-LOW DO connects to p5 (P0.9).")
    add_bullet_p(doc, "Processing and Classification Stage (Bare-Metal LPC1768): ",
                 "Direct register-level firmware quantizes AD0.5 (0–4095) into Dry (>= 3000), Light Rain (1500–2999), and Heavy Rain (< 1500) states.")
    add_bullet_p(doc, "Multi-Stage Alert Output Stage: ",
                 "Onboard Port 1 LEDs (LED1–LED4) and a 2-pin passive buzzer on Port 0 (P0.8 / mbed p6) deliver graduated visual and acoustic warnings.")

    # P.3 Methodology (Starts cleanly on Page 3 via page_break_before=True so Table 1 fits intact!)
    add_h1(doc, "P.3 Methodology", bm_name="bm_p3", new_page=True)
    add_h2(doc, "P.3.1 Circuit Connection and mbed Pin-to-Port Mapping")
    add_body_p(
        doc,
        "In the NXP LPC1768 architecture, each external DIP-40 mbed pin maps to an internal GPIO port bit and "
        "Pin Connect Block alternate function (NXP Semiconductors, 2016). Table 1 summarizes the exact mbed pin assignments, internal "
        "LPC1768 ports, pin modes (analog input, digital input, or digital output), and electrical conventions "
        "corresponding to the complete circuit schematic detailed in Chapter 2 (Figure 3)."
    )
    add_table_caption(doc, "Table 1: Complete mbed NXP LPC1768 Pin-to-Port Hardware Mapping", space_before=6)
    add_utem_table(
        doc,
        ["Device / Signal", "Module Pin", "mbed Pin", "LPC1768 Port / Mode", "Pin Type", "Electrical & Logical Convention"],
        [
            ["MH-RD Power", "VCC", "Pin 40 (VOUT)", "+3.3 V Regulated Supply", "Power Out", "Strictly +3.3 V (protects AD0.5 <= VDDA)"],
            ["Common Ground", "GND / Buzz −", "Pin 1 (GND)", "0 V Reference Rail", "Ground", "Shared MB-102 bottom blue − ground rail"],
            ["MH-RD Analog", "AO (Mandatory)", "p20", "P1.31 / AD0.5 (Ch 5)", "Analog In", "0.0–3.3 V -> 12-bit 0–4095 (Dry=High, Wet=Low)"],
            ["MH-RD Digital", "DO (Optional)", "p5", "P0.9 / GPIO0[9]", "Digital In", "Active-LOW: Logic 0 = Wet, Logic 1 = Dry"],
            ["Acoustic Alarm", "Buzzer + (Long)", "p6", "P0.8 / GPIO0[8]", "Digital Out", "Square-wave drive (passive) / HIGH (active)"],
            ["Status LED 1", "Onboard LED1", "LED1", "P1.18 / GPIO1[18]", "Digital Out", "Active-HIGH: ON in Light & Heavy Rain"],
            ["Status LED 2", "Onboard LED2", "LED2", "P1.20 / GPIO1[20]", "Digital Out", "Active-HIGH: ON in Heavy Rain only"],
            ["Status LED 3", "Onboard LED3", "LED3", "P1.21 / GPIO1[21]", "Digital Out", "Active-HIGH: ON in Heavy Rain only"],
            ["Status LED 4", "Onboard LED4", "LED4", "P1.23 / GPIO1[23]", "Digital Out", "Active-HIGH: ON in Heavy Rain only"],
        ],
        [2.4, 2.2, 1.9, 2.9, 1.8, 4.2],
        font_size=8.3,
        center_cols=[2, 4],
        cell_pad_v=36,
        line_spacing=1.08
    )

    add_h2(doc, "P.3.2 I/O Configuration and Pin Read/Write Operations", new_page=True)
    add_body_p(
        doc,
        "The ARM Cortex-M3 accesses Fast GPIO ports on the local AHB bus (0x2009 C000) and ADC0 on APB0 "
        "(0x4003 4000) via Memory-Mapped I/O (NXP Semiconductors, 2016). Following BERN 2423 Chapter 4 methodology, Table 2 lists "
        "every initialization register. Analog samples on p20 (AD0.5) are read by toggling AD0CR START[26:24] "
        "from 000 to 001, polling AD0GDR bit 31 (DONE) in a single atomic read, and shifting (AD0GDR >> 4) & "
        "0x0FFF; digital DO status is read via FIO0PIN bit 9; and outputs are written atomically through "
        "FIO1SET/FIO1CLR (LED1–LED4) and FIO0SET/FIO0CLR (buzzer P0.8). The complete program flowchart is "
        "presented in Chapter 3 (Figure 6)."
    )
    add_table_caption(doc, "Table 2: LPC1768 Memory-Mapped I/O and 12-Bit ADC Register Configuration Summary", space_before=6)
    add_utem_table(
        doc,
        ["Register (CMSIS)", "Hex Address", "Bitfield Configured", "Value / Mask", "Hardware Function"],
        [
            ["PCONP", "0x400F C0C4", "Bit 12 (PCADC)", "|= 0x00001000", "Powers on 12-bit ADC0 silicon block prior to configuration"],
            ["PCLKSEL0", "0x400F C1A8", "Bits [25:24] (PCLK_ADC)", "0b11 (0x03000000)", "Sets PCLK_ADC = CCLK/8 (12.0 MHz at 96 MHz CCLK)"],
            ["PINSEL0", "0x4002 C000", "Bits [19:16] (P0.9, P0.8)", "0b0000 (Clear)", "Selects GPIO mode for Buzzer (P0.8) & MH-RD DO (P0.9)"],
            ["PINSEL3", "0x4002 C00C", "LEDs; [31:30] (P1.31)", "00 (LEDs); 11 (AD0.5)", "GPIO for LED1–LED4; Function 11 (AD0.5) for mbed p20"],
            ["PINMODE3", "0x4002 C04C", "Bits [31:30] (P1.31)", "0b10 (0x80000000)", "Disables internal pull-up/down on AD0.5 (UM10360 §29.6.3)"],
            ["FIO0DIR / MASK", "0x2009 C000/10", "Bit 8 (P0.8), Bit 9 (P0.9)", "DIR: 1/0; MASK: 0/0", "P0.8 Digital Output (Buzzer), P0.9 Digital Input (DO)"],
            ["FIO1DIR / MASK", "0x2009 C020/30", "Bits 18, 20, 21, 23", "DIR|=0x00B40000; MASK=0", "Configures onboard LED1–LED4 as unmasked outputs"],
            ["AD0CR", "0x4003 4000", "SEL=5, CLKDIV=3, PDN=1", "0x00200320", "Selects AD0.5, ADC clk <= 13 MHz, operational, START=000"],
            ["AD0GDR", "0x4003 4004", "Bit 31 (DONE), [15:4] RES", "Poll bit 31; >>4 & 0xFFF", "Single atomic read capturing DONE status and 12-bit value"],
        ],
        [2.5, 2.3, 3.0, 2.9, 4.7],
        font_size=8.4,
        center_cols=[1]
    )

    # P.4 Features and Expected Output Specification (Starts cleanly at top of a new page!)
    add_h1(doc, "P.4 Features and Expected Output Specification", bm_name="bm_p4", new_page=True)
    add_body_p(
        doc,
        "RainGuard-1768 incorporates five core embedded engineering features: (i) continuous 12-bit analog "
        "intensity quantization separating Dry, Light Rain, and Heavy Rain conditions; (ii) explicit AD0CR "
        "START[26:24] 000 -> 001 -> 000 conversion re-triggering and atomic AD0GDR bit-31 polling preventing "
        "ADC stalls; (iii) passive 2-pin buzzer acoustic tone synthesis via 50% duty-cycle square-wave toggling "
        "on P0.8 (BUZZER_TONE); (iv) a startup Power-On Self-Test (POST) flashing LED1–LED4 with a short ~2 kHz "
        "buzzer chirp upon pressing RESET; and (v) strictly regulated +3.3 V sensor excitation protecting the "
        "LPC1768 ADC silicon. Table 3 defines every output port/pin and the exact electrical meaning of logic "
        "HIGH (3.3 V) and logic LOW (0 V) across all three operating levels."
    )
    add_table_caption(doc, "Table 3: Expected System Output Specification and Meaning of HIGH / LOW Output Signals", space_before=6)
    add_utem_table(
        doc,
        ["Rainfall Level", "12-Bit ADC (V_AO)", "LED1 (P1.18)", "LED2–LED4 (P1.20/21/23)", "Buzzer (P0.8 / p6)", "Electrical Meaning of HIGH (1) / LOW (0)"],
        [
            ["Level 0:\nDry (No Rain)", "ADC >= 3000\n(>= 2.42 V)", "LOW (0)\nOFF", "LOW (0)\nALL OFF", "LOW (0)\nSilent",
             "FIO1CLR=0x00B40000 drives P1.18/20/21/23 LOW (0 V, all LEDs OFF); FIO0CLR=0x00000100 holds P0.8 LOW (0 V, buzzer silent)."],
            ["Level 1:\nLight Rain\n(Warning)", "1500 <= ADC < 3000\n(1.21–2.42 V)", "HIGH (1)\nSOLID ON", "LOW (0)\nALL OFF", "Intermittent\n~2.0 kHz Beep",
             "FIO1SET=0x00040000 drives P1.18 HIGH (3.3 V, LED1 ON) while LED2–4 stay LOW. P0.8 toggles 0/3.3 V at ~2.0 kHz for ~200 ms, then LOW for ~600–800 ms."],
            ["Level 2:\nHeavy Rain\n(Critical)", "ADC < 1500\n(< 1.21 V)", "HIGH (1)\nSOLID ON", "HIGH (1)\nALL SOLID ON", "Continuous\n2-Tone Siren",
             "FIO1SET=0x00B40000 drives all 4 Port 1 LED pins HIGH (3.3 V). P0.8 continuously alternates ~2.1 kHz / ~3.0 kHz square wave via BUZZER_TONE."],
        ],
        [2.0, 2.4, 1.8, 2.1, 2.1, 5.0],
        font_size=8.3,
        center_cols=[2, 3, 4]
    )

    # P.5 Project Planning (Starts cleanly at top of a new page so Tables 4 & 5 stay together cleanly!)
    add_h1(doc, "P.5 Project Planning", bm_name="bm_p5", new_page=True)
    add_body_p(
        doc,
        "To deliver every design, firmware, hardware assembly, laboratory verification, reporting, and "
        "presentation milestone within Weeks 10–15 of Semester 1, 2026/2027, engineering responsibilities are "
        "distributed equitably across all six members of Group I as documented in Table 4. The project "
        "execution schedule and milestone completion status are presented in Table 5. All cited literature "
        "and technical standards are consolidated in Section 6.3 (References)."
    )
    add_table_caption(doc, "Table 4: Group Task Distribution Matrix (Group I)", space_before=6)
    add_utem_table(
        doc,
        ["No.", "Group Member Name", "Assigned Role", "Key Project Responsibilities"],
        [
            ["1", "ELGIN LEW JUEN HONG", "Team Leader & Firmware Architect",
             "System architecture, bare-metal Keil µVision5 assembly programming (RainGuard1.s), lab board flashing, GitHub repository management, and final report integration."],
            ["2", "MD. ATIKUJZAMAN ATIK", "Hardware Interfacing Engineer",
             "MB-102 breadboard layout, 3.3 V safe MH-RD & LM393 wiring, passive buzzer identification and polarity testing, schematic verification, and continuity/voltage checks."],
            ["3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "ADC Calibration & Testing Lead",
             "MH-RD analog voltage characterization across Dry, Light, and Heavy wet states, ADC threshold calibration, Keil register debugging, and bench test data logging."],
            ["4", "MOHAMMAD MUAZ MOHIUDDIN", "Low-Level Register & Assembly Analyst",
             "NXP UM10360 register bitfield auditing (PCONP, PCLKSEL0, PINSEL3, PINMODE3, AD0CR, AD0GDR), ARM Cortex-M3 assembly validation, and flowchart design."],
            ["5", "MOHAMMED SUFIYAN ABDUL RASHEED", "SDG-9 & Literature Research Lead",
             "Malaysian flash-flood impact research (DOSM, MetMalaysia, NADMA, JPS), UN SDG-9 Target 9.1 and Target 9.4 sustainability mapping, and APA reference curation."],
            ["6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "Demonstration & Presentation Coordinator",
             "Live laboratory hardware video capture (dry.mp4, light.mp4, heavy.mp4), bench photography, oral presentation slide deck, and PO 10 Q&A preparation."],
        ],
        [0.9, 4.3, 3.2, 7.0],
        font_size=7.6,
        center_cols=[0],
        cell_pad_v=18,
        line_spacing=1.04
    )

    add_table_caption(doc, "Table 5: Project Execution Timeline (Weeks 10–15, Semester 1 2026/2027)", space_before=5)
    add_utem_table(
        doc,
        ["Week (Dates)", "Assignment Phase", "Planned Milestones & Deliverables", "Status"],
        [
            ["Week 10\n(30 Nov – 4 Dec 2026)", "Group Formation & Problem Definition",
             "Form Group I, analyze Malaysian urban flash-flood hazard, define RainGuard-1768 title, finalize hardware BOM (mbed LPC1768, MH-RD, passive buzzer).", "Completed"],
            ["Week 11\n(7 – 11 Dec 2026)", "Project Proposal & Hardware Design",
             "Produce block diagram, 3.3 V safe schematic, pin/port & ADC register maps, interactive 3D breadboard wiring guide, task matrix, and Week 11 Proposal.", "Completed"],
            ["Week 12\n(14 – 18 Dec 2026)", "Firmware Coding & Verification",
             "Implement bare-metal ARM Cortex-M3 assembly program (RainGuard1.s) in Keil µVision5; verify 0 errors/0 warnings and register-level debugger simulation.", "Completed"],
            ["Week 13\n(21 – 25 Dec 2026)", "Lab Assembly, Debugging & Flashing",
             "Assemble MB-102 circuit in FTKEK lab, debug ADC START & passive buzzer tone synthesis in Keil µVision5 (LO1.uvprojx), patch vector checksum, and flash RainGuard1.bin.", "Completed"],
            ["Week 14\n(28 Dec 2026 – 1 Jan 2027)", "Live Demo Video & Final Report",
             "Capture live bench photos and 3-stage test videos (dry.mp4, light.mp4, heavy.mp4), verify buzzer acoustic FFT, complete SDG-9 discussion, and submit Report.", "Completed"],
            ["Week 15\n(4 – 8 Jan 2027)", "Face-to-Face Group Presentation",
             "Conduct live hardware demonstration and group oral presentation (PO 10 Oral Communication) with technical Q&A session.", "Scheduled"],
        ],
        [3.1, 3.0, 7.4, 1.9],
        font_size=7.6,
        center_cols=[3],
        cell_pad_v=16,
        line_spacing=1.04
    )

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 1", "INTRODUCTION", bm_name="bm_ch1", new_page=True)

    add_h1(doc, "1.1 Introduction", bm_name="bm_1_1", space_before=6)
    add_body_p(
        doc,
        "Climate variability and rapid urban expansion across Southeast Asia have markedly intensified the "
        "frequency and peak intensity of short-duration convective cloudbursts. Across Malaysia—particularly in "
        "Kuala Lumpur, Selangor, Melaka, Penang, and Johor Bahru—localized flash floods routinely occur when "
        "torrential downpours overwhelm municipal stormwater drains within 15 to 45 minutes (MetMalaysia, 2025). Official "
        "assessments published by the Department of Statistics Malaysia (DOSM) record RM 6.1 billion in total "
        "flood losses during 2021/2022, followed by RM 755.4 million in 2023 and RM 933.4 million in 2024, "
        "with public infrastructure, residential homes, parked vehicles, and open-air commercial or "
        "agricultural yards bearing recurring damage (DOSM, 2024–2025). While national platforms operated by MetMalaysia, "
        "NADMA, and JPS (Public InfoBanjir) deliver invaluable regional hydrological advisories (NADMA & JPS, 2025), "
        "individual premises rarely possess dedicated, real-time localized rainfall intensity warning units."
    )
    add_body_p(
        doc,
        "Conventional low-cost rain detectors often depend solely on a single-bit digital comparator output, "
        "which triggers identically for isolated light mist and a hazardous flash-flood cloudburst, causing "
        "alert fatigue or delayed intervention. Meanwhile, cloud-dependent IoT monitors are vulnerable to "
        "Wi-Fi or cellular outages precisely during severe thunderstorms. To address both engineering gaps, "
        "this project develops RainGuard-1768, an autonomous bare-metal embedded monitoring system built on "
        "the ARM Cortex-M3 mbed NXP LPC1768 microcontroller (NXP Semiconductors, 2016; Ünsalan et al., 2022). By programming the LPC1768 12-bit ADC "
        "and Fast GPIO peripherals directly in Keil µVision5 using ARM Cortex-M3 assembly language (RainGuard1.s), "
        "RainGuard-1768 provides deterministic, zero-OS-overhead, three-level rainfall classification with "
        "graduated LED and passive-buzzer acoustic warnings."
    )

    add_h1(doc, "1.2 Theory and Background", bm_name="bm_1_2", new_page=True)
    add_body_p(
        doc,
        "The design of RainGuard-1768 integrates four foundational microprocessor engineering principles "
        "covered in BERN 2423 Microprocessor Technology:",
        first_line_indent=False,
        space_after=4,
    )
    add_bullet_p(
        doc,
        "1. ARM Cortex-M3 Memory-Mapped I/O (MMIO): ",
        "In the NXP LPC1768 architecture, peripheral configuration and data registers reside within a unified "
        "4 GB linear address space (NXP Semiconductors, 2016). Fast GPIO Ports 0 and 1 sit directly on the local AHB bus (base "
        "0x2009 C000) for single-cycle atomic bit updates via FIOxSET and FIOxCLR, eliminating read-modify-"
        "write hazards when toggling indicator LEDs or acoustic transducers (Zhu, 2023)."
    )
    add_bullet_p(
        doc,
        "2. Resistive Raindrop Transduction (MH-RD + LM393): ",
        "The MH-RD sensing plate consists of exposed interdigitated copper/nickel traces wired in series "
        "with a fixed 10 kΩ pull-up resistor on the blue LM393 conditioning PCB. Water droplets bridge "
        "adjacent tracks, decreasing surface resistance R_plate inversely with wetness and lowering the "
        "divider analog output voltage V_AO = V_CC × [R_plate / (R_plate + 10 kΩ)] from ~3.3 V (dry) toward "
        "0 V (heavy water film) (Wijaya, n.d.)."
    )
    add_bullet_p(
        doc,
        "3. 12-Bit Successive Approximation Register (SAR) ADC Quantization: ",
        "The LPC1768 integrates an 8-channel, 12-bit SAR ADC (ADC0) clocked at <= 13 MHz with a 65-clock "
        "conversion cycle (NXP Semiconductors, 2016). Referenced to VDDA = 3.30 V, its quantization step size is 3.30 V / 4096 = "
        "0.8057 mV/LSB, mapping analog voltage V_AO cleanly to 12-bit integer codes D_out in [0, 4095]."
    )
    add_bullet_p(
        doc,
        "4. Passive vs. Active Acoustic Transducer Actuation: ",
        "Whereas an active DC buzzer contains an internal self-oscillating circuit and sounds when driven "
        "with a steady logic HIGH (3.3 V), a passive electromagnetic/piezo buzzer requires an externally "
        "synthesized 50% duty-cycle square wave (typically 2.0–3.2 kHz) generated by toggling P0.8 via "
        "FIO0SET and FIO0CLR to vibrate its acoustic diaphragm audibly."
    )

    add_h1(doc, "1.3 Objectives", bm_name="bm_1_3", new_page=True)
    add_body_p(
        doc,
        "The primary engineering objectives of this group assignment are to:",
        first_line_indent=False,
        space_after=4,
    )
    add_bullet_p(doc, "", "Design and assemble a 3.3 V safe hardware interface connecting an MH-RD raindrop sensing module (AO and DO) and a 2-pin passive buzzer to an mbed NXP LPC1768 board on an MB-102 breadboard.")
    add_bullet_p(doc, "", "Develop, assemble, and verify bare-metal ARM Cortex-M3 firmware (Keil µVision5 assembly program RainGuard1.s) performing direct memory-mapped register programming of PCONP, PCLKSEL0, PINSEL0/3, PINMODE3, AD0CR, AD0GDR, and Fast GPIO0/1.")
    add_bullet_p(doc, "", "Implement and experimentally validate deterministic 3-level rainfall intensity detection (Dry, Light Rain Warning, and Heavy Rain Critical Alert) via onboard LED1–LED4 and square-wave passive buzzer tones.")
    add_bullet_p(doc, "", "Evaluate and align the embedded system design with two specific targets of United Nations Sustainable Development Goal 9 (SDG 9 Targets 9.1 and 9.4).")

    # =========================================================================
    # CHAPTER 2: PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT
    # (NOW CONTAINS ALL BLOCK DIAGRAM, HARDWARE INVENTORY, SCHEMATIC & ADC DESIGN!)
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 2", "PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT", bm_name="bm_ch2", new_page=True)

    add_h1(doc, "2.1 System Block Diagram and Hardware Architecture", bm_name="bm_2_1", space_before=6)
    add_body_p(
        doc,
        "RainGuard-1768 is structured around three tightly coupled embedded hardware stages: an analog/digital "
        "raindrop sensing front end, an ARM Cortex-M3 processing core (mbed NXP LPC1768), and a dual-modality "
        "visual and acoustic warning output stage. Figure 1 presents the complete end-to-end functional system "
        "block diagram illustrating signal flow, power domains, and internal LPC1768 peripheral paths."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig1_system_block_diagram.png"),
        14.6,
        "Figure 1: RainGuard-1768 Functional System Block Diagram Showing Mandatory Analog Input (AO), Optional Digital Input (DO), LPC1768 Core, and Multi-Stage Alert Outputs."
    )
    add_body_p(
        doc,
        "As illustrated in Figure 1, the input sensing stage energizes the blue LM393 conditioning PCB strictly "
        "from mbed Pin 40 (VOUT, +3.3 V) so that its analog rainfall voltage AO stays safely bounded within "
        "0–3.3 V before entering 12-bit ADC Channel 5 (AD0.5 on P1.31 / p20), while its active-LOW comparator "
        "output DO feeds P0.9 (p5). The LPC1768 core continuously samples AD0.5, classifies rainfall severity "
        "into Dry, Light Rain, or Heavy Rain tiers, and drives the onboard Port 1 LEDs (LED1–LED4) together "
        "with a 2-pin passive acoustic buzzer on P0.8 (p6). Figure 2 displays the physical hardware inventory "
        "prepared for breadboard assembly, and Table 6 lists the complete Bill of Materials (BOM)."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "hardware_components.jpg"),
        9.6,
        "Figure 2: Physical Hardware Inventory — MB-102 Solderless Breadboard, MH-RD Raindrop Sensing Plate, Blue LM393 Comparator Module, 2-Pin Passive Buzzer, and Dupont Jumper Cables."
    )
    add_table_caption(doc, "Table 6: Hardware Bill of Materials (BOM) and Electrical Specifications", space_before=6)
    add_utem_table(
        doc,
        ["Component", "Model / Specification", "Qty", "Operating Voltage", "Interface / Role in System"],
        [
            ["Microcontroller Board", "mbed NXP LPC1768 (ARM Cortex-M3, 512 kB Flash, 64 kB SRAM, 12-bit ADC)", "1", "5 V USB / 3.3 V core", "Main MCU, AD0.5 (p20), Fast GPIO0/1, USB drag-and-drop flashing"],
            ["Raindrop Sensor Module", "MH-RD Nickel-Plated Sensing Plate + Blue LM393 Comparator PCB", "1", "3.3 V via mbed VOUT", "Analog rainfall intensity (AO -> p20) & digital flag (DO -> p5)"],
            ["Acoustic Alert Device", "2-Pin 12 mm Passive Magnetic/Piezo Buzzer (Verified in Lab)", "1", "3.3 V square wave", "Synthesized ~2.0 kHz warning beep & ~2.1/3.0 kHz siren on P0.8 (p6)"],
            ["Visual Status Indicators", "Onboard mbed Surface-Mount Blue LEDs (LED1–LED4)", "4", "3.3 V internal", "Multi-stage visual rainfall severity bar (P1.18, P1.20, P1.21, P1.23)"],
            ["Prototyping Platform", "MB-102 830-Point Solderless Breadboard + Dupont Jumpers", "1 set", "—", "Compact continuous-rail wiring & 2-pin F-F sensor plate ribbon"],
        ],
        [2.9, 4.3, 0.9, 2.5, 4.8],
        font_size=8.6,
        center_cols=[2, 3]
    )

    add_h1(doc, "2.2 Schematic Circuit Design and 3.3 V ADC Safety Conditioning", bm_name="bm_2_2", new_page=True)
    add_body_p(
        doc,
        "Figure 3 presents the complete 3.3 V safe schematic circuit and MB-102 breadboard wire routing "
        "connecting the mbed NXP LPC1768, MH-RD raindrop sensing plate, blue LM393 conditioning module, and "
        "2-pin passive buzzer. A critical electrical constraint specified in NXP UM10360 Table 530 is that "
        "analog input voltages applied to AD0.0–AD0.7 must never exceed VDDA (3.3 V); exceeding VDDA causes "
        "invalid saturation and risks ESD clamping-diode damage to the LPC1768 silicon (NXP Semiconductors, 2016). RainGuard-1768 "
        "therefore supplies LM393 VCC strictly from mbed Pin 40 (VOUT, regulated +3.3 V) and leaves Pin 39 "
        "(VU, +5 V) unconnected, while tying all grounds together on the shared MB-102 ground bus."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig2_circuit_schematic.png"),
        12.4,
        "Figure 3: Complete RainGuard-1768 Hardware Schematic Circuit and 3.3 V Safe Wiring Diagram on MB-102 Breadboard."
    )
    add_body_p(
        doc,
        "Internally, the LM393 conditioning module forms a resistive voltage divider between a fixed 10 kΩ "
        "pull-up resistor connected to V_CC = 3.30 V and the variable plate resistance R_plate connected to GND:"
    )
    add_body_p(
        doc,
        "V_AO = V_CC × [ R_plate / (R_plate + 10 kΩ) ],     where V_CC = 3.30 V",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_line_indent=False,
        space_after=4,
        size_pt=11.5,
        italic=True
    )
    add_body_p(
        doc,
        "With 12-bit SAR resolution (2^12 = 4096 levels) referenced to V_ref = 3.30 V, the quantization step "
        "size (1 LSB) and digital output code D_out are computed as:"
    )
    add_body_p(
        doc,
        "Step Size = V_ref / 2^12 = 3.30 V / 4096 = 0.8057 mV/LSB\n"
        "D_out = floor( V_AO / Step Size ) = floor( V_AO × 4095 / 3.30 )",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_line_indent=False,
        space_after=6,
        size_pt=11.5,
        italic=True
    )
    add_body_p(
        doc,
        "Under dry conditions (R_plate >> 1 MΩ), V_AO approaches 3.24–3.30 V (D_out ≈ 4020–4095). During light "
        "rainfall (R_plate ≈ 10 kΩ), V_AO drops to ~1.65 V (D_out ≈ 2048). Under heavy rainfall (R_plate <= "
        "3.4 kΩ), V_AO falls below 0.85 V (D_out <= 1055). Furthermore, UM10360 Section 29.6.3 mandates "
        "disabling internal pull-up and pull-down resistors on P1.31 via PINMODE3[31:30] = 0b10 so the "
        "microcontroller's ~40 kΩ internal pull-up does not load the MH-RD divider (NXP Semiconductors, 2016). Figure 4 plots this "
        "nonlinear transfer characteristic alongside all three decision zones and hysteresis bands."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig4_adc_response_curve.png"),
        14.6,
        "Figure 4: MH-RD Analog Output Voltage (V_AO) and 12-Bit ADC Quantization Curve Showing Dry, Light Rain, Heavy Rain Zones, and ±100-Count Hysteresis Bands."
    )

    add_h1(doc, "2.3 Physical Breadboard Prototype Assembly", bm_name="bm_2_3", new_page=True)
    add_body_p(
        doc,
        "Figure 5 presents the completed physical RainGuard-1768 prototype assembled on the FTKEK microprocessor "
        "laboratory bench in strict accordance with the schematic in Figure 3. The mbed NXP LPC1768 sits cleanly "
        "across the central trench of the MB-102 breadboard (0.9-inch DIP-40 pitch) powered via Mini-USB from "
        "the host PC, with the 2-pin passive buzzer seated across separate tie-point columns to the right of the "
        "mbed. The blue LM393 comparator board—verified energized by its illuminated green PWR-LED—receives "
        "regulated +3.3 V from mbed VOUT (Pin 40), routes AO cleanly to mbed p20 (AD0.5), and connects to the "
        "external MH-RD copper raindrop plate via the non-polarized 2-pin female-to-female ribbon cable. An "
        "interactive 3D breadboard wiring viewer (web_3d_schematic/index.html) was also built in the project "
        "repository (Lew et al., 2026) to verify exact hole-by-hole placement prior to bench assembly."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "lab_prototype_bench.jpg"),
        14.6,
        "Figure 5: Completed Physical RainGuard-1768 Prototype Assembled on the FTKEK Laboratory Bench Showing mbed NXP LPC1768, MB-102 Breadboard, Passive Buzzer, Energized Blue LM393 Module (Green PWR-LED ON), and MH-RD Sensing Plate."
    )

    # =========================================================================
    # CHAPTER 3: PROJECT CODING, PROGRAM AND FLOWCHART
    # (NOW CONTAINS THE PROGRAM FLOWCHART RIGHT AT 3.1!)
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 3", "PROJECT CODING, PROGRAM AND FLOWCHART", bm_name="bm_ch3", new_page=True)

    add_h1(doc, "3.1 Software Execution Flowchart and Bare-Metal Register Analysis", bm_name="bm_3_1", space_before=6)
    add_body_p(
        doc,
        "The complete bare-metal RainGuard-1768 application was written directly in ARM Cortex-M3 Thumb-2 "
        "assembly language (RainGuard1.s, 768 bytes), assembled and linked in Keil µVision5 (LO1.uvprojx, "
        "ARM Compiler V5.06) alongside startup_LPC17xx.s, and flashed directly onto the physical mbed NXP "
        "LPC1768 board (Lew et al., 2026). Figure 6 illustrates the complete software execution flowchart governing peripheral "
        "initialization, the RESET Power-On Self-Test, AD0.5 polling, and 3-level alert actuation, while "
        "Table 7 analyzes every bare-metal assembly register operation line by line."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig3_program_flowchart.png"),
        8.8,
        "Figure 6: RainGuard-1768 Complete Bare-Metal Firmware Execution Flowchart Showing Peripheral Initialization, RESET POST, AD0.5 Acquisition, and 3-Level Alert Classification."
    )
    add_table_caption(doc, "Table 7: Line-by-Line Bare-Metal LPC1768 Register Programming Analysis", space_before=6)
    add_utem_table(
        doc,
        ["Keil µVision5 Assembly Operation (RainGuard1.s)", "Register & Bits Modified", "Engineering Rationale & UM10360 Compliance"],
        [
            ["LDR R0, =PINSEL0; BIC R1, R1, #0x000F0000; STR R1, [R0]", "PINSEL0[19:16] = 0000", "Clears alternate SPI/I2S functions on P0.8 (p6) & P0.9 (p5) to select GPIO."],
            ["LDR R0, =FIO0DIR; ORR R1, #BUZZER_BIT; BIC R1, #RAIN_DO_BIT", "FIO0DIR[8]=1, FIO0DIR[9]=0", "Configures P0.8 (Buzzer) as digital output and P0.9 (LM393 DO) as digital input."],
            ["LDR R0, =FIO0MASK; BIC R1, R1, #0x00000300; STR R1, [R0]", "FIO0MASK[9:8] = 00", "Unmasks physical pin access on P0.8 and P0.9 (0 = enabled per UM10360 Table 112)."],
            ["PINSEL3 BIC #0xCF30; FIO1DIR ORR #LED_ALL; FIO1MASK BIC #LED_ALL", "PINSEL3 LEDs=00;\nFIO1DIR[23,21,20,18]=1", "Configures onboard mbed LED1–LED4 as unmasked Port 1 fast digital outputs."],
            ["LDR R0, =PCONP; ORR R1, R1, #0x1000; STR R1, [R0]", "PCONP[12] = 1 (PCADC)", "Energizes ADC0 silicon block BEFORE accessing AD0CR (required by UM10360 §29.1)."],
            ["LDR R0, =PCLKSEL0; ORR R1, R1, #0x03000000; STR R1, [R0]", "PCLKSEL0[25:24] = 11", "Selects PCLK_ADC = CCLK / 8 (12.0 MHz at 96 MHz CCLK)."],
            ["LDR R0, =PINSEL3; ORR R1, R1, #0xC0000000; STR R1, [R0]", "PINSEL3[31:30] = 11", "Connects P1.31 (mbed p20) to internal SAR ADC Channel 5 (AD0.5)."],
            ["LDR R0, =PINMODE3; BIC #0xC0000000; ORR #0x80000000", "PINMODE3[31:30] = 10", "Disables internal pull-up/pull-down on P1.31 to prevent loading MH-RD divider."],
            ["LDR R0, =AD0CR; STR #0x00200320 -> ORR #0x01000000 -> #0x00200320", "SEL=5, CLKDIV=3, PDN=1,\nSTART[26:24] edge", "Explicitly clears START[26:24]=000 before & after each conversion to prevent ADC stall."],
            ["LDR R4, [AD0GDR]; TST R4, #0x80000000; LSR #4; AND #0x0FFF", "AD0GDR[31] DONE,\nAD0GDR[15:4] RESULT", "Single atomic 32-bit read captures DONE and 12-bit code before auto-clear."],
            ["BL BUZZER_TONE (toggles FIO0SET / FIO0CLR bit 8 via DELAY_LOOP)", "FIO0SET/CLR bit 8 (P0.8)", "Generates 50% duty-cycle 2.0–3.0 kHz tones required to drive the passive buzzer."],
        ],
        [5.2, 3.2, 7.0],
        font_size=8.2,
        cell_pad_v=40
    )

    add_h1(doc, "3.2 Keil µVision5 Assembly Language Program (RainGuard1.s)", bm_name="bm_3_2", new_page=True)
    add_body_p(
        doc,
        "Listing 1 presents the complete, lab-verified ARM Cortex-M3 Thumb-2 assembly program "
        "(RainGuard1.s) assembled and linked in Keil µVision5 (LO1.uvprojx) with "
        "startup_LPC17xx.s to generate the 768-byte RainGuard1.bin deployed to the physical mbed board. "
        "It incorporates all five integration fixes discovered on the laboratory bench: weak SystemInit and "
        "__main exports for clean startup linkage, explicit AD0CR START[26:24] = 000 -> 001 re-triggering, "
        "a 150 ms RESET Power-On Self-Test (LED1–LED4 flash with ~2 kHz chirp), and the BUZZER_TONE "
        "50% duty-cycle square-wave subroutine driving the passive buzzer."
    )
    with open(os.path.join(ROOT, "keil_project", "asm", "RainGuard1.s"), "r", encoding="utf-8") as f:
        asm_src = f.read()
    add_code_block(doc, "Listing 1: RainGuard1.s — Lab-Verified Keil µVision5 Assembly Language Program (LO1.uvprojx)", asm_src)

    # =========================================================================
    # CHAPTER 4: PROJECT DEMONSTRATION AND RESULTS (100% REAL LAB EVIDENCE)
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 4", "PROJECT DEMONSTRATION AND RESULTS", bm_name="bm_ch4", new_page=True)

    add_h1(doc, "4.1 Keil µVision5 Lab Assembly, Flashing, and Build Verification", bm_name="bm_4_1", space_before=6)
    add_body_p(
        doc,
        "The RainGuard-1768 firmware was verified thoroughly on the FTKEK Keil µVision5 laboratory "
        "workstation before and during physical board execution. RainGuard1.s was assembled and linked "
        "alongside startup_LPC17xx.s inside Keil µVision5 (LO1.uvprojx, ARM Compiler V5.06 — armasm, armlink, "
        "and fromelf), achieving 0 Error(s) and 0 Warning(s) with a compact 768-byte code footprint (2% of the "
        "32 KB evaluation limit). Figure 7 displays the live Keil µVision5 debugger session captured directly on "
        "the lab PC, showing initialized ARM Cortex-M3 core registers (SP = 0x10000200, LR = 0xFFFFFFFF, "
        "PC = 0x000000CC, xPSR = 0x01000000), Thumb-2 disassembly (LDR r0,[pc,#36]; BLX r0), the RainGuard1.s "
        "source window, and the build confirmation message in the Command pane."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "keil_uvision5_lab_debug.jpg"),
        13.6,
        "Figure 7: Live Keil µVision5 Lab Debugger Screenshot (LO1.uvprojx / RainGuard1.s) Showing 768-Byte Footprint, ARM Cortex-M3 Core Registers, Disassembly, and Source Code."
    )
    add_body_p(
        doc,
        "Following binary conversion via fromelf --bin --output=@L.bin !L, the LPC1768 vector table checksum "
        "at offset 0x1C was patched to 0xEFFFF8F6 so the 32-bit sum of exception vectors 0 through 7 equals "
        "exactly 0x00000000 as required by the NXP LPC1768 on-chip Boot ROM (NXP Semiconductors, 2016). The verified image was then "
        "copied onto the mbed USB mass-storage drive (MBED F:) as RainGuard1.bin (1 KB on disk, dated "
        "11/12/2026 15:57), as evidenced in Figure 8. Table 8 summarizes the verified Keil µVision5 build "
        "and LPC1768 hardware register states."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "mbed_usb_flash_rainguard1.jpg"),
        9.6,
        "Figure 8: Windows File Explorer Capture of MBED (F:) USB Mass-Storage Drive Confirming Deployment of Checksum-Verified RainGuard1.bin (768 Bytes) onto the Physical LPC1768 Board."
    )
    add_table_caption(doc, "Table 8: Verified Keil µVision5 Build, LPC1768 Register States, and Hardware Verification Results", space_before=5)
    add_utem_table(
        doc,
        ["Verification Item", "Expected Register / Target", "Observed Verified Result", "Status"],
        [
            ["Keil µVision5 Assembly Build (RainGuard1.s)", "0 Error(s), 0 Warning(s); valid boot checksum", "0 Error(s), 0 Warning(s); 768 B; vector 0x1C=0xEFFFF8F6 (sum=0)", "PASS"],
            ["PCONP & PCLKSEL0 Initialization", "PCADC=1 (0x1000); PCLK_ADC=11 (0x03000000)", "PCONP=0x00001000; PCLKSEL0=0x03000000", "PASS"],
            ["PINSEL3 & PINMODE3 (AD0.5 + LEDs)", "P1.31=11 (AD0.5), Mode=10 (No Pull), LEDs=00", "PINSEL3=0xC0000000; PINMODE3=0x80000000", "PASS"],
            ["AD0CR Control Register Setup", "SEL=Ch5, CLKDIV=3, BURST=0, PDN=1 (0x00200320)", "AD0CR=0x00200320 (START=000->001->000 verified)", "PASS"],
            ["Live ADC0 & Fast GPIO Outputs (Heavy)", "ADC < 1500 -> LED1–4 & Buzzer ON", "FIO1PIN=0x00B40000; P0.8 passive square-wave active", "PASS"],
            ["RESET POST & Passive Buzzer Drive", "150 ms LED1–4 flash + ~2 kHz chirp; 2.0–3.0 kHz square wave", "Verified on physical mbed hardware via BUZZER_TONE (P0.8)", "PASS"],
        ],
        [4.2, 4.3, 5.2, 1.7],
        font_size=7.8,
        center_cols=[3],
        cell_pad_v=24,
        line_spacing=1.06
    )

    add_h1(doc, "4.2 Technical Issues Identified and Resolved During Lab Integration", bm_name="bm_4_2", new_page=True)
    add_body_p(
        doc,
        "Transitioning bare-metal embedded code from compilation onto physical LPC1768 laboratory hardware "
        "revealed five practical hardware-software integration issues. Each fault was systematically "
        "diagnosed using Keil µVision5 linker maps, UM10360 register rules, and physical breadboard continuity "
        "checks, and resolved completely as documented in Table 9."
    )
    add_table_caption(doc, "Table 9: Technical Issues Identified and Resolved During Laboratory Hardware Integration", space_before=6)
    add_utem_table(
        doc,
        ["#", "Issue Observed in Lab", "Root Cause Analysis", "Engineering Resolution Applied"],
        [
            ["1", "Linker entry-point mismatch with startup_LPC17xx.s",
             "Initial reference assembly exported rain_asm_main, whereas Keil Reset_Handler imports SystemInit and __main.",
             "Added EXPORT SystemInit [WEAK] (BX LR) and EXPORT __main in RainGuard1.s; rebuilt cleanly with 0 errors and 0 warnings."],
            ["2", "Compiled .bin image not located inside Objects\\ folder",
             "Keil post-build command fromelf --bin --output=@L.bin !L emitted LO1.bin into the project root rather than Objects\\.",
             "Verified LO1.lnp linked rainguard1.o + startup_lpc17xx.o, patched LPC1768 vector checksum (0xEFFFF8F6), and flashed F:\\RainGuard1.bin."],
            ["3", "12-bit ADC stalled after completing first conversion",
             "Leaving AD0CR START[26:24] = 001 continuously prevented the required 000 -> 001 transition to trigger subsequent conversions.",
             "Updated MAIN_LOOP in RainGuard1.s to write START = 000 explicitly before and after every AD0.5 conversion cycle."],
            ["4", "No audible sound from 2-pin buzzer during wet tests",
             "Physical bench testing identified the 2-pin buzzer as a passive transducer, which only clicks softly under steady DC HIGH.",
             "Implemented BUZZER_TONE (50% duty-cycle square wave on P0.8): ~2.0 kHz intermittent beep for Light Rain and ~2.1 / ~3.0 kHz siren for Heavy Rain."],
            ["5", "Breadboard wiring misalignment & silent boot ambiguity",
             "AO jumper was misaligned from p20, unnecessary power-rail loops crowded the buzzer, and silent dry startup hid boot confirmation.",
             "Rewired into a tidy continuous-rail layout (left rail half), separated buzzer legs cleanly, and added a 150 ms RESET POST (LED1–LED4 flash + chirp)."],
        ],
        [0.8, 3.6, 5.1, 5.9],
        font_size=8.4,
        center_cols=[0]
    )

    add_h1(doc, "4.3 Physical Hardware Live Demonstration and Acoustic Verification", bm_name="bm_4_3", new_page=True)
    add_body_p(
        doc,
        "After flashing RainGuard1.bin onto the physical mbed NXP LPC1768 and pressing the onboard RESET "
        "pushbutton, the prototype executed the 150 ms Power-On Self-Test (all four onboard blue LEDs "
        "flashed briefly alongside a single ~2.0 kHz startup chirp), confirming live Cortex-M3 execution and "
        "passive buzzer actuation. The assembled circuit was then tested across three recorded laboratory "
        "demonstration clips archived in the repository (evidence/demo_videos/dry.mp4, light.mp4, and "
        "heavy.mp4). Figure 9 presents extracted high-resolution video frames paired with zoomed insets "
        "of the mbed LED1–LED4 indicator bank across all operating states."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig7_hardware_demo_3stage.png"),
        15.0,
        "Figure 9: Physical Hardware Demonstration Frames Extracted from Recorded Lab Videos (dry.mp4, light.mp4, heavy.mp4) with Zoomed mbed LED1–LED4 Insets Confirming 0 LEDs (Dry), 1 LED (Light Rain), and All 4 LEDs (Heavy Rain Surge)."
    )
    add_body_p(
        doc,
        "Visual inspection of Figure 9 confirms exact physical alignment with the firmware specification: "
        "(a) Under dry conditions (dry.mp4, t = 1.20 s), the copper MH-RD plate remains dry, only the LM393 "
        "green PWR-LED is lit, and all four mbed alert LEDs (LED1–LED4) remain completely OFF; "
        "(b) Applying damp cotton contact to the plate (light.mp4, t = 2.75 s) illuminates both LM393 status "
        "LEDs and drives LED1 (P1.18) brightly ON while LED2–LED4 remain OFF; "
        "(c) Pressing saturated wet cotton firmly across the copper grid (light.mp4, t = 0.85 s, driving "
        "ADC < 1500) immediately activates all four onboard blue LEDs (LED1–LED4) simultaneously; and "
        "(d) Leaving wet tissue resting across the lower grid (heavy.mp4, t = 0.60 s) sustains continuous "
        "wet-alert signaling until the moisture is wiped away."
    )
    add_body_p(
        doc,
        "To objectively verify the passive buzzer's acoustic response, the 44.1 kHz audio tracks of dry.mp4, "
        "light.mp4, and heavy.mp4 were analyzed via short-time Fast Fourier Transform (FFT) across the "
        "1.4–4.6 kHz buzzer harmonic band. Figure 10 plots the resulting time-domain acoustic envelopes: "
        "dry.mp4 exhibits complete silence (peak magnitude < 0.30 throughout all 2.38 s); light.mp4 captures "
        "both the initial Heavy Rain dual-tone surge at t = 0.60–0.78 s (~3.0 kHz and ~4.27 kHz peaks "
        "coinciding with the 4-LED illumination in Figure 9(c)) and three clean intermittent Light Rain "
        "warning beeps at t = 2.75 s, 4.55 s, and 6.65 s (~2.0 kHz fundamental / 3.98 kHz second harmonic); "
        "and heavy.mp4 confirms rapid repeated alarm pulses at ~0.75 s spacing (t = 0.45 s and 1.25 s). "
        "Table 10 consolidates all physical hardware and functional test-case results."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig8_audio_fft_verification.png"),
        14.8,
        "Figure 10: Measured Passive Buzzer Acoustic Output Verification (1.4–4.6 kHz Band FFT Envelope) Extracted Directly from Lab Recordings dry.mp4, light.mp4, and heavy.mp4."
    )
    add_table_caption(doc, "Table 10: Complete Hardware Verification & Functional Demonstration Test-Case Matrix", space_before=6)
    add_utem_table(
        doc,
        ["Test ID", "Rainfall / Hardware Condition", "12-Bit ADC (AD0.5)", "LED1–LED4 Observed", "Passive Buzzer (P0.8)", "Lab Evidence / Status"],
        [
            ["POST", "Press mbed RESET Button", "Startup self-test", "LED1–LED4 flash ~150 ms -> OFF", "Single ~2.0 kHz chirp", "VERIFIED ON HARDWARE"],
            ["TC1", "Dry Sensing Plate (Baseline)", ">= 3000 (~3.1–3.3 V)", "ALL 4 LEDs OFF (0 / 4)", "Silent (FFT < 0.30)", "PASS (dry.mp4, Fig. 9a)"],
            ["TC2", "Light Rain (Damp Contact)", "1500–2999 (~1.4–2.3 V)", "LED1 ON; LED2–4 OFF (1 / 4)", "Intermittent ~2 kHz beep", "PASS (light.mp4, Fig. 9b)"],
            ["TC3", "Heavy Rain (Saturated Grid)", "< 1500 (< 1.21 V)", "LED1–LED4 ALL ON (4 / 4)", "Dual-tone ~3.0/4.3 kHz", "PASS (light.mp4 0.85s, Fig. 9c)"],
            ["TC4", "Sustained Wet Tissue Contact", "Wet contact (< 3000)", "Active LED alert + LM393 DO ON", "Rapid ~0.75 s pulses", "PASS (heavy.mp4, Fig. 9d)"],
            ["TC5", "Drying Recovery (Lift / Wipe)", ">= 3000 (~2.9–3.3 V)", "Returns cleanly to ALL OFF", "Buzzer stops cleanly", "PASS (light.mp4 t > 8 s)"],
        ],
        [1.3, 3.2, 2.5, 2.8, 2.7, 2.9],
        font_size=8.1,
        center_cols=[0, 5]
    )

    # =========================================================================
    # CHAPTER 5: SDG-9 CONSIDERATION AND DISCUSSION
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 5", "SDG-9 CONSIDERATION AND DISCUSSION", bm_name="bm_ch5", new_page=True)

    add_h1(doc, "5.1 Engineering Discussion of Hardware Performance", bm_name="bm_5_1", space_before=6)
    add_body_p(
        doc,
        "The experimental bench results in Chapter 4 validate the core architectural thesis of RainGuard-1768: "
        "direct bare-metal register control of the LPC1768 12-bit SAR ADC and Fast GPIO peripherals yields "
        "predictable, low-latency, multi-stage rainfall detection with minimal memory overhead (768 bytes in "
        "Keil µVision5 ARM Thumb-2 assembly). Crucially, physical testing exposed two real-world "
        "hardware subtleties that pure textbook design often overlooks. First, software-triggered SAR ADC "
        "conversions on the LPC1768 strictly require clearing AD0CR START[26:24] back to 0b000 between samples "
        "to generate a fresh start edge; overlooking this locks the converter after its initial sample. Second, "
        "identifying whether an unlabelled 2-pin buzzer is passive rather than active is essential before "
        "deployment, because passive transducers demand square-wave tone synthesis rather than steady DC HIGH."
    )
    add_body_p(
        doc,
        "The recorded videos and FFT spectra also demonstrate why analog quantization on AD0.5 outperforms "
        "single-bit digital comparators. In light.mp4, light dampness on the sensing traces triggered LED1 "
        "with a calm intermittent warning beep, whereas firmer saturated water bridging across the copper bus "
        "immediately escalated the output to all four LEDs and a high-urgency dual-tone siren. Once moisture "
        "was removed, the system returned cleanly to its silent baseline without latching faults. This "
        "graduated behavior directly fulfills all four project objectives defined in Section 1.3."
    )

    add_h1(doc, "5.2 Alignment with SDG Target 9.1: Resilient and Affordable Localized Infrastructure", bm_name="bm_5_2", new_page=True)
    add_body_p(
        doc,
        "United Nations Sustainable Development Goal 9 (SDG 9) urges engineers to “Build resilient "
        "infrastructure, promote inclusive and sustainable industrialization and foster innovation” "
        "(United Nations Department of Economic and Social Affairs [UN DESA], 2025). "
        "Official UN wording for Target 9.1 states: “Develop quality, reliable, sustainable and resilient "
        "infrastructure, including regional and transborder infrastructure, to support economic development "
        "and human well-being, with a focus on affordable and equitable access for all” (UN DESA, 2025)."
    )
    add_body_p(
        doc,
        "Urban stormwater drains, residential basement ramps, school walkways, and rural culverts remain "
        "highly exposed to sudden tropical cloudbursts that strike faster than macro-scale weather bulletins "
        "can reach local occupants (DOSM, 2024–2025; MetMalaysia, 2025). RainGuard-1768 strengthens infrastructural resilience in three "
        "concrete ways. First, its autonomous bare-metal Cortex-M3 firmware operates completely independently "
        "of Wi-Fi routers, cellular towers, or cloud APIs—ensuring uninterrupted warnings during severe "
        "storms when communication networks drop out. Second, graduated 12-bit analog intensity classification "
        "gives facility caretakers proactive lead time during Light Rain (Level 1) to clear blocked grates "
        "or protect electrical assets before Heavy Rain (Level 2) triggers immediate flood-readiness alarms. "
        "Third, with peripheral sensing and alert hardware costing under RM 35, the system promotes equitable "
        "and affordable access for low-income urban neighborhoods and rural communities."
    )

    add_h1(doc, "5.3 Alignment with SDG Target 9.4: Sustainable Infrastructure Upgrading and Retrofitting", bm_name="bm_5_3")
    add_body_p(
        doc,
        "Official UN wording for Target 9.4 states: “By 2030, upgrade infrastructure and retrofit industries "
        "to make them sustainable, with increased resource-use efficiency and greater adoption of clean and "
        "environmentally sound technologies and industrial processes, with all countries taking action in "
        "accordance with their respective capabilities” (UN DESA, 2025)."
    )
    add_body_p(
        doc,
        "Small- and medium-scale industrial storage yards, construction depots, logistics loading bays, and "
        "agro-industrial drying facilities frequently operate legacy open-air structures that cannot "
        "economically be demolished and rebuilt. RainGuard-1768 provides a clean, non-invasive retrofitting "
        "pathway directly aligned with Target 9.4. Operating exclusively on a regulated 3.3 V rail with "
        "sub-watt power consumption and selective PCONP peripheral power gating (energizing only ADC0 and "
        "Fast GPIO0/1), the controller can be retrofitted onto existing warehouse awnings, drainage sumps, "
        "or agricultural irrigation timers. Timely heavy-rain warnings prevent moisture spoilage of raw "
        "materials (cement, timber, textiles, or harvested crops) and avoid water-induced electrical faults—"
        "improving resource-use efficiency and cutting industrial waste. Moreover, abundant spare LPC1768 "
        "GPIO, PWM, UART, CAN, and Ethernet peripherals (NXP Semiconductors, 2016) enable straightforward future upgrades to "
        "motorized stormwater valves, solar sump pumps, or rain-cutoff smart irrigation. Table 11 maps "
        "RainGuard-1768's engineering features directly to both SDG 9 targets."
    )
    add_table_caption(doc, "Table 11: Mapping of RainGuard-1768 Engineering Features to UN SDG 9 Targets 9.1 and 9.4", space_before=6)
    add_utem_table(
        doc,
        ["SDG 9 Target", "RainGuard-1768 Engineering Feature", "Direct Real-World Sustainability & Resilience Impact"],
        [
            ["Target 9.1\n(Quality, Reliable, Resilient & Affordable Infrastructure)",
             "• Autonomous bare-metal LPC1768 execution (zero cloud/Wi-Fi dependency)\n• 3-stage 12-bit ADC intensity quantization (Dry / Light / Heavy)\n• Low-cost peripheral BOM (< RM 35)",
             "Delivers deterministic localized flash-flood early warning during storms even if power-grid internet fails; makes resilient sensing accessible to vulnerable urban and rural communities."],
            ["Target 9.4\n(Upgrade Infrastructure & Retrofit Industries Sustainably)",
             "• Non-invasive 3.3 V sub-watt modular retrofit architecture\n• Selective PCONP peripheral clock/power gating\n• Extensible LPC1768 I/O for automated drainage pumps & rain-cutoff irrigation",
             "Upgrades legacy warehouses, construction yards, and farms without structural replacement; prevents rain-damaged material waste and enables water-conserving clean automation."],
        ],
        [3.6, 5.7, 6.1],
        font_size=8.6
    )

    # =========================================================================
    # CHAPTER 6: CONCLUSION, RECOMMENDATIONS AND REFERENCES
    # =========================================================================
    add_chapter_heading(doc, "CHAPTER 6", "CONCLUSION, RECOMMENDATIONS AND REFERENCES", bm_name="bm_ch6", new_page=True)

    add_h1(doc, "6.1 Conclusion", bm_name="bm_6_1", space_before=6)
    add_body_p(
        doc,
        "In conclusion, all technical and sustainability objectives of RainGuard-1768 were successfully "
        "achieved and validated on physical ARM Cortex-M3 hardware. A 3.3 V safe hardware circuit interfacing "
        "the MH-RD raindrop sensing plate, blue LM393 signal-conditioning module, and 2-pin passive buzzer to "
        "the mbed NXP LPC1768 was assembled on an MB-102 breadboard and programmed at the bare-metal register "
        "level via PCONP, PCLKSEL0, PINSEL0/3, PINMODE3, AD0CR, AD0GDR, and Fast GPIO0/1 registers in strict "
        "compliance with NXP UM10360."
    )
    add_body_p(
        doc,
        "The ARM Cortex-M3 assembly build (RainGuard1.s, 768 bytes) assembled with zero errors and zero "
        "warnings in Keil µVision5, passed boot-vector checksum verification (0xEFFFF8F6), and executed live "
        "on the mbed board after resolving ADC conversion re-triggering and passive-buzzer square-wave drive "
        "requirements. Recorded laboratory demonstrations (dry.mp4, light.mp4, and heavy.mp4) and acoustic "
        "FFT analysis conclusively confirmed silent Dry baseline operation (0 LEDs), intermittent ~2.0 kHz "
        "Light Rain Warning alerts (LED1 ON), and urgent dual-tone Heavy Rain Critical Alerts (LED1–LED4 ON). "
        "By addressing UN SDG 9 Targets 9.1 and 9.4, RainGuard-1768 proves how compact, low-cost microprocessor "
        "systems can deliver resilient localized flash-flood warnings."
    )
    add_body_p(
        doc,
        "",
        bold_prefix="RainGuard1768 demo videos:",
        first_line_indent=False,
        space_before=4,
        space_after=2,
    )
    p_drv = doc.add_paragraph()
    p_drv.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_drv.paragraph_format.line_spacing = 1.5
    p_drv.paragraph_format.space_before = Pt(0)
    p_drv.paragraph_format.space_after = Pt(8)
    drv_url = "https://drive.google.com/file/d/1g9FWDjf-ZvRzsAujUNun3cFEUyzZT15S/view?usp=sharing"
    add_hyperlink(p_drv, drv_url, drv_url, size_pt=11)

    add_h1(doc, "6.2 Future Work and Recommendations", bm_name="bm_6_2", new_page=True)
    add_body_p(
        doc,
        "While the physical RainGuard-1768 prototype satisfied all laboratory verification criteria, several "
        "practical engineering enhancements are recommended for long-term outdoor field deployment:"
    )
    for prefix, body in [
        ("1. Anti-Corrosion Sensor Durability: ",
         "Continuous DC excitation across exposed copper/nickel MH-RD traces accelerates electrolysis over "
         "months of outdoor rainfall. Future revisions should pulse sensor excitation power via a GPIO MOSFET "
         "only during 1 ms ADC sampling windows."),
        ("2. Off-Grid Solar Power and Weatherproof Enclosure: ",
         "Integrating a compact 5 V solar panel, LiFePO4 battery charger, and IP65 polycarbonate enclosure "
         "will allow autonomous installation at remote culverts, rural bridges, and agricultural drying yards."),
        ("3. Telemetry and Automated Drainage Actuation: ",
         "Leveraging the LPC1768's unused UART/SPI/Ethernet peripherals to transmit LoRaWAN or MQTT rainfall "
         "intensity packets to municipal JPS dashboards."),
    ]:
        p_fw = doc.add_paragraph()
        p_fw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_fw.paragraph_format.left_indent = Cm(0.85)
        p_fw.paragraph_format.first_line_indent = Cm(-0.45)
        p_fw.paragraph_format.line_spacing = 1.5
        p_fw.paragraph_format.space_before = Pt(0)
        p_fw.paragraph_format.space_after = Pt(4)
        p_fw.paragraph_format.widow_control = True
        rb = p_fw.add_run(prefix)
        set_run_font(rb, size_pt=12, bold=True)
        rt = p_fw.add_run(body)
        set_run_font(rt, size_pt=12)

    # 6.3 References starts cleanly FLUSH AT THE TOP MARGIN of a new page!
    add_h1(doc, "6.3 References", bm_name="bm_6_3", new_page=True)
    add_apa_reference_list(doc, APA_REFS)


# =============================================================================
# EXACT TRUETYPE FONT-METRICS A4 PAGINATOR (CALIBRATED FOR WORD / WPS OFFICE)
# =============================================================================
_FONT_CACHE = {}


def _get_font(name, pt, bold=False):
    key = (name, pt, bold)
    if key not in _FONT_CACHE:
        px = max(6, int(round(pt * 2)))
        if "Courier" in (name or ""):
            _FONT_CACHE[key] = ImageFont.truetype(COUR_PATH, px)
        else:
            _FONT_CACHE[key] = ImageFont.truetype(TNR_B_PATH if bold else TNR_PATH, px)
    return _FONT_CACHE[key]


def _wrap_lines(text, width_pt, font, first_line_indent_pt=0.0):
    if not text:
        return 1
    total = 0
    for li, para_line in enumerate(text.split("\n")):
        if not para_line:
            total += 1
            continue
        words = para_line.split(" ")
        cur = ""
        lines = 1
        avail = max(40.0, width_pt - (first_line_indent_pt if li == 0 else 0.0))
        for w in words:
            cand = (cur + " " + w) if cur else w
            if font.getlength(cand) / 2.0 <= avail:
                cur = cand
            else:
                if cur:
                    lines += 1
                    avail = width_pt
                    cur = w
                else:
                    lines += max(1, int((font.getlength(w) / 2.0) // avail))
                    avail = width_pt
                    cur = w
        total += lines
    return total


def to_roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, sym in vals:
        while n >= v:
            out += sym
            n -= v
    return out


def compute_exact_page_map(docx_path):
    """Measure every element with exact TrueType metrics to compute bookmark display pages."""
    d = Document(docx_path)
    secs = list(d.sections)
    sec_i = 0

    def sec_info(si):
        s = secs[min(si, len(secs) - 1)]
        w_pt = s.page_width.pt - s.left_margin.pt - s.right_margin.pt
        h_pt = s.page_height.pt - s.top_margin.pt - s.bottom_margin.pt
        pgn = s._sectPr.find(qn("w:pgNumType"))
        fmt = pgn.get(qn("w:fmt")) if pgn is not None else "decimal"
        return w_pt, h_pt, fmt

    w_pt, h_pt, sec_fmt = sec_info(0)
    cur_y = 0.0
    abs_page = 1
    sec_page = 1
    bm_pages = {}
    bm_log = []

    def para_height(p_el, avail_w):
        pPr = p_el.find(qn("w:pPr"))
        sb = sa = 0.0
        ls_mult = 1.15
        exact_pt = None
        indent_l = indent_r = indent_fl = 0.0
        if pPr is not None:
            sp = pPr.find(qn("w:spacing"))
            if sp is not None:
                if sp.get(qn("w:before")):
                    sb = int(sp.get(qn("w:before"))) / 20.0
                if sp.get(qn("w:after")):
                    sa = int(sp.get(qn("w:after"))) / 20.0
                rule = sp.get(qn("w:lineRule"))
                if sp.get(qn("w:line")):
                    if rule == "exact":
                        exact_pt = int(sp.get(qn("w:line"))) / 20.0
                    else:
                        ls_mult = int(sp.get(qn("w:line"))) / 240.0
            ind = pPr.find(qn("w:ind"))
            if ind is not None:
                if ind.get(qn("w:left")):
                    indent_l = int(ind.get(qn("w:left"))) / 20.0
                if ind.get(qn("w:right")):
                    indent_r = int(ind.get(qn("w:right"))) / 20.0
                if ind.get(qn("w:firstLine")):
                    indent_fl = int(ind.get(qn("w:firstLine"))) / 20.0

        extents = p_el.xpath(".//wp:extent")
        if extents:
            cy_pt = int(extents[0].get("cy", "0")) / 12700.0
            return sb + cy_pt + sa + 4.0

        parts = []
        for node in p_el.iter():
            t = node.tag.split("}")[-1]
            if t == "t" and node.text:
                parts.append(node.text)
            elif t == "br" and node.get(qn("w:type")) != "page":
                parts.append("\n")
        txt = "".join(parts)
        sz_pt = 12.0
        fname = "Times New Roman"
        bold = False
        rPr = p_el.find(".//" + qn("w:rPr"))
        if rPr is not None:
            sz = rPr.find(qn("w:sz"))
            if sz is not None:
                sz_pt = int(sz.get(qn("w:val"))) / 2.0
            rf = rPr.find(qn("w:rFonts"))
            if rf is not None and rf.get(qn("w:ascii")):
                fname = rf.get(qn("w:ascii"))
            if rPr.find(qn("w:b")) is not None:
                bold = True

        font = _get_font(fname, sz_pt, bold)
        eff_w = max(40.0, avail_w - indent_l - indent_r)
        nlines = _wrap_lines(txt, eff_w, font, first_line_indent_pt=indent_fl)
        line_h = exact_pt if exact_pt is not None else (sz_pt * 1.15 * ls_mult)
        return sb + nlines * line_h + sa

    body_children = list(d.element.body)
    for idx_el, el in enumerate(body_children):
        tag = el.tag.split("}")[-1]
        if tag == "p":
            pPr = el.find(qn("w:pPr"))
            pbb_el = pPr.find(qn("w:pageBreakBefore")) if pPr is not None else None
            has_pbb = (pbb_el is not None and pbb_el.get(qn("w:val"), "1") not in ("0", "false", "False"))
            has_br = bool(el.xpath('.//w:br[@w:type="page"]'))
            has_sect = (pPr is not None and pPr.find(qn("w:sectPr")) is not None)
            kn_el = pPr.find(qn("w:keepNext")) if pPr is not None else None
            keep_next = (kn_el is not None and kn_el.get(qn("w:val"), "1") not in ("0", "false", "False"))
            txt = "".join(el.xpath(".//w:t/text()")).strip()

            if (has_pbb or has_br) and cur_y > 0.1:
                abs_page += 1
                sec_page += 1
                cur_y = 0.0
            if has_br and not txt:
                continue

            ph = para_height(el, w_pt)
            # Account for keep_with_next pushing a heading + next block together if near bottom
            lookahead = 0.0
            if keep_next and idx_el + 1 < len(body_children):
                nxt = body_children[idx_el + 1]
                if nxt.tag.split("}")[-1] == "p":
                    lookahead = min(para_height(nxt, w_pt), 160.0)
                else:
                    lookahead = 80.0

            if cur_y > 0.1 and (cur_y + ph + lookahead) > h_pt:
                abs_page += 1
                sec_page += 1
                cur_y = 0.0

            for bm in el.findall(qn("w:bookmarkStart")):
                name = bm.get(qn("w:name"))
                disp = to_roman(sec_page) if sec_fmt == "lowerRoman" else str(sec_page)
                bm_pages[name] = disp
                bm_log.append((abs_page, sec_i, disp, round(cur_y / h_pt * 100), name, txt[:62]))

            cur_y += ph
            if has_sect:
                sec_i += 1
                w_pt, h_pt, sec_fmt = sec_info(sec_i)
                abs_page += 1
                s_pgn = secs[min(sec_i, len(secs) - 1)]._sectPr.find(qn("w:pgNumType"))
                if s_pgn is not None and s_pgn.get(qn("w:start")):
                    sec_page = int(s_pgn.get(qn("w:start")))
                else:
                    sec_page += 1
                cur_y = 0.0

        elif tag == "tbl":
            rows = el.findall(qn("w:tr"))
            for row in rows:
                trPr = row.find(qn("w:trPr"))
                min_h = 0.0
                if trPr is not None:
                    trH = trPr.find(qn("w:trHeight"))
                    if trH is not None and trH.get(qn("w:val")):
                        min_h = int(trH.get(qn("w:val"))) / 20.0
                max_ch = min_h
                cells = row.findall(qn("w:tc"))
                for tc in cells:
                    tcPr = tc.find(qn("w:tcPr"))
                    cw = w_pt / max(1, len(cells))
                    pad_v = 6.5
                    if tcPr is not None:
                        tcW = tcPr.find(qn("w:tcW"))
                        if tcW is not None and tcW.get(qn("w:w")):
                            cw = int(tcW.get(qn("w:w"))) / 20.0
                        tcMar = tcPr.find(qn("w:tcMar"))
                        if tcMar is not None:
                            tm = tcMar.find(qn("w:top"))
                            bm_el = tcMar.find(qn("w:bottom"))
                            pad_v = ((int(tm.get(qn("w:w"))) if tm is not None else 55) +
                                     (int(bm_el.get(qn("w:w"))) if bm_el is not None else 55)) / 20.0
                    ch = pad_v
                    for cp in tc.findall(qn("w:p")):
                        ch += para_height(cp, max(30.0, cw - 10.0))
                    if ch > max_ch:
                        max_ch = ch
                if cur_y > 0.1 and max_ch <= h_pt and cur_y + max_ch > h_pt:
                    abs_page += 1
                    sec_page += 1
                    cur_y = 0.0
                cur_y += max_ch
                while cur_y > h_pt:
                    cur_y -= h_pt
                    abs_page += 1
                    sec_page += 1

    return bm_pages, bm_log, abs_page, sec_page


# =============================================================================
# AUTOMATED QUALITY ASSURANCE SELF-CHECK
# =============================================================================
def run_qa_audit(docx_path):
    doc = Document(docx_path)
    # Include both plain runs and <w:hyperlink> text across paragraphs & tables
    all_paras = ["".join(p._p.xpath(".//w:t/text()")).strip() for p in doc.paragraphs]
    all_paras = [t for t in all_paras if t]
    all_table_text = []
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                txt_c = "".join(c._tc.xpath(".//w:t/text()")).strip()
                if txt_c:
                    all_table_text.append(txt_c)
    full_text = "\n".join(all_paras + all_table_text)

    # 1. Verify email beside Elgin on Front Page ONLY (not Assessment Forms)
    assert LEADER_EMAIL in doc.tables[0].rows[1].cells[1].text, "FAIL: Email missing beside Elgin on Front Page!"
    assert LEADER_EMAIL not in doc.tables[3].rows[1].cells[0].text, "FAIL: Email should not be on Assessment Form p.1!"
    assert LEADER_EMAIL not in doc.tables[7].rows[3].cells[1].text, "FAIL: Email should not be on PO 10 Form!"

    # 2. Verify all 10 Figures and 11 Tables are captioned sequentially AND cross-referenced in prose
    prose_only = "\n".join(
        p for p in all_paras if not re.match(r"^(Figure|Table)\s+\d+:", p)
    )
    for n in range(1, 11):
        assert re.search(rf"\bFigure\s+{n}:", full_text), f"FAIL: Missing caption Figure {n}:"
        assert re.search(rf"\bFigure\s+{n}\b", prose_only), f"FAIL: Figure {n} not cross-referenced in prose!"
    assert not re.search(r"\bFigure\s+11\b", full_text), "FAIL: Unexpected Figure 11 reference!"
    for n in range(1, 12):
        assert re.search(rf"\bTable\s+{n}:", full_text), f"FAIL: Missing caption Table {n}:"
        assert re.search(rf"\bTable\s+{n}\b", prose_only), f"FAIL: Table {n} not cross-referenced in prose!"

    # 3. Verify Chapter 2 has Block Diagram + Schematic, Chapter 3 has Flowchart & Assembly ONLY
    ch2_idx = full_text.index("CHAPTER 2\nPROJECT DESIGN")
    ch3_idx = full_text.index("CHAPTER 3\nPROJECT CODING")
    ch4_idx = full_text.index("CHAPTER 4\nPROJECT DEMONSTRATION")
    ch2_txt = full_text[ch2_idx:ch3_idx]
    ch3_txt = full_text[ch3_idx:ch4_idx]
    assert "Figure 1:" in ch2_txt and "Figure 3:" in ch2_txt, "FAIL: Chapter 2 missing Block Diagram or Circuit Schematic!"
    assert "Figure 6:" in ch3_txt, "FAIL: Chapter 3 missing Program Flowchart!"
    assert "Listing 1:" in ch3_txt and "Listing 2:" not in full_text and "Listing 3:" not in full_text, "FAIL: Unexpected C11 Listing present!"

    # 4. Verify ZERO consecutive empty non-code paragraphs anywhere in body flow
    empty_run = 0
    max_empty_run = 0
    for el in doc.element.body:
        tag = el.tag.split("}")[-1]
        if tag != "p":
            empty_run = 0
            continue
        txt = "".join(el.xpath(".//w:t/text()")).strip()
        has_img = bool(el.xpath(".//w:drawing"))
        has_sect = bool(el.xpath("./w:pPr/w:sectPr"))
        has_shd = bool(el.xpath("./w:pPr/w:shd"))
        if not txt and not has_img and not has_sect and not has_shd:
            empty_run += 1
            max_empty_run = max(max_empty_run, empty_run)
        else:
            empty_run = 0
    assert max_empty_run <= 1, f"FAIL: Found {max_empty_run} consecutive empty paragraphs!"

    # 5. Verify user edits preserved and ZERO C11 / Mac / IEEE-citation references remain
    assert "Assignment" == doc.paragraphs[1].text.strip(), "FAIL: Cover title not 'Assignment'!"
    assert "20 December 2026" in full_text, "FAIL: Submission date 20 December 2026 missing!"
    assert "P.6 Proposal References" not in full_text, "FAIL: Deleted P.6 Proposal References still present!"
    assert "https://drive.google.com/file/d/1g9FWDjf-ZvRzsAujUNun3cFEUyzZT15S/view?usp=sharing" in full_text, "FAIL: Google Drive demo videos link missing!"
    assert "ELGIN LEW JUEN HONG (B122510508)" not in full_text, "FAIL: Table 4 matric removal was overwritten!"
    assert "Rather than relying on single-bit binary wet/dry triggers" not in full_text, "FAIL: P.1 edit from (2).docx was overwritten!"
    for forbidden in ("3.3 Bare-Metal C11", "rain_config.h", "main.c", "Arm Compiler 6", "Arm GNU Toolchain", "1,576", "C11 Unit Test", "GCC", "IEEE reference"):
        assert forbidden not in full_text, f"FAIL: Forbidden reference still present: {forbidden!r}"

    # 6. Verify 100% APA 7th compliance (0 leftover IEEE bracketed citations, 11 APA entries with 0.5-in hanging indent & italicized title)
    ieee_leftover = re.search(r"(?<![A-Za-z0-9_])\[(1\d|[1-9])\](?!\s*=)", full_text)
    assert not ieee_leftover, f"FAIL: Leftover IEEE bracketed citation found: {ieee_leftover.group(0)!r}"
    ref_heading_idx = [i for i, p in enumerate(doc.paragraphs) if "".join(p._p.xpath(".//w:t/text()")).strip() == "6.3 References"][0]
    apa_paras = doc.paragraphs[ref_heading_idx + 1:]
    assert len(apa_paras) == 11, f"FAIL: Expected 11 APA references after 6.3 References, got {len(apa_paras)}"
    for rp in apa_paras:
        pf = rp.paragraph_format
        assert pf.left_indent == Inches(0.5) and pf.first_line_indent == Inches(-0.5), "FAIL: APA paragraph missing 0.5-in hanging indent!"
        assert any(r.italic for r in rp.runs), f"FAIL: APA reference missing italicized title: {rp.text!r}"
    apa_texts = ["".join(rp._p.xpath(".//w:t/text()")).strip() for rp in apa_paras]
    assert apa_texts[0].startswith("Department of Statistics Malaysia."), f"FAIL: APA first entry mismatch: {apa_texts[0]}"
    assert apa_texts[-1].startswith("Zhu, Y."), f"FAIL: APA last entry mismatch: {apa_texts[-1]}"

    print("QA AUDIT PASSED 100%: 10/10 Figures & 11/11 Tables sequential & cross-referenced, "
          "Block Diagram + Schematic in Ch 2, Flowchart + Lab Assembly (RainGuard1.s) ONLY in Ch 3, "
          "11/11 APA 7th references & in-text citations verified, 0 C11/Mac references, 0 empty-paragraph runs, all user edits preserved!")


def build_document(out_path, page_map):
    global _BOOKMARK_ID
    _BOOKMARK_ID = 100
    doc = Document()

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

    settings_el = doc.settings.element
    if settings_el.find(qn("w:updateFields")) is None:
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        settings_el.append(upd)

    build_front_page(doc)
    build_assessment_form_page1(doc)
    build_assessment_form_pages2_3(doc)
    build_preliminary_pages(doc, page_map)
    build_main_body(doc)
    doc.save(out_path)


def main():
    # Two-pass build: Pass 1 measures exact TrueType A4 page numbers; Pass 2 embeds them into TOC!
    build_document(OUT_DOCX, {})
    page_map, bm_log, total_abs, final_disp = compute_exact_page_map(OUT_DOCX)
    build_document(OUT_DOCX, page_map)
    # Re-verify Pass 2 converged identically!
    page_map2, bm_log2, total_abs2, final_disp2 = compute_exact_page_map(OUT_DOCX)
    if page_map2 != page_map:
        build_document(OUT_DOCX, page_map2)
        page_map2, bm_log2, total_abs2, final_disp2 = compute_exact_page_map(OUT_DOCX)

    # Also save matching copies with user's filenames BERN2423_RainGuard1768.docx and BERN2423_RainGuard1768(3).docx
    with open(OUT_DOCX, "rb") as src:
        raw_bytes = src.read()
    for dst_path in (OUT_DOCX_ALT, OUT_DOCX_V3):
        with open(dst_path, "wb") as dst:
            dst.write(raw_bytes)

    print(f"Successfully generated: {OUT_DOCX} ({os.path.getsize(OUT_DOCX):,} bytes)")
    print(f"Also saved user-named copies: {OUT_DOCX_ALT}, {OUT_DOCX_V3}")
    print(f"Converged Pagination: {total_abs2} total pages (Main body Pages 1..{final_disp2})")
    print("--- EXACT COMPUTED TOC PAGE MAP ---")
    for ap, si, disp, ypct, bm, txt in bm_log2:
        print(f"  Abs={ap:2d} | Sec={si} | Page={disp:>3s} | TopOffset={ypct:2d}% | {bm:10s} | {txt}")

    run_qa_audit(OUT_DOCX)


if __name__ == "__main__":
    main()
