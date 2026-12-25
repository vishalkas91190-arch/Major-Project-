"""
Build the complete 55-60 page academic Major Project-1 (CA301P) report
for ResumeIQ / Resume-analyser using python-docx.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(__file__)
DIAG_DIR = os.path.join(BASE_DIR, "diagrams")
SHOT_DIR = os.path.join(BASE_DIR, "screenshots")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "aktu_logo.jpeg")
OUT_DOCX = os.path.join(BASE_DIR, "ResumeIQ_Project_Report.docx")

NAVY = RGBColor(0x00, 0x00, 0x00)
SLATE = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x33, 0x33, 0x33)
ORANGE = RGBColor(0x00, 0x00, 0x00)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_field(run, fmt="decimal"):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def configure_section_pg_num(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))


def add_p(doc, text="", space_after=6, line_spacing=1.5, bold=False, italic=False, size=12, color=SLATE, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = color
    return p


def read_repo_file(rel_path, max_lines=65):
    full_path = os.path.join(BASE_DIR, "..", rel_path)
    if not os.path.exists(full_path):
        return f"// File not found: {rel_path}"
    with open(full_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"... ({len(lines) - max_lines} more lines omitted for brevity) ..."]
    return "\n".join(lines)


def add_bullet(doc, lead, text):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    if lead:
        r1 = p.add_run(lead + " ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(12)
        r1.bold = True
        r1.font.color.rgb = NAVY
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12)
    r2.font.color.rgb = SLATE
    return p


def add_chapter_title(doc, num, title):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(18)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"CHAPTER {num}\n\n")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(15)
    r1.bold = True
    r1.font.color.rgb = NAVY
    r2 = p.add_run(title.upper())
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(15)
    r2.bold = True
    r2.font.color.rgb = NAVY
    return p


def add_front_heading(doc, title, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run(title.upper())
    r.font.name = "Times New Roman"
    r.font.size = Pt(15)
    r.bold = True
    r.font.color.rgb = NAVY
    return p


def add_h2(doc, num_str, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{num_str} {title}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(13.5)
    r.bold = True
    r.font.color.rgb = NAVY
    return p


def add_h3(doc, num_str, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{num_str} {title}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.bold = True
    r.font.color.rgb = SLATE
    return p


def add_table(doc, caption, headers, rows, col_widths=None):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(4)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)
    rc.bold = True
    rc.font.color.rgb = NAVY

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        set_cell_shading(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], 110, 110, 120, 120)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            hdr_cells[i].width = Inches(col_widths[i])

    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = ""
            set_cell_shading(row_cells[c_idx], bg)
            set_cell_margins(row_cells[c_idx], 95, 95, 120, 120)
            row_cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.color.rgb = SLATE
            if col_widths:
                row_cells[c_idx].width = Inches(col_widths[c_idx])

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(6)
    return table


def add_figure(doc, img_path, caption, width_in=6.0):
    if not os.path.exists(img_path):
        add_p(doc, f"[Missing Figure: {img_path}]", italic=True, color=ORANGE)
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10)
    rc.italic = True
    rc.bold = True
    rc.font.color.rgb = NAVY


def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.1
    pShd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
    p._p.get_or_add_pPr().append(pShd)
    r = p.add_run(code_text)
    r.font.name = "Courier New"
    r.font.size = Pt(8.5)
    r.font.color.rgb = SLATE


def build_cover_page(doc):
    top_lines = [
        ("RESUMEIQ: AI-POWERED RESUME ANALYSIS &\nINTERVIEW PREPARATION PLATFORM", 16, True, 16),
        ("A PROJECT REPORT\nfor\nMajor Project-1 (CA301P)\nSession (2026-27)", 12, True, 14),
        ("Submitted by", 12, True, 6),
        ("VISHAL KASHYAP\n(University Roll No. 202510116100248)", 11.5, True, 5),
        ("VISHAKHA\n(University Roll No. 202510116100247)", 11.5, True, 5),
        ("VAISHALI BHARDWAJ\n(University Roll No. 202510116100239)", 11.5, True, 10),
        ("Submitted in partial fulfilment of the\nRequirements for the Degree of", 11, False, 6),
        ("MASTER OF COMPUTER APPLICATIONS", 13.5, True, 12),
        ("Under the Supervision of\nMr. Vijay Kumar\nAssistant Professor", 11.5, True, 10),
    ]
    for line, sz, is_bold, sp in top_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(sp)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(line)
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)
        r.bold = is_bold
        r.font.color.rgb = NAVY

    if os.path.exists(LOGO_PATH):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(8)
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.25))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(4)
    p_sub.paragraph_format.line_spacing = 1.2
    rs = p_sub.add_run("Submitted to\nDEPARTMENT OF COMPUTER APPLICATIONS\nKIET Group of Institutions, Ghaziabad\nUttar Pradesh-201206\n\n(December 2026)")
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(11.5)
    rs.bold = True
    rs.font.color.rgb = NAVY


def build_front_matter(doc):
    # Section 2: Front matter with Roman numerals starting at ii
    sec2 = doc.add_section()
    sec2.top_margin = Inches(1.0)
    sec2.bottom_margin = Inches(1.0)
    sec2.left_margin = Inches(1.0)
    sec2.right_margin = Inches(1.0)
    sec2.footer.is_linked_to_previous = False
    sec2.header.is_linked_to_previous = False
    configure_section_pg_num(sec2, fmt="lowerRoman", start=2)
    fp = sec2.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run()
    fr.font.name = "Times New Roman"
    fr.font.size = Pt(10)
    add_page_number_field(fr, "lowerRoman")

    # CERTIFICATE (ii)
    add_front_heading(doc, "Certificate", page_break=False)
    add_p(doc,
          "This is to certify that the Major Project-1 (CA301P) report entitled \"ResumeIQ: AI-Powered Resume Analysis & Interview Preparation Platform\" is a bonafide record of the project work carried out by Vishal Kashyap (University Roll No. 202510116100248), Vishakha (University Roll No. 202510116100247), and Vaishali Bhardwaj (University Roll No. 202510116100239), students of Master of Computer Applications (MCA), Session 2026-27, at KIET Group of Institutions (an Autonomous college), Ghaziabad, affiliated to Dr. A.P.J. Abdul Kalam Technical University (AKTU), Lucknow, in partial fulfillment of the requirements for the award of the degree of Master of Computer Applications.")
    add_p(doc,
          "The project work embodied in this report has been carried out under our guidance and supervision, and to the best of our knowledge, the matter presented herein has not been submitted elsewhere for the award of any other degree or diploma.")

    add_p(doc, "", space_after=18)
    sig_tbl = doc.add_table(rows=3, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(sig_tbl, "FFFFFF")
    sigs = [
        ("__________________________\nVishal Kashyap\nRoll No. 202510116100248", "__________________________\nMr. Vijay Kumar\nAssistant Professor (Supervisor)"),
        ("__________________________\nVishakha\nRoll No. 202510116100247", "__________________________\nDr. Sachin Malhotra\nDean (MCA)"),
        ("__________________________\nVaishali Bhardwaj\nRoll No. 202510116100239", "Date: December 2026\nPlace: Ghaziabad"),
    ]
    for ri, (l, r_txt) in enumerate(sigs):
        for ci, txt in enumerate([l, r_txt]):
            cell = sig_tbl.rows[ri].cells[ci]
            cell.width = Inches(3.2)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(8)
            rn = p.add_run(txt)
            rn.font.name = "Times New Roman"
            rn.font.size = Pt(10.5)
            rn.font.color.rgb = SLATE

    # ABSTRACT (iii)
    add_front_heading(doc, "Abstract")
    add_p(doc,
          "Recruitment screening and technical interview preparation remain significant bottlenecks for university graduates and early-career software engineers. Candidates frequently submit generic resumes that fail to align with target job descriptions, lack visibility into their specific competency gaps, and prepare for interviews using uncurated question banks. ResumeIQ (implemented in the Resume-analyser repository) addresses these challenges by combining a modern React 19 single-page web application with a structured REST API backend and Google Gemini generative AI models.")
    add_p(doc,
          "The platform enables authenticated candidates to upload a PDF resume alongside a target job description and a brief self-description. The system extracts candidate profile context, evaluates resume-to-job alignment as an actionable match score (0–100%), categorizes missing competencies by severity (low, medium, high), and synthesizes role-tailored technical and behavioral interview questions complete with interviewer intent and recommended answer strategies. Furthermore, the system generates a structured day-wise preparation roadmap containing daily focus areas and concrete learning tasks.")
    add_p(doc,
          "This report presents the complete engineering analysis, architectural design, and implementation of the Resume-analyser / ResumeIQ codebase. It documents the implemented React 19 + Vite 7 + Tailwind CSS v4 frontend, the ongoing architectural migration from a legacy Node.js/SQLite service to an asynchronous Python FastAPI + Motor (MongoDB) + Google GenAI (gemini-2.5-flash) backend specified in ARCHITECTURE.md, database indexing, API contracts, live browser verification, and future enhancements.")

    # ACKNOWLEDGEMENTS (iv)
    add_front_heading(doc, "Acknowledgements")
    add_p(doc,
          "We express our deep sense of gratitude to our project supervisor, Mr. Vijay Kumar, Assistant Professor, Department of Computer Applications, KIET Group of Institutions, Ghaziabad, for his invaluable guidance, constructive feedback, and continuous encouragement throughout the conceptualization and development of this Major Project-1 (CA301P).")
    add_p(doc,
          "We are sincerely thankful to Dr. Sachin Malhotra, Dean (MCA), KIET Group of Institutions, for providing an enriching academic environment, institutional support, and the computational infrastructure required to execute this project.")
    add_p(doc,
          "We also acknowledge the open-source communities behind React, Vite, Tailwind CSS, FastAPI, Motor, MongoDB, PyMuPDF, ReportLab, and the Google Gemini API (google-genai), whose documentation and tooling made this system possible. Finally, we extend our heartfelt thanks to our parents, family members, and MCA classmates for their unwavering moral support.")

    # TABLE OF CONTENTS (v)
    add_front_heading(doc, "Table of Contents")
    toc_rows = [
        ("Certificate", "ii"),
        ("Abstract", "iii"),
        ("Acknowledgements", "iv"),
        ("Table of Contents", "v"),
        ("List of Abbreviations", "vi"),
        ("List of Tables", "vii"),
        ("List of Figures", "viii"),
        ("CHAPTER 1: INTRODUCTION", "1"),
        ("CHAPTER 2: INTRODUCTION TO EXISTING SYSTEM", "6"),
        ("CHAPTER 3: PROPOSED SYSTEM", "9"),
        ("CHAPTER 4: SYSTEM ARCHITECTURE", "14"),
        ("CHAPTER 5: TECHNOLOGY STACK", "18"),
        ("CHAPTER 6: SYSTEM DESIGN", "22"),
        ("CHAPTER 7: IMPLEMENTATION", "30"),
        ("CHAPTER 8: APPLICATION DEMONSTRATION / SCREENSHOTS", "40"),
        ("CHAPTER 9: TESTING", "46"),
        ("CHAPTER 10: RESULTS AND ANALYSIS", "50"),
        ("CHAPTER 11: CONCLUSION", "52"),
        ("CHAPTER 12: FUTURE SCOPE", "53"),
        ("CHAPTER 13: REFERENCES", "54"),
        ("APPENDIX A: COMPLETE DIRECTORY TREE", "56"),
        ("APPENDIX B: ENVIRONMENT & SETUP GUIDE", "58"),
    ]
    add_table(doc, "Contents Overview", ["Section / Chapter", "Ref."], toc_rows, [5.4, 0.9])

    # LIST OF ABBREVIATIONS (vi)
    add_front_heading(doc, "List of Abbreviations")
    abbr_rows = [
        ("AI", "Artificial Intelligence"),
        ("API", "Application Programming Interface"),
        ("ASGI", "Asynchronous Server Gateway Interface"),
        ("ATS", "Applicant Tracking System"),
        ("CORS", "Cross-Origin Resource Sharing"),
        ("CRUD", "Create, Read, Update, Delete"),
        ("CSS", "Cascading Style Sheets"),
        ("DFD", "Data Flow Diagram"),
        ("DOCX", "Office Open XML Document Format"),
        ("ER", "Entity-Relationship"),
        ("HTML", "HyperText Markup Language"),
        ("HTTP", "HyperText Transfer Protocol"),
        ("JD", "Job Description"),
        ("JSON", "JavaScript Object Notation"),
        ("JWT", "JSON Web Token"),
        ("LLM", "Large Language Model"),
        ("NLP", "Natural Language Processing"),
        ("PDF", "Portable Document Format"),
        ("REST", "Representational State Transfer"),
        ("SPA", "Single-Page Application"),
        ("UI / UX", "User Interface / User Experience"),
    ]
    add_table(doc, "Abbreviations Used in Report", ["Abbreviation", "Full Form"], abbr_rows, [1.8, 4.5])

    # LIST OF TABLES (vii)
    add_front_heading(doc, "List of Tables")
    lot_rows = [
        ("Table 1.1", "Hardware and Software Requirements"),
        ("Table 1.2", "Verified Package Versions from package.json and requirements.txt"),
        ("Table 2.1", "Comparison of Existing Resume Tools vs. ResumeIQ"),
        ("Table 3.1", "Key Advantages of the Proposed System"),
        ("Table 3.2", "Functional Requirements (FR-1 to FR-18)"),
        ("Table 4.1", "Functional Modules Breakdown"),
        ("Table 4.2", "Student Roles and Contribution Matrix"),
        ("Table 5.1", "Programming Languages Used"),
        ("Table 5.2", "Frameworks, Libraries, and Drivers"),
        ("Table 6.1", "System Actors and Responsibilities"),
        ("Table 7.1", "Frontend Views and Routing Mapping"),
        ("Table 7.2", "Backend Modules and Target Components"),
        ("Table 7.3", "MongoDB Collections and Index Definitions"),
        ("Table 7.4", "API Endpoint Inventory"),
        ("Table 7.5", "Environment Configuration Variables"),
        ("Table 7.6", "Repository Directory Structure"),
        ("Table 9.1", "Authentication, Routing & Upload Test Cases (TC-01 to TC-14)"),
        ("Table 9.2", "Report Views, Backend Config & Build Test Cases (TC-15 to TC-28)"),
        ("Table 9.3", "Test Environment & Observed Defect Record"),
    ]
    add_table(doc, "Index of Tables", ["Table No.", "Title"], lot_rows, [1.4, 4.9])

    # LIST OF FIGURES (viii)
    add_front_heading(doc, "List of Figures")
    lof_rows = [
        ("Fig. 3.1", "Proposed End-to-End Processing Pipeline"),
        ("Fig. 4.1", "3-Tier System & Website Architecture"),
        ("Fig. 6.1", "Use Case Diagram – ResumeIQ / Resume Analyser"),
        ("Fig. 6.2", "Data Flow Diagram (DFD) – Level 0 Context Diagram"),
        ("Fig. 6.3", "Data Flow Diagram (DFD) – Level 1 Operational Pipeline"),
        ("Fig. 6.4", "Entity-Relationship (ER) & MongoDB Schema"),
        ("Fig. 6.5", "Sequence Diagram – Auth & Resume Upload/Analysis Pipeline"),
        ("Fig. 6.6", "Sequence Diagram – Interview Questions & Roadmap Retrieval"),
        ("Fig. 6.7", "Activity Diagram – Complete User & AI Workflow"),
        ("Fig. 8.1", "Login Page (Frontend/routes/auth/pages/Login.jsx)"),
        ("Fig. 8.2", "Registration Page (Frontend/routes/auth/pages/Register.jsx)"),
        ("Fig. 8.3", "Homepage Landing View (Frontend/routes/auth/pages/Homepage.jsx)"),
        ("Fig. 8.4", "Candidate Report Dashboard (Frontend/routes/interview/pages/Dashboard.jsx)"),
        ("Fig. 8.5", "Resume Upload & JD Input Form (Resumeupload.jsx)"),
        ("Fig. 8.6", "Interview Workspace – Technical Questions & Match Score"),
        ("Fig. 8.7", "Interview Workspace – Behavioral Questions Accordion"),
        ("Fig. 8.8", "Interview Workspace – Day-Wise Preparation Roadmap"),
    ]
    add_table(doc, "Index of Figures", ["Figure No.", "Title"], lof_rows, [1.4, 4.9])


def build_chapters(doc):
    # Section 3: Main Chapters with Arabic numerals starting at 1
    sec3 = doc.add_section()
    sec3.top_margin = Inches(1.0)
    sec3.bottom_margin = Inches(1.0)
    sec3.left_margin = Inches(1.0)
    sec3.right_margin = Inches(1.0)
    sec3.footer.is_linked_to_previous = False
    sec3.header.is_linked_to_previous = False
    configure_section_pg_num(sec3, fmt="decimal", start=1)

    fp = sec3.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr2 = fp.add_run()
    fr2.font.name = "Times New Roman"
    fr2.font.size = Pt(10)
    fr2.font.color.rgb = NAVY
    add_page_number_field(fr2, "decimal")

    # ---------------- CHAPTER 1 ----------------
    add_chapter_title(doc, 1, "Introduction")
    add_h2(doc, "1.1", "Background")
    add_p(doc,
          "In the contemporary software engineering job market, technical hiring pipelines rely heavily on automated Applicant Tracking Systems (ATS) followed by multi-round technical and behavioral interviews. Fresh graduates and Master of Computer Applications (MCA) candidates often possess relevant academic projects and programming skills but fail to clear initial screening or interview rounds because their resumes are poorly aligned with specific job descriptions (JDs) and their interview preparation lacks structure.")
    add_p(doc,
          "Recent advancements in Large Language Models (LLMs), such as Google's Gemini family (accessed via the google-genai SDK), enable contextual reasoning over unstructured resume text and job requirements. However, raw LLM chat interfaces do not provide persistent report tracking, structured rubric outputs, versioned resume history, or a dedicated preparation workspace. The Resume-analyser (ResumeIQ) project bridges this gap by delivering a full-stack web platform tailored to personalized interview strategy generation.")

    add_h2(doc, "1.2", "Problem Statement")
    add_p(doc,
          "Candidates preparing for software engineering and IT roles face four interrelated challenges:")
    add_bullet(doc, "Opaque Resume-JD Alignment:", "Job seekers lack an objective, instant indicator of how strongly their resume matches a target job description before applying.")
    add_bullet(doc, "Unstructured Skill Gap Identification:", "Without role-specific gap analysis, candidates cannot distinguish critical missing competencies (high severity) from minor nice-to-have skills (low severity).")
    add_bullet(doc, "Generic Interview Preparation:", "Static question banks do not adapt to a candidate's self-description, resume background, or target role, nor do they explain the interviewer's underlying intention.")
    add_bullet(doc, "Lack of Execution Roadmaps:", "Feedback without a time-bound, day-wise study plan rarely translates into measurable interview readiness.")

    add_h2(doc, "1.3", "Aims and Objectives")
    add_p(doc,
          "The primary aim of Major Project-1 (CA301P) is to design, analyze, and engineer an AI-powered Resume Analysis and Interview Preparation platform (ResumeIQ). The specific technical objectives are:")
    add_bullet(doc, "Obj 1:", "Build a responsive, animated React 19 + Tailwind CSS v4 Single-Page Application (Frontend/) supporting authentication, PDF resume upload, report dashboards, and nested interview preparation views.")
    add_bullet(doc, "Obj 2:", "Design an asynchronous Python FastAPI + Motor (MongoDB) backend architecture (Backend/ & ARCHITECTURE.md) capable of parsing PDF/DOCX resumes and persisting structured career intelligence documents.")
    add_bullet(doc, "Obj 3:", "Integrate Google Gemini (gemini-2.5-flash via google-genai) using structured JSON schemas to produce match scores, severity-ranked skill gaps, technical/behavioral Q&A with interviewer intentions, and day-wise preparation roadmaps.")
    add_bullet(doc, "Obj 4:", "Establish transparent software engineering documentation, UML/DFD/ER models, and automated browser verification.")

    add_h2(doc, "1.4", "Expected Outcomes")
    add_p(doc,
          "Upon completion, the platform delivers: (1) an authenticated user dashboard displaying historical resume analysis reports and match scores; (2) an intuitive resume upload and JD submission workflow; (3) an interactive 3-column interview workspace presenting match score gauges, color-coded skill gap badges, expandable technical/behavioral Q&A accordions, and a day-wise preparation roadmap; and (4) a documented MongoDB schema supporting Career Twins, versioned resumes, and PDF exports.")

    add_h2(doc, "1.5", "Scope of the Project")
    add_p(doc,
          "The project scope encompasses client-side UI/UX implementation in React 19, RESTful API contract definition (/api/auth/* and /api/interview/*), MongoDB database configuration and indexing (Backend/app/database.py), and target system architecture (ARCHITECTURE.md). It is important to note transparently that the repository is currently mid-migration: the React frontend is complete and runnable, while the legacy Node.js backend has been removed in favor of a newly initialized FastAPI + MongoDB scaffold whose route handlers are scheduled for completion in the next phase.")

    add_h2(doc, "1.6", "Hardware and Software Requirements")
    add_table(doc, "Table 1.1: Hardware and Software Requirements",
              ["Category", "Component", "Minimum Specification / Version"],
              [
                  ("Hardware", "Processor", "Apple Silicon (M-series) or Intel Core i5 / AMD Ryzen 5 (64-bit)"),
                  ("Hardware", "Memory (RAM)", "8 GB RAM (16 GB recommended for concurrent Vite + MongoDB + IDE)"),
                  ("Hardware", "Storage", "2 GB free disk space for node_modules, Python .venv, and database"),
                  ("Software", "Operating System", "macOS / Linux / Windows 10+"),
                  ("Software", "Node.js & npm", "Node.js v20+ with npm for Frontend Vite build & dev server"),
                  ("Software", "Python Runtime", "Python 3.12+ (verified on Python 3.14.6 in this workspace)"),
                  ("Software", "Database", "MongoDB 6.0+ (local mongod or MongoDB Atlas)"),
                  ("Software", "Browser", "Chromium / Chrome / Edge / Safari (ES2022+ support)"),
              ], [1.3, 1.8, 3.2])

    add_table(doc, "Table 1.2: Verified Package Versions from Frontend/package.json and Backend/requirements.txt",
              ["Layer", "Package Name", "Declared Version", "Role in Repository"],
              [
                  ("Frontend", "react / react-dom", "^19.2.0", "Core UI component library & DOM renderer"),
                  ("Frontend", "react-router-dom", "^7.15.1", "Client-side routing & nested Outlet views"),
                  ("Frontend", "axios", "^1.16.1", "HTTP client with cookie credentials support"),
                  ("Frontend", "framer-motion", "^12.38.0", "Declarative UI animations & transitions"),
                  ("Frontend", "tailwindcss / @tailwindcss/vite", "^4.3.0", "Utility-first styling framework (v4)"),
                  ("Frontend", "lucide-react", "^1.16.0", "Vector icon components"),
                  ("Frontend", "ldrs", "^1.1.9", "LineSpinner loading indicator"),
                  ("Frontend", "vite / @vitejs/plugin-react", "^7.2.4 / ^5.1.1", "Dev server & production bundler"),
                  ("Backend", "fastapi", ">=0.115.0", "Async Python REST API framework"),
                  ("Backend", "uvicorn[standard]", ">=0.32.0", "ASGI server for FastAPI"),
                  ("Backend", "motor", ">=3.6.0", "Async MongoDB driver"),
                  ("Backend", "pymupdf / python-docx", ">=1.25.0 / >=1.1.2", "PDF and DOCX text extraction"),
                  ("Backend", "google-genai", ">=1.0.0", "Google Gemini API SDK"),
                  ("Backend", "PyJWT / bcrypt", ">=2.9.0 / >=4.2.0", "JWT authentication & password hashing"),
                  ("Backend", "pydantic-settings", ">=2.6.0", "Typed .env configuration management"),
                  ("Backend", "reportlab", ">=4.2.0", "PDF career intelligence report generator"),
              ], [1.1, 1.8, 1.3, 2.1])

    # ---------------- CHAPTER 2 ----------------
    add_chapter_title(doc, 2, "Introduction to Existing System")
    add_h2(doc, "2.1", "Overview of Existing Systems")
    add_p(doc,
          "Several commercial and open-source platforms address isolated parts of the job-hunting workflow. Traditional ATS checkers (such as Jobscan or ResumeWorded) focus primarily on static keyword frequency matching between a resume and a job description. Conversely, interview preparation portals (such as LeetCode, GeeksforGeeks, or InterviewBit) provide large, static question banks without personalizing questions to the candidate's actual resume projects or self-described experience. General-purpose AI chatbots (such as ChatGPT or Gemini web interfaces) can answer ad-hoc prompts, but they lack persistent report storage, structured severity tagging, and unified dashboards.")

    add_h2(doc, "2.2", "Limitations of Existing Systems")
    add_bullet(doc, "Fragmented Workflow:", "Candidates must switch between separate tools for resume scoring, skill-gap analysis, technical Q&A, behavioral prep, and study planning.")
    add_bullet(doc, "Lack of Interviewer Intent:", "Existing question banks provide answers without explaining why an interviewer asks a specific question or what signal they are evaluating.")
    add_bullet(doc, "No Day-Wise Execution Plan:", "Static feedback scores do not guide candidates on what to study on Day 1 versus Day 5.")
    add_bullet(doc, "Black-Box Scoring:", "Many ATS tools output an opaque percentage without explaining matched vs. missing keywords or structural rationale.")

    add_table(doc, "Table 2.1: Comparison of Existing Resume Tools vs. ResumeIQ",
              ["Capability", "Traditional ATS Checkers", "Generic LLM Chatbots", "ResumeIQ (Proposed)"],
              [
                  ("Resume + JD Match Score", "Keyword frequency only", "Unstructured text", "Structured 0–100% score + rubric"),
                  ("Skill Gap Severity", "Missing word list", "Ad-hoc prose", "Categorized (low / medium / high)"),
                  ("Tailored Tech & HR Q&A", "Not supported", "Requires manual prompting", "Auto-generated with intent & answer"),
                  ("Day-Wise Prep Roadmap", "Not supported", "Unstructured text", "Structured Day-by-Day focus & tasks"),
                  ("Persistent Report History", "Paid tiers only", "Chat history only", "Authenticated MongoDB dashboard"),
              ], [1.6, 1.5, 1.5, 1.7])

    add_h2(doc, "2.3", "Motivation")
    add_p(doc,
          "The motivation behind ResumeIQ is to unify resume evaluation, skill-gap diagnostics, personalized interview simulation, and structured preparation planning into a single, cohesive full-stack application. By leveraging asynchronous Python services (FastAPI + Motor) and structured Gemini AI outputs, the system transforms a single PDF upload into an actionable, multi-view interview strategy.")

    # ---------------- CHAPTER 3 ----------------
    add_chapter_title(doc, 3, "Proposed System")
    add_h2(doc, "3.1", "Proposed Solution")
    add_p(doc,
          "ResumeIQ is designed as an end-to-end AI Career Intelligence and Interview Preparation platform. A candidate logs into the React 19 SPA, uploads their PDF resume alongside a target job description and self-description, and receives a comprehensive, persisted interview strategy report. The report is rendered across a dedicated 3-column workspace featuring a match score gauge, color-coded skill gap badges, expandable technical and behavioral Q&A cards, and a day-wise preparation roadmap.")

    add_p(doc,
          "Figure 3.1 illustrates the complete end-to-end processing pipeline transforming raw candidate artifacts (PDF resume, job description, and self-description) into structured interview preparation outputs stored in MongoDB and rendered inside the React workspace.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_3_1_pipeline.png"),
               "Fig. 3.1: Proposed End-to-End Processing Pipeline (ResumeIQ)", width_in=6.15)
    add_p(doc,
          "As depicted in Fig. 3.1, each stage isolates a distinct responsibility: client-side FormData capture prevents premature payload mutation, server-side document parsers normalize PDF/DOCX text before prompting, structured JSON schema enforcement keeps Gemini responses deterministic, and persistent MongoDB storage enables repeatable access through the dashboard without redundant LLM calls.")

    add_h2(doc, "3.2", "Key Features of the Proposed System")
    add_bullet(doc, "Secure Authentication & Route Guards:", "Cookie/JWT-based registration, login, session verification (/api/auth/getme), and ProtectedRoute guards in React.")
    add_bullet(doc, "Multi-Part Resume & JD Ingestion:", "Unified upload form (Resumeupload.jsx) accepting PDF resumes, target job descriptions, and candidate self-descriptions.")
    add_bullet(doc, "Visual Match Score & Skill Gap Diagnostics:", "Dynamic ScoreCircle (red <40%, yellow 40–74%, green >=75%) and severity-coded skill badges.")
    add_bullet(doc, "Intent-Aware Interview Q&A:", "Separate Technical and Behavioral question views displaying the question, interviewer intention, and recommended answer approach.")
    add_bullet(doc, "Day-Wise Preparation Roadmap:", "Structured daily focus areas and actionable task lists (Roadmap.jsx).")

    add_table(doc, "Table 3.1: Key Advantages of the Proposed System",
              ["Dimension", "Advantage Delivered by ResumeIQ"],
              [
                  ("Personalization", "Questions and roadmaps are synthesized from both the candidate's resume and the target JD."),
                  ("Explainability", "Every question includes interviewer intention; target architecture adds deterministic rubric formulas."),
                  ("Persistence", "Reports are stored per user in MongoDB and accessible anytime from Dashboard.jsx."),
                  ("Performance", "FastAPI + Motor async I/O prevents blocking during concurrent database and Gemini API calls."),
                  ("Extensibility", "Modular schema supports Career Twins, versioned resumes, and ReportLab PDF exports."),
              ], [1.6, 4.7])

    add_h2(doc, "3.3", "Feasibility Study")
    add_p(doc,
          "Economic Feasibility: The system relies exclusively on open-source frameworks (React, Vite, Tailwind CSS, FastAPI, Motor, MongoDB Community, PyMuPDF, ReportLab) and Google Gemini's pay-as-you-go/free-tier developer API, resulting in minimal infrastructure cost for academic and prototype deployment.")
    add_p(doc,
          "Operational Feasibility: The browser-based SPA requires zero client installation, uses intuitive glassmorphic UI patterns, and guides users linearly from login to dashboard, resume upload, and nested report tabs.")

    add_h2(doc, "3.4", "Functional Requirements")
    fr_rows = [
        ("FR-1", "User Registration", "Allow new users to register with username, email, and password (/register)."),
        ("FR-2", "User Login", "Authenticate users via email/username identifier and password (/login)."),
        ("FR-3", "Session Retrieval", "Verify active user session via GET /api/auth/getme."),
        ("FR-4", "User Logout", "Clear session credentials and redirect to /login."),
        ("FR-5", "Protected Routing", "Redirect unauthenticated users from / and /dashboard to /login."),
        ("FR-6", "PDF Resume Upload", "Accept .pdf file uploads via multipart/form-data."),
        ("FR-7", "JD & Self-Desc Input", "Capture target job description and candidate self-description text."),
        ("FR-8", "Document Text Extraction", "Extract raw text from PDF (PyMuPDF) and DOCX (python-docx) files."),
        ("FR-9", "AI Strategy Generation", "Invoke Gemini (gemini-2.5-flash) to generate structured JSON report."),
        ("FR-10", "Match Score Calculation", "Compute and display 0–100% match score with color thresholds."),
        ("FR-11", "Skill Gap Classification", "Identify missing skills tagged with low, medium, or high severity."),
        ("FR-12", "Technical Q&A Display", "Render expandable technical questions with intention and answer."),
        ("FR-13", "Behavioral Q&A Display", "Render expandable behavioral questions with intention and answer."),
        ("FR-14", "Preparation Roadmap", "Render day-wise focus areas and task checklists."),
        ("FR-15", "Report Dashboard", "List all historical reports for the logged-in user."),
        ("FR-16", "Report Deep-Linking", "Fetch and display any report by ID (/interview/:id/*)."),
        ("FR-17", "Database Indexing", "Maintain unique and compound MongoDB indexes on startup."),
        ("FR-18", "PDF Report Export (Target)", "Generate downloadable Career Intelligence PDF via ReportLab."),
    ]
    add_table(doc, "Table 3.2: Functional Requirements (FR-1 to FR-18)", ["ID", "Requirement", "Description"], fr_rows, [0.8, 1.8, 3.7])

    add_h2(doc, "3.5", "Non-Functional Requirements")
    add_bullet(doc, "Security:", "Passwords must be hashed with bcrypt; JWTs signed with HS256; CORS restricted via CORS_ORIGINS.")
    add_bullet(doc, "Scalability & Concurrency:", "Async ASGI server (Uvicorn) paired with Motor async MongoDB driver.")
    add_bullet(doc, "Usability:", "Responsive layout (1440px desktop to mobile grid) with loading spinners (LineSpinner) during async operations.")
    add_bullet(doc, "Maintainability:", "Separation of concerns across Frontend routes/services and Backend config/database/routers.")

    # ---------------- CHAPTER 4 ----------------
    add_chapter_title(doc, 4, "System Architecture")
    add_h2(doc, "4.1", "Overall 3-Tier Design")
    add_p(doc,
          "ResumeIQ follows a decoupled 3-tier client-server architecture. The Presentation Tier (Frontend/) is a React 19 SPA served by Vite. The Application & AI Tier (Backend/) is a Python FastAPI service running on Uvicorn that orchestrates document parsing, authentication, and Google Gemini inference. The Data & External Services Tier comprises MongoDB (resumeiq database via Motor) and the external Google Gemini API.")

    add_p(doc,
          "Figure 4.1 illustrates the three-tier architecture separating presentation, application orchestration, and data/external services so each layer can evolve independently.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_4_1_architecture.png"),
               "Fig. 4.1: 3-Tier System & Website Architecture", width_in=6.15)
    add_p(doc,
          "This separation ensures that the React SPA communicates exclusively through versioned REST endpoints (/api/*), allowing the backend to migrate cleanly from the legacy Node.js/SQLite server to the asynchronous FastAPI + Motor (MongoDB) stack while preserving clear data boundaries and external API encapsulation.")

    add_h2(doc, "4.2", "Functional Modules Description")
    add_h3(doc, "4.2.1", "Authentication Context & Route Protection")
    add_p(doc,
          "Authentication state in the frontend is centralized inside Frontend/services/auth.context.jsx via AuthContext and AuthProvider. The provider exposes user (defaulting to null) and loading (defaulting to false) along with their setters (setUser, setloading) so child components can read or update session state without prop drilling. Frontend/routes/auth/components/Protected.jsx consumes AuthContext and acts as a declarative route guard around / and /dashboard, redirecting unauthenticated visitors to /login via React Router's <Navigate to=\"/login\" />.")
    add_h3(doc, "4.2.2", "Login & Registration Views")
    add_p(doc,
          "Frontend/routes/auth/pages/Login.jsx and Frontend/routes/auth/pages/Register.jsx render centered glassmorphic cards (.auth) styled with Tailwind CSS v4 and Framer Motion hover glow transitions. Login.jsx posts { identifier, password } to /api/auth/login and follows up with GET /api/auth/getme to populate AuthContext. Register.jsx posts { username, email, password } to /api/auth/register, retrieves the newly created user profile from /api/auth/getme, sets context state, and navigates to the Homepage (/).")
    add_h3(doc, "4.2.3", "Dashboard & Resume Upload Module")
    add_p(doc,
          "Frontend/routes/interview/pages/Dashboard.jsx fetches historical reports from GET /api/interview/reports on mount and displays them inside a responsive CSS grid (1 to 3 columns depending on viewport width). Each card highlights the target job description, candidate self-description, and a color-coded matchScore (>=75% green, >=40% yellow, <40% red). It also exposes a Logout control calling GET /api/auth/logout. Frontend/routes/interview/pages/Resumeupload.jsx captures jobdescription, resume (.pdf), and selfdescription via a FormData submission to POST /api/interview/ while rendering a LineSpinner indicator.")
    add_h3(doc, "4.2.4", "Interview Context & Workspace Shell")
    add_p(doc,
          "Frontend/routes/interview/pages/Interviewcontext.jsx wraps the nested /interview/:id route tree, reading the dynamic :id parameter with useParams() and executing GET /api/interview/report/:id once per report selection. By holding report and loading state at the layout level, switching between Technical Questions, Behavioral Questions, and the Roadmap incurs zero redundant network requests. Interview.jsx organizes the viewport into a 3-column shell: 15% left navigation sidebar, 60% center <Outlet /> panel, and 25% right sidebar displaying ScoreCircle and severity-badged skill gaps.")
    add_h3(doc, "4.2.5", "Technical Questions, Behavioral Questions & Roadmap Views")
    add_p(doc,
          "TechnicalQuestions.jsx and Behavioralquestions.jsx leverage native HTML5 <details> and <summary> elements styled with the .glass class to provide accessible, zero-dependency expandable accordions displaying each question alongside its interviewer intention and recommended answer strategy. Roadmap.jsx iterates over report.preparationplan, displaying each day's focus theme and a bulleted checklist of concrete tasks (task.task) to guide structured preparation.")
    add_h3(doc, "4.2.6", "FastAPI Configuration & Motor MongoDB Layer")
    add_p(doc,
          "On the server side, Backend/app/config.py uses Pydantic v2 BaseSettings (pydantic-settings >= 2.6.0) to load typed environment configuration from .env, cached as a singleton via @lru_cache on get_settings(). Backend/app/database.py manages the AsyncIOMotorClient lifecycle through connect_db(), close_db(), and get_db(), automatically executing ensure_indexes(_db) on startup to enforce unique constraints on users.email and career_twins.user_id and descending compound indexes on all user-scoped report collections.")
    add_h3(doc, "4.2.7", "Target AI, NLP & PDF Reporting Services (ARCHITECTURE.md)")
    add_p(doc,
          "The target architecture documented in ARCHITECTURE.md extends the backend with four modular services: a document parser (PyMuPDF + python-docx), a deterministic NLP & TF-IDF rubric scoring engine with explainable sub-score formulas, a Google Gemini (google-genai) synthesis engine for Career Twins, grounded bullet rewriting, and 30/60/90-day roadmaps, and a ReportLab generator for downloadable executive Career Intelligence PDF reports.")

    add_table(doc, "Table 4.1: Functional Modules Breakdown",
              ["Module", "Location / Files", "Responsibilities"],
              [
                  ("Auth & Context", "Frontend/services/auth.context.jsx, Login.jsx, Register.jsx, Protected.jsx", "Manages user state, login/register API calls, and route protection."),
                  ("Dashboard & Upload", "Frontend/routes/interview/pages/Dashboard.jsx, Resumeupload.jsx", "Lists historical reports, handles logout, and submits PDF + JD FormData."),
                  ("Interview Workspace", "Interviewcontext.jsx, Interview.jsx, TechnicalQuestions.jsx, Behavioralquestions.jsx, Roadmap.jsx", "Fetches report by ID and renders Match Score, Skill Gaps, Q&A, and Roadmap."),
                  ("Backend Config & DB", "Backend/app/config.py, Backend/app/database.py", "Loads typed .env settings and initializes Motor MongoDB client & indexes."),
                  ("Target AI & PDF Engine", "ARCHITECTURE.md (FastAPI Target)", "PyMuPDF/DOCX parsing, deterministic rubric scoring, Gemini synthesis, ReportLab PDF."),
              ], [1.4, 2.5, 2.4])

    add_h2(doc, "4.3", "Team Roles and Contribution Matrix")
    add_table(doc, "Table 4.2: Group of Three Student Roles & Contribution Matrix",
              ["Student Name", "University Roll No.", "Primary Responsibilities"],
              [
                  ("Vishal Kashyap", "202510116100248", "System Architecture, Backend FastAPI/MongoDB Scaffold (config.py, database.py), Gemini AI Integration Design, End-to-End Verification."),
                  ("Vishakha", "202510116100247", "Frontend React 19 UI/UX, Auth Pages (Login, Register, ProtectedRoute), Tailwind CSS v4 Glassmorphic Styling & Framer Motion."),
                  ("Vaishali Bhardwaj", "202510116100239", "Interview Workspace Components (Dashboard, Resumeupload, TechnicalQuestions, Behavioralquestions, Roadmap), Testing & Documentation."),
              ], [1.5, 1.6, 3.2])

    # ---------------- CHAPTER 5 ----------------
    add_chapter_title(doc, 5, "Technology Stack")
    add_h2(doc, "5.1", "Programming Languages")
    add_table(doc, "Table 5.1: Programming Languages Used",
              ["Language", "Usage in Repository"],
              [
                  ("JavaScript (ES2022+ / JSX)", "Frontend React 19 components, Context providers, Axios API calls, Vite & ESLint configs."),
                  ("Python 3.14+", "Backend FastAPI configuration (config.py), async MongoDB initialization (database.py), and report tooling."),
                  ("CSS3 (Tailwind CSS v4)", "Utility classes and custom glassmorphism styles in Frontend/src/index.css."),
                  ("HTML5", "SPA entry point (Frontend/index.html) and semantic <details>/<summary> accordions."),
                  ("JSON / Markdown", "Package manifests (package.json), API payloads, and architecture docs (ARCHITECTURE.md)."),
              ], [1.9, 4.4])

    add_h2(doc, "5.2", "Frameworks, Libraries, and Drivers")
    add_table(doc, "Table 5.2: Frameworks, Libraries, and Drivers",
              ["Technology", "Version", "Category", "Key Capability"],
              [
                  ("React", "^19.2.0", "Frontend UI", "Component tree, Hooks (useState, useEffect, useContext)"),
                  ("Vite", "^7.2.4 (7.3.3)", "Build Tool", "Fast HMR dev server and Rollup production bundling"),
                  ("React Router DOM", "^7.15.1", "Routing", "Declarative routes, useParams, useNavigate, Outlet"),
                  ("Tailwind CSS", "^4.3.0", "Styling", "Zero-runtime utility styling via @tailwindcss/vite"),
                  ("Framer Motion", "^12.38.0", "Animation", "Fade-in transitions and hover glow micro-interactions"),
                  ("Axios", "^1.16.1", "HTTP Client", "Promise-based REST calls with withCredentials: true"),
                  ("FastAPI", ">=0.115.0", "Backend API", "Async Python web framework with OpenAPI schema"),
                  ("Motor", ">=3.6.0", "DB Driver", "Non-blocking async MongoDB operations"),
                  ("Google GenAI", ">=1.0.0", "AI SDK", "Structured JSON generation via Gemini 2.5 Flash"),
                  ("PyMuPDF / python-docx", ">=1.25.0 / >=1.1.2", "Doc Parsing", "Text extraction from PDF and DOCX resumes"),
                  ("ReportLab", ">=4.2.0", "PDF Export", "Programmatic PDF report generation"),
              ], [1.5, 1.1, 1.1, 2.6])

    add_h2(doc, "5.3", "Database and Development Tools")
    add_p(doc,
          "MongoDB serves as the primary document-oriented database (resumeiq), chosen for its native alignment with nested JSON structures such as rubric breakdowns, question-answer arrays, and 30/60/90-day career roadmaps. Development and quality tooling includes ESLint 9.39.1 for frontend static analysis, pytest >=8.0.0 and httpx >=0.27.0 for backend testing, and Git for version control.")

    # ---------------- CHAPTER 6 ----------------
    add_chapter_title(doc, 6, "System Design")
    add_h2(doc, "6.1", "Use Case Diagram and Actors")
    add_p(doc,
          "The Use Case Diagram (Fig. 6.1) models the interactions between the primary human actor (Candidate / Student) and external system actors (Google Gemini AI Service and MongoDB Database) across seven core use cases.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_1_use_case.png"),
               "Fig. 6.1: Use Case Diagram – ResumeIQ / Resume Analyser", width_in=6.1)
    add_p(doc,
          "Fig. 6.1 establishes the functional boundary of the platform: candidates initiate all interactive flows (UC1–UC7), while the Gemini AI service handles generative inference for strategy creation (UC3) and MongoDB manages persistence for both report generation (UC3) and historical dashboard retrieval (UC7).")

    add_table(doc, "Table 6.1: System Actors and Responsibilities",
              ["Actor", "Type", "Responsibilities"],
              [
                  ("Candidate / Student", "Primary Human", "Registers, logs in, uploads PDF resume & JD, reviews match score, skill gaps, Q&A, and roadmap."),
                  ("Google Gemini AI Service", "External System", "Receives structured prompt + resume/JD context; returns JSON interview report."),
                  ("MongoDB Database", "Data Store", "Persists user accounts, resumes, readiness reports, interview sessions, and roadmaps."),
              ], [1.8, 1.3, 3.2])

    add_h2(doc, "6.2", "Data Flow Diagrams (DFD Level 0 & Level 1)")
    add_p(doc,
          "The Level 0 Context Diagram (Fig. 6.2) abstracts the entire platform as process 0.0 interacting with the Candidate and Google Gemini API, highlighting primary inputs (credentials, PDF resume, JD) and outputs (match score, Q&A, roadmap).")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_2_dfd_level0.png"),
               "Fig. 6.2: Data Flow Diagram (DFD) – Level 0 Context Diagram", width_in=6.1)
    add_p(doc,
          "Building upon the context view, the Level 1 DFD (Fig. 6.3) decomposes the system into four operational processes—1.0 Auth & Session Management, 2.0 Resume & JD Ingestion, 3.0 AI Strategy Generation, and 4.0 Report & Dashboard Retrieval—linked directly to MongoDB data stores D1, D2, and D3.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_3_dfd_level1.png"),
               "Fig. 6.3: Data Flow Diagram (DFD) – Level 1 Operational Pipeline", width_in=6.15)
    add_p(doc,
          "Separating ingestion (Process 2.0) from AI generation (Process 3.0) isolates document-parsing errors from external API timeouts, while storing generated outputs in D2 and D3 allows Process 4.0 to serve repeated report views instantaneously without re-invoking the LLM.")

    add_h2(doc, "6.3", "Entity-Relationship (ER) & Database Schema Design")
    add_p(doc,
          "Fig. 6.4 illustrates the eight MongoDB collections defined in Backend/app/database.py and ARCHITECTURE.md, showing primary keys (_id), unique constraints (users.email, career_twins.user_id), and foreign-key references (user_id, resume_id).")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_4_er_schema.png"),
               "Fig. 6.4: Entity-Relationship (ER) & MongoDB Schema (Backend/app/database.py)", width_in=6.15)
    add_p(doc,
          "The document-oriented schema mirrors the hierarchical nature of career intelligence data: a single user owns a one-to-one career_twins document and one-to-many collections for versioned resumes, job readiness reports, interview sessions, project recommendations, career roadmaps, and activity logs.")

    add_h2(doc, "6.4", "Sequence Diagrams")
    add_p(doc,
          "Fig. 6.5 traces the authentication and resume upload/analysis sequence from user submission through Gemini AI inference and MongoDB persistence.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_5_seq_auth_upload.png"),
               "Fig. 6.5: Sequence Diagram – Auth & Resume Upload/Analysis Pipeline", width_in=6.15)
    add_p(doc,
          "Notice the two-step authentication handshake visible in Fig. 6.5: after POST /api/auth/login returns success with the auth cookie, the React client immediately calls GET /api/auth/getme to retrieve the authoritative user profile before populating AuthContext.")
    add_p(doc,
          "Fig. 6.6 traces dashboard loading and nested interview report retrieval via Interviewcontext.jsx once a user selects a saved report card.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_6_seq_interview_roadmap.png"),
               "Fig. 6.6: Sequence Diagram – Interview Questions & Roadmap Retrieval", width_in=6.15)
    add_p(doc,
          "By fetching the full report document once inside Interviewcontext.jsx, navigating across Technical Questions, Behavioral Questions, and the Roadmap renders instantaneously from React context memory.")

    add_h2(doc, "6.5", "Activity Diagram")
    add_p(doc,
          "Fig. 6.7 depicts the end-to-end control flow from user authentication through report generation and parallel exploration of Match Score/Skill Gaps, Technical/Behavioral Q&A, and the Day-Wise Preparation Roadmap.")
    add_figure(doc, os.path.join(DIAG_DIR, "fig_6_7_activity.png"),
               "Fig. 6.7: Activity Diagram – Complete User & AI Workflow", width_in=6.0)
    add_p(doc,
          "The fork-and-join structure at the bottom of Fig. 6.7 reflects the non-linear study experience provided by the 3-column Interview workspace: candidates can freely inspect match score diagnostics, drill Q&A accordions, and follow the day-wise roadmap in any sequence.")

    # ---------------- CHAPTER 7 ----------------
    add_chapter_title(doc, 7, "Implementation")
    add_h2(doc, "7.1", "Frontend Implementation (React 19 + Vite 7)")
    add_p(doc,
          "The frontend application is bootstrapped in Frontend/src/main.jsx, which wraps <App /> inside <AuthProvider> and <BrowserRouter>. Styling is driven by Tailwind CSS v4 (@import \"tailwindcss\"; in Frontend/src/index.css) combined with custom glassmorphic utility classes (.glass, .glass-input, .auth, .submitbutton) over a dark radial-gradient theme.")
    add_p(doc,
          "Client-side navigation is orchestrated in Frontend/src/App.jsx using React Router v7 (<Routes> and <Route>). Public authentication routes (/login, /register) sit alongside ProtectedRoute-wrapped views (/ and /dashboard) and the nested interview workspace (/interview/:id with child <Outlet /> routes for technicalQuestions, behavioralQuestions, and Roadmap). To resolve a browserslist EPERM stat error during Vite Babel transformation when traversing parent directories outside the workspace, \"browserslist\": [\"defaults\"] is pinned inside Frontend/package.json.")
    add_code_block(doc,
"""// Frontend/src/App.jsx (Route Tree)
<Routes>
  <Route path="/login" element={<Login/>}/>
  <Route path="/register" element={<Register/>} />
  <Route path="/" element={<ProtectedRoute><Homepage/></ProtectedRoute>} />
  <Route path="/resumeupload" element={<Resumeupload/>} />
  <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
  <Route path="/interview/:id" element={<Interviewcontext><Interview/></Interviewcontext>} >
    <Route path="technicalQuestions" element={<TechnicalQuestions/>} />
    <Route path="behavioralQuestions" element={<Behavioralquestions/>} />
    <Route path="Roadmap" element={<Roadmap/>} />
  </Route>
