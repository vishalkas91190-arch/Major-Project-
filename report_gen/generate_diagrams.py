"""
Generate 9 publication-grade 300 DPI architectural and UML diagrams
for the ResumeIQ / Resume-analyser MCA Major Project-1 (CA301P) report.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = os.path.join(os.path.dirname(__file__), "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = "#1B365D"
SLATE = "#334155"
ORANGE = "#EA580C"
BLUE = "#2563EB"
TEAL = "#0D9488"
BG_LIGHT = "#F8FAFC"
BG_BLUE = "#EFF6FF"
BG_ORANGE = "#FFF7ED"
BG_TEAL = "#F0FDFA"
BORDER = "#CBD5E1"


def setup_fig(w=11, h=6.5, title=""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    if title:
        ax.text(50, 96, title, ha="center", va="top", fontsize=13, fontweight="bold", color=NAVY, family="sans-serif")
    return fig, ax


def draw_box(ax, x, y, w, h, title, subtitle="", fc=BG_BLUE, ec=NAVY, title_color=NAVY, fs=9.5, sub_fs=7.5):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.6,rounding_size=1.5",
        facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center", fontsize=sub_fs, color=SLATE, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=title_color, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, label="", color=SLATE, rad=0.0, ls="-"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=5,head_width=3",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=1.3, linestyle=ls, zorder=2
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 2.0, label, ha="center", va="center", fontsize=7.5, color=color,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85), zorder=5)


def fig_3_1_pipeline():
    fig, ax = setup_fig(12, 6.2, "Fig. 3.1: Proposed End-to-End Processing Pipeline (ResumeIQ)")
    steps = [
        (3, 56, 16, 22, "1. User Input", "PDF Resume +\nTarget JD +\nSelf-Description", BG_ORANGE, ORANGE),
        (23, 56, 16, 22, "2. React SPA", "Resumeupload.jsx\nFormData POST\n/api/interview/", BG_BLUE, BLUE),
        (43, 56, 16, 22, "3. Doc Parser", "PyMuPDF (fitz)\npython-docx\nText Extraction", BG_TEAL, TEAL),
        (63, 56, 16, 22, "4. AI Engine", "google-genai\ngemini-2.5-flash\nStructured JSON", BG_ORANGE, ORANGE),
        (83, 56, 14, 22, "5. Persistence", "MongoDB\n(resumeiq)\nMotor Async", BG_BLUE, NAVY),
    ]
    for x, y, w, h, t, s, fc, ec in steps:
        draw_box(ax, x, y, w, h, t, s, fc=fc, ec=ec)

    draw_arrow(ax, 19.5, 67, 22.5, 67)
    draw_arrow(ax, 39.5, 67, 42.5, 67)
    draw_arrow(ax, 59.5, 67, 62.5, 67)
    draw_arrow(ax, 79.5, 67, 82.5, 67)

    # Bottom row: Report Output Views
    draw_box(ax, 12, 16, 76, 24, "", "", fc=BG_LIGHT, ec=BORDER)
    ax.text(50, 37, "6. Interactive Interview Strategy & Analytics Views (Interview.jsx + Nested Routes)",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    views = [
        (15, 19, 16, 13, "Match Score", "ScoreCircle (0-100%)", BG_BLUE, BLUE),
        (33, 19, 16, 13, "Skill Gaps", "Low / Med / High", BG_ORANGE, ORANGE),
        (51, 19, 16, 13, "Tech & HR Q&A", "Intent + Model Answer", BG_TEAL, TEAL),
        (69, 19, 16, 13, "Prep Roadmap", "Day-wise Focus & Tasks", BG_BLUE, NAVY),
    ]
    for x, y, w, h, t, s, fc, ec in views:
        draw_box(ax, x, y, w, h, t, s, fc=fc, ec=ec, fs=8.5, sub_fs=7)

    draw_arrow(ax, 90, 55.5, 50, 41, label="GET /api/interview/report/:id (JSON)", color=NAVY, rad=-0.12)
    fig.savefig(os.path.join(OUT_DIR, "fig_3_1_pipeline.png"), bbox_inches="tight")
    plt.close(fig)


def fig_4_1_architecture():
    fig, ax = setup_fig(11.5, 7.2, "Fig. 4.1: 3-Tier System & Website Architecture")
    # Tier 1
    draw_box(ax, 5, 66, 90, 22, "", "", fc=BG_BLUE, ec=BLUE)
    ax.text(8, 84.5, "TIER 1: PRESENTATION LAYER (Frontend/ - React 19 + Vite 7 + Tailwind CSS v4)",
            ha="left", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    t1 = [
        (8, 69, 19, 11, "Auth Pages", "Login.jsx, Register.jsx\nProtected.jsx", "white", BLUE),
        (30, 69, 19, 11, "Dashboard", "Dashboard.jsx\nReport Cards & Logout", "white", BLUE),
        (52, 69, 19, 11, "Resume Upload", "Resumeupload.jsx\nPDF + JD FormData", "white", BLUE),
        (74, 69, 18, 11, "Interview View", "Interview.jsx, Roadmap\nTech & Behavioral Q&A", "white", BLUE),
    ]
    for x, y, w, h, t, s, fc, ec in t1:
        draw_box(ax, x, y, w, h, t, s, fc=fc, ec=ec, fs=8.5, sub_fs=7)

    # Tier 2
    draw_box(ax, 5, 36, 90, 22, "", "", fc=BG_ORANGE, ec=ORANGE)
    ax.text(8, 54.5, "TIER 2: APPLICATION & AI LAYER (Backend/ - FastAPI + Uvicorn + Google GenAI)",
            ha="left", va="center", fontsize=9.5, fontweight="bold", color=ORANGE)
    t2 = [
        (8, 39, 19, 11, "Config & CORS", "app/config.py\nPydantic BaseSettings", "white", ORANGE),
        (30, 39, 19, 11, "Auth & Security", "PyJWT (HS256)\nbcrypt Hashing", "white", ORANGE),
        (52, 39, 19, 11, "Doc & Scoring", "PyMuPDF, python-docx\nRubric + ReportLab", "white", ORANGE),
        (74, 39, 18, 11, "Gemini AI", "google-genai SDK\ngemini-2.5-flash", "white", ORANGE),
    ]
    for x, y, w, h, t, s, fc, ec in t2:
        draw_box(ax, x, y, w, h, t, s, fc=fc, ec=ec, fs=8.5, sub_fs=7)

    # Tier 3
    draw_box(ax, 5, 8, 90, 20, "", "", fc=BG_TEAL, ec=TEAL)
    ax.text(8, 24.5, "TIER 3: DATA & EXTERNAL SERVICES LAYER (Backend/app/database.py + Cloud API)",
            ha="left", va="center", fontsize=9.5, fontweight="bold", color=TEAL)
    draw_box(ax, 10, 11, 48, 10, "MongoDB (resumeiq) via Motor AsyncIOMotorClient",
             "Collections: users, career_twins, resumes, job_readiness_reports,\nproject_recommendations, interview_sessions, career_roadmaps, activity_logs",
             fc="white", ec=TEAL, fs=8.5, sub_fs=6.8)
    draw_box(ax, 63, 11, 28, 10, "Google Gemini API", "External LLM Inference\nJSON Schema Generation",
             fc="white", ec=TEAL, fs=8.5, sub_fs=7)

    draw_arrow(ax, 50, 65.5, 50, 58.5, label="REST API (/api/*) + Axios", color=NAVY)
    draw_arrow(ax, 35, 35.5, 35, 28.5, label="Motor Async Queries", color=TEAL)
    draw_arrow(ax, 82, 35.5, 77, 28.5, label="HTTPS / GEMINI_API_KEY", color=ORANGE)

    fig.savefig(os.path.join(OUT_DIR, "fig_4_1_architecture.png"), bbox_inches="tight")
    plt.close(fig)


def fig_6_1_use_case():
    fig, ax = setup_fig(11, 6.8, "Fig. 6.1: Use Case Diagram – ResumeIQ / Resume Analyser")
    # System boundary
    draw_box(ax, 24, 8, 52, 80, "", "", fc=BG_LIGHT, ec=NAVY)
    ax.text(50, 85, "ResumeIQ System Boundary", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)

    ucs = [
        (33, 74, 34, 7, "UC1: Register / Login / Logout"),
        (33, 63, 34, 7, "UC2: Upload PDF Resume & Target JD"),
        (33, 52, 34, 7, "UC3: Generate AI Interview Strategy"),
        (33, 41, 34, 7, "UC4: View Match Score & Skill Gaps"),
        (33, 30, 34, 7, "UC5: Review Tech & Behavioral Q&A"),
        (33, 19, 34, 7, "UC6: Follow Day-Wise Prep Roadmap"),
        (33, 10, 34, 6.5, "UC7: Manage Report History Dashboard"),
    ]
    for x, y, w, h, t in ucs:
        el = patches.Ellipse((x + w / 2, y + h / 2), w, h, facecolor=BG_BLUE, edgecolor=BLUE, linewidth=1.3, zorder=3)
        ax.add_patch(el)
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.5, fontweight="bold", color=NAVY, zorder=4)

    # Actors
    draw_box(ax, 3, 46, 15, 14, "Candidate /\nStudent", "Primary Actor", fc=BG_ORANGE, ec=ORANGE, fs=9, sub_fs=7.5)
    draw_box(ax, 82, 56, 15, 14, "Google Gemini\nAI Service", "External System", fc=BG_TEAL, ec=TEAL, fs=9, sub_fs=7.5)
    draw_box(ax, 82, 24, 15, 14, "MongoDB\nDatabase", "Data Store Actor", fc=BG_BLUE, ec=NAVY, fs=9, sub_fs=7.5)

    for cy in [77.5, 66.5, 55.5, 44.5, 33.5, 22.5, 13.2]:
        ax.plot([18, 33], [53, cy], color=SLATE, linewidth=1.1, zorder=2)
    ax.plot([67, 82], [55.5, 63], color=TEAL, linewidth=1.2, zorder=2)
    ax.plot([67, 82], [55.5, 31], color=NAVY, linewidth=1.2, zorder=2)
    ax.plot([67, 82], [13.2, 31], color=NAVY, linewidth=1.2, zorder=2)

    fig.savefig(os.path.join(OUT_DIR, "fig_6_1_use_case.png"), bbox_inches="tight")
    plt.close(fig)


def fig_6_2_dfd_level0():
    fig, ax = setup_fig(11, 5.5, "Fig. 6.2: Data Flow Diagram (DFD) – Level 0 Context Diagram")
    draw_box(ax, 4, 38, 18, 22, "Candidate /\nUser", "External Entity", fc=BG_ORANGE, ec=ORANGE, fs=10)
    draw_box(ax, 38, 32, 24, 34, "0.0\nResumeIQ /\nResume Analyser\nSystem", "Central Process", fc=BG_BLUE, ec=NAVY, fs=10.5)
    draw_box(ax, 78, 38, 18, 22, "Google Gemini\nAPI", "External Entity", fc=BG_TEAL, ec=TEAL, fs=10)

    draw_arrow(ax, 22.5, 54, 37.5, 54, label="Credentials, PDF, JD", color=NAVY)
    draw_arrow(ax, 37.5, 42, 22.5, 42, label="Match Score, Q&A, Roadmap", color=ORANGE)
    draw_arrow(ax, 62.5, 54, 77.5, 54, label="Structured Prompt", color=TEAL)
    draw_arrow(ax, 77.5, 42, 62.5, 42, label="JSON Interview Report", color=SLATE)

    fig.savefig(os.path.join(OUT_DIR, "fig_6_2_dfd_level0.png"), bbox_inches="tight")
    plt.close(fig)


def fig_6_3_dfd_level1():
    fig, ax = setup_fig(12, 7.0, "Fig. 6.3: Data Flow Diagram (DFD) – Level 1 Operational Pipeline")
    draw_box(ax, 3, 72, 16, 14, "Candidate", "External Entity", fc=BG_ORANGE, ec=ORANGE)
    draw_box(ax, 26, 72, 18, 14, "1.0 Auth &\nSession Mgmt", "/api/auth/*", fc=BG_BLUE, ec=BLUE)
    draw_box(ax, 26, 46, 18, 14, "2.0 Resume &\nJD Ingestion", "PyMuPDF / DOCX", fc=BG_BLUE, ec=BLUE)
    draw_box(ax, 54, 46, 18, 14, "3.0 AI Strategy\nGeneration", "google-genai", fc=BG_TEAL, ec=TEAL)
    draw_box(ax, 54, 18, 18, 14, "4.0 Report &\nDashboard View", "/api/interview/*", fc=BG_BLUE, ec=BLUE)

    # Data Stores
    draw_box(ax, 78, 72, 18, 12, "D1: users", "MongoDB", fc=BG_LIGHT, ec=NAVY)
    draw_box(ax, 78, 46, 18, 12, "D2: resumes /\nreadiness_reports", "MongoDB", fc=BG_LIGHT, ec=NAVY)
    draw_box(ax, 78, 18, 18, 12, "D3: interview_sessions\n/ career_roadmaps", "MongoDB", fc=BG_LIGHT, ec=NAVY)

    draw_arrow(ax, 19.5, 79, 25.5, 79, label="Login/Reg")
    draw_arrow(ax, 11, 71.5, 25.5, 53, label="PDF + JD")
    draw_arrow(ax, 44.5, 79, 77.5, 79, label="Verify/Save")
    draw_arrow(ax, 44.5, 53, 53.5, 53, label="Parsed Text")
    draw_arrow(ax, 63, 45.5, 63, 32.5, label="Report Data")
    draw_arrow(ax, 72.5, 52, 77.5, 52, label="Save")
    draw_arrow(ax, 72.5, 25, 77.5, 25, label="Query")
    draw_arrow(ax, 53.5, 25, 11, 71.5, label="HTML/JSON Views", color=ORANGE, rad=-0.2)

    fig.savefig(os.path.join(OUT_DIR, "fig_6_3_dfd_level1.png"), bbox_inches="tight")
    plt.close(fig)


def fig_6_4_er_schema():
    fig, ax = setup_fig(12.5, 7.8, "Fig. 6.4: Entity-Relationship (ER) & MongoDB Schema (Backend/app/database.py)")
    entities = [
        (4, 64, 21, 22, "users", "_id: ObjectId (PK)\nemail: string (unique)\nfull_name: string\npassword_hash: string\ncreated_at, updated_at"),
        (30, 64, 21, 22, "career_twins", "_id: ObjectId (PK)\nuser_id: string (FK, unique)\ncareer_identity, headline\ntarget_role, education[]\ntechnical_skills[], projects[]"),
        (56, 64, 21, 22, "resumes", "_id: ObjectId (PK)\nuser_id: string (FK)\nversion_number: int\nfilename, file_type, raw_text\nsections{}, analysis{}"),
        (79, 64, 18, 22, "activity_logs", "_id: ObjectId (PK)\nuser_id: string (FK)\naction_type: string\ntitle, description\ncreated_at: datetime"),
        (4, 22, 22, 24, "job_readiness_reports", "_id: ObjectId (PK)\nuser_id, resume_id (FK)\ntarget_role: string\nreadiness_score: float\nmissing_skills[], radar_data[]"),
        (30, 22, 22, 24, "interview_sessions", "_id: ObjectId (PK)\nuser_id, resume_id (FK)\ntarget_role: string\nquestions[{id, category,\nquestion, feedback}]\noverall_score: float"),
        (56, 22, 21, 24, "career_roadmaps", "_id: ObjectId (PK)\nuser_id: string (FK)\ntarget_role: string\nplan_30{}, plan_60{}\nplan_90{}"),
        (79, 22, 18, 24, "project_recs", "_id: ObjectId (PK)\nuser_id: string (FK)\ntarget_role: string\nmissing_skills[]\nprojects[{name, difficulty}]"),
    ]
    for x, y, w, h, title, fields in entities:
        draw_box(ax, x, y, w, h, "", "", fc="white", ec=NAVY)
        draw_box(ax, x, y + h - 5.5, w, 5.5, title, "", fc=NAVY, ec=NAVY, title_color="white", fs=8.5)
        ax.text(x + 1.2, y + h - 7.5, fields, ha="left", va="top", fontsize=6.8, color=SLATE, family="monospace")

    # Relationship lines from users
    draw_arrow(ax, 25.5, 75, 29.5, 75, label="1:1", color=ORANGE)
    draw_arrow(ax, 14.5, 63.5, 14.5, 46.5, label="1:N", color=BLUE)
    draw_arrow(ax, 14.5, 63.5, 41, 46.5, label="1:N", color=BLUE)
    draw_arrow(ax, 66.5, 63.5, 26, 46.5, label="1:N", color=TEAL)

    fig.savefig(os.path.join(OUT_DIR, "fig_6_4_er_schema.png"), bbox_inches="tight")
    plt.close(fig)


def draw_sequence(filename, title, lifelines, messages):
    fig, ax = setup_fig(11.5, 6.8, title)
    n = len(lifelines)
    xs = [12 + i * (76 / max(n - 1, 1)) for i in range(n)]
    for x, name in zip(xs, lifelines):
        draw_box(ax, x - 9, 80, 18, 9, name, "", fc=BG_BLUE, ec=NAVY, fs=8.5)
        ax.plot([x, x], [10, 80], color=BORDER, linestyle="--", linewidth=1.3, zorder=1)

    step_y = 64 / max(len(messages), 1)
    for idx, (src, dst, label, is_ret) in enumerate(messages):
        y = 74 - idx * step_y
        x1, x2 = xs[src], xs[dst]
        ls = "--" if is_ret else "-"
        col = ORANGE if is_ret else NAVY
        draw_arrow(ax, x1, y, x2, y, label=f"{idx+1}. {label}", color=col, ls=ls)

    fig.savefig(os.path.join(OUT_DIR, filename), bbox_inches="tight")
    plt.close(fig)


def fig_6_5_seq_auth_upload():
    draw_sequence(
        "fig_6_5_seq_auth_upload.png",
        "Fig. 6.5: Sequence Diagram – Auth & Resume Upload/Analysis Pipeline",
        ["Candidate", "React SPA", "FastAPI API", "MongoDB", "Gemini AI"],
        [
            (0, 1, "Submit Login / Register", False),
            (1, 2, "POST /api/auth/login", False),
            (2, 3, "Verify user & password_hash", False),
            (3, 2, "User document", True),
            (2, 1, "Set Auth Cookie + GET /getme", True),
            (0, 1, "Upload PDF + JD + Self-Desc", False),
            (1, 2, "POST /api/interview/ (FormData)", False),
            (2, 4, "Send parsed text + prompt", False),
            (4, 2, "Structured JSON Report", True),
            (2, 3, "Insert report document", False),
            (2, 1, "Return { reportId }", True),
        ]
    )


def fig_6_6_seq_interview_roadmap():
    draw_sequence(
        "fig_6_6_seq_interview_roadmap.png",
        "Fig. 6.6: Sequence Diagram – Interview Questions & Roadmap Retrieval",
        ["Candidate", "Dashboard.jsx", "Interviewcontext", "FastAPI API", "MongoDB"],
        [
            (0, 1, "Open /dashboard", False),
            (1, 3, "GET /api/interview/reports", False),
            (3, 4, "Query user reports", False),
            (4, 3, "Report summaries[]", True),
            (3, 1, "{ report: [...] }", True),
            (0, 2, "Click report card (:id)", False),
            (2, 3, "GET /api/interview/report/:id", False),
            (3, 4, "Fetch Q&A, skillgap, plan", False),
            (4, 3, "Full report document", True),
            (3, 2, "JSON report payload", True),
            (2, 0, "Render Tech/HR Q&A & Roadmap", True),
        ]
    )


def fig_6_7_activity():
    fig, ax = setup_fig(10.5, 7.5, "Fig. 6.7: Activity Diagram – Complete User & AI Workflow")
    # Start node
    start = patches.Circle((50, 88), 2.2, facecolor=NAVY, edgecolor=NAVY, zorder=4)
    ax.add_patch(start)

    nodes = [
        (35, 74, 30, 8, "Authenticate (Login / Register)", BG_BLUE, NAVY),
        (35, 60, 30, 8, "View Dashboard (/dashboard)", BG_BLUE, NAVY),
        (35, 46, 30, 8, "Upload PDF + JD (/resumeupload)", BG_ORANGE, ORANGE),
        (35, 32, 30, 8, "Parse Text & Invoke Gemini AI", BG_TEAL, TEAL),
        (10, 16, 24, 8, "Review Match Score\n& Skill Gaps", BG_BLUE, BLUE),
        (38, 16, 24, 8, "Practice Tech &\nBehavioral Q&A", BG_BLUE, BLUE),
        (66, 16, 24, 8, "Follow Day-Wise\nPrep Roadmap", BG_BLUE, BLUE),
    ]
    for x, y, w, h, t, fc, ec in nodes:
        draw_box(ax, x, y, w, h, t, "", fc=fc, ec=ec, fs=8.5)

    draw_arrow(ax, 50, 85.5, 50, 82.5)
    draw_arrow(ax, 50, 73.5, 50, 68.5)
    draw_arrow(ax, 50, 59.5, 50, 54.5)
    draw_arrow(ax, 50, 45.5, 50, 40.5)
    draw_arrow(ax, 42, 31.5, 22, 24.5)
    draw_arrow(ax, 50, 31.5, 50, 24.5)
    draw_arrow(ax, 58, 31.5, 78, 24.5)

    # End node
    end_outer = patches.Circle((50, 6), 2.5, facecolor="white", edgecolor=NAVY, linewidth=1.8, zorder=4)
    end_inner = patches.Circle((50, 6), 1.5, facecolor=NAVY, edgecolor=NAVY, zorder=5)
    ax.add_patch(end_outer)
    ax.add_patch(end_inner)
    draw_arrow(ax, 22, 15.5, 48, 7.5)
    draw_arrow(ax, 50, 15.5, 50, 8.8)
    draw_arrow(ax, 78, 15.5, 52, 7.5)

    fig.savefig(os.path.join(OUT_DIR, "fig_6_7_activity.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_3_1_pipeline()
    fig_4_1_architecture()
    fig_6_1_use_case()
    fig_6_2_dfd_level0()
    fig_6_3_dfd_level1()
    fig_6_4_er_schema()
    fig_6_5_seq_auth_upload()
    fig_6_6_seq_interview_roadmap()
    fig_6_7_activity()
    print("Generated all 9 diagrams in", OUT_DIR)
