from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import json
import re
from typing import Any

import bcrypt
import jwt
import pymupdf
from bson import ObjectId
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import get_settings
from app.database import close_db, connect_db, get_db

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(title="ResumeIQ API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    identifier: str
    password: str


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def _create_token(user_id: str, email: str, username: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {
        "sub": user_id,
        "email": email,
        "username": username,
        "exp": exp,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        path="/",
    )


async def get_current_user(request: Request) -> dict[str, Any]:
    token = request.cookies.get("token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail={"message": "Authentication required"})

    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail={"message": "Invalid or expired token"})

    db = get_db()
    user_id = payload.get("sub")
    try:
        doc = await db.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        doc = None
    if not doc:
        raise HTTPException(status_code=401, detail={"message": "User not found"})

    return {
        "id": str(doc["_id"]),
        "username": doc.get("username") or doc.get("full_name", ""),
        "email": doc.get("email", ""),
    }


@app.get("/api/health")
async def health_check():
    db = get_db()
    await db.command("ping")
    return {"status": "ok", "db": "connected"}


@app.post("/api/auth/register")
async def register(body: RegisterRequest, response: Response):
    db = get_db()
    email = body.email.strip().lower()
    username = body.username.strip()
    if not email or not username or not body.password:
        raise HTTPException(status_code=400, detail={"message": "All fields are required"})

    existing = await db.users.find_one({"$or": [{"email": email}, {"username": username}]})
    if existing:
        raise HTTPException(status_code=409, detail={"message": "User already exists"})

    now = datetime.now(timezone.utc)
    result = await db.users.insert_one(
        {
            "email": email,
            "username": username,
            "full_name": username,
            "password_hash": _hash_password(body.password),
            "created_at": now,
            "updated_at": now,
        }
    )
    user_id = str(result.inserted_id)
    token = _create_token(user_id, email, username)
    _set_auth_cookie(response, token)
    return {"message": "register successful", "token": token}


@app.post("/api/auth/login")
async def login(body: LoginRequest, response: Response):
    db = get_db()
    identifier = body.identifier.strip()
    if not identifier or not body.password:
        raise HTTPException(status_code=400, detail={"message": "Identifier and password are required"})

    user = await db.users.find_one(
        {"$or": [{"email": identifier.lower()}, {"username": identifier}]}
    )
    if not user or not _verify_password(body.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail={"message": "Invalid credentials"})

    user_id = str(user["_id"])
    username = user.get("username") or user.get("full_name", "")
    token = _create_token(user_id, user["email"], username)
    _set_auth_cookie(response, token)
    return {"message": "login successful", "token": token}


@app.get("/api/auth/getme")
async def get_me(user: dict[str, Any] = Depends(get_current_user)):
    return {"rows": [user]}


@app.get("/api/auth/logout")
async def logout(response: Response):
    response.delete_cookie(key="token", path="/")
    return {"message": "logged out"}


def _extract_pdf_text(data: bytes) -> str:
    doc = pymupdf.open(stream=data, filetype="pdf")
    try:
        return "\n".join(page.get_text("text") for page in doc).strip()
    finally:
        doc.close()


def _clamp_score(value: Any, default: int = 0) -> int:
    try:
        return max(0, min(100, int(round(float(value)))))
    except (TypeError, ValueError):
        return default


def _clean_str_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _clean_qa_list(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        return []
    cleaned = []
    for item in value:
        if isinstance(item, dict) and item.get("question"):
            cleaned.append(
                {
                    "question": str(item.get("question", "")).strip(),
                    "intention": str(item.get("intention", "")).strip(),
                    "answer": str(item.get("answer", "")).strip(),
                }
            )
    return cleaned


def _clean_interview_ai_data(raw: Any) -> dict[str, Any]:
    data = raw if isinstance(raw, dict) else {}

    skillgap = []
    for item in data.get("skillgap", []) if isinstance(data.get("skillgap"), list) else []:
        if isinstance(item, dict) and item.get("skill"):
            sev = str(item.get("severity", "medium")).strip().lower()
            if sev not in {"low", "medium", "high"}:
                sev = "medium"
            skillgap.append({"skill": str(item["skill"]).strip(), "severity": sev})

    kw_raw = data.get("keywordMatch") if isinstance(data.get("keywordMatch"), dict) else {}
    keyword_match = {
        "matched": _clean_str_list(kw_raw.get("matched")),
        "missing": _clean_str_list(kw_raw.get("missing")),
    }

    section_breakdown = []
    for item in data.get("sectionBreakdown", []) if isinstance(data.get("sectionBreakdown"), list) else []:
        if isinstance(item, dict) and item.get("section"):
            section_breakdown.append(
                {
                    "section": str(item["section"]).strip(),
                    "strengths": _clean_str_list(item.get("strengths")),
                    "weaknesses": _clean_str_list(item.get("weaknesses")),
                }
            )

    resume_suggestions = []
    for item in data.get("resumeSuggestions", []) if isinstance(data.get("resumeSuggestions"), list) else []:
        if isinstance(item, dict) and (item.get("improved") or item.get("original")):
            resume_suggestions.append(
                {
                    "original": str(item.get("original", "")).strip(),
                    "improved": str(item.get("improved", "")).strip(),
                    "reason": str(item.get("reason", "")).strip(),
                }
            )

    prep_plan = []
    for i, day in enumerate(data.get("preparationplan", []) if isinstance(data.get("preparationplan"), list) else []):
        if not isinstance(day, dict):
            continue
        tasks = [
            {"task": str(t["task"]).strip()}
            if isinstance(t, dict) and "task" in t
            else {"task": str(t).strip()}
            for t in (day.get("tasks") if isinstance(day.get("tasks"), list) else [])
            if str(t).strip()
        ]
        prep_plan.append(
            {
                "day": str(day.get("day", i + 1)),
                "focus": str(day.get("focus", "")).strip(),
                "tasks": tasks,
                "resources": _clean_str_list(day.get("resources")),
            }
        )

    return {
        "matchScore": _clamp_score(data.get("matchScore"), 0),
        "atsScore": _clamp_score(data.get("atsScore"), 0),
        "skillgap": skillgap,
        "keywordMatch": keyword_match,
        "sectionBreakdown": section_breakdown,
        "resumeSuggestions": resume_suggestions,
        "technicalquestions": _clean_qa_list(data.get("technicalquestions")),
        "behavioralquestions": _clean_qa_list(data.get("behavioralquestions")),
        "preparationplan": prep_plan,
    }


def _get_gemini_client():
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
        raise RuntimeError("GEMINI_API_KEY is not configured")
    from google import genai
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def _generate_with_gemini(resume_text: str, self_description: str, job_description: str) -> dict[str, Any]:
    from google.genai import types

    client = _get_gemini_client()
    prompt = f"""Analyze the candidate resume against the job description and return ONLY valid JSON.
Resume:
{resume_text[:8000]}

Self Description:
{self_description[:1500]}

Job Description:
{job_description[:4000]}

Return JSON with this exact schema:
{{
  "matchScore": 0,
  "atsScore": 0,
  "skillgap": [{{"skill": "...", "severity": "low|medium|high"}}],
  "keywordMatch": {{
    "matched": ["..."],
    "missing": ["..."]
  }},
  "sectionBreakdown": [
    {{"section": "Summary|Skills|Experience|Projects|Education", "strengths": ["..."], "weaknesses": ["..."]}}
  ],
  "resumeSuggestions": [
    {{"original": "...", "improved": "...", "reason": "..."}}
  ],
  "technicalquestions": [{{"question": "...", "intention": "...", "answer": "..."}}],
  "behavioralquestions": [{{"question": "...", "intention": "...", "answer": "..."}}],
  "preparationplan": [{{"day": "1", "focus": "...", "tasks": [{{"task": "..."}}], "resources": ["..."]}}]
}}
Rules:
- matchScore and atsScore must be integers 0 to 100.
- Generate 5 to 8 technical questions and 5 to 8 behavioral questions with model answer outlines.
- Generate at least 7 days in preparationplan, each with concrete tasks and 1 to 3 learning resources.
- Provide 3 to 5 specific bullet-level resumeSuggestions grounded in the candidate's actual resume.
- severity must be exactly "low", "medium", or "high"."""

    resp = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    raw_text = (resp.text or "").strip()
    raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text)
    return _clean_interview_ai_data(json.loads(raw_text))


@app.post("/api/interview/")
async def create_interview_report(
    jobdescription: str = Form(...),
    selfdescription: str = Form(...),
    resume: UploadFile = File(...),
    user: dict[str, Any] = Depends(get_current_user),
):
    pdf_bytes = await resume.read()
    try:
        resume_text = _extract_pdf_text(pdf_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail={"message": f"Failed to parse PDF: {exc}"})

    try:
        ai_data = _generate_with_gemini(resume_text, selfdescription, jobdescription)
    except Exception as exc:
        raise HTTPException(status_code=502, detail={"message": f"AI generation failed: {exc}"})

    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user["id"],
        "jobDesciption": jobdescription,
        "selfDescription": selfdescription,
        "resume": resume_text,
        "matchScore": ai_data["matchScore"],
        "atsScore": ai_data["atsScore"],
        "skillgap": ai_data["skillgap"],
        "keywordMatch": ai_data["keywordMatch"],
        "sectionBreakdown": ai_data["sectionBreakdown"],
        "resumeSuggestions": ai_data["resumeSuggestions"],
        "technicalquestions": ai_data["technicalquestions"],
        "behavioralquestions": ai_data["behavioralquestions"],
        "preparationplan": ai_data["preparationplan"],
        "created_at": now,
    }
    db = get_db()
    result = await db.interview_reports.insert_one(doc)
    return {"reportId": str(result.inserted_id)}


@app.get("/api/interview/reports")
async def list_interview_reports(user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    cursor = db.interview_reports.find({"user_id": user["id"]}).sort("created_at", -1)
    reports = []
    async for doc in cursor:
        created_at = doc.get("created_at")
        reports.append(
            {
                "sno": str(doc["_id"]),
                "jobDesciption": doc.get("jobDesciption", ""),
                "selfDescription": doc.get("selfDescription", ""),
                "matchScore": doc.get("matchScore", 0),
                "atsScore": doc.get("atsScore", 0),
                "createdAt": created_at.isoformat() if isinstance(created_at, datetime) else None,
            }
        )
    return {"report": reports}


@app.get("/api/interview/report/{report_id}")
async def get_interview_report(report_id: str, user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    try:
        oid = ObjectId(report_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid report ID"})

    doc = await db.interview_reports.find_one({"_id": oid, "user_id": user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail={"message": "Report not found"})

    return {
        "report": {
            "sno": str(doc["_id"]),
            "matchScore": doc.get("matchScore", 0),
            "atsScore": doc.get("atsScore", 0),
            "jobDesciption": doc.get("jobDesciption", ""),
            "selfDescription": doc.get("selfDescription", ""),
        },
        "atsScore": doc.get("atsScore", 0),
        "skillgap": doc.get("skillgap", []),
        "keywordMatch": doc.get("keywordMatch", {"matched": [], "missing": []}),
        "sectionBreakdown": doc.get("sectionBreakdown", []),
        "resumeSuggestions": doc.get("resumeSuggestions", []),
        "technicalquestions": doc.get("technicalquestions", []),
        "behavioralquestions": doc.get("behavioralquestions", []),
        "preparationplan": doc.get("preparationplan", []),
    }


@app.delete("/api/interview/report/{report_id}")
async def delete_interview_report(report_id: str, user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    try:
        oid = ObjectId(report_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid report ID"})

    result = await db.interview_reports.delete_one({"_id": oid, "user_id": user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail={"message": "Report not found"})
    return {"message": "Report deleted"}


class ResumeMakerPayload(BaseModel):
    title: str = "Untitled Resume"
    personalInfo: dict[str, Any] = {}
    summary: str = ""
    education: list[dict[str, Any]] = []
    experience: list[dict[str, Any]] = []
    projects: list[dict[str, Any]] = []
    skills: list[str] = []
    certifications: list[str] = []
    links: dict[str, Any] = {}
    suggestedNotes: list[str] = []


class TailorResumePayload(BaseModel):
    resume: ResumeMakerPayload
    jobDescription: str


def _serialize_built_resume(doc: dict[str, Any]) -> dict[str, Any]:
    created_at = doc.get("created_at")
    updated_at = doc.get("updated_at")
    return {
        "id": str(doc["_id"]),
        "title": doc.get("title", "Untitled Resume"),
        "personalInfo": doc.get("personalInfo", {}),
        "summary": doc.get("summary", ""),
        "education": doc.get("education", []),
        "experience": doc.get("experience", []),
        "projects": doc.get("projects", []),
        "skills": doc.get("skills", []),
        "certifications": doc.get("certifications", []),
        "links": doc.get("links", {}),
        "suggestedNotes": doc.get("suggestedNotes", []),
        "createdAt": created_at.isoformat() if isinstance(created_at, datetime) else None,
        "updatedAt": updated_at.isoformat() if isinstance(updated_at, datetime) else None,
    }


@app.post("/api/resume-maker/generate")
async def generate_resume_with_ai(
    body: ResumeMakerPayload,
    user: dict[str, Any] = Depends(get_current_user),
):
    from google.genai import types

    try:
        client = _get_gemini_client()
        prompt = f"""Polish this resume data into ATS-friendly, concise, action-verb-driven content.
STRICT RULES:
- Do NOT invent companies, roles, dates, metrics, degrees, or skills the user did not provide.
- Only quantify results if the user provided numbers; otherwise keep impact factual.
- If you suggest an optional improvement or metric placeholder, put it in "suggestedNotes" so the user can review it.
- Return ONLY valid JSON matching this schema:
{{
  "summary": "...",
  "experience": [
    {{
      "company": "...",
      "role": "...",
      "duration": "...",
      "bullets": ["..."]
    }}
  ],
  "projects": [
    {{
      "name": "...",
      "technologies": "...",
      "bullets": ["..."]
    }}
  ],
  "skills": ["..."],
  "suggestedNotes": ["Suggested: ..."]
}}

User Resume Input:
{json.dumps(body.model_dump(), ensure_ascii=False)[:9000]}"""

        resp = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        raw_text = (resp.text or "").strip()
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text)
        ai_data = json.loads(raw_text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail={"message": f"AI generation failed: {exc}"})

    return {
        "summary": str(ai_data.get("summary", body.summary)).strip(),
        "experience": ai_data.get("experience", body.experience)
        if isinstance(ai_data.get("experience"), list)
        else body.experience,
        "projects": ai_data.get("projects", body.projects)
        if isinstance(ai_data.get("projects"), list)
        else body.projects,
        "skills": _clean_str_list(ai_data.get("skills")) or body.skills,
        "suggestedNotes": _clean_str_list(ai_data.get("suggestedNotes")),
    }


@app.post("/api/resume-maker/tailor")
async def tailor_resume_to_job(
    body: TailorResumePayload,
    user: dict[str, Any] = Depends(get_current_user),
):
    from google.genai import types

    if not body.jobDescription.strip():
        raise HTTPException(status_code=400, detail={"message": "Job description is required"})

    try:
        client = _get_gemini_client()
        prompt = f"""Tailor ONLY the candidate's summary and skills order/phrasing to the job description without inventing new experience or skills they do not have.
Return ONLY valid JSON:
{{
  "summary": "...",
  "skills": ["..."],
  "matchedKeywords": ["..."],
  "missingKeywords": ["..."],
  "suggestedNotes": ["Suggested: ..."]
}}

Candidate Resume:
{json.dumps(body.resume.model_dump(), ensure_ascii=False)[:6000]}

Target Job Description:
{body.jobDescription[:4000]}"""

        resp = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        raw_text = (resp.text or "").strip()
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text)
        ai_data = json.loads(raw_text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail={"message": f"AI tailoring failed: {exc}"})

    return {
        "summary": str(ai_data.get("summary", body.resume.summary)).strip(),
        "skills": _clean_str_list(ai_data.get("skills")) or body.resume.skills,
        "matchedKeywords": _clean_str_list(ai_data.get("matchedKeywords")),
        "missingKeywords": _clean_str_list(ai_data.get("missingKeywords")),
        "suggestedNotes": _clean_str_list(ai_data.get("suggestedNotes")),
    }


@app.get("/api/resume-maker/")
async def list_built_resumes(user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    cursor = db.built_resumes.find({"user_id": user["id"]}).sort("updated_at", -1)
    resumes = []
    async for doc in cursor:
        resumes.append(_serialize_built_resume(doc))
    return {"resumes": resumes}


@app.post("/api/resume-maker/")
async def create_built_resume(
    body: ResumeMakerPayload,
    user: dict[str, Any] = Depends(get_current_user),
):
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user["id"],
        **body.model_dump(),
        "created_at": now,
        "updated_at": now,
    }
    result = await db.built_resumes.insert_one(doc)
    doc["_id"] = result.inserted_id
    return {"id": str(result.inserted_id), "resume": _serialize_built_resume(doc)}


@app.get("/api/resume-maker/{resume_id}")
async def get_built_resume(resume_id: str, user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    try:
        oid = ObjectId(resume_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid resume ID"})
    doc = await db.built_resumes.find_one({"_id": oid, "user_id": user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail={"message": "Resume not found"})
    return {"resume": _serialize_built_resume(doc)}


@app.put("/api/resume-maker/{resume_id}")
async def update_built_resume(
    resume_id: str,
    body: ResumeMakerPayload,
    user: dict[str, Any] = Depends(get_current_user),
):
    db = get_db()
    try:
        oid = ObjectId(resume_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid resume ID"})
    now = datetime.now(timezone.utc)
    result = await db.built_resumes.update_one(
        {"_id": oid, "user_id": user["id"]},
        {"$set": {**body.model_dump(), "updated_at": now}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail={"message": "Resume not found"})
    doc = await db.built_resumes.find_one({"_id": oid, "user_id": user["id"]})
    return {"resume": _serialize_built_resume(doc)}


@app.post("/api/resume-maker/{resume_id}/duplicate")
async def duplicate_built_resume(resume_id: str, user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    try:
        oid = ObjectId(resume_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid resume ID"})
    doc = await db.built_resumes.find_one({"_id": oid, "user_id": user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail={"message": "Resume not found"})
    now = datetime.now(timezone.utc)
    copy_doc = {k: v for k, v in doc.items() if k != "_id"}
    copy_doc["title"] = f"{doc.get('title', 'Untitled Resume')} (Copy)"
    copy_doc["created_at"] = now
    copy_doc["updated_at"] = now
    result = await db.built_resumes.insert_one(copy_doc)
    copy_doc["_id"] = result.inserted_id
    return {"resume": _serialize_built_resume(copy_doc)}


@app.delete("/api/resume-maker/{resume_id}")
async def delete_built_resume(resume_id: str, user: dict[str, Any] = Depends(get_current_user)):
    db = get_db()
    try:
        oid = ObjectId(resume_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"message": "Invalid resume ID"})
    result = await db.built_resumes.delete_one({"_id": oid, "user_id": user["id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail={"message": "Resume not found"})
    return {"message": "Resume deleted"}
