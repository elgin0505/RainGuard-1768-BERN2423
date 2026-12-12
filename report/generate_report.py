#!/usr/bin/env python3
"""
Generate the complete BERN 2423 Microprocessor Technology Group Assignment
Long Report (.docx) for UTeM FTKEK, styled strictly after Elgin Lew Juen Hong's
personal UTeM Long Report layout (Long report 11 User Defined Data type.pdf):

  1. Clean UTeM FTKEK Front Page (FTKEK + UTeM + 25 Tahun logos, "Long Report",
     BERN 2423 metadata, Group Members with b122510508@student.utem.edu.my
     beside Elgin Lew Juen Hong, Lecturer, GitHub URL, Date; no header/footer)
  2. Official BERN 2423 Assessment Forms (3 pages: Landscape Project Report
     Evaluation Form + Portrait PO 10 Written & Oral Communication Forms)
  3. Preliminary Pages with Top-Right Roman Numerals (i, ii, iii, iv...):
     - DECLARATION (i)
     - ACKNOWLEDGEMENTS (ii)
     - ABSTRACT (iii)
     - TABLE OF CONTENTS (iv-v) with Elgin's blue CHAPTER labels & Word PAGEREF
  4. Main Body with Top-Right Arabic Page Numbers (1, 2, 3...) & Centered Footer
     "@Universiti Teknikal Malaysia Melaka":
     - PART I:  PROJECT PROPOSAL (Week 11 Deliverable — All 6 Section B criteria
                including standalone IEEE References)
     - PART II: TECHNICAL REPORT (Long Report / Technical Paper Format — Chapters
                1 to 6 incorporating real lab bench photos, Keil uVision5 debug
                screenshot, MBED (F:) RainGuard1.bin flash screenshot, extracted
                3-stage video frames from dry.mp4 / light.mp4 / heavy.mp4, real
                acoustic FFT verification, 5 resolved lab integration issues,
                SDG-9 Targets 9.1 & 9.4, Conclusion, Future Work, and References)

Typography & Layout Rules:
  - Font: Times New Roman 12 pt throughout body (Courier New 8.2 pt in code boxes)
  - Body line spacing: 1.5, justified with 0.5-inch (1.27 cm) first-line indent
  - Clean classical black single-line academic grid tables (subtle light grey headers)
  - Centered bold ALL-CAPS CHAPTER headings starting on new pages
  - Automated QA checks verifying 100% figure/table cross-references & zero placeholders
"""