</Routes>
""")
    add_table(doc, "Table 7.1: Frontend Views and Routing Mapping (Frontend/src/App.jsx)",
              ["Route Path", "Component File", "Guard", "Core Functionality"],
              [
                  ("/login", "routes/auth/pages/Login.jsx", "Public", "Submits identifier & password to /api/auth/login; fetches /getme."),
                  ("/register", "routes/auth/pages/Register.jsx", "Public", "Registers username, email, password; hydrates AuthContext."),
                  ("/", "routes/auth/pages/Homepage.jsx", "ProtectedRoute", "Hero landing view with CTA button linking to /dashboard."),
                  ("/dashboard", "routes/interview/pages/Dashboard.jsx", "ProtectedRoute", "Fetches /api/interview/reports; renders report cards & Logout."),
                  ("/resumeupload", "routes/interview/pages/Resumeupload.jsx", "Public (in App.jsx)", "Uploads PDF + JD + selfdescription FormData to /api/interview/."),
                  ("/interview/:id", "Interviewcontext.jsx + Interview.jsx", "Public (in App.jsx)", "Fetches report/:id; 3-column shell with ScoreCircle & Skill Gaps."),
                  ("/interview/:id/technicalQuestions", "TechnicalQuestions.jsx", "Nested Outlet", "Expandable <details> cards for technical Q&A."),
                  ("/interview/:id/behavioralQuestions", "Behavioralquestions.jsx", "Nested Outlet", "Expandable <details> cards for behavioral Q&A."),
                  ("/interview/:id/Roadmap", "Roadmap.jsx", "Nested Outlet", "Day-wise focus areas and task checklists."),
              ], [1.7, 2.0, 1.0, 1.6])

    add_h2(doc, "7.2", "Backend Implementation (FastAPI + Motor Scaffold)")
    add_p(doc,
          "Following the architectural pivot documented in ARCHITECTURE.md, Backend/ is structured as a Python FastAPI application. Currently, Backend/app/config.py and Backend/app/database.py are implemented:")
    add_p(doc,
          "In Backend/app/config.py, configuration is managed via Pydantic v2 BaseSettings (pydantic-settings >= 2.6.0). The Settings class reads environment variables from .env using UTF-8 encoding with extra='ignore', exposing MONGODB_URI, MONGODB_DB, JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRE_MINUTES, GEMINI_API_KEY, GEMINI_MODEL, and CORS_ORIGINS. A @lru_cache-decorated get_settings() factory ensures singleton settings reuse across FastAPI dependencies, while the cors_origins_list property splits comma-separated origins cleanly.")
    add_code_block(doc,
"""# Backend/app/config.py (Verified Excerpt)
class Settings(BaseSettings):
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "resumeiq"
    JWT_SECRET_KEY: str = "dev-secret-key-resumeiq"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
