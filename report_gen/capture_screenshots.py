"""
Playwright Screenshot Harness for ResumeIQ / Resume-analyser.
Captures 1440x900 screenshots of all key live Frontend views using
route interception for the mid-migration backend API endpoints.
"""

import json
import os
import time
from playwright.sync_api import sync_playwright

OUT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(OUT_DIR, exist_ok=True)
BASE_URL = "http://localhost:5173"

MOCK_USER = {
    "rows": [
        {
            "id": 1,
            "username": "vishalkashyap",
            "email": "vishal.kashyap@kiet.edu",
        }
    ]
}

MOCK_REPORTS_LIST = {
    "report": [
        {
            "sno": 101,
            "jobDesciption": "Full Stack Software Engineer (React / FastAPI / MongoDB)",
            "selfDescription": "MCA student experienced in React 19, Tailwind CSS, Python FastAPI, and Gemini API.",
            "matchScore": 82,
        },
        {
            "sno": 102,
            "jobDesciption": "Backend Python & AI Engineer (FastAPI / Motor / LLMs)",
            "selfDescription": "Built async REST services, PDF/DOCX extraction pipelines, and structured LLM prompts.",
            "matchScore": 68,
        },
        {
            "sno": 103,
            "jobDesciption": "Frontend UI Engineer (React / Vite / Framer Motion)",
            "selfDescription": "Designed responsive glassmorphic dashboards and multi-step interactive workflows.",
            "matchScore": 76,
        },
    ]
}

MOCK_REPORT_DETAIL = {
    "report": {
        "sno": 101,
        "matchScore": 82,
        "jobDesciption": "Full Stack Software Engineer (React / FastAPI / MongoDB)",
    },
    "skillgap": [
        {"skill": "Docker & Containerization", "severity": "medium"},
        {"skill": "Redis Caching", "severity": "low"},
        {"skill": "Automated Pytest / Vitest CI", "severity": "high"},
        {"skill": "MongoDB Aggregation Pipelines", "severity": "medium"},
        {"skill": "REST API Rate Limiting", "severity": "low"},
    ],
    "technicalquestions": [
        {
            "question": "How does FastAPI handle asynchronous I/O with Motor when querying MongoDB?",
            "intention": "Assess understanding of Python asyncio event loops and non-blocking database drivers.",
            "answer": "FastAPI runs on an ASGI server (Uvicorn) using asyncio. Motor wraps PyMongo operations in async coroutines, allowing the event loop to handle concurrent requests while awaiting MongoDB network I/O.",
        },
        {
            "question": "Explain how React Context API prevents prop drilling in multi-view interview workflows.",
            "intention": "Evaluate frontend state architecture choices for nested routes.",
            "answer": "InterviewContext fetches the report once via useParams(:id) and exposes {report, setreport, loading} to Interview.jsx and all nested Outlet routes (TechnicalQuestions, Behavioralquestions, Roadmap).",
        },
        {
            "question": "How do you enforce structured JSON outputs from Google Gemini models?",
            "intention": "Test practical LLM integration reliability and schema validation.",
            "answer": "Use response_mime_type='application/json' alongside a Pydantic/Zod JSON schema definition so the model returns deterministic keys for matchScore, skillgap, questions, and preparationplan.",
        },
        {
            "question": "What security considerations apply when storing JWTs in HTTP-only cookies with CORS?",
            "intention": "Check knowledge of authentication, CSRF, and cross-origin cookie policies.",
            "answer": "Set HttpOnly, SameSite, and Secure flags on cookies, configure explicit CORS_ORIGINS rather than wildcards, and pass withCredentials: true in Axios requests.",
        },
    ],
    "behavioralquestions": [
        {
            "question": "Describe a time you had to refactor or migrate an existing backend architecture.",
            "intention": "Evaluate adaptability, architectural planning, and trade-off analysis.",
            "answer": "Use the STAR method: explain the migration from Node.js/SQLite to FastAPI/MongoDB to support richer nested document schemas (Career Twins, versioned resumes) and async PDF/AI processing.",
        },
        {
            "question": "How do you prioritize tasks when multiple team members work across frontend and backend?",
            "intention": "Assess collaboration, API contract alignment, and ownership.",
            "answer": "Define the REST API contract and JSON schemas upfront (e.g., ARCHITECTURE.md), mock endpoints during parallel UI development, and verify integration with end-to-end test cases.",
        },
        {
            "question": "Tell me about a challenging bug you diagnosed in a React build pipeline.",
            "intention": "Test debugging methodology and root-cause analysis.",
            "answer": "Explain diagnosing a browserslist EPERM error during Vite Babel transformation by tracing parent-directory config traversal and pinning browserslist in Frontend/package.json.",
        },
    ],
    "preparationplan": [
        {
            "day": "1",
            "focus": "Core Python Async & FastAPI Fundamentals",
            "tasks": [
                {"task": "Review ASGI lifecycle, Pydantic v2 validation, and dependency injection"},
                {"task": "Implement /api/auth/register and /api/auth/login with bcrypt & PyJWT"},
            ],
        },
        {
            "day": "2",
            "focus": "MongoDB Schema Design & Motor Indexing",
            "tasks": [
                {"task": "Practice Motor async CRUD operations and compound indexes"},
                {"task": "Design aggregation pipelines for user report history"},
            ],
        },
        {
            "day": "3",
            "focus": "Document Parsing & Gemini AI Prompt Engineering",
            "tasks": [
                {"task": "Test PyMuPDF (fitz) text extraction across multi-column PDFs"},
                {"task": "Refine structured JSON schemas for deterministic skill-gap scoring"},
            ],
        },
        {
            "day": "4",
            "focus": "React 19 State, Routing & Error Boundaries",
            "tasks": [
                {"task": "Audit AuthContext session hydration and ProtectedRoute guards"},
                {"task": "Verify nested Outlet rendering for Interview sub-routes"},
            ],
        },
        {
            "day": "5",
            "focus": "Testing, Pytest & API Contract Verification",
            "tasks": [
                {"task": "Write httpx AsyncClient + pytest tests for auth and upload endpoints"},
                {"task": "Validate CORS headers and cookie handling across localhost origins"},
            ],
        },
    ],
}


