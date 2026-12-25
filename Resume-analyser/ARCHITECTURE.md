# ResumeIQ – Beyond Resume Analysis: Architecture & Database Schema

## 1. System Architecture

ResumeIQ is a full-stack AI Career Intelligence SaaS platform built with a decoupled client-server architecture:

- **Frontend (`Frontend/`)**: React.js + Vite + Tailwind CSS v4 + Framer Motion + Recharts + Axios.
  - Communicates with FastAPI via REST (`/api/*`) with JWT Bearer authentication.
- **Backend (`Backend/`)**: Python + FastAPI + Uvicorn + Motor (async MongoDB driver).
  - **Document Processing**: `PyMuPDF` (`fitz`) for PDF extraction, `python-docx` for DOCX extraction.
  - **Transparent NLP & Scoring Engine**: Deterministic, explainable rubric + TF-IDF / semantic keyword matching + structural heuristics. Every score is accompanied by its exact formula, sub-score weights, and human-readable rationale.
  - **AI Engine (`google-genai`)**: Google Gemini API for deep Career Twin extraction, Achievement Bullet Rewriting (strictly grounded in user facts), Smart Project Recommendations, Personalized Interview Simulation & Evaluation, and 30/60/90-Day Career Roadmaps.
  - **PDF Report Generator**: `reportlab` generates downloadable executive Career Intelligence PDF reports.
- **Database (`MongoDB`)**: Document-oriented storage for users, digital career twins, versioned resumes, readiness reports, interview sessions, roadmaps, and activity logs.

## 2. MongoDB Collections & Schema

### `users`
- `_id`: ObjectId
- `email`: string (unique, indexed)
- `full_name`: string
- `password_hash`: string (bcrypt/pbkdf2)
- `created_at`: datetime
- `updated_at`: datetime

### `career_twins`
- `_id`: ObjectId
- `user_id`: string (unique, indexed)
- `career_identity`: string (AI-synthesized persona summary)
- `headline`: string
- `target_role`: string
- `education`: list[{ institution, degree, field, year, gpa }]
- `technical_skills`: list[string]
- `soft_skills`: list[string]
- `projects`: list[{ name, description, technologies, impact }]
- `internships`: list[{ company, role, duration, highlights }]
- `certifications`: list[string]
- `experience`: list[{ company, role, duration, highlights }]
- `achievements`: list[string]
- `career_interests`: list[string]
- `updated_at`: datetime

### `resumes`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `version_number`: int
- `label`: string
- `filename`: string
- `file_type`: "pdf" | "docx"
- `target_role`: string
- `raw_text`: string
- `word_count`: int
- `sections`: { summary, skills, experience, projects, education, certifications, achievements }
- `analysis`: {
    `overall_score`: float,
    `rubric_breakdown`: list[{ category, score, max_score, weight, formula, explanation }],
    `section_evaluations`: dict,
    `ats_reality_check`: {
      `score`: float,
      `keyword_coverage_pct`: float,
      `matched_keywords`: list[string],
      `missing_keywords`: list[string],
      `structure_score`: float,
      `readability_score`: float,
      `section_organization`: list[string],
      `disclaimer`: string
    },
    `achievement_audit`: {
      `total_bullets`: int,
      `strong_bullets_count`: int,
      `weak_bullets`: list[{ original, reason, suggested_rewrite, preserved_facts }]
    }
  }
- `created_at`: datetime

### `job_readiness_reports`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `resume_id`: string
- `target_role`: string
- `readiness_score`: float
- `score_explanation`: string
- `existing_skill_matches`: list[string]
- `missing_skills`: list[string]
- `priority_improvements`: list[{ area, priority, reason, action }]
- `radar_data`: list[{ axis, category, user_score, target_score, explanation }]
- `created_at`: datetime

### `project_recommendations`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `target_role`: string
- `missing_skills`: list[string]
- `projects`: list[{
    `name`: string,
    `difficulty`: "Beginner" | "Intermediate" | "Advanced",
    `required_technologies`: list[string],
    `learning_objectives`: list[string],
    `implementation_roadmap`: list[string]
  }]
- `created_at`: datetime

### `interview_sessions`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `resume_id`: string
- `target_role`: string
- `questions`: list[{
    `id`: string,
    `category`: "Technical" | "HR" | "Project" | "Scenario",
    `question`: string,
    `focus_area`: string,
    `user_answer`: string | null,
    `feedback`: { score, strengths, improvements, ideal_points } | null
  }]
- `overall_score`: float | null
- `created_at`: datetime
- `updated_at`: datetime

### `career_roadmaps`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `target_role`: string
- `plan_30`: { focus, skills_to_learn, projects_to_build, topics_to_revise, interview_prep, weekly_milestones }
- `plan_60`: { focus, skills_to_learn, projects_to_build, topics_to_revise, interview_prep, weekly_milestones }
- `plan_90`: { focus, skills_to_learn, projects_to_build, topics_to_revise, interview_prep, weekly_milestones }
- `created_at`: datetime

### `activity_logs`
- `_id`: ObjectId
- `user_id`: string (indexed)
- `action_type`: string
- `title`: string
- `description`: string
- `created_at`: datetime