""")
    add_p(doc,
          "In Backend/app/database.py, asynchronous MongoDB connectivity is handled via Motor's AsyncIOMotorClient with a 5,000 ms serverSelectionTimeoutMS. The connect_db() coroutine verifies connectivity via an admin ping command and invokes ensure_indexes(_db) to idempotently create unique and descending compound indexes across all eight collections. The close_db() coroutine cleanly terminates the client on application shutdown, and get_db() guards against uninitialized database access.")
    add_code_block(doc,
"""# Backend/app/database.py (Index Initialization)
async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.users.create_index("email", unique=True)
    await db.career_twins.create_index("user_id", unique=True)
    await db.resumes.create_index([("user_id", 1), ("version_number", -1)])
    await db.job_readiness_reports.create_index([("user_id", 1), ("created_at", -1)])
    await db.project_recommendations.create_index([("user_id", 1), ("created_at", -1)])
    await db.interview_sessions.create_index([("user_id", 1), ("created_at", -1)])
    await db.career_roadmaps.create_index([("user_id", 1), ("created_at", -1)])
    await db.activity_logs.create_index([("user_id", 1), ("created_at", -1)])
""")
    add_table(doc, "Table 7.2: Backend Modules and Target Components",
              ["File / Component", "Status", "Implementation Details"],
              [
                  ("Backend/app/config.py", "Implemented", "Pydantic BaseSettings loading MONGODB_URI, MONGODB_DB, JWT_*, GEMINI_*, CORS_ORIGINS."),
                  ("Backend/app/database.py", "Implemented", "AsyncIOMotorClient connect_db(), close_db(), get_db(), and ensure_indexes() for 8 collections."),
                  ("Backend/requirements.txt", "Implemented", "Declares FastAPI, Uvicorn, Motor, PyMuPDF, python-docx, google-genai, PyJWT, bcrypt, ReportLab."),
                  ("Backend/app/main.py & routers", "Pending Migration", "FastAPI app instance, CORS middleware, and /api/auth/* & /api/interview/* endpoints."),
              ], [1.8, 1.2, 3.3])

    add_h2(doc, "7.3", "Database Schemas and Indexes")
    add_table(doc, "Table 7.3: MongoDB Collections and Index Definitions (Backend/app/database.py)",
              ["Collection Name", "Indexed Fields", "Index Type / Order", "Purpose"],
              [
                  ("users", "email", "Unique (1)", "Stores registered user credentials & timestamps"),
                  ("career_twins", "user_id", "Unique (1)", "AI-synthesized candidate profile & skills"),
                  ("resumes", "user_id, version_number", "Compound (1, -1)", "Versioned PDF/DOCX resumes & ATS analysis"),
                  ("job_readiness_reports", "user_id, created_at", "Compound (1, -1)", "Readiness scores, skill gaps, radar data"),
                  ("project_recommendations", "user_id, created_at", "Compound (1, -1)", "Recommended portfolio projects for missing skills"),
                  ("interview_sessions", "user_id, created_at", "Compound (1, -1)", "Technical/HR/Scenario Q&A and feedback"),
                  ("career_roadmaps", "user_id, created_at", "Compound (1, -1)", "30/60/90-day structured preparation plans"),
                  ("activity_logs", "user_id, created_at", "Compound (1, -1)", "Audit trail of user actions"),
              ], [1.6, 1.6, 1.3, 1.8])

    add_h2(doc, "7.4", "Complete API Endpoint Inventory")
    add_table(doc, "Table 7.4: API Endpoint Inventory (Expected by Frontend at localhost:3000)",
              ["Method", "Endpoint Path", "Request Body / Params", "Response Contract"],
              [
                  ("POST", "/api/auth/register", "{ username, email, password }", "Sets auth cookie; returns registration status"),
                  ("POST", "/api/auth/login", "{ identifier, password }", "{ message: \"login successful\" } + auth cookie"),
                  ("GET", "/api/auth/getme", "Cookie (withCredentials)", "{ rows: [{ id, username, email }] }"),
                  ("GET", "/api/auth/logout", "Cookie (withCredentials)", "Clears auth cookie"),
                  ("POST", "/api/interview/", "FormData: jobdescription, resume (.pdf), selfdescription", "{ reportId }"),
                  ("GET", "/api/interview/reports", "Cookie (withCredentials)", "{ report: [{ sno, jobDesciption, selfDescription, matchScore }] }"),
                  ("GET", "/api/interview/report/:id", "Path param :id + Cookie", "{ report, skillgap, technicalquestions, behavioralquestions, preparationplan }"),
              ], [0.7, 1.8, 1.9, 1.9])

    add_h2(doc, "7.5", "Configuration & Environment Variables")
    add_table(doc, "Table 7.5: Environment Configuration Variables (Backend/.env.example)",
              ["Variable Name", "Default Value", "Description"],
              [
                  ("MONGODB_URI", "mongodb://localhost:27017", "MongoDB connection string"),
                  ("MONGODB_DB", "resumeiq", "MongoDB database name"),
                  ("JWT_SECRET_KEY", "dev-secret-key-resumeiq", "Secret key for HS256 JWT signing"),
                  ("JWT_ALGORITHM", "HS256", "JWT cryptographic algorithm"),
                  ("JWT_EXPIRE_MINUTES", "10080", "Token lifetime in minutes (7 days)"),
                  ("GEMINI_API_KEY", "(empty)", "Google Gemini API authentication key"),
                  ("GEMINI_MODEL", "gemini-2.5-flash", "Target Gemini model identifier"),
                  ("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173", "Comma-separated allowed origins"),
              ], [1.6, 2.2, 2.5])

    add_h2(doc, "7.6", "Selected Code Snippets (Verbatim Repository Excerpts)")
    add_p(doc,
          "The following verbatim excerpts from the active repository illustrate the core routing, state management, database initialization, and UI rendering logic implemented in ResumeIQ.")
    snippets = [
        ("7.6.1", "Frontend/src/App.jsx", 40,
         "Defines the complete React Router v7 route hierarchy, pairing public auth views with ProtectedRoute guards and nested <Outlet /> routes inside the Interviewcontext shell."),
        ("7.6.2", "Frontend/services/auth.context.jsx", 30,
         "Provides AuthContext and AuthProvider across the component tree, storing authenticated user metadata and loading state in memory."),
        ("7.6.3", "Frontend/routes/interview/pages/Interviewcontext.jsx", 50,
         "Reads the :id URL parameter, fetches GET /api/interview/report/:id once with cookie credentials, renders a centered LineSpinner while loading, and shares report state with all nested views."),
        ("7.6.4", "Backend/app/database.py", 45,
         "Implements asynchronous MongoDB connectivity using Motor's AsyncIOMotorClient, startup ping verification, shutdown cleanup, and idempotent unique/compound index creation across all eight collections."),
        ("7.6.5", "Frontend/routes/interview/pages/Resumeupload.jsx", 55,
         "Implements the two-column multipart resume upload workflow, capturing target job description, PDF file, and candidate self-description before redirecting to the generated report."),
        ("7.6.6", "Frontend/routes/interview/pages/Dashboard.jsx", 55,
         "Fetches and renders the user's saved report cards with threshold-based match score colors (>=75% green, >=40% yellow, <40% red) and provides a Logout action."),
        ("7.6.7", "Frontend/routes/interview/pages/Interview.jsx", 60,
         "Implements the 3-column interview workspace shell featuring left navigation links, the central nested <Outlet />, and the right sidebar containing ScoreCircle and severity-badged skill gaps."),
        ("7.6.8", "Frontend/routes/interview/pages/TechnicalQuestions.jsx", 50,
         "Renders expandable HTML5 <details>/<summary> accordion cards displaying technical questions, interviewer intentions, and recommended answer strategies."),
        ("7.6.9", "Frontend/routes/interview/pages/Behavioralquestions.jsx", 50,
         "Renders behavioral prompts with interviewer intentions and suggested answers from the shared InterviewContext payload."),
        ("7.6.10", "Frontend/routes/interview/pages/Roadmap.jsx", 50,
         "Iterates through report.preparationplan to display day-by-day focus themes and bulleted task checklists."),
    ]
    for sec_num, rel_path, max_ln, expl in snippets:
        add_h3(doc, sec_num, rel_path)
        add_p(doc, expl)
        add_code_block(doc, read_repo_file(rel_path, max_lines=max_ln))

    add_h2(doc, "7.7", "Target ResumeIQ Architecture Specifications (ARCHITECTURE.md)")
    add_p(doc,
          "Beyond the core interview report workflow currently wired in the React frontend, ARCHITECTURE.md specifies four advanced analytical subsystems designed for the completed FastAPI + MongoDB platform:")
    add_bullet(doc, "1. Document Processing Pipeline:", "Uses PyMuPDF (fitz) for multi-column PDF text extraction and python-docx for DOCX parsing, normalizing extracted text into structured sections (summary, skills, experience, projects, education, certifications, achievements) along with word_count telemetry.")
    add_bullet(doc, "2. Transparent NLP & Deterministic Scoring Engine:", "Combines a rule-based structural rubric with TF-IDF and semantic keyword matching. Every overall_score is decomposed into rubric_breakdown items ({category, score, max_score, weight, formula, explanation}) and an ats_reality_check object reporting keyword_coverage_pct, matched_keywords, missing_keywords, structure_score, readability_score, and an explicit ATS disclaimer.")
    add_bullet(doc, "3. Digital Career Twin & Grounded Bullet Auditing:", "The career_twins collection maintains a unified candidate persona (career_identity, headline, education, technical_skills, soft_skills, projects, internships, certifications, experience, achievements, career_interests). An achievement_audit module identifies weak resume bullets and generates suggested_rewrite alternatives strictly grounded in preserved_facts to prevent AI hallucination.")
    add_bullet(doc, "4. 30/60/90-Day Career Roadmaps & ReportLab PDF Export:", "The career_roadmaps collection stores structured plan_30, plan_60, and plan_90 objects containing focus, skills_to_learn, projects_to_build, topics_to_revise, interview_prep, and weekly_milestones, while reportlab renders downloadable executive Career Intelligence PDF reports.")

    add_h2(doc, "7.8", "Repository Directory Structure")
    add_table(doc, "Table 7.6: Repository Directory Structure",
              ["Path", "Type", "Description"],
              [
                  ("package.json", "File", "Root workspace scripts (start:backend, start:frontend, install:all)"),
                  ("ARCHITECTURE.md", "File", "Full ResumeIQ FastAPI + MongoDB system specification"),
                  ("Backend/app/config.py", "File", "Pydantic BaseSettings environment configuration"),
                  ("Backend/app/database.py", "File", "Motor async MongoDB connection and index setup"),
                  ("Backend/requirements.txt", "File", "Python dependencies manifest"),
                  ("Frontend/package.json", "File", "React 19 / Vite 7 dependencies and browserslist config"),
                  ("Frontend/src/App.jsx", "File", "Application router and nested interview routes"),
                  ("Frontend/routes/auth/", "Directory", "Homepage, Login, Register, and ProtectedRoute"),
                  ("Frontend/routes/interview/", "Directory", "Dashboard, Resumeupload, Interviewcontext, Interview, Q&A, Roadmap"),
              ], [2.1, 0.9, 3.3])

    # ---------------- CHAPTER 8 ----------------
    add_chapter_title(doc, 8, "Application Demonstration / Screenshots")
    add_p(doc,
          "This chapter presents live 1440x900 headless Chromium (Playwright) screenshots of the running React 19 frontend served by Vite (http://localhost:5173). Because the backend is currently mid-migration to FastAPI, Playwright route interception was used on http://localhost:3000/api/** to supply schema-compliant JSON responses so that every UI workflow could be exercised end-to-end.")

    shots = [
        ("01_login.png", "Fig. 8.1: Login Page (Frontend/routes/auth/pages/Login.jsx)",
         "Screen 8.1 captures the Login view rendered at /login. A centered glassmorphic card (.auth) floats above the dark radial-gradient canvas defined in Frontend/src/index.css, presenting Email/Username and Password inputs with Framer Motion hover glow borders.",
         "UI Breakdown & Flow: Submitting the form invokes POST /api/auth/login with { identifier, password } and withCredentials: true, followed by GET /api/auth/getme to hydrate AuthContext. A footer link directs new users to /register. Note: Chapter 9 documents two observed defects on this screen (missing useNavigate() initialization and type=\"email\" validation on identifier)."),
        ("02_register.png", "Fig. 8.2: Registration Page (Frontend/routes/auth/pages/Register.jsx)",
         "Screen 8.2 displays the Registration view at /register, maintaining visual parity with the Login screen while collecting three fields: Email, Username, and Password.",
         "UI Breakdown & Flow: On submit, Register.jsx executes POST /api/auth/register, fetches GET /api/auth/getme, populates user in AuthContext, and redirects cleanly to the protected Homepage (/)."),
        ("03_homepage.png", "Fig. 8.3: Homepage Landing View (Frontend/routes/auth/pages/Homepage.jsx)",
         "Screen 8.3 shows the authenticated Homepage rendered inside ProtectedRoute at /. It presents the platform tagline ('ANALYZE. PREPARE. GET HIRED.'), hero headline, concise value summary, and an orange call-to-action button.",
         "UI Breakdown & Flow: Clicking 'Analyze My Resume →' triggers client-side navigation via React Router <Link to=\"/dashboard\"> into the candidate's historical report dashboard without a full page reload."),
        ("04_dashboard.png", "Fig. 8.4: Candidate Report Dashboard (Frontend/routes/interview/pages/Dashboard.jsx)",
         "Screen 8.4 displays the Candidate Report Dashboard at /dashboard. On mount, Dashboard.jsx calls GET /api/interview/reports and arranges each saved report card in a responsive multi-column grid.",
         "UI Breakdown & Flow: Each card previews the job description, self-description, and a threshold-colored Match Score (>=75% green, >=40% yellow, <40% red). The header button opens /resumeupload, clicking any card opens /interview/:id/technicalQuestions, and the footer Logout button calls GET /api/auth/logout."),
        ("05_resume_upload.png", "Fig. 8.5: Resume Upload & JD Input Form (Resumeupload.jsx)",
         "Screen 8.5 illustrates the two-column Resume Upload workspace at /resumeupload, styled with translucent .glass and .glass-input containers for high readability.",
         "UI Breakdown & Flow: The left column captures the Target Job Description textarea; the right column captures the PDF Resume file input (accept=\".pdf\") and Quick Self Description. Submitting sends a multipart FormData payload to POST /api/interview/, displays a LineSpinner loading state, and redirects to /interview/:reportId/technicalQuestions."),
        ("06_technical_questions.png", "Fig. 8.6: Interview Workspace – Technical Questions & Match Score",
         "Screen 8.6 captures the 3-column Interview shell at /interview/101/technicalQuestions, displaying section navigation (left), expandable Technical Questions (center), and Match Score + Skill Gaps (right).",
         "UI Breakdown & Flow: Opening a <details> card reveals the interviewer's Intention and recommended Answer strategy. On the right, ScoreCircle renders the 82% match score inside a green circular ring, followed by severity-badged skill gaps (low, medium, high)."),
        ("07_behavioral_questions.png", "Fig. 8.7: Interview Workspace – Behavioral Questions Accordion",
         "Screen 8.7 presents the Behavioral Questions view at /interview/101/behavioralQuestions, rendered inside the same InterviewContext layout without re-fetching the report from the backend.",
         "UI Breakdown & Flow: Each accordion card displays a role-relevant behavioral prompt paired with its interviewer Intention and STAR-method Answer guidance. Clicking the left-nav links switches seamlessly between Technical Questions, Behavioral Questions, Roadmap, and Dashboard."),
        ("08_roadmap.png", "Fig. 8.8: Interview Workspace – Day-Wise Preparation Roadmap",
         "Screen 8.8 shows the Day-Wise Preparation Roadmap at /interview/101/Roadmap, converting the AI-generated preparationplan array into structured daily study cards.",
         "UI Breakdown & Flow: Each card highlights the day number, primary focus theme (e.g., Core Python Async & FastAPI Fundamentals), and a bulleted task checklist (task.task) designed for sequential interview preparation."),
    ]
    for fname, cap, pre_desc, post_desc in shots:
        add_p(doc, pre_desc)
        add_figure(doc, os.path.join(SHOT_DIR, fname), cap, width_in=6.1)
        add_p(doc, post_desc)

    add_h2(doc, "8.2", "Core Functionality Demonstration")
    add_p(doc,
          "An end-to-end operational walkthrough confirms cohesive execution across all React 19 views. Upon opening http://localhost:5173, unauthenticated visitors are routed to /login or /register by ProtectedRoute (Frontend/routes/auth/components/Protected.jsx). Registering a new account dispatches POST /api/auth/register followed by GET /api/auth/getme, hydrating AuthContext and transitioning to the Homepage (/). Clicking 'Analyze My Resume' navigates to /dashboard, which fetches GET /api/interview/reports and renders historical report cards with color-coded match scores.")
    add_p(doc,
          "Clicking 'Analyse New Resume' opens /resumeupload (Resumeupload.jsx), where the candidate enters a target job description, attaches a .pdf resume, and provides a quick self-description. Submitting the FormData triggers a LineSpinner loading state and posts to POST /api/interview/, redirecting to /interview/:id/technicalQuestions. Inside the 3-column Interview shell (Interview.jsx), Interviewcontext.jsx fetches GET /api/interview/report/:id once and shares the payload across TechnicalQuestions.jsx, Behavioralquestions.jsx, and Roadmap.jsx, while the right sidebar renders the dynamic ScoreCircle and severity-badged skill gaps.")

    # ---------------- CHAPTER 9 ----------------
    add_chapter_title(doc, 9, "Testing")
    add_h2(doc, "9.1", "Testing Strategies")
    add_p(doc,
          "Verification of the repository was conducted across three layers: (1) Static & Build Verification using Vite production bundling (npm --prefix Frontend run build); (2) Automated Browser UI & Workflow Testing using Playwright (1440x900 headless Chromium) with mocked REST responses matching the frontend API contract; and (3) Code-level Audit of both Frontend/ and Backend/ modules.")

    add_table(doc, "Table 9.1: Authentication, Routing & Upload Test Cases (TC-01 to TC-14)",
              ["TC ID", "Module", "Test Scenario", "Expected Result", "Observed Status"],
              [
                  ("TC-01", "ProtectedRoute", "Access / while unauthenticated", "Redirect to /login", "PASS"),
                  ("TC-02", "ProtectedRoute", "Access /dashboard while unauthenticated", "Redirect to /login", "PASS"),
                  ("TC-03", "Register.jsx", "Submit valid email, username, password", "POST /register + GET /getme; redirect /", "PASS (Mocked API)"),
                  ("TC-04", "Register.jsx", "Click 'Login' footer link", "Navigate to /login", "PASS"),
                  ("TC-05", "Login.jsx", "Submit valid email & password", "Hydrate AuthContext and redirect to /", "FAIL (Missing useNavigate() init)"),
                  ("TC-06", "Login.jsx", "Enter username (non-email) in identifier", "Allow username submission", "FAIL (input type=\"email\" blocks)"),
                  ("TC-07", "Login.jsx", "Backend returns invalid credentials message", "Display red inline error message", "PASS (Mocked API)"),
                  ("TC-08", "Login.jsx", "Click 'Register' footer link", "Navigate to /register", "PASS"),
                  ("TC-09", "Homepage.jsx", "Click 'Analyze My Resume →' CTA", "Navigate to /dashboard", "PASS"),
                  ("TC-10", "Dashboard.jsx", "Click 'Analyse New Resume →' button", "Navigate to /resumeupload", "PASS"),
                  ("TC-11", "Dashboard.jsx", "Click 'Logout' button", "GET /logout, clear user, redirect /login", "PASS (Mocked API)"),
                  ("TC-12", "Resumeupload.jsx", "Submit empty form (required fields)", "HTML5 required validation prevents POST", "PASS"),
                  ("TC-13", "Resumeupload.jsx", "Attach non-PDF file", "File input accept=\".pdf\" filters selection", "PASS"),
                  ("TC-14", "Resumeupload.jsx", "Submit JD, self-description & PDF", "FormData POST /api/interview/; redirect", "PASS (Mocked API)"),
              ], [0.65, 1.25, 1.8, 1.5, 1.1])

    add_table(doc, "Table 9.2: Report Views, Backend Config & Build Test Cases (TC-15 to TC-28)",
              ["TC ID", "Module", "Test Scenario", "Expected Result", "Observed Status"],
              [
                  ("TC-15", "Dashboard.jsx", "Load saved reports grid (3 cards)", "Render cards with color-coded matchScore", "PASS (Mocked API)"),
                  ("TC-16", "Dashboard.jsx", "Empty reports array returned", "Show 'No reports yet' empty state", "PASS (Code Verified)"),
                  ("TC-17", "Interviewcontext.jsx", "Load /interview/101/technicalQuestions", "Single GET /report/101 shared in context", "PASS (Mocked API)"),
                  ("TC-18", "Interview.jsx", "Render matchScore >= 75%", "Green circular border around 82%", "PASS"),
                  ("TC-19", "Interview.jsx", "Render low/medium/high skillgap badges", "Distinct red/yellow/green translucent pills", "PASS"),
                  ("TC-20", "TechnicalQuestions.jsx", "Expand first <details> accordion", "Display Intention & Answer text", "PASS"),
                  ("TC-21", "Behavioralquestions.jsx", "Expand first behavioral prompt", "Display Intention & STAR Answer", "PASS"),
                  ("TC-22", "Behavioralquestions.jsx", "Render while report is null", "Show loading/fallback safely", "FAIL (No null guard)"),
                  ("TC-23", "Roadmap.jsx", "Render day-wise preparationplan", "Display Day, focus, and task bullets", "PASS"),
                  ("TC-24", "AuthContext", "Refresh browser page on /dashboard", "Preserve logged-in session via /getme", "FAIL (No mount hydration)"),
                  ("TC-25", "config.py", "Parse comma-separated CORS_ORIGINS", "Return clean list of origin strings", "PASS (Code Verified)"),
                  ("TC-26", "database.py", "Call ensure_indexes(db) on startup", "Create unique & compound indexes on 8 colls", "PASS (Code Verified)"),
                  ("TC-27", "Vite Build", "Run npm --prefix Frontend run build", "2,272 modules built cleanly (exit 0)", "PASS (990ms)"),
                  ("TC-28", "Playwright Suite", "Capture all 8 views at 1440x900", "8 PNG screenshots saved without errors", "PASS"),
              ], [0.65, 1.3, 1.75, 1.5, 1.1])

    add_h2(doc, "9.2", "Test Environment & Observed Defects")
    add_table(doc, "Table 9.3: Test Environment Record & Observed Repository State",
              ["Parameter", "Recorded Value / Observation"],
              [
                  ("Frontend Runtime", "React 19.2.0, Vite 7.3.3, Node.js, Playwright Chromium 1440x900"),
                  ("Backend State", "Mid-migration: Legacy Node.js backend removed; FastAPI config.py & database.py present; main.py/routers pending."),
                  ("Build Fix Applied", "Added \"browserslist\": [\"defaults\"] in Frontend/package.json to resolve EPERM stat error on parent directory."),
                  ("Key Code Defects Found", "1) Login.jsx missing const navigate = useNavigate(); 2) Login.jsx identifier input type=\"email\"; 3) Behavioralquestions.jsx missing null/loading guard; 4) AuthContext lacks session hydration on reload."),
              ], [1.8, 4.5])

    add_h2(doc, "9.3", "Defect Tracking & Regression Verification")
    add_p(doc,
          "During build verification, Vite initially failed while transforming Frontend/src/main.jsx because browserslist traversed upward into /Users/vishalkashyap/package.json and triggered an EPERM permission error. Adding \"browserslist\": [\"defaults\"] to Frontend/package.json scoped config lookup inside the project directory and resolved the build failure permanently (2,272 modules transformed in 990 ms). The four remaining frontend logic defects documented in Table 9.3 (Login.jsx navigate hook, identifier input type, Behavioralquestions.jsx null guard, and AuthContext mount hydration) are queued alongside the completion of FastAPI main.py and API routers.")

    # ---------------- CHAPTER 10 ----------------
    add_chapter_title(doc, 10, "Results and Analysis")
    add_h2(doc, "10.1", "Build & Rendering Performance Observations")
    add_p(doc,
          "The React 19 production build (vite build) successfully transformed 2,272 modules in 990 ms, producing a compact bundle (dist/index.html at 0.46 kB, CSS at 20.67 kB / 4.80 kB gzipped, and JS at 413.57 kB / 134.50 kB gzipped). All eight primary frontend views rendered cleanly at 1440x900 resolution with zero console runtime errors during mocked end-to-end navigation.")

    add_h2(doc, "10.2", "Architectural Constraints and Limitations")
    add_bullet(doc, "Incomplete Backend Migration:", "The transition from Node.js/SQLite to FastAPI/MongoDB is currently incomplete; Backend/app/main.py and API routers must be implemented before live end-to-end execution without mocks.")
    add_bullet(doc, "API Contract Divergence:", "The frontend expects legacy field names (rows[0], sno, jobDesciption, reportId, task.task) and cookie auth on port 3000, whereas ARCHITECTURE.md specifies Bearer JWTs and expanded MongoDB schemas.")
    add_bullet(doc, "Session Persistence:", "AuthContext stores user only in React memory without a startup /api/auth/getme check, causing page refreshes to reset authentication state.")

    # ---------------- CHAPTER 11 ----------------
    add_chapter_title(doc, 11, "Conclusion")
    add_p(doc,
          "ResumeIQ (Resume-analyser) demonstrates a well-structured, user-centric approach to AI-assisted interview preparation. By integrating a responsive React 19 + Tailwind CSS v4 frontend with an asynchronous FastAPI + Motor (MongoDB) + Google Gemini backend architecture, the platform addresses key pain points in candidate readiness: resume-to-JD alignment, severity-ranked skill gap diagnostics, intent-aware technical/behavioral Q&A, and day-wise study roadmaps.")
    add_p(doc,
          "Through thorough repository analysis, live Playwright browser verification, and architectural modeling, both the strengths of the current UI implementation and the exact engineering tasks required to complete the FastAPI backend migration have been clearly established, providing a solid foundation for Major Project-2.")

    # ---------------- CHAPTER 12 ----------------
    add_chapter_title(doc, 12, "Future Scope")
    add_bullet(doc, "1. Complete FastAPI Router Implementation:", "Implement app/main.py, auth router (/api/auth/*), and interview router (/api/interview/*) to match and unify the frontend and ARCHITECTURE.md contracts.")
    add_bullet(doc, "2. Deterministic ATS Rubric & TF-IDF Engine:", "Add explainable keyword coverage, section scoring, and transparent rubric breakdowns as specified in ARCHITECTURE.md.")
    add_bullet(doc, "3. Digital Career Twin & Versioned Resumes:", "Enable multi-version resume tracking and persistent Career Twin profiles across job applications.")
    add_bullet(doc, "4. Interactive Mock Interview Evaluation:", "Allow candidates to submit typed or voice answers and receive Gemini-powered scoring, strengths, and ideal talking points.")
    add_bullet(doc, "5. ReportLab PDF Export & Containerized Deployment:", "Generate downloadable executive Career Intelligence PDFs and add Dockerfile / docker-compose.yml with CI/CD pipelines.")

    # ---------------- CHAPTER 13 ----------------
    add_chapter_title(doc, 13, "References")
    refs = [
        "[1] Meta Platforms, Inc., \"React 19 Documentation,\" 2025. [Online]. Available: https://react.dev/",
        "[2] Vite Contributors, \"Vite: Next Generation Frontend Tooling (v7),\" 2025. [Online]. Available: https://vite.dev/",
        "[3] Tailwind Labs, \"Tailwind CSS v4 Documentation,\" 2025. [Online]. Available: https://tailwindcss.com/",
        "[4] Remix Software Inc., \"React Router v7 Documentation,\" 2025. [Online]. Available: https://reactrouter.com/",
        "[5] S. Ramirez, \"FastAPI Framework, High Performance, Easy to Learn,\" 2025. [Online]. Available: https://fastapi.tiangolo.com/",
        "[6] Encode OSS, \"Uvicorn: An ASGI Web Server Implementation for Python,\" 2025. [Online]. Available: https://www.uvicorn.org/",
        "[7] MongoDB, Inc., \"Motor: Asynchronous Python Driver for MongoDB,\" 2025. [Online]. Available: https://motor.readthedocs.io/",
        "[8] Google DeepMind, \"Google GenAI Python SDK (google-genai) & Gemini Models,\" 2025. [Online]. Available: https://ai.google.dev/",
        "[9] Artifex Software, \"PyMuPDF (fitz) Documentation,\" 2025. [Online]. Available: https://pymupdf.readthedocs.io/",
        "[10] S. Canny, \"python-docx Documentation,\" 2025. [Online]. Available: https://python-docx.readthedocs.io/",
        "[11] ReportLab Inc., \"ReportLab PDF Library User Guide,\" 2025. [Online]. Available: https://www.reportlab.com/docs/reportlab-userguide.pdf",
        "[12] M. Jones, J. Bradley, and N. Sakimura, \"JSON Web Token (JWT),\" IETF RFC 7519, May 2015.",
        "[13] S. Colvin, \"Pydantic Settings Management (pydantic-settings),\" 2025. [Online]. Available: https://docs.pydantic.dev/",
        "[14] Microsoft, \"Playwright for Python: Reliable End-to-End Testing,\" 2025. [Online]. Available: https://playwright.dev/python/",
        "[15] Axios Contributors, \"Axios Promise-Based HTTP Client,\" 2025. [Online]. Available: https://axios-http.com/",
        "[16] Framer, \"Framer Motion Animation Library for React,\" 2025. [Online]. Available: https://www.framer.com/motion/",
    ]
    for ref in refs:
        add_p(doc, ref, space_after=5, line_spacing=1.3, size=11, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ---------------- APPENDIX A ----------------
    add_front_heading(doc, "Appendix A: Complete Repository Directory Tree")
    add_p(doc,
          "The tree below records the active source files inside the Resume-analyser repository (excluding node_modules, .venv, __pycache__, dist, and .git).")
    add_code_block(doc,
"""Resume-analyser/
├── package.json
├── README.md
├── ARCHITECTURE.md
├── Backend/
│   ├── .env.example
│   ├── .gitignore
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       └── database.py
├── Frontend/
│   ├── .gitignore
│   ├── README.md
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── public/
│   │   └── vite.svg
│   ├── services/
│   │   └── auth.context.jsx
│   ├── routes/
│   │   ├── auth/
│   │   │   ├── components/
│   │   │   │   └── Protected.jsx
│   │   │   └── pages/
│   │   │       ├── Homepage.jsx
│   │   │       ├── Login.jsx
│   │   │       └── Register.jsx
│   │   └── interview/
│   │       └── pages/
│   │           ├── Behavioralquestions.jsx
│   │           ├── Dashboard.jsx
│   │           ├── Interview.jsx
│   │           ├── Interviewcontext.jsx
│   │           ├── Resumeupload.jsx
│   │           ├── Roadmap.jsx
│   │           └── TechnicalQuestions.jsx
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       └── assets/
│           └── react.svg
└── report_gen/
    ├── extract_logo.py
    ├── generate_diagrams.py
    ├── capture_screenshots.py
    ├── build_report.py
    ├── assets/aktu_logo.jpeg
    ├── diagrams/ (9 high-res 300 DPI PNGs)
    └── screenshots/ (8 Playwright 1440x900 PNGs)""")

    # ---------------- APPENDIX B ----------------
    add_front_heading(doc, "Appendix B: Environment Configuration & Local Setup Guide")
    add_p(doc,
          "Follow the steps below to configure the development environment, install dependencies, run the React 19 frontend, and prepare the Python FastAPI + MongoDB backend.")
    add_h2(doc, "B.1", "Frontend Setup & Execution")
    add_code_block(doc,
"""# 1. Install frontend dependencies
npm --prefix Frontend install