def setup_routes(page):
    def handle_api(route):
        url = route.request.url
        if "/api/auth/login" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"message": "login successful"}))
        elif "/api/auth/register" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"message": "register successful"}))
        elif "/api/auth/getme" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps(MOCK_USER))
        elif "/api/auth/logout" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"message": "logged out"}))
        elif "/api/interview/reports" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps(MOCK_REPORTS_LIST))
        elif "/api/interview/report/" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps(MOCK_REPORT_DETAIL))
        elif "/api/interview/" in url:
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"reportId": 101}))
        else:
            route.continue_()

    page.route("http://localhost:3000/api/**", handle_api)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        setup_routes(page)

        # 1. Login Page
        page.goto(f"{BASE_URL}/login", wait_until="networkidle")
        time.sleep(1.3)
        page.screenshot(path=os.path.join(OUT_DIR, "01_login.png"))

        # 2. Register Page & Authenticate into App
        page.goto(f"{BASE_URL}/register", wait_until="networkidle")
        time.sleep(1.3)
        page.fill('input[name="email"]', "vishal.kashyap@kiet.edu")
        page.fill('input[name="username"]', "vishalkashyap")
        page.fill('input[name="password"]', "SecurePass2026!")
        page.screenshot(path=os.path.join(OUT_DIR, "02_register.png"))

        # Submit Register to populate AuthContext and navigate to Homepage (/)
        page.click('button[class="submitbutton"]')
        page.wait_for_url(f"{BASE_URL}/", timeout=5000)
        time.sleep(0.8)
        page.screenshot(path=os.path.join(OUT_DIR, "03_homepage.png"))

        # 4. Navigate to Dashboard
        page.click('a[href="/dashboard"]')
        page.wait_for_url(f"{BASE_URL}/dashboard", timeout=5000)
        time.sleep(0.8)
        page.screenshot(path=os.path.join(OUT_DIR, "04_dashboard.png"))

        # 5. Navigate to Resume Upload
        page.click('button:has-text("Analyse New Resume")')
        page.wait_for_url(f"{BASE_URL}/resumeupload", timeout=5000)
        time.sleep(0.6)
        page.fill('textarea[name="jobdescription"]', "Full Stack Software Engineer (React / FastAPI / MongoDB) - Build AI-powered SaaS workflows and REST APIs.")
        page.fill('textarea[name="selfdescription"]', "MCA student at KIET Group of Institutions with strong React, Python, FastAPI, and Gemini API experience.")
        page.screenshot(path=os.path.join(OUT_DIR, "05_resume_upload.png"))

        # 6. Go back to Dashboard and open Report 101 -> Technical Questions
        page.goto(f"{BASE_URL}/register", wait_until="networkidle")
        page.fill('input[name="email"]', "vishal.kashyap@kiet.edu")
        page.fill('input[name="username"]', "vishalkashyap")
        page.fill('input[name="password"]', "SecurePass2026!")
        page.click('button[class="submitbutton"]')
        page.wait_for_url(f"{BASE_URL}/", timeout=5000)
        page.click('a[href="/dashboard"]')
        page.wait_for_url(f"{BASE_URL}/dashboard", timeout=5000)
        time.sleep(0.6)
        page.click('text=Full Stack Software Engineer')
        page.wait_for_url(f"{BASE_URL}/interview/101/technicalQuestions", timeout=5000)
        time.sleep(0.8)
        # Expand first technical question
        page.locator("details summary").first.click()
        time.sleep(0.3)
        page.screenshot(path=os.path.join(OUT_DIR, "06_technical_questions.png"))

        # 7. Behavioral Questions
        page.click('a:has-text("Behavioral Questions")')
        page.wait_for_url(f"{BASE_URL}/interview/101/behavioralQuestions", timeout=5000)
        time.sleep(0.5)
        page.locator("details summary").first.click()
        time.sleep(0.3)
        page.screenshot(path=os.path.join(OUT_DIR, "07_behavioral_questions.png"))

        # 8. Learning Roadmap
        page.click('a:has-text("Roadmap")')
        page.wait_for_url(f"{BASE_URL}/interview/101/Roadmap", timeout=5000)
        time.sleep(0.5)
        page.screenshot(path=os.path.join(OUT_DIR, "08_roadmap.png"))

        browser.close()
        print("Captured all 8 screenshots in", OUT_DIR)


if __name__ == "__main__":
    main()