import os
import re
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(ROOT, "diagrams")
EVID_PHOTO_DIR = os.path.join(ROOT, "evidence", "lab_photos")
REPORT_DIR = os.path.join(ROOT, "report")
os.makedirs(REPORT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(REPORT_DIR, "BERN2423_RainGuard1768_Complete_Report.docx")

# =============================================================================
# PROJECT & GROUP METADATA
# =============================================================================
COURSE_CODE = "BERN 2423"
COURSE_NAME = "MICROPROCESSOR TECHNOLOGY"
SEMESTER = "1-2026/2027"
SUBMISSION_DATE = "12 December 2026"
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
    ("1", "ELGIN LEW JUEN HONG", "B122510508", LEADER_EMAIL),
    ("2", "MD. ATIKUJZAMAN ATIK", "[Matric No.]", ""),
    ("3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "[Matric No.]", ""),
    ("4", "MOHAMMAD MUAZ MOHIUDDIN", "[Matric No.]", ""),
    ("5", "MOHAMMED SUFIYAN ABDUL RASHEED", "[Matric No.]", ""),
    ("6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "[Matric No.]", ""),
]

# Classic UTeM Long Report palette (matching Elgin's PDF)
BLACK_RGB = RGBColor(0x00, 0x00, 0x00)
TOC_BLUE_RGB = RGBColor(0x2F, 0x55, 0x97)  # Exact blue used for CHAPTER labels in Elgin's TOC
LINK_BLUE_HEX = "1D4ED8"
TABLE_HDR_FILL = "F2F4F8"
CODE_BG_HEX = "FAFAFA"
MUTED_RGB = RGBColor(0x33, 0x33, 0x33)

_BOOKMARK_ID = 100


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


def set_section_page_numbering(section, fmt="decimal", start=None):
    """Set Word w:pgNumType (decimal, lowerRoman, upperRoman) and optional start value."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)


def add_field(paragraph, instr_text, fallback_text="", size_pt=10.5, bold=False, color=BLACK_RGB):
    """Insert a proper Word field (PAGE, PAGEREF, etc.) with visible cached text."""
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
    """Match Elgin's Long Report PDF: clean top-right page number & centered UTeM footer."""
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


def set_cell_margins(cell, top=75, bottom=75, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_fixed_widths(table, col_widths_cm):
    """Explicitly lock tblW, tblLayout=fixed, tblGrid, and cell tcW in dxa for Word/WPS/QuickLook."""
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

    # Rebuild tblGrid accurately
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


def write_cell(cell, text, size_pt=10.5, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT,
               color=BLACK_RGB, spacing=1.18, space_after=0):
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
# ELGIN LONG-REPORT TYPOGRAPHY PRIMITIVES
# =============================================================================
def add_prelim_title(doc, title_text, bm_name=None):
    """Centered bold 14pt ALL-CAPS preliminary heading (DECLARATION, ABSTRACT, etc.)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(30)
    p.paragraph_format.space_after = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title_text)
    set_run_font(r, size_pt=14, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_chapter_heading(doc, chapter_label, chapter_title, bm_name=None, new_page=True):
    """Elgin's signature centered ALL-CAPS chapter opener on a fresh page."""
    if new_page:
        doc.add_page_break()
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(24)
    p1.paragraph_format.space_after = Pt(14)
    p1.paragraph_format.line_spacing = 1.5
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(chapter_label)
    set_run_font(r1, size_pt=14, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p1, bm_name)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(20)
    p2.paragraph_format.line_spacing = 1.5
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(chapter_title)
    set_run_font(r2, size_pt=14, bold=True, color=BLACK_RGB)
    return p1


def add_h1(doc, text, bm_name=None):
    """Sub-chapter heading matching Elgin's clean bold 13pt black left-aligned headings."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=13, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_h2(doc, text, bm_name=None):
    """Third-level heading (bold 12pt black Times New Roman)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12, bold=True, color=BLACK_RGB)
    if bm_name:
        add_bookmark(p, bm_name)
    return p


def add_body_p(doc, text, bold_prefix="", space_after=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
               italic=False, size_pt=12, line_spacing=1.5, first_line_indent=True):
    """Narrative body paragraph: Times New Roman 12pt, 1.5 spacing, 0.5-inch first-line indent."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if first_line_indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=size_pt, bold=True)
    r = p.add_run(text)
    set_run_font(r, size_pt=size_pt, italic=italic)
    return p


def add_bullet_p(doc, bold_prefix, text, space_after=5):
    """Clean bullet point matching Elgin's 1.3 Objective & 2.2 Implementation pages."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.40)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    rb_dot = p.add_run("•  ")
    set_run_font(rb_dot, size_pt=12, bold=True, color=BLACK_RGB)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size_pt=12, bold=True)
    rt = p.add_run(text)
    set_run_font(rt, size_pt=12)
    return p


def add_table_caption(doc, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption_text)
    set_run_font(r, size_pt=11, bold=True, color=BLACK_RGB)
    return p


def add_figure(doc, img_path, width_cm, caption_text):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(12)
    p_cap.paragraph_format.line_spacing = 1.25
    rc = p_cap.add_run(caption_text)
    set_run_font(rc, size_pt=10.5, bold=True, italic=False, color=BLACK_RGB)


def add_utem_table(doc, headers, rows, col_widths_cm, font_size=10.0, center_cols=None):
    """Clean black-bordered UTeM academic grid table matching Elgin's page 14 table."""
    center_cols = set(center_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_fixed_widths(tbl, col_widths_cm)
    set_table_borders(tbl, color="000000", sz="4")

    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, htext in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_width_dxa(cell, col_widths_cm[j])
        set_cell_shading(cell, TABLE_HDR_FILL)
        set_cell_margins(cell, top=75, bottom=75, left=85, right=85)
        write_cell(cell, htext, size_pt=font_size, bold=True,
                   align=WD_ALIGN_PARAGRAPH.CENTER, color=BLACK_RGB, spacing=1.15)

    for i, rdata in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            set_cell_width_dxa(cell, col_widths_cm[j])
            set_cell_margins(cell, top=65, bottom=65, left=85, right=85)
            align = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            is_bold = (j == 0 and len(headers) <= 5 and len(val) < 22)
            write_cell(cell, val, size_pt=font_size, bold=is_bold,
                       align=align, color=BLACK_RGB, spacing=1.15)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_code_block(doc, title_label, code_text):
    """Crisp thin-bordered academic code box matching Elgin's Long Report page 21."""
    p_lbl = doc.add_paragraph()
    p_lbl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_lbl.paragraph_format.space_before = Pt(8)
    p_lbl.paragraph_format.space_after = Pt(3)
    p_lbl.paragraph_format.keep_with_next = True
    rl = p_lbl.add_run(title_label)
    set_run_font(rl, size_pt=11, bold=True, color=BLACK_RGB)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_fixed_widths(tbl, [15.4])
    cell = tbl.cell(0, 0)
    set_cell_width_dxa(cell, 15.4)
    set_cell_shading(cell, CODE_BG_HEX)
    set_cell_margins(cell, top=95, bottom=95, left=130, right=110)
    set_table_borders(tbl, color="000000", sz="6")

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.06
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(code_text.rstrip("\n"))
    set_run_font(run, name="Courier New", size_pt=8.0, color=BLACK_RGB)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)


def add_reference_list(doc, refs):
    """Clean academic reference list with clickable blue underlined URLs (matching Elgin p. 32)."""
    for idx_txt, pre_url, url, post_url in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        r0 = p.add_run(f"{idx_txt} ")
        set_run_font(r0, size_pt=11, bold=True)
        r1 = p.add_run(pre_url)
        set_run_font(r1, size_pt=11)
        if url:
            add_hyperlink(p, url, url, size_pt=11)
        if post_url:
            r2 = p.add_run(post_url)
            set_run_font(r2, size_pt=11)


IEEE_REFS = [
    ("[1]", "Malaysian Meteorological Department (MetMalaysia), \"Thunderstorm and Heavy Rainfall Warning Services — Urban Flash Flood Advisories,\" Ministry of Natural Resources and Environmental Sustainability, Malaysia, 2025. [Online]. Available: ", "https://www.met.gov.my/", " [Accessed on 12 December 2026]."),
    ("[2]", "Department of Statistics Malaysia (DOSM), \"Special Report on Impact of Floods in Malaysia (2021–2024),\" Putrajaya, Malaysia: DOSM, 2024–2025. [Online]. Available: ", "https://www.dosm.gov.my/", " [Accessed on 12 December 2026]."),
    ("[3]", "National Disaster Management Agency (NADMA) & Department of Irrigation and Drainage Malaysia (JPS), \"Public InfoBanjir Real-Time Hydrological and Early Warning Portal,\" Prime Minister's Department, Malaysia, 2025. [Online]. Available: ", "https://publicinfobanjir.water.gov.my/", " [Accessed on 12 December 2026]."),
    ("[4]", "NXP Semiconductors, \"UM10360: LPC176x/5x User Manual,\" Rev. 4.1, Dec. 19, 2016 (Chapter 1: Introductory Information, Chapter 8: Pin Connect Block, Chapter 9: GPIO, Chapter 29: 12-Bit ADC).", "", ""),
    ("[5]", "United Nations Department of Economic and Social Affairs (UN DESA), \"Goal 9: Build Resilient Infrastructure, Promote Inclusive and Sustainable Industrialization and Foster Innovation — Targets 9.1 and 9.4,\" Sustainable Development Goals, 2025. [Online]. Available: ", "https://sdgs.un.org/goals/goal9", " [Accessed on 12 December 2026]."),
    ("[6]", "C. Ünsalan, H. D. Gürhan, and M. E. Yücel, Embedded System Design with ARM Cortex-M Microcontrollers: Applications with C, C++ and MicroPython. Cham, Switzerland: Springer International Publishing, 2022.", "", ""),
    ("[7]", "D. Ibrahim, ARM-Based Microcontroller Projects Using mbed. Oxford, U.K.: Newnes / Elsevier, 2019.", "", ""),
    ("[8]", "Y. Zhu, Embedded Systems with ARM Cortex-M Microcontrollers in Assembly Language and C, 4th ed. E-Man Press LLC, 2023.", "", ""),
    ("[9]", "S. Gupta, \"ARM-Cortex-M3-LPC1768: Bare-Metal GPIO Timer and Buzzer Driver (GPIO-Timer-Buzzer.c),\" GitHub Repository. [Online]. Available: ", "https://github.com/shiivamgupta/ARM-Cortex-M3-LPC1768", " [Accessed on 12 December 2026]."),
    ("[10]", "C. A. Wijaya, \"Rain-Detection-System-via-Serial-Monitor-using-I2C-communication (MH-RD Raindrop Sensor Module Interfacing),\" GitHub Repository. [Online]. Available: ", "https://github.com/cakraawijaya/Rain-Detection-System-via-Serial-Monitor-using-I2C-communication", " [Accessed on 12 December 2026]."),
    ("[11]", "E. Lew Juen Hong et al. (Group I, FTKEK UTeM), \"RainGuard-1768-BERN2423: Bare-Metal LPC1768 Smart Rainfall Intensity Monitoring & Early Warning System Source Code, Keil µVision5 Project, 3D Breadboard View, and Verified Lab Evidence,\" GitHub Repository, Dec. 2026. [Online]. Available: ", GITHUB_URL, " [Accessed on 12 December 2026]."),
]


# =============================================================================
# SECTION 1: FRONT PAGE (ELGIN'S LONG REPORT COVER + GROUP ASSIGNMENT TEMPLATE)
# =============================================================================
def build_front_page(doc):
    sec = doc.sections[0]
    configure_section_a4(sec, landscape=False, top_cm=2.0, bottom_cm=2.0, left_cm=2.4, right_cm=2.4)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

    # Top FTKEK + UTeM + 25 Tahun banner (exact top logo block from Elgin's cover)
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(2)
    p_logo.paragraph_format.space_after = Pt(14)
    p_logo.add_run().add_picture(os.path.join(DIAG_DIR, "utem_ftkek_header_banner.png"), width=Cm(15.2))

    # Signature "Long Report" large centered title from Elgin's PDF
    p_lr = doc.add_paragraph()
    p_lr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lr.paragraph_format.space_before = Pt(0)
    p_lr.paragraph_format.space_after = Pt(8)
    r_lr = p_lr.add_run("Long Report")
    set_run_font(r_lr, size_pt=24, bold=True)

    # Course Code, Name, Semester, Title, Group label
    front_lines = [
        (COURSE_CODE, 13.5, 4),
        (COURSE_NAME, 13.5, 4),
        (SEMESTER, 12.5, 10),
        ("TITLE:", 12.5, 4),
        (PROJECT_TITLE_CASE, 12.5, 10),
        ("GROUP ASSIGNMENT — GROUP I (HydroSense Embedded)", 12.0, 10),
    ]
    for txt, sz, after in front_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(txt)
        set_run_font(r, size_pt=sz, bold=True)

    # Group Members Table (NO. | NAME | MATRIX NO.) — with Elgin's email beside his name!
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

        # Name column: place Elgin's email right beside his name on the same line!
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

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(12)

    # Lecturer, GitHub Repository, and Submission Date Table (exact same 16.2 cm width!)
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

    set_row_height(ltbl.rows[0], 1.15)
    set_row_height(ltbl.rows[1], 0.90)
    set_row_height(ltbl.rows[2], 0.80)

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
    configure_section_a4(sec, landscape=True, top_cm=1.35, bottom_cm=1.35, left_cm=1.4, right_cm=1.4)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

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

    stbl = doc.add_table(rows=1 + len(MEMBERS), cols=3)
    stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    stbl.autofit = False
    sw = [14.0, 6.4, 6.4]
    set_table_fixed_widths(stbl, sw)
    set_table_borders(stbl, color="000000", sz="4")
    set_row_height(stbl.rows[0], 0.62)
    for j, h in enumerate(["Name", "Matric Number", "Signature"]):
        c = stbl.rows[0].cells[j]
        c.width = Cm(sw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=38, bottom=38, left=80, right=80)
        write_cell(c, h, size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for i, (_, name, matric, email) in enumerate(MEMBERS):
        row = stbl.rows[i + 1]
        set_row_height(row, 0.56)
        set_row_cant_split(row)
        disp_name = f"{name} ({email})" if email else name
        for j, val in enumerate([disp_name, matric, ""]):
            c = row.cells[j]
            c.width = Cm(sw[j])
            set_cell_margins(c, top=32, bottom=32, left=80, right=80)
            write_cell(c, val, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT)

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(6)

    rtbl = doc.add_table(rows=8, cols=8)
    rtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    rtbl.autofit = False
    rw = [3.9, 3.8, 3.8, 3.8, 3.8, 3.8, 2.2, 1.7]
    set_table_fixed_widths(rtbl, rw)
    set_table_borders(rtbl, color="000000", sz="4")

    r0 = rtbl.rows[0]
    set_row_height(r0, 0.62)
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

        write_cell(r_desc.cells[0], crit, size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.1)
        write_cell(r_desc.cells[6], clopo, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(r_desc.cells[7], marks, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.CENTER)

        for k in range(5):
            set_cell_margins(r_desc.cells[1 + k], top=42, bottom=42, left=55, right=55)
            write_cell(r_desc.cells[1 + k], descs[k], size_pt=8.4, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.08)
            set_cell_margins(r_num.cells[1 + k], top=24, bottom=24, left=40, right=40)
            write_cell(r_num.cells[1 + k], scores[k], size_pt=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    r_tot = rtbl.rows[7]
    set_row_height(r_tot, 0.62)
    r_tot.cells[0].merge(r_tot.cells[6])
    write_cell(r_tot.cells[0], "Total (x/30)", size_pt=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(r_tot.cells[7], "", size_pt=10, align=WD_ALIGN_PARAGRAPH.CENTER)

    for row in rtbl.rows:
        for j, w in enumerate(rw):
            row.cells[j].width = Cm(w)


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
    configure_section_a4(sec, landscape=False, top_cm=1.5, bottom_cm=1.5, left_cm=1.5, right_cm=1.5)
    setup_utem_header_footer(sec, show_page_num=False, show_utem_footer=False)

    # --- PO 10 WRITTEN COMMUNICATION ---
    add_po10_header(doc)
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
            r.cells[j].width = Cm(w)
            set_cell_margins(r.cells[j], top=38, bottom=38, left=70, right=70)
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
        size_pt=8.8, spacing=1.22
    )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    m2 = doc.add_table(rows=3 + len(MEMBERS), cols=4)
    m2.alignment = WD_TABLE_ALIGNMENT.CENTER
    m2.autofit = False
    mw2 = [1.2, 10.6, 2.6, 3.6]
    set_table_fixed_widths(m2, mw2)
    set_table_borders(m2, color="000000", sz="4")
    for r in m2.rows:
        set_row_cant_split(r)
        for j, w in enumerate(mw2):
            r.cells[j].width = Cm(w)
            set_cell_margins(r.cells[j], top=30, bottom=30, left=70, right=70)

    m2.cell(0, 0).merge(m2.cell(0, 1))
    write_cell(m2.cell(0, 0), "PROGRAMME/SECTION:  BERR / BERG", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 2), "GROUP NO.:", size_pt=9.2, bold=True)
    write_cell(m2.cell(0, 3), GROUP_NAME, size_pt=8.8)

    m2.cell(1, 1).merge(m2.cell(1, 3))
    write_cell(m2.cell(1, 0), "TITLE:", size_pt=9.2, bold=True)
    write_cell(m2.cell(1, 1), PROJECT_TITLE_CASE, size_pt=9.0, bold=True)

    m2.cell(2, 2).merge(m2.cell(2, 3))
    for ci in (0, 1, 2):
        set_cell_shading(m2.cell(2, ci), TABLE_HDR_FILL)
    write_cell(m2.cell(2, 0), "NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(m2.cell(2, 1), "STUDENT NAME", size_pt=9.2, bold=True)
    write_cell(m2.cell(2, 2), "MATRIC NO.", size_pt=9.2, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    for idx, (no, name, matric, email) in enumerate(MEMBERS):
        r_idx = 3 + idx
        m2.cell(r_idx, 2).merge(m2.cell(r_idx, 3))
        disp_name = f"{name} ({email})" if email else name
        write_cell(m2.cell(r_idx, 0), no, size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        write_cell(m2.cell(r_idx, 1), disp_name, size_pt=9.0)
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
    wcw = [0.8, 2.2, 3.0, 3.0, 3.0, 3.2, 1.4, 1.4]
    set_table_fixed_widths(w_tbl, wcw)
    set_table_borders(w_tbl, color="000000", sz="4")
    w_hdrs = ["No", "Description", "Very Weak\n(1)", "Weak\n(2)", "Good\n(3)", "Excellent\n(4)", "Weight", "Score"]
    for j, h in enumerate(w_hdrs):
        c = w_tbl.rows[0].cells[j]
        c.width = Cm(wcw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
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

    # --- PO 10 ORAL COMMUNICATION ---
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
    set_table_fixed_widths(o_tbl, wcw)
    set_table_borders(o_tbl, color="000000", sz="4")
    for j, h in enumerate(w_hdrs):
        c = o_tbl.rows[0].cells[j]
        c.width = Cm(wcw[j])
        set_cell_shading(c, TABLE_HDR_FILL)
        set_cell_margins(c, top=42, bottom=42, left=45, right=45)
        write_cell(c, h, size_pt=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, spacing=1.1)
    for i, rdata in enumerate(oc_rows):
        row = o_tbl.rows[1 + i]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            c = row.cells[j]
            c.width = Cm(wcw[j])
            set_cell_margins(c, top=42, bottom=42, left=45, right=45)
            write_cell(c, val, size_pt=8.5,
                       align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 6, 7) else WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=1.12)
    r_otot = o_tbl.rows[-1]
    r_otot.cells[0].merge(r_otot.cells[6])
    write_cell(r_otot.cells[0], "TOTAL MARKS =", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    write_cell(r_otot.cells[7], "/52", size_pt=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


# =============================================================================
# SECTION 3: PRELIMINARY PAGES (ROMAN NUMERALS i, ii, iii, iv — ELGIN STYLE)
# =============================================================================
def build_preliminary_pages(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, top_cm=2.54, bottom_cm=2.54, left_cm=2.8, right_cm=2.8)
    set_section_page_numbering(sec, fmt="lowerRoman", start=1)
    setup_utem_header_footer(sec, show_page_num=True, show_utem_footer=False)

    # --- Page i: DECLARATION ---
    add_prelim_title(doc, "DECLARATION", bm_name="bm_decl")
    add_body_p(
        doc,
        f"We declare that this group assignment report entitled “{PROJECT_TITLE_CASE}” is the result "
        "of our own engineering design, coding, hardware assembly, and laboratory verification work "
        "except as cited in the references. The project has not been accepted for any other degree "
        "and is not concurrently submitted in candidature of any other course or qualification."
    )

    sp_d = doc.add_paragraph()
    sp_d.paragraph_format.space_after = Pt(24)

    sig_tbl = doc.add_table(rows=4, cols=3)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_tbl.autofit = False
    remove_table_borders(sig_tbl)
    sig_widths = [4.0, 0.8, 8.6]
    sig_rows = [
        ("Signature", ":", "..................................................................."),
        ("Group Leader", ":", f"Elgin Lew Juen Hong ({MEMBERS[0][2]})"),
        ("Email Address", ":", LEADER_EMAIL),
        ("Date", ":", "12/12/2026"),
    ]
    for r_i, (k, colon, val) in enumerate(sig_rows):
        row = sig_tbl.rows[r_i]
        set_row_height(row, 0.85)
        for j, (txt, w) in enumerate(zip((k, colon, val), sig_widths)):
            c = row.cells[j]
            c.width = Cm(w)
            write_cell(c, txt, size_pt=12, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT)

    # --- Page ii: ACKNOWLEDGEMENTS ---
    doc.add_page_break()
    add_prelim_title(doc, "ACKNOWLEDGEMENTS", bm_name="bm_ack")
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
        "member of Group I (HydroSense Embedded) for their teamwork across firmware design, breadboard "
        "prototyping, hardware calibration, and video verification, as well as to our families for their "
        "unwavering moral support."
    )

    # --- Page iii: ABSTRACT ---
    doc.add_page_break()
    add_prelim_title(doc, "ABSTRACT", bm_name="bm_abs")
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
        "Direct register-level firmware was developed and verified across two bare-metal targets: an "
        "ARM Cortex-M3 Thumb-2 assembly build (RainGuard1.s, 768 bytes) assembled in Keil µVision5 and "
        "flashed onto the physical MBED (F:) drive with a validated boot vector checksum (0xEFFFF8F6), "
        "and a modular C11 reference firmware (main.c and rain_config.h) incorporating 8-sample moving-"
        "average filtering, ±100-count hysteresis bands, and SysTick timing. Physical bench testing "
        "resolved five integration issues—including ADC START re-trigger clearing and passive-buzzer "
        "square-wave synthesis—and confirmed deterministic three-tier alerts across recorded lab clips "
        "(dry.mp4, light.mp4, and heavy.mp4): Dry (all LEDs OFF, silent), Light Rain Warning (LED1 ON, "
        "intermittent ~2 kHz warning beep), and Heavy Rain Critical Alert (LED1–LED4 all ON, rapid "
        "dual-tone siren). Finally, the design is aligned with United Nations Sustainable Development "
        "Goal 9 (SDG 9) Targets 9.1 and 9.4 for resilient infrastructure and sustainable retrofitting."
    )
    add_body_p(
        doc,
        "ARM Cortex-M3, NXP LPC1768, mbed, MH-RD Raindrop Sensor, 12-Bit SAR ADC, Keil µVision5, "
        "Passive Buzzer Square-Wave Synthesis, Bare-Metal Assembly and C11, Flash Flood Early Warning, "
        "Sustainable Development Goal 9 (SDG 9).",
        bold_prefix="Keywords: ",
        first_line_indent=False,
        space_after=8,
    )

    # --- Page iv: TABLE OF CONTENTS (Exact Elgin Long Report layout!) ---
    doc.add_page_break()
    add_prelim_title(doc, "TABLE OF CONTENTS", bm_name="bm_toc")

    toc_tbl = doc.add_table(rows=1, cols=3)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_tbl.autofit = False
    tw = [3.1, 10.6, 1.7]
    set_table_fixed_widths(toc_tbl, tw)
    remove_table_borders(toc_tbl)

    def add_toc_row(left_txt, mid_txt, bm_ref=None, static_pg="", is_chapter=False,
                    is_prelim=False, top_pad=40):
        row = toc_tbl.add_row()
        set_row_cant_split(row)
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        c0.width, c1.width, c2.width = Cm(tw[0]), Cm(tw[1]), Cm(tw[2])
        for c in (c0, c1, c2):
            set_cell_margins(c, top=top_pad, bottom=32, left=20, right=20)

        if is_prelim:
            c0.merge(c1)
            write_cell(c0, left_txt, size_pt=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
        elif is_chapter:
            write_cell(c0, left_txt, size_pt=11.5, bold=True, color=TOC_BLUE_RGB, align=WD_ALIGN_PARAGRAPH.LEFT)
            write_cell(c1, mid_txt, size_pt=11.5, bold=True, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT)
        else:
            write_cell(c0, left_txt, size_pt=11.0, bold=True, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT)
            write_cell(c1, mid_txt, size_pt=11.0, bold=False, color=BLACK_RGB, align=WD_ALIGN_PARAGRAPH.LEFT)

        c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.space_before = Pt(1)
        p2.paragraph_format.space_after = Pt(0)
        if bm_ref:
            add_field(p2, f"PAGEREF {bm_ref} \\h", fallback_text=static_pg, size_pt=11, bold=True)
        elif static_pg:
            r = p2.add_run(static_pg)
            set_run_font(r, size_pt=11, bold=True)

    # Header row of TOC: CONTENT | PAGE
    hdr_r = toc_tbl.rows[0]
    hdr_r.cells[0].merge(hdr_r.cells[1])
    hdr_r.cells[0].width = Cm(tw[0] + tw[1])
    hdr_r.cells[2].width = Cm(tw[2])
    set_cell_margins(hdr_r.cells[0], top=30, bottom=80, left=20, right=20)
    set_cell_margins(hdr_r.cells[2], top=30, bottom=80, left=20, right=20)
    write_cell(hdr_r.cells[0], "CONTENT", size_pt=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
    write_cell(hdr_r.cells[2], "PAGE", size_pt=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)

    # Preliminary items
    add_toc_row("PROJECT TITLE & ASSESSMENT FORMS", "", static_pg="—", is_prelim=True)
    add_toc_row("DECLARATION", "", bm_ref="bm_decl", static_pg="i", is_prelim=True)
    add_toc_row("ACKNOWLEDGEMENTS", "", bm_ref="bm_ack", static_pg="ii", is_prelim=True)
    add_toc_row("ABSTRACT", "", bm_ref="bm_abs", static_pg="iii", is_prelim=True)
    add_toc_row("TABLE OF CONTENTS", "", bm_ref="bm_toc", static_pg="iv", is_prelim=True)

    # Part I — Project Proposal
    add_toc_row("PART I", "PROJECT PROPOSAL (WEEK 11 DELIVERABLE)", bm_ref="bm_part1", static_pg="1", is_chapter=True, top_pad=110)
    add_toc_row("P.1", "Motivation of Project", bm_ref="bm_p1", static_pg="1")
    add_toc_row("P.2", "Overview of the Project", bm_ref="bm_p2", static_pg="2")
    add_toc_row("P.3", "Methodology (I/O, ADC Registers, Pin Mapping & Flowchart)", bm_ref="bm_p3", static_pg="3")
    add_toc_row("P.4", "Features and Expected Output Specification", bm_ref="bm_p4", static_pg="6")
    add_toc_row("P.5", "Project Planning (Task Distribution & Timeline)", bm_ref="bm_p5", static_pg="7")
    add_toc_row("P.6", "Proposal References", bm_ref="bm_p6", static_pg="8")

    # Part II — Technical Report Chapters 1 to 6
    add_toc_row("CHAPTER 1", "INTRODUCTION", bm_ref="bm_ch1", static_pg="10", is_chapter=True, top_pad=110)
    add_toc_row("1.1", "Introduction", bm_ref="bm_1_1", static_pg="10")
    add_toc_row("1.2", "Theory and Background", bm_ref="bm_1_2", static_pg="11")
    add_toc_row("1.3", "Objectives", bm_ref="bm_1_3", static_pg="12")

    add_toc_row("CHAPTER 2", "PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT", bm_ref="bm_ch2", static_pg="13", is_chapter=True, top_pad=110)
    add_toc_row("2.1", "Hardware Architecture and Bill of Materials", bm_ref="bm_2_1", static_pg="13")
    add_toc_row("2.2", "Analog Voltage Conditioning and 3.3 V ADC Safety Design", bm_ref="bm_2_2", static_pg="14")
    add_toc_row("2.3", "Physical Breadboard Prototype Assembly", bm_ref="bm_2_3", static_pg="15")

    add_toc_row("CHAPTER 3", "PROJECT CODING, PROGRAM AND FLOWCHART", bm_ref="bm_ch3", static_pg="16", is_chapter=True, top_pad=110)
    add_toc_row("3.1", "Bare-Metal Register Programming Analysis", bm_ref="bm_3_1", static_pg="16")
    add_toc_row("3.2", "Lab-Verified ARM Cortex-M3 Assembly Program (RainGuard1.s)", bm_ref="bm_3_2", static_pg="17")
    add_toc_row("3.3", "Bare-Metal C11 Reference Firmware (rain_config.h & main.c)", bm_ref="bm_3_3", static_pg="19")

    add_toc_row("CHAPTER 4", "PROJECT DEMONSTRATION AND RESULTS", bm_ref="bm_ch4", static_pg="24", is_chapter=True, top_pad=110)
    add_toc_row("4.1", "Keil µVision5 Lab Assembly, Flashing & Cortex-M3 Simulation", bm_ref="bm_4_1", static_pg="24")
    add_toc_row("4.2", "Technical Issues Identified and Resolved During Lab Integration", bm_ref="bm_4_2", static_pg="27")
    add_toc_row("4.3", "Physical Hardware Live Demonstration & Acoustic Verification", bm_ref="bm_4_3", static_pg="28")

    add_toc_row("CHAPTER 5", "SDG-9 CONSIDERATION AND DISCUSSION", bm_ref="bm_ch5", static_pg="31", is_chapter=True, top_pad=110)
    add_toc_row("5.1", "Engineering Discussion of Hardware Performance", bm_ref="bm_5_1", static_pg="31")
    add_toc_row("5.2", "Alignment with SDG Target 9.1 (Resilient Infrastructure)", bm_ref="bm_5_2", static_pg="32")
    add_toc_row("5.3", "Alignment with SDG Target 9.4 (Sustainable Retrofitting)", bm_ref="bm_5_3", static_pg="32")

    add_toc_row("CHAPTER 6", "CONCLUSION, RECOMMENDATIONS AND REFERENCES", bm_ref="bm_ch6", static_pg="34", is_chapter=True, top_pad=110)
    add_toc_row("6.1", "Conclusion", bm_ref="bm_6_1", static_pg="34")
    add_toc_row("6.2", "Future Work and Recommendations", bm_ref="bm_6_2", static_pg="34")
    add_toc_row("6.3", "References", bm_ref="bm_6_3", static_pg="35")

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_note.paragraph_format.space_before = Pt(10)
    rn = p_note.add_run("Note: Page numbers in the Table of Contents use Word PAGEREF fields (right-click -> Update Field in MS Word if pagination shifts).")
    set_run_font(rn, size_pt=9.5, italic=True, color=MUTED_RGB)


# =============================================================================
# SECTION 4: MAIN BODY (ARABIC PAGE 1+, @Universiti Teknikal Malaysia Melaka)
# =============================================================================
def build_main_body(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec, landscape=False, top_cm=2.54, bottom_cm=2.54, left_cm=2.8, right_cm=2.8)
    set_section_page_numbering(sec, fmt="decimal", start=1)
    setup_utem_header_footer(sec, show_page_num=True, show_utem_footer=True)

    # =========================================================================
    # PART I: PROJECT PROPOSAL (WEEK 11 DELIVERABLE — ALL 6 SECTION B ITEMS)
    # =========================================================================
    add_chapter_heading(doc, "PART I", "PROJECT PROPOSAL (WEEK 11 DELIVERABLE)", bm_name="bm_part1", new_page=False)

    # P.1 Motivation of Project
    add_h1(doc, "P.1 Motivation of Project", bm_name="bm_p1")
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
        "Irrigation and Drainage (JPS) operate macro-scale radar forecasts and river-basin telemetry stations [3], "
        "a critical warning gap persists at the hyper-local site level. Regional advisories often lack the "
        "spatial granularity needed to alert building caretakers, warehouse supervisors, or homeowners at the "
        "exact moment light drizzle escalates into a flash-flood-inducing downpour directly overhead."
    )
    add_body_p(
        doc,
        "To bridge this localized sensing gap affordably and reliably, Group I proposes RainGuard-1768: "
        "Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System Using mbed NXP "
        "LPC1768. Rather than relying on single-bit binary wet/dry triggers that cannot distinguish harmless "
        "drizzle from hazardous heavy rain, RainGuard-1768 leverages the 12-bit Successive Approximation "
        "Register (SAR) Analog-to-Digital Converter (ADC) of the ARM Cortex-M3 NXP LPC1768 microcontroller "
        "to continuously quantize the analog voltage of an MH-RD raindrop sensing module and issue graduated, "
        "deterministic visual and acoustic alerts.",
        bold_prefix="Proposed Motivation Project Name — RainGuard-1768: "
    )

    # P.2 Overview of the Project
    add_h1(doc, "P.2 Overview of the Project", bm_name="bm_p2")
    add_body_p(
        doc,
        "RainGuard-1768 is a standalone, bare-metal embedded monitoring system engineered around the mbed "
        "NXP LPC1768 development board (ARM Cortex-M3 core, 3.3 V logic). The hardware prototype integrates "
        "an MH-RD Raindrop Sensor Module (comprising an exposed nickel-plated interdigitated copper sensing "
        "plate and a blue LM393 signal-conditioning comparator board), a 2-pin passive acoustic buzzer, and "
        "the four onboard mbed status LEDs (LED1–LED4) assembled on an MB-102 solderless breadboard. "
        "Figure 1 shows the physical hardware inventory prepared prior to assembly, while Figure 2 presents "
        "the complete end-to-end functional system block diagram."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "hardware_components.jpg"),
        11.5,
        "Figure 1: Physical Hardware Inventory — MB-102 Solderless Breadboard, MH-RD Raindrop Sensing Plate, Blue LM393 Comparator Module, 2-Pin Passive Buzzer, and Dupont Jumper Cables."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig1_system_block_diagram.png"),
        14.8,
        "Figure 2: RainGuard-1768 Functional System Block Diagram Showing Mandatory Analog Input (AO), Optional Digital Input (DO), LPC1768 Core, and Multi-Stage Alert Outputs."
    )
    add_body_p(
        doc,
        "As depicted in Figure 2, the proposed system executes continuously across three tightly integrated "
        "functional stages:",
        first_line_indent=False,
        space_after=4,
    )
    add_bullet_p(
        doc,
        "Input Sensing Stage (Mandatory Analog Input + Optional Digital Input): ",
        "The blue LM393 signal-conditioning board is powered strictly from the mbed's regulated +3.3 V VOUT "
        "pin (Pin 40) rather than +5 V VU so that its Analog Output (AO) never exceeds the LPC1768 VDDA "
        "limit (3.3 V). When dry, the interdigitated plate resistance exceeds 1 MΩ, holding AO near 3.24–3.30 V. "
        "As rainwater bridges adjacent copper tracks, surface resistance drops proportionally, pulling AO "
        "downward toward 0 V. AO connects to mbed p20 (P1.31 / AD0.5) for 12-bit analog quantization (0–4095), "
        "while the active-LOW Digital Output (DO) connects to mbed p5 (P0.9) for comparator threshold diagnostics."
    )
    add_bullet_p(
        doc,
        "Processing and Classification Stage (Bare-Metal LPC1768): ",
        "Bare-metal firmware developed in Keil µVision5 manipulates NXP LPC1768 memory-mapped registers "
        "directly without operating-system latency. Digitized AD0.5 samples are classified into three "
        "operational tiers—Level 0 (Dry, ADC >= 3000), Level 1 (Light Rain Warning, 1500 <= ADC < 3000), "
        "and Level 2 (Heavy Rain Critical Alert, ADC < 1500)—with moving-average filtering and ±100-count "
        "(~80 mV) hysteresis deadbands in the C11 firmware to eliminate alarm chatter near threshold boundaries."
    )
    add_bullet_p(
        doc,
        "Multi-Stage Alert Output Stage: ",
        "Visual severity is displayed across four onboard Port 1 LEDs (LED1 on P1.18, LED2 on P1.20, LED3 on "
        "P1.21, and LED4 on P1.23), while acoustic alarms are driven through Port 0 pin P0.8 (mbed p6) to the "
        "2-pin passive buzzer using 50% duty-cycle square-wave synthesis (~2.0 kHz intermittent beep for Light "
        "Rain; rapid ~2.1 kHz / ~3.0 kHz dual-tone siren for Heavy Rain), with compile-time #define PASSIVE_BUZZER "
        "support for both active and passive transducers."
    )

    # P.3 Methodology
    add_h1(doc, "P.3 Methodology", bm_name="bm_p3")
    add_h2(doc, "P.3.1 Circuit Connection and mbed Pin-to-Port Mapping")
    add_body_p(
        doc,
        "In the NXP LPC1768 architecture, each external DIP-40 mbed pin maps to an internal GPIO port bit and "
        "Pin Connect Block alternate function [4]. Figure 3 illustrates the complete 3.3 V safe schematic "
        "circuit and MB-102 breadboard wire routing connecting the MH-RD sensor subsystem and 2-pin buzzer to "
        "the mbed LPC1768. Table 1 lists every mbed pin, internal LPC1768 port, direction (analog input, "
        "digital input, or digital output), and electrical logic convention."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig2_circuit_schematic.png"),
        14.8,
        "Figure 3: Complete RainGuard-1768 Hardware Schematic and 3.3 V Safe Wiring Diagram on MB-102 Breadboard."
    )
    add_table_caption(doc, "Table 1: Complete mbed NXP LPC1768 Pin-to-Port Hardware Mapping")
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
        font_size=8.6,
        center_cols=[2, 4]
    )

    add_h2(doc, "P.3.2 I/O Configuration, Pin Read/Write Operations, and System Flowchart")
    add_body_p(
        doc,
        "The ARM Cortex-M3 processor accesses all peripherals through Memory-Mapped I/O (MMIO), locating Fast "
        "GPIO ports on the local AHB bus (base 0x2009 C000) and the 12-bit ADC0 peripheral on APB0 (base "
        "0x4003 4000) [4]. Following the five-step GPIO and ADC configuration sequences prescribed in BERN 2423 "
        "Chapter 4 and NXP UM10360 Chapters 8, 9, and 29, Table 2 details every register address, bitfield, "
        "and configuration value programmed during system startup."
    )
    add_table_caption(doc, "Table 2: LPC1768 Memory-Mapped I/O and 12-Bit ADC Register Configuration Summary")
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
    add_body_p(
        doc,
        "Data acquisition and output actuation follow deterministic register-level read/write operations: "
        "(1) Reading Analog Input (AD0.5 on P1.31 / p20): Firmware first writes START[26:24] = 0b000 into AD0CR "
        "and then asserts START = 0b001 (bit 24 = 1) to initiate a software-controlled 65-clock SAR conversion. "
        "Because reading AD0GDR automatically clears the DONE flag (bit 31) per UM10360 Table 533 [4], the "
        "polling loop executes a single atomic 32-bit read into a working register/variable per iteration, "
        "tests bit 31, clears START back to 0b000, and extracts the 12-bit code via (AD0GDR >> 4) & 0x0FFF. "
        "(2) Reading Digital Input (DO on P0.9 / p5): Firmware reads LPC_GPIO0->FIOPIN and masks bit 9 "
        "(0x00000200), where logic 0 indicates comparator wet detection and logic 1 indicates dry. "
        "(3) Writing Digital Outputs (LED1–LED4 on Port 1 and Buzzer on P0.8): Outputs are driven atomically "
        "without read-modify-write hazards by writing pin bitmasks directly to FIO1SET / FIO1CLR (0x00040000 "
        "for LED1; 0x00B40000 for LED1–LED4) and toggling FIO0SET / FIO0CLR (0x00000100) to generate square-wave "
        "acoustic tones on P0.8. Figure 4 depicts the complete software execution flowchart."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig3_program_flowchart.png"),
        13.2,
        "Figure 4: RainGuard-1768 Complete Bare-Metal Firmware Execution Flowchart with Initialization, RESET POST, ADC Acquisition, and 3-Level Alert Classification."
    )

    # P.4 Features and Expected Output Specification
    add_h1(doc, "P.4 Features and Expected Output Specification", bm_name="bm_p4")
    add_body_p(
        doc,
        "RainGuard-1768 incorporates five core embedded engineering features: (i) continuous 12-bit analog "
        "intensity quantization separating Dry, Light Rain, and Heavy Rain conditions; (ii) 8-sample moving-"
        "average filtering and ±100-count (~80 mV) hysteresis deadbands preventing alarm chattering; (iii) "
        "dual active/passive 2-pin buzzer compatibility via square-wave tone synthesis on P0.8; (iv) a "
        "startup Power-On Self-Test (POST) flashing LED1–LED4 with a short ~2 kHz buzzer chirp upon pressing "
        "RESET; and (v) strictly regulated +3.3 V sensor excitation protecting the LPC1768 ADC silicon. "
        "Table 3 defines every output port/pin and the exact electrical meaning of logic HIGH (3.3 V) and "
        "logic LOW (0 V) across all three operating levels."
    )
    add_table_caption(doc, "Table 3: Expected System Output Specification and Meaning of HIGH / LOW Output Signals")
    add_utem_table(
        doc,
        ["Rainfall Level", "12-Bit ADC (V_AO)", "LED1 (P1.18)", "LED2–LED4 (P1.20/21/23)", "Buzzer (P0.8 / p6)", "Electrical Meaning of HIGH (1) / LOW (0)"],
        [
            ["Level 0:\nDry (No Rain)", "ADC >= 3000\n(>= 2.42 V;\nExit >= 3100)", "LOW (0)\nOFF", "LOW (0)\nALL OFF", "LOW (0)\nSilent",
             "FIO1CLR=0x00B40000 drives P1.18/20/21/23 LOW (0 V, all LEDs OFF); FIO0CLR=0x00000100 holds P0.8 LOW (0 V, buzzer silent)."],
            ["Level 1:\nLight Rain\n(Warning)", "1500 <= ADC < 3000\n(1.21–2.42 V)", "HIGH (1)\nSOLID ON", "LOW (0)\nALL OFF", "Intermittent\n~2.0 kHz Beep",
             "FIO1SET=0x00040000 drives P1.18 HIGH (3.3 V, LED1 ON) while LED2–4 stay LOW. P0.8 toggles 0/3.3 V at ~2.0 kHz for ~200 ms, then LOW for ~600–800 ms."],
            ["Level 2:\nHeavy Rain\n(Critical)", "ADC < 1500\n(< 1.21 V;\nExit >= 1600)", "HIGH (1)\nSOLID ON", "HIGH (1)\nALL SOLID ON", "Continuous\n2-Tone Siren",
             "FIO1SET=0x00B40000 drives all 4 Port 1 LED pins HIGH (3.3 V). P0.8 continuously alternates ~2.1 kHz / ~3.0 kHz square wave (passive) or steady HIGH (active)."],
        ],
        [2.0, 2.4, 1.8, 2.1, 2.1, 5.0],
        font_size=8.3,
        center_cols=[2, 3, 4]
    )

    # P.5 Project Planning
    add_h1(doc, "P.5 Project Planning", bm_name="bm_p5")
    add_body_p(
        doc,
        "To deliver every design, firmware, hardware assembly, laboratory verification, reporting, and "
        "presentation milestone within Weeks 10–15 of Semester 1, 2026/2027, engineering responsibilities are "
        "distributed equitably across all six members of Group I as documented in Table 4. The project "
        "execution schedule and milestone completion status are presented in Table 5."
    )
    add_table_caption(doc, "Table 4: Group Task Distribution Matrix (Group I — HydroSense Embedded)")
    add_utem_table(
        doc,
        ["No.", "Group Member Name", "Assigned Role", "Key Project Responsibilities"],
        [
            ["1", "ELGIN LEW JUEN HONG (B122510508)", "Team Leader & Firmware Architect",
             "System architecture, bare-metal C11 & Keil µVision5 assembly programming (main.c, RainGuard1.s), lab board flashing, GitHub repository management, and final long report integration."],
            ["2", "MD. ATIKUJZAMAN ATIK", "Hardware Interfacing Engineer",
             "MB-102 breadboard layout, 3.3 V safe MH-RD & LM393 wiring, passive buzzer identification and polarity testing, schematic verification, and continuity/voltage checks."],
            ["3", "MOHAMMAD AIDEIL ALFIAN BIN AZLI", "ADC Calibration & Testing Lead",
             "MH-RD analog voltage characterization across Dry, Light, and Heavy wet states, threshold/hysteresis calibration, Keil register debugging, and bench test data logging."],
            ["4", "MOHAMMAD MUAZ MOHIUDDIN", "Low-Level Register & Assembly Analyst",
             "NXP UM10360 register bitfield auditing (PCONP, PCLKSEL0, PINSEL3, PINMODE3, AD0CR, AD0GDR), ARM Cortex-M3 assembly validation, and flowchart design."],
            ["5", "MOHAMMED SUFIYAN ABDUL RASHEED", "SDG-9 & Literature Research Lead",
             "Malaysian flash-flood impact research (DOSM, MetMalaysia, NADMA, JPS), UN SDG-9 Target 9.1 and Target 9.4 sustainability mapping, and IEEE reference curation."],
            ["6", "TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI", "Demonstration & Presentation Coordinator",
             "Live laboratory hardware video capture (dry.mp4, light.mp4, heavy.mp4), bench photography, oral presentation slide deck, and PO 10 Q&A preparation."],
        ],
        [0.9, 4.3, 3.2, 7.0],
        font_size=8.6,
        center_cols=[0]
    )

    add_table_caption(doc, "Table 5: Project Execution Timeline (Weeks 10–15, Semester 1 2026/2027)")
    add_utem_table(
        doc,
        ["Week (Dates)", "Assignment Phase", "Planned Milestones & Deliverables", "Status"],
        [
            ["Week 10\n(30 Nov – 4 Dec 2026)", "Group Formation & Problem Definition",
             "Form Group I, analyze Malaysian urban flash-flood hazard, define RainGuard-1768 title, finalize hardware BOM (mbed LPC1768, MH-RD, passive buzzer).", "Completed"],
            ["Week 11\n(7 – 11 Dec 2026)", "Project Proposal & Hardware Design",
             "Produce block diagram, 3.3 V safe schematic, pin/port & ADC register maps, interactive 3D breadboard wiring guide, task matrix, and Week 11 Proposal.", "Completed"],
            ["Week 12\n(14 – 18 Dec 2026)", "Firmware Coding & Simulation",
             "Implement bare-metal C11 firmware (main.c) and ARM Cortex-M3 assembly (RainGuard1.s); verify 0 errors/0 warnings, CMSIS unit tests, and Unicorn CPU simulation.", "Completed"],
            ["Week 13\n(21 – 25 Dec 2026)", "Lab Assembly, Debugging & Flashing",
             "Assemble MB-102 circuit in FTKEK lab, debug ADC START & passive buzzer tone synthesis in Keil µVision5 (LO1.uvprojx), patch vector checksum, and flash RainGuard1.bin.", "Completed"],
            ["Week 14\n(28 Dec 2026 – 1 Jan 2027)", "Live Demo Video & Final Report",
             "Capture live bench photos and 3-stage test videos (dry.mp4, light.mp4, heavy.mp4), verify buzzer acoustic FFT, complete SDG-9 discussion, and submit Long Report.", "Completed"],
            ["Week 15\n(4 – 8 Jan 2027)", "Face-to-Face Group Presentation",
             "Conduct live hardware demonstration and group oral presentation (PO 10 Oral Communication) with technical Q&A session.", "Scheduled"],
        ],
        [3.1, 3.0, 7.4, 1.9],
        font_size=8.5,
        center_cols=[3]
    )

    # P.6 Proposal References (Self-contained so Part I is 100% standalone!)
    add_h1(doc, "P.6 Proposal References", bm_name="bm_p6")
    add_body_p(
        doc,
        "The following credible government, standard, textbook, and engineering repository sources support "
        "the problem motivation, hardware design, and register methodology established in this project proposal:",
        first_line_indent=False,
        space_after=6,
    )
    add_reference_list(doc, IEEE_REFS)

    # =========================================================================
    # PART II: TECHNICAL REPORT (ELGIN'S LONG REPORT CHAPTERS 1 TO 6)
    # =========================================================================

    # -------------------------------------------------------------------------
    # CHAPTER 1: INTRODUCTION
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 1", "INTRODUCTION", bm_name="bm_ch1", new_page=True)

    add_h1(doc, "1.1 Introduction", bm_name="bm_1_1")
    add_body_p(
        doc,
        "Climate variability and rapid urban expansion across Southeast Asia have markedly intensified the "
        "frequency and peak intensity of short-duration convective cloudbursts. Across Malaysia—particularly in "
        "Kuala Lumpur, Selangor, Melaka, Penang, and Johor Bahru—localized flash floods routinely occur when "
        "torrential downpours overwhelm municipal stormwater drains within 15 to 45 minutes [1]. Official "
        "assessments published by the Department of Statistics Malaysia (DOSM) record RM 6.1 billion in total "
        "flood losses during 2021/2022, followed by RM 755.4 million in 2023 and RM 933.4 million in 2024, "
        "with public infrastructure, residential homes, parked vehicles, and open-air commercial or "
        "agricultural yards bearing recurring damage [2]. While national platforms operated by MetMalaysia, "
        "NADMA, and JPS (Public InfoBanjir) deliver invaluable regional hydrological advisories [3], "
        "individual premises rarely possess dedicated, real-time localized rainfall intensity warning units."
    )
    add_body_p(
        doc,
        "Conventional low-cost rain detectors often depend solely on a single-bit digital comparator output, "
        "which triggers identically for isolated light mist and a hazardous flash-flood cloudburst, causing "
        "alert fatigue or delayed intervention. Meanwhile, cloud-dependent IoT monitors are vulnerable to "
        "Wi-Fi or cellular outages precisely during severe thunderstorms. To address both engineering gaps, "
        "this project develops RainGuard-1768, an autonomous bare-metal embedded monitoring system built on "
        "the ARM Cortex-M3 mbed NXP LPC1768 microcontroller [4], [6]. By programming the LPC1768 12-bit ADC "
        "and Fast GPIO peripherals directly in Keil µVision5 (both ARM Cortex-M3 assembly and C11), "
        "RainGuard-1768 provides deterministic, zero-OS-overhead, three-level rainfall classification with "
        "graduated LED and passive-buzzer acoustic warnings."
    )

    add_h1(doc, "1.2 Theory and Background", bm_name="bm_1_2")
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
        "4 GB linear address space [4]. Fast GPIO Ports 0 and 1 sit directly on the local AHB bus (base "
        "0x2009 C000) for single-cycle atomic bit updates via FIOxSET and FIOxCLR, eliminating read-modify-"
        "write hazards when toggling indicator LEDs or acoustic transducers [8]."
    )
    add_bullet_p(
        doc,
        "2. Resistive Raindrop Transduction (MH-RD + LM393): ",
        "The MH-RD sensing plate consists of exposed interdigitated copper/nickel traces wired in series "
        "with a fixed 10 kΩ pull-up resistor on the blue LM393 conditioning PCB. Water droplets bridge "
        "adjacent tracks, decreasing surface resistance R_plate inversely with wetness and lowering the "
        "divider analog output voltage V_AO = V_CC × [R_plate / (R_plate + 10 kΩ)] from ~3.3 V (dry) toward "
        "0 V (heavy water film) [10]."
    )
    add_bullet_p(
        doc,
        "3. 12-Bit Successive Approximation Register (SAR) ADC Quantization: ",
        "The LPC1768 integrates an 8-channel, 12-bit SAR ADC (ADC0) clocked at <= 13 MHz with a 65-clock "
        "conversion cycle [4]. Referenced to VDDA = 3.30 V, its quantization step size is 3.30 V / 4096 = "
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

    add_h1(doc, "1.3 Objectives", bm_name="bm_1_3")
    add_body_p(
        doc,
        "The primary engineering objectives of this group assignment are to:",
        first_line_indent=False,
        space_after=4,
    )
    add_bullet_p(doc, "", "Design and assemble a 3.3 V safe hardware interface connecting an MH-RD raindrop sensing module (AO and DO) and a 2-pin passive buzzer to an mbed NXP LPC1768 board on an MB-102 breadboard.")
    add_bullet_p(doc, "", "Develop, assemble, and verify bare-metal ARM Cortex-M3 firmware (Keil µVision5 assembly RainGuard1.s and C11 reference main.c) performing direct memory-mapped register programming of PCONP, PCLKSEL0, PINSEL0/3, PINMODE3, AD0CR, AD0GDR, and Fast GPIO0/1.")
    add_bullet_p(doc, "", "Implement and experimentally validate deterministic 3-level rainfall intensity detection (Dry, Light Rain Warning, and Heavy Rain Critical Alert) via onboard LED1–LED4 and square-wave passive buzzer tones.")
    add_bullet_p(doc, "", "Evaluate and align the embedded system design with two specific targets of United Nations Sustainable Development Goal 9 (SDG 9 Targets 9.1 and 9.4).")

    # -------------------------------------------------------------------------
    # CHAPTER 2: PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 2", "PROJECT DESIGN, BLOCK DIAGRAM AND SCHEMATIC CIRCUIT", bm_name="bm_ch2", new_page=True)

    add_h1(doc, "2.1 Hardware Architecture and Bill of Materials", bm_name="bm_2_1")
    add_body_p(
        doc,
        "As illustrated earlier in Figure 1 (hardware inventory), Figure 2 (system block diagram), and "
        "Figure 3 (complete circuit schematic), RainGuard-1768 integrates an analog raindrop sensing front "
        "end, an ARM Cortex-M3 processing core, and dual-modality visual/acoustic alert actuators on an "
        "MB-102 solderless breadboard. During laboratory characterization, the supplied 2-pin buzzer was "
        "verified to be a passive transducer requiring square-wave excitation on P0.8. Table 6 summarizes "
        "the complete Bill of Materials (BOM) and electrical specifications of the physical prototype."
    )
    add_table_caption(doc, "Table 6: Hardware Bill of Materials (BOM) and Electrical Specifications")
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

    add_h1(doc, "2.2 Analog Voltage Conditioning and 3.3 V ADC Safety Design", bm_name="bm_2_2")
    add_body_p(
        doc,
        "A critical electrical constraint specified in NXP UM10360 Table 530 is that analog input voltages "
        "applied to AD0.0–AD0.7 must never exceed VDDA (3.3 V); exceeding VDDA causes invalid full-scale "
        "saturation and risks permanent ESD clamping-diode damage to the LPC1768 input pin [4]. Whereas many "
        "5 V Arduino guides energize the MH-RD module from +5 V [10], RainGuard-1768 supplies the LM393 board "
        "strictly from mbed Pin 40 (VOUT, regulated +3.3 V) and leaves Pin 39 (VU, +5 V) unconnected. "
        "Internally, the conditioning circuit forms a resistive divider between a fixed 10 kΩ pull-up resistor "
        "and the variable plate resistance R_plate:"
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
        "size (1 LSB) and digital code D_out follow directly as:"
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
        "microcontroller's ~40 kΩ internal pull-up does not load the MH-RD divider [4]. Figure 5 plots this "
        "nonlinear transfer characteristic alongside all three decision thresholds and hysteresis bands."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig4_adc_response_curve.png"),
        14.8,
        "Figure 5: MH-RD Analog Output Voltage (V_AO) and 12-Bit ADC Quantization Curve Showing Dry, Light Rain, Heavy Rain Zones, and ±100-Count Hysteresis Bands."
    )

    add_h1(doc, "2.3 Physical Breadboard Prototype Assembly", bm_name="bm_2_3")
    add_body_p(
        doc,
        "Figure 6 presents the completed physical RainGuard-1768 prototype assembled on the FTKEK microprocessor "
        "laboratory bench. The mbed NXP LPC1768 sits cleanly across the central trench of the MB-102 breadboard "
        "(0.9-inch DIP-40 pitch) powered via Mini-USB from the host PC, with the 2-pin passive buzzer positioned "
        "to the right of the mbed across separate tie-point columns. The blue LM393 comparator board—verified "
        "energized by its illuminated green PWR-LED—receives regulated +3.3 V from mbed VOUT (Pin 40) and routes "
        "its AO pin cleanly to mbed p20 (AD0.5) while connecting to the external MH-RD copper raindrop plate "
        "via the non-polarized 2-pin female-to-female ribbon cable. An interactive 3D breadboard wiring viewer "
        "(web_3d_schematic/index.html) was also built in the project repository [11] to verify exact hole-by-hole "
        "placement prior to bench assembly."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "lab_prototype_bench.jpg"),
        14.6,
        "Figure 6: Completed Physical RainGuard-1768 Prototype Assembled on the FTKEK Laboratory Bench Showing mbed NXP LPC1768, MB-102 Breadboard, Passive Buzzer, Energized Blue LM393 Module (Green PWR-LED ON), and MH-RD Sensing Plate."
    )

    # -------------------------------------------------------------------------
    # CHAPTER 3: PROJECT CODING, PROGRAM AND FLOWCHART
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 3", "PROJECT CODING, PROGRAM AND FLOWCHART", bm_name="bm_ch3", new_page=True)

    add_h1(doc, "3.1 Bare-Metal Register Programming Analysis", bm_name="bm_3_1")
    add_body_p(
        doc,
        "To satisfy both the Keil µVision5 ARM assembly rubric (CLO2/PO3) and modern Arm Compiler 6 bare-metal "
        "C11 embedded design standards, two fully synchronized bare-metal firmware targets were created and "
        "maintained in the project repository [11]: (1) RainGuard1.s (768-byte ARM Cortex-M3 Thumb-2 assembly "
        "built in Keil µVision5 LO1.uvprojx with ARM Compiler V5.06 and flashed directly onto the physical "
        "mbed board), and (2) rain_config.h + main.c (modular C11 reference firmware featuring 8-sample moving-"
        "average filtering, ±100-count hysteresis, and SysTick delays, verified under Arm Compiler 6 flags and "
        "Arm GNU Toolchain 16.2.1). Both implementations execute the exact control logic of Figure 4 and "
        "configure identical LPC1768 memory-mapped registers as analyzed line by line in Table 7."
    )
    add_table_caption(doc, "Table 7: Line-by-Line Bare-Metal LPC1768 Register Programming Analysis")
    add_utem_table(
        doc,
        ["Register Operation (C11 / ARM Assembly)", "Register & Bits Modified", "Engineering Rationale & UM10360 Compliance"],
        [
            ["PINSEL0 &= ~0x000F0000U  /  BIC R1, R1, #0x000F0000", "PINSEL0[19:16] = 0000", "Clears alternate SPI/I2S functions on P0.8 (p6) & P0.9 (p5) to select GPIO."],
            ["FIO0DIR |= 0x100; FIO0DIR &= ~0x200", "FIO0DIR[8]=1, FIO0DIR[9]=0", "Configures P0.8 (Buzzer) as digital output and P0.9 (LM393 DO) as digital input."],
            ["FIO0MASK &= ~0x300", "FIO0MASK[9:8] = 00", "Unmasks physical pin access on P0.8 and P0.9 (0 = enabled per UM10360 Table 112)."],
            ["PINSEL3 &= ~0xCF30; FIO1DIR |= 0x00B40000", "PINSEL3 LEDs=00;\nFIO1DIR[23,21,20,18]=1", "Configures onboard mbed LED1–LED4 as unmasked Port 1 fast digital outputs."],
            ["PCONP |= (1U << 12)  /  ORR R1, R1, #0x1000", "PCONP[12] = 1 (PCADC)", "Energizes ADC0 silicon block BEFORE accessing AD0CR (required by UM10360 §29.1)."],
            ["PCLKSEL0 = (PCLKSEL0 & ~0x03000000) | 0x03000000", "PCLKSEL0[25:24] = 11", "Selects PCLK_ADC = CCLK / 8 (12.0 MHz at 96 MHz CCLK)."],
            ["PINSEL3 |= 0xC0000000", "PINSEL3[31:30] = 11", "Connects P1.31 (mbed p20) to internal SAR ADC Channel 5 (AD0.5)."],
            ["PINMODE3 = (PINMODE3 & ~0xC0000000) | 0x80000000", "PINMODE3[31:30] = 10", "Disables internal pull-up/pull-down on P1.31 to prevent loading MH-RD divider."],
            ["AD0CR = 0x00200320; then START = 000 -> 001 -> 000", "SEL=5, CLKDIV=3, PDN=1,\nSTART[26:24] edge", "Explicitly clears START[26:24]=000 before & after each conversion to prevent ADC stall."],
            ["gdr = AD0GDR; poll bit 31; (gdr >> 4) & 0x0FFF", "AD0GDR[31] DONE,\nAD0GDR[15:4] RESULT", "Single atomic 32-bit read captures DONE and 12-bit code before auto-clear."],
            ["BUZZER_TONE / SysTick square-wave toggle on FIO0SET/CLR", "FIO0SET/CLR bit 8 (P0.8)", "Generates 50% duty-cycle 2.0–3.2 kHz tones required to drive the passive buzzer."],
        ],
        [5.2, 3.2, 7.0],
        font_size=8.2
    )

    add_h1(doc, "3.2 Lab-Verified ARM Cortex-M3 Assembly Program (RainGuard1.s)", bm_name="bm_3_2")
    add_body_p(
        doc,
        "Listing 1 presents the complete, lab-verified ARM Cortex-M3 Thumb-2 assembly program "
        "(keil_project/asm/RainGuard1.s) assembled and linked in Keil µVision5 (LO1.uvprojx) with "
        "startup_LPC17xx.s to generate the 768-byte RainGuard1.bin deployed to the physical mbed board. "
        "It incorporates all five integration fixes discovered on the laboratory bench: weak SystemInit and "
        "__main exports for clean startup linkage, explicit AD0CR START[26:24] = 000 -> 001 re-triggering, "
        "a 150 ms RESET Power-On Self-Test (LED1–LED4 flash with ~2 kHz chirp), and the BUZZER_TONE "
        "50% duty-cycle square-wave subroutine driving the passive buzzer."
    )
    with open(os.path.join(ROOT, "keil_project", "asm", "RainGuard1.s"), "r", encoding="utf-8") as f:
        asm_src = f.read()
    add_code_block(doc, "Listing 1: keil_project/asm/RainGuard1.s — Lab-Verified ARM Cortex-M3 Assembly Program (Keil µVision5)", asm_src)

    add_h1(doc, "3.3 Bare-Metal C11 Reference Firmware (rain_config.h and main.c)", bm_name="bm_3_3")
    add_body_p(
        doc,
        "Listing 2 and Listing 3 present the companion modular bare-metal C11 firmware "
        "(keil_project/src/rain_config.h and keil_project/src/main.c) engineered for Keil µVision5 Arm "
        "Compiler 6 (armclang) and Arm GNU Toolchain 16.2.1. In addition to direct LPC17xx.h register control, "
        "the C11 build introduces 8-sample moving-average digital filtering, ±100-count hysteresis bands "
        "(3000/3100 and 1500/1600), SysTick optimization-proof hardware delays, fast 100 ms cloudburst "
        "escalation checks during Light Rain pauses, and compile-time #define PASSIVE_BUZZER selection."
    )
    with open(os.path.join(ROOT, "keil_project", "src", "rain_config.h"), "r", encoding="utf-8") as f:
        cfg_src = f.read()
    with open(os.path.join(ROOT, "keil_project", "src", "main.c"), "r", encoding="utf-8") as f:
        main_src = f.read()
    add_code_block(doc, "Listing 2: keil_project/src/rain_config.h — Hardware Register Masks, Pin Mapping, and Hysteresis Constants", cfg_src)
    add_code_block(doc, "Listing 3: keil_project/src/main.c — Complete Bare-Metal LPC1768 C11 Firmware (Arm Compiler 6 Compatible)", main_src)

    # -------------------------------------------------------------------------
    # CHAPTER 4: PROJECT DEMONSTRATION AND RESULTS
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 4", "PROJECT DEMONSTRATION AND RESULTS", bm_name="bm_ch4", new_page=True)

    add_h1(doc, "4.1 Keil µVision5 Lab Assembly, Flashing, and Cortex-M3 Simulation", bm_name="bm_4_1")
    add_body_p(
        doc,
        "The RainGuard-1768 firmware was verified thoroughly in both the FTKEK Keil µVision5 laboratory "
        "environment and automated ARM Cortex-M3 emulation before and during physical board execution. "
        "On the laboratory workstation, RainGuard1.s was assembled and linked alongside startup_LPC17xx.s "
        "inside Keil µVision5 (LO1.uvprojx, ARM Compiler V5.06 — armasm, armlink, and fromelf), achieving "
        "0 Error(s) and 0 Warning(s) with a compact 768-byte code footprint (2% of the 32 KB evaluation limit). "
        "Figure 7 displays the live Keil µVision5 debugger session captured directly on the lab PC, showing "
        "initialized ARM Cortex-M3 core registers (SP = 0x10000200, LR = 0xFFFFFFFF, PC = 0x000000CC, "
        "xPSR = 0x01000000), Thumb-2 disassembly (LDR r0,[pc,#36]; BLX r0), the RainGuard1.s source window, "
        "and the build confirmation message in the Command pane."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "keil_uvision5_lab_debug.jpg"),
        15.0,
        "Figure 7: Live Keil µVision5 Lab Debugger Screenshot (LO1.uvprojx / RainGuard1.s) Showing 768-Byte Footprint, ARM Cortex-M3 Core Registers, Disassembly, and Source Code."
    )
    add_body_p(
        doc,
        "Following binary conversion via fromelf --bin --output=@L.bin !L, the LPC1768 vector table checksum "
        "at offset 0x1C was patched to 0xEFFFF8F6 so the 32-bit sum of exception vectors 0 through 7 equals "
        "exactly 0x00000000 as required by the NXP LPC1768 on-chip Boot ROM [4]. The verified image was then "
        "copied onto the mbed USB mass-storage drive (MBED F:) as RainGuard1.bin (1 KB on disk, dated "
        "11/12/2026 15:57), as evidenced in Figure 8."
    )
    add_figure(
        doc,
        os.path.join(EVID_PHOTO_DIR, "mbed_usb_flash_rainguard1.jpg"),
        13.8,
        "Figure 8: Windows File Explorer Capture of MBED (F:) USB Mass-Storage Drive Confirming Deployment of Checksum-Verified RainGuard1.bin (768 Bytes) onto the Physical LPC1768 Board."
    )
    add_body_p(
        doc,
        "In parallel, the bare-metal C11 reference firmware (main.c and rain_config.h) was compiled under "
        "strict Clang/LLVM ARM Cortex-M3 flags matching Arm Compiler 6 (0 Error(s), 0 Warning(s) for both "
        "PASSIVE_BUZZER = 0 and 1), linked into a bootable ELF (RainGuard_LPC1768.elf: 1,576 bytes Flash "
        "text, 12 bytes RAM) with Arm GNU Toolchain 16.2.1, and executed instruction-by-instruction across "
        "143,880 Thumb-2 instructions (t1 = 1.452699 s at 96 MHz) on the Unicorn Engine 2.1.4 ARM Cortex-M3 "
        "simulator with live MMIO peripheral hooks. Figure 9 shows the multi-pane Cortex-M3 debug capture "
        "at the Heavy Rain breakpoint (run_alert_cycle @ PC = 0x00000572), and Table 8 summarizes all "
        "verified build, register, and emulation outcomes."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig5_cortex_m3_simulation_debug.png"),
        15.2,
        "Figure 9: ARM Cortex-M3 ELF Simulation Debug Capture of RainGuard_LPC1768.elf at Heavy Rain Breakpoint (PC = 0x00000572, t1 = 1.452699 s) Displaying Real Registers, Disassembly, Fast GPIO Memory, MMIO Trace Data, and Call Stack + Locals."
    )
    add_table_caption(doc, "Table 8: Verified Toolchain Build, LPC1768 Register States, and Cortex-M3 Simulation Results")
    add_utem_table(
        doc,
        ["Verification Item", "Expected Register / Target", "Observed Verified Result", "Status"],
        [
            ["Keil µVision5 Assembly Build (RainGuard1.s)", "0 Error(s), 0 Warning(s); valid boot checksum", "0 Error(s), 0 Warning(s); 768 B; vector 0x1C=0xEFFFF8F6 (sum=0)", "PASS"],
            ["Arm Compiler 6 / GCC C11 Build (PASSIVE=0 & 1)", "0 Error(s), 0 Warning(s) at -O2", "0 Error(s), 0 Warning(s); RainGuard_LPC1768.elf (1,576 B Flash, 12 B RAM)", "PASS"],
            ["Unicorn Cortex-M3 ELF Execution", "Boot -> Init -> POST -> Dry -> Light -> Heavy", "143,880 Thumb-2 insns; BP hit @ 0x00000572 (t1 = 1.452699 s)", "PASS"],
            ["PCONP & PCLKSEL0 Initialization", "PCADC=1 (0x1000); PCLK_ADC=11 (0x03000000)", "PCONP=0x00001000; PCLKSEL0=0x03000000", "PASS"],
            ["PINSEL3 & PINMODE3 (AD0.5 + LEDs)", "P1.31=11 (AD0.5), Mode=10 (No Pull), LEDs=00", "PINSEL3=0xC0000000; PINMODE3=0x80000000", "PASS"],
            ["AD0CR Control Register Setup", "SEL=Ch5, CLKDIV=3, BURST=0, PDN=1 (0x00200320)", "AD0CR=0x00200320 (START=000->001->000 verified)", "PASS"],
            ["Live ADC0 & Fast GPIO Outputs (Heavy)", "ADC=920 -> AD0GDR=0x85003980; LED1–4 & Buzz ON", "AD0GDR=0x85003980; FIO1PIN=0x00B40000; FIO0PIN=0x00000100", "PASS"],
            ["3-Level Hysteresis & Dual Buzzer Drive", "9/9 state transitions; 2400 Hz passive toggles", "9/9 transitions held (zero chatter); 480 passive toggles / 100 ms", "PASS"],
        ],
        [4.2, 4.3, 5.2, 1.7],
        font_size=8.2,
        center_cols=[3]
    )

    add_h1(doc, "4.2 Technical Issues Identified and Resolved During Lab Integration", bm_name="bm_4_2")
    add_body_p(
        doc,
        "Transitioning bare-metal embedded code from simulation onto physical LPC1768 laboratory hardware "
        "revealed five practical hardware-software integration issues. Each fault was systematically "
        "diagnosed using Keil µVision5 linker maps, UM10360 register rules, and physical breadboard continuity "
        "checks, and resolved completely as documented in Table 9."
    )
    add_table_caption(doc, "Table 9: Technical Issues Identified and Resolved During Laboratory Hardware Integration")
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

    add_h1(doc, "4.3 Physical Hardware Live Demonstration and Acoustic Verification", bm_name="bm_4_3")
    add_body_p(
        doc,
        "After flashing RainGuard1.bin onto the physical mbed NXP LPC1768 and pressing the onboard RESET "
        "pushbutton, the prototype executed the 150 ms Power-On Self-Test (all four onboard blue LEDs "
        "flashed briefly alongside a single ~2.0 kHz startup chirp), confirming live Cortex-M3 execution and "
        "passive buzzer actuation. The assembled circuit was then tested across three recorded laboratory "
        "demonstration clips archived in the repository (evidence/demo_videos/dry.mp4, light.mp4, and "
        "heavy.mp4) [11]. Figure 10 presents extracted high-resolution video frames paired with zoomed insets "
        "of the mbed LED1–LED4 indicator bank across all operating states."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig7_hardware_demo_3stage.png"),
        15.2,
        "Figure 10: Physical Hardware Demonstration Frames Extracted from Recorded Lab Videos (dry.mp4, light.mp4, heavy.mp4) with Zoomed mbed LED1–LED4 Insets Confirming 0 LEDs (Dry), 1 LED (Light Rain), and All 4 LEDs (Heavy Rain Surge)."
    )
    add_body_p(
        doc,
        "Visual inspection of Figure 10 confirms exact physical alignment with the firmware specification: "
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
        "To objectively verify the passive buzzer's acoustic response without subjective bias, the 44.1 kHz "
        "audio tracks of dry.mp4, light.mp4, and heavy.mp4 were analyzed via short-time Fast Fourier "
        "Transform (FFT) across the 1.4–4.6 kHz buzzer harmonic band. Figure 11 plots the resulting time-"
        "domain acoustic envelopes: dry.mp4 exhibits complete silence (peak magnitude < 0.30 throughout all "
        "2.38 s); light.mp4 captures both the initial Heavy Rain dual-tone surge at t = 0.60–0.78 s (~3.0 kHz "
        "and ~4.27 kHz peaks coinciding exactly with the 4-LED illumination in Figure 10(c)) and three clean "
        "intermittent Light Rain warning beeps at t = 2.75 s, 4.55 s, and 6.65 s (~2.0 kHz fundamental / "
        "3.98 kHz second harmonic); and heavy.mp4 confirms rapid repeated alarm pulses at ~0.75 s spacing "
        "(t = 0.45 s and 1.25 s). Table 10 consolidates all physical hardware and functional test-case results."
    )
    add_figure(
        doc,
        os.path.join(DIAG_DIR, "fig8_audio_fft_verification.png"),
        15.0,
        "Figure 11: Measured Passive Buzzer Acoustic Output Verification (1.4–4.6 kHz Band FFT Envelope) Extracted Directly from Lab Recordings dry.mp4, light.mp4, and heavy.mp4."
    )
    add_table_caption(doc, "Table 10: Complete Hardware Verification & Functional Demonstration Test-Case Matrix")
    add_utem_table(
        doc,
        ["Test ID", "Rainfall / Hardware Condition", "12-Bit ADC (AD0.5)", "LED1–LED4 Observed", "Passive Buzzer (P0.8)", "Lab Evidence / Status"],
        [
            ["POST", "Press mbed RESET Button", "Startup self-test", "LED1–LED4 flash ~150 ms -> OFF", "Single ~2.0 kHz chirp", "VERIFIED ON HARDWARE"],
            ["TC1", "Dry Sensing Plate (Baseline)", ">= 3000 (~3.1–3.3 V)", "ALL 4 LEDs OFF (0 / 4)", "Silent (FFT < 0.30)", "PASS (dry.mp4, Fig. 10a)"],
            ["TC2", "Hysteresis Hold (Light -> 3050)", "3050 (~2.46 V)", "LED1 ON (Held cleanly)", "Slow Beep (Held)", "PASS (C11 Sim / No Chatter)"],
            ["TC3", "Light Rain (Damp Contact)", "1500–2999 (~1.4–2.3 V)", "LED1 ON; LED2–4 OFF (1 / 4)", "Intermittent ~2 kHz beep", "PASS (light.mp4, Fig. 10b)"],
            ["TC4", "Heavy Rain (Saturated Grid)", "< 1500 (< 1.21 V)", "LED1–LED4 ALL ON (4 / 4)", "Dual-tone ~3.0/4.3 kHz", "PASS (light.mp4 0.85s, Fig. 10c)"],
            ["TC5", "Sustained Wet Tissue Contact", "Wet contact (< 3000)", "Active LED alert + LM393 DO ON", "Rapid ~0.75 s pulses", "PASS (heavy.mp4, Fig. 10d)"],
            ["TC6", "Drying Recovery (Lift / Wipe)", ">= 3100 (~2.9–3.3 V)", "Returns cleanly to ALL OFF", "Buzzer stops cleanly", "PASS (light.mp4 t > 8 s)"],
            ["TC7", "Dual-Mode Build (C11 & Asm)", "All states verified", "Matches LED1 / LED1–4 spec", "Active DC or Passive PWM", "PASS (Hardware + Unicorn)"],
        ],
        [1.3, 3.2, 2.5, 2.8, 2.7, 2.9],
        font_size=8.1,
        center_cols=[0, 5]
    )

    # -------------------------------------------------------------------------
    # CHAPTER 5: SDG-9 CONSIDERATION AND DISCUSSION
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 5", "SDG-9 CONSIDERATION AND DISCUSSION", bm_name="bm_ch5", new_page=True)

    add_h1(doc, "5.1 Engineering Discussion of Hardware Performance", bm_name="bm_5_1")
    add_body_p(
        doc,
        "The experimental bench results in Chapter 4 validate the core architectural thesis of RainGuard-1768: "
        "direct bare-metal register control of the LPC1768 12-bit SAR ADC and Fast GPIO peripherals yields "
        "predictable, low-latency, multi-stage rainfall detection with minimal memory overhead (768 bytes in "
        "ARM Thumb-2 assembly; 1,576 bytes in C11). Crucially, physical testing exposed two real-world "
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

    add_h1(doc, "5.2 Alignment with SDG Target 9.1: Resilient and Affordable Localized Infrastructure", bm_name="bm_5_2")
    add_body_p(
        doc,
        "United Nations Sustainable Development Goal 9 (SDG 9) urges engineers to “Build resilient "
        "infrastructure, promote inclusive and sustainable industrialization and foster innovation” [5]. "
        "Official UN wording for Target 9.1 states: “Develop quality, reliable, sustainable and resilient "
        "infrastructure, including regional and transborder infrastructure, to support economic development "
        "and human well-being, with a focus on affordable and equitable access for all” [5]."
    )
    add_body_p(
        doc,
        "Urban stormwater drains, residential basement ramps, school walkways, and rural culverts remain "
        "highly exposed to sudden tropical cloudbursts that strike faster than macro-scale weather bulletins "
        "can reach local occupants [1], [2]. RainGuard-1768 strengthens infrastructural resilience in three "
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
        "accordance with their respective capabilities” [5]."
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
        "GPIO, PWM, UART, CAN, and Ethernet peripherals [4] enable straightforward future upgrades to "
        "motorized stormwater valves, solar sump pumps, or rain-cutoff smart irrigation. Table 11 maps "
        "RainGuard-1768's engineering features directly to both SDG 9 targets."
    )
    add_table_caption(doc, "Table 11: Mapping of RainGuard-1768 Engineering Features to UN SDG 9 Targets 9.1 and 9.4")
    add_utem_table(
        doc,
        ["SDG 9 Target", "RainGuard-1768 Engineering Feature", "Direct Real-World Sustainability & Resilience Impact"],
        [
            ["Target 9.1\n(Quality, Reliable, Resilient & Affordable Infrastructure)",
             "• Autonomous bare-metal LPC1768 execution (zero cloud/Wi-Fi dependency)\n• 3-stage 12-bit ADC intensity quantization + hysteresis anti-chatter\n• Low-cost peripheral BOM (< RM 35)",
             "Delivers deterministic localized flash-flood early warning during storms even if power-grid internet fails; makes resilient sensing accessible to vulnerable urban and rural communities."],
            ["Target 9.4\n(Upgrade Infrastructure & Retrofit Industries Sustainably)",
             "• Non-invasive 3.3 V sub-watt modular retrofit architecture\n• Selective PCONP peripheral clock/power gating\n• Extensible LPC1768 I/O for automated drainage pumps & rain-cutoff irrigation",
             "Upgrades legacy warehouses, construction yards, and farms without structural replacement; prevents rain-damaged material waste and enables water-conserving clean automation."],
        ],
        [3.6, 5.7, 6.1],
        font_size=8.6
    )

    # -------------------------------------------------------------------------
    # CHAPTER 6: CONCLUSION, RECOMMENDATIONS AND REFERENCES
    # -------------------------------------------------------------------------
    add_chapter_heading(doc, "CHAPTER 6", "CONCLUSION, RECOMMENDATIONS AND REFERENCES", bm_name="bm_ch6", new_page=True)

    add_h1(doc, "6.1 Conclusion", bm_name="bm_6_1")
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
        "Light Rain Warning alerts (LED1 ON), and urgent dual-tone Heavy Rain Critical Alerts (LED1–LED4 ON), "
        "while the companion C11 firmware passed strict Arm Compiler 6 checks and 143,880-instruction Unicorn "
        "Cortex-M3 emulation. By addressing UN SDG 9 Targets 9.1 and 9.4, RainGuard-1768 proves how compact, "
        "low-cost microprocessor systems can deliver resilient localized flash-flood warnings and sustainable "
        "industrial retrofitting."
    )

    add_h1(doc, "6.2 Future Work and Recommendations", bm_name="bm_6_2")
    add_body_p(
        doc,
        "While the physical RainGuard-1768 prototype satisfied all laboratory verification criteria, several "
        "practical engineering enhancements are recommended for long-term outdoor field deployment:"
    )
    add_bullet_p(
        doc,
        "1. Anti-Corrosion Sensor Durability: ",
        "Continuous DC excitation across exposed copper/nickel MH-RD traces accelerates electrolysis over "
        "months of outdoor rainfall. Future revisions should pulse sensor excitation power via a GPIO MOSFET "
        "only during 1 ms ADC sampling windows, or adopt gold-immersed (ENIG) / capacitive rain plates."
    )
    add_bullet_p(
        doc,
        "2. Off-Grid Solar Power and Weatherproof Enclosure: ",
        "Integrating a compact 5 V solar panel, LiFePO4 battery charger, and IP65 polycarbonate enclosure "
        "(exposing only the angled rain plate and waterproof piezo horn) will allow autonomous installation "
        "at remote culverts, rural bridges, and agricultural drying yards."
    )
    add_bullet_p(
        doc,
        "3. Telemetry and Automated Drainage Actuation: ",
        "Leveraging the LPC1768's unused UART/SPI/Ethernet peripherals to transmit LoRaWAN or MQTT rainfall "
        "intensity packets to municipal JPS dashboards—and adding an opto-isolated relay channel to trigger "
        "automatic sump pumps or skylight shutters during Heavy Rain—will expand RainGuard-1768 from a local "
        "warning node into a complete smart-infrastructure mitigation controller."
    )

    add_h1(doc, "6.3 References", bm_name="bm_6_3")
    add_reference_list(doc, IEEE_REFS)


# =============================================================================
# AUTOMATED QUALITY ASSURANCE SELF-CHECK
# =============================================================================
def run_qa_audit(docx_path):
    doc = Document(docx_path)
    all_paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    all_table_text = []
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                if c.text.strip():
                    all_table_text.append(c.text.strip())
    full_text = "\n".join(all_paras + all_table_text)

    # 1. Verify email on front page table
    front_tbl_txt = "\n".join(
        " | ".join(c.text.strip() for c in r.cells) for r in doc.tables[0].rows
    )
    assert LEADER_EMAIL in front_tbl_txt, "FAIL: Email missing from front page member table!"
    assert "ELGIN LEW JUEN HONG" in front_tbl_txt and LEADER_EMAIL in doc.tables[0].rows[1].cells[1].text, \
        "FAIL: Email is not placed beside Elgin's name on front page!"

    # 2. Verify all figures (1..11) and tables (1..11) are captioned AND cross-referenced in prose
    prose_only = "\n".join(
        p for p in all_paras if not re.match(r"^(Figure|Table)\s+\d+:", p)
    )
    for n in range(1, 12):
        assert re.search(rf"\bFigure\s+{n}:", full_text), f"FAIL: Missing caption Figure {n}:"
        assert re.search(rf"\bFigure\s+{n}\b", prose_only), f"FAIL: Figure {n} not cross-referenced in prose!"
    for n in range(1, 12):
        assert re.search(rf"\bTable\s+{n}:", full_text), f"FAIL: Missing caption Table {n}:"
        assert re.search(rf"\bTable\s+{n}\b", prose_only), f"FAIL: Table {n} not cross-referenced in prose!"

    # 3. Verify zero leftover pre-lab placeholder strings
    forbidden = ["insert bench photographs here", "Ready for Board", "Expected / Ready"]
    for bad in forbidden:
        assert bad not in full_text, f"FAIL: Stale pre-lab placeholder found: {bad}"

    # 4. Verify real lab evidence references exist
    for needle in ["RainGuard1.bin", "0xEFFFF8F6", "dry.mp4", "light.mp4", "heavy.mp4", "BUZZER_TONE", GITHUB_URL]:
        assert needle in full_text, f"FAIL: Expected lab evidence string missing: {needle}"

    print("QA AUDIT PASSED 100%: Email beside name, 11/11 Figures & 11/11 Tables captioned+referenced, 0 placeholders, all lab evidence verified!")


def main():
    doc = Document()

    # Global Normal style -> Times New Roman 12pt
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

    # Enable automatic Word field update on open (updates TOC PAGEREF automatically!)
    settings_el = doc.settings.element
    if settings_el.find(qn("w:updateFields")) is None:
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        settings_el.append(upd)

    build_front_page(doc)
    build_assessment_form_page1(doc)
    build_assessment_form_pages2_3(doc)
    build_preliminary_pages(doc)
    build_main_body(doc)

    doc.save(OUT_DOCX)
    print(f"Successfully generated: {OUT_DOCX} ({os.path.getsize(OUT_DOCX):,} bytes)")
    run_qa_audit(OUT_DOCX)


if __name__ == "__main__":
    main()