# 2. Start Vite development server (default: http://localhost:5173)
npm --prefix Frontend run dev

# 3. Verify production bundle build
npm --prefix Frontend run build

# 4. Run ESLint static checks
npm --prefix Frontend run lint""")
    add_h2(doc, "B.2", "Backend Environment Setup (FastAPI + MongoDB)")
    add_code_block(doc,
"""# 1. Create and activate Python virtual environment
cd Backend
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux (Windows: .venv\\Scripts\\activate)

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# Edit .env to set MONGODB_URI, JWT_SECRET_KEY, and GEMINI_API_KEY

# 4. Start MongoDB locally (or point MONGODB_URI to MongoDB Atlas)
mongod --dbpath /path/to/data

# 5. Once app/main.py and routers are implemented:
uvicorn app.main:app --reload --port 3000""")
    add_h2(doc, "B.3", "Report Generation Pipeline")
    add_code_block(doc,
"""# Regenerate final DOCX report using existing assets, diagrams, and screenshots
report_gen/.venv/bin/python report_gen/build_report.py""")


def main():
    doc = Document()
    sec1 = doc.sections[0]
    sec1.page_width = Inches(8.27)
    sec1.page_height = Inches(11.69)
    sec1.top_margin = Inches(1.0)
    sec1.bottom_margin = Inches(1.0)
    sec1.left_margin = Inches(1.0)
    sec1.right_margin = Inches(1.0)
    sec1.different_first_page_header_footer = True

    build_cover_page(doc)
    build_front_matter(doc)
    build_chapters(doc)

    doc.save(OUT_DOCX)
    print(f"Saved report to {OUT_DOCX}")


if __name__ == "__main__":
    main()
