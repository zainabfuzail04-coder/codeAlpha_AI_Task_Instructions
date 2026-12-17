# IntelliBot – AI-Powered FAQ & Knowledge Platform

IntelliBot is a modern, full-stack Flask + Google Gemini AI web application featuring a hybrid FAQ + Knowledge Base + Gemini AI engine, persistent SQLite storage via SQLAlchemy, interactive Chart.js analytics, and a responsive SaaS admin console.

## Key Features

- **Hybrid AI Chat Engine**:
  1. Searches the curated SQLite FAQ database using fuzzy NLP + typo-tolerant matching.
  2. Searches uploaded Knowledge Base documents (`.txt`, `.pdf`, `.docx`, or manual entries) for grounded context.
  3. Routes general knowledge, programming, science, educational, business, and multilingual (English, Urdu, Roman Urdu) questions—as well as follow-up turns—to Google Gemini AI via the official `google-genai` SDK.
  4. Never fabricates AI answers when the API key is missing or the service is unavailable.
- **ChatGPT-Style Chat Interface**:
  - Conversation history sidebar, new/clear chat, suggested prompts, markdown & code-block rendering, copy answer, regenerate answer, helpful/not helpful feedback buttons, timestamps, and auto-scroll.
- **Full Admin Suite**:
  - **Dashboard** & **Analytics**: Real database KPIs and interactive Chart.js charts (daily, weekly, monthly activity, response sources, categories, satisfaction score).
  - **All FAQs**: Full CRUD, search, category/status filters, sorting, pagination, and JSON/CSV import & export.
  - **Knowledge Base**: Upload TXT, PDF, and DOCX files with automatic text extraction, plus manual knowledge editing and search.
  - **Categories**, **Conversations**, **Feedback**, and **Settings** (profile, password update, chatbot parameters, light/dark mode, and server-side `.env` Gemini key & model configuration).
- **Security**:
  - Admin authentication with Werkzeug password hashing, HTTP-only session cookies, CSRF protection on all state-changing routes, safe file upload validation, and server-only `.env` secret management.

## Project Structure

```text
├── app.py                     # Flask application factory & entry point
├── config.py                  # Environment & app configuration
├── models.py                  # SQLAlchemy database models
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── database/
│   └── db.py                  # SQLite initialization, default settings & starter FAQs
├── services/
│   ├── auth_service.py        # Session auth & CSRF helpers
│   ├── faq_service.py         # Hybrid NLP & fuzzy FAQ matching
│   ├── gemini_service.py      # Official google-genai SDK integration
│   ├── knowledge_service.py   # TXT/PDF/DOCX extraction & chunk retrieval
│   ├── hybrid_chat_service.py # Chat orchestration & conversation memory
│   └── analytics_service.py   # Real-time SQLAlchemy metrics & charts
├── routes/
│   ├── auth.py                # /login & /logout
│   ├── pages.py               # All 9 protected dashboard HTML views
│   └── api.py                 # RESTful JSON APIs
├── templates/                 # Jinja2 HTML templates
├── static/                    # CSS design system, modular JS & SVG brand assets
└── uploads/                   # Uploaded Knowledge Base documents (gitignored)
```

## Setup & Run Locally (Windows PowerShell)

1. **Create and activate a virtual environment (recommended outside the repo, or locally if gitignored):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env` (if not already present) and set your Google Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey):
   ```dotenv
   GEMINI_API_KEY=your_google_gemini_api_key_here
   GEMINI_MODEL=gemini-2.5-flash
   SECRET_KEY=replace-with-a-strong-random-secret
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=Admin@123
   ```

4. **Run the application:**
   ```powershell
   python app.py
   ```
   Open **http://127.0.0.1:5000** in your browser and sign in with your configured admin credentials (`admin` / `Admin@123` by default—change the password under **Settings**).

## Running Tests

```powershell
python -m pytest -v
```
