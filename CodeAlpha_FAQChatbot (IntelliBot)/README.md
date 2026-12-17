# 🤖 CodeAlpha_FAQChatbot (IntelliBot)

**IntelliBot** is an AI-powered FAQ chatbot built for the **CodeAlpha Artificial Intelligence Internship – Task 2**.

It uses a hybrid approach. The chatbot first matches the user's question against stored FAQs using NLP text preprocessing and similarity matching. If there is no good match, it searches uploaded documents and, when configured, falls back to **Google Gemini AI**.

## ✨ Features

**Chatbot**
- Text preprocessing: lowercasing, punctuation removal, tokenization, stop-word removal (English and Roman Urdu)
- Typo-tolerant FAQ matching with similarity scoring
- Best matching answer is shown as the chatbot reply
- Knowledge Base search over uploaded `.txt`, `.pdf` and `.docx` files
- Optional Gemini AI fallback for questions not covered by FAQs
- Chat UI with conversation history, suggested prompts, copy answer, regenerate and helpful / not helpful feedback

**Admin panel**
- Secure login (password hashing, HTTP-only cookies, CSRF protection)
- Dashboard and analytics with Chart.js
- FAQ management: add, edit, delete, search, filter, import and export (JSON/CSV)
- Knowledge Base, Categories, Conversations, Feedback and Settings pages
- Light / Dark mode

## 🛠️ Technologies Used

- Python, Flask, Flask-SQLAlchemy, SQLite
- NLP: custom tokenizer and fuzzy similarity matching (`difflib`)
- Google Gemini API (`google-genai`)
- `pypdf` and `python-docx` for document parsing
- HTML, CSS, JavaScript, Chart.js
- `pytest` for testing

## 📁 Project Structure

```
CodeAlpha_FAQChatbot/
├── app.py                  # Flask entry point
├── config.py               # App configuration
├── models.py               # Database models
├── requirements.txt
├── .env.example            # Environment variables template
├── database/               # DB setup (SQLite file is created here)
├── routes/                 # Pages, API and auth routes
├── services/
│   ├── faq_service.py      # Text preprocessing and FAQ matching
│   ├── knowledge_service.py# Document parsing and retrieval
│   ├── gemini_service.py   # Gemini AI integration
│   ├── hybrid_chat_service.py
│   ├── analytics_service.py
│   └── auth_service.py
├── templates/              # HTML pages
├── static/                 # CSS, JS, images
├── uploads/                # Uploaded documents
└── tests/test_intellibot.py
```

## 🚀 Installation and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/CodeAlpha_FAQChatbot.git
   cd CodeAlpha_FAQChatbot
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Linux / macOS
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create your `.env` file from the template:
   ```bash
   copy .env.example .env       # Windows
   cp .env.example .env         # Linux / macOS
   ```
5. Edit `.env` and set a strong `SECRET_KEY`. Optionally add your `GEMINI_API_KEY` (get one at https://aistudio.google.com/apikey). The chatbot works with FAQs even without a key.
6. Run the app:
   ```bash
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

**Default admin login (first run only):** `admin` / `Admin@123`. Change the password from the Settings page after logging in.

## 🧪 Run Tests

```bash
pytest
```

## ⚙️ How It Works

1. The user's question is cleaned and tokenized.
2. It is compared with every stored FAQ question using similarity scoring.
3. If a good match is found, the stored answer is displayed.
4. Otherwise the Knowledge Base is searched, and then Gemini AI is used if an API key is configured.
5. Every conversation and feedback is saved for analytics.

## 🔐 Security Note

Never commit your `.env` file. It is already listed in `.gitignore`.

## 👤 Author

**Your Name**
CodeAlpha AI Internship – Task 2
LinkedIn: <your-linkedin-link>
