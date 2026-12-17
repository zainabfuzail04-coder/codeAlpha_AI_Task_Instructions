# 🤖 CodeAlpha AI Internship – Tasks

This repository contains my work for the **Artificial Intelligence Internship at [CodeAlpha](https://www.codealpha.tech)**.
I completed **3 out of the 4** assigned tasks. Each task has its own GitHub repository with the full source code.

## 👩‍💻 Intern

**Zainab Fuzail**
🔗 LinkedIn: [zainab-fuzail](https://www.linkedin.com/in/zainab-fuzail-977b18331/)
💻 GitHub: [zainabfuzail04-coder](https://github.com/zainabfuzail04-coder)

## ✅ Completed Tasks

| # | Task | Repository | Tech Stack |
|---|------|-----------|------------|
| 1 | Language Translation Tool | [CodeAlpha_LanguageTranslationTool](https://github.com/zainabfuzail04-coder/CodeAlpha_LanguageTranslationTool) | HTML, CSS, JavaScript, MyMemory API |
| 2 | Chatbot for FAQs | [CodeAlpha_FAQChatbot](https://github.com/zainabfuzail04-coder/CodeAlpha_FAQChatbot) | Python, Flask, SQLite, NLP, Gemini API |
| 4 | Object Detection and Tracking | [CodeAlpha_ObjectDetectionTracking](https://github.com/zainabfuzail04-coder/CodeAlpha_ObjectDetectionTracking) | Python, YOLOv8, SORT, OpenCV, Streamlit |

---

## 🌊 Task 1: Language Translation Tool

**LingoWave AI Translator** is a web app where users enter text, choose the source and target languages, and get the translated text instantly.

**Key features**
- Translation between 25+ languages using the MyMemory Translation API
- Language search dropdowns with flags and a swap button
- Copy button and Text-to-Speech (Web Speech API)
- Voice input, download as `.txt`
- Translation history and favorites saved in `localStorage`
- Dark / Light theme and responsive design

**Run:** open `index.html` in a browser. No installation needed.

---

## 🤖 Task 2: Chatbot for FAQs

**IntelliBot** is a hybrid FAQ chatbot. It preprocesses the user's question (lowercasing, tokenization, stop-word removal), matches it with the most similar stored FAQ, and displays the best answer. If no FAQ matches, it searches uploaded documents and can fall back to Google Gemini AI.

**Key features**
- Typo-tolerant FAQ matching with similarity scoring
- Chat UI with history, copy, regenerate and feedback buttons
- Admin panel: FAQ management, Knowledge Base (TXT, PDF, DOCX), analytics, categories, feedback, settings
- Secure login with password hashing and CSRF protection

**Run:**
```bash
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000. The chatbot works with FAQs even without a Gemini API key.

---

## 🎯 Task 4: Object Detection and Tracking

A real-time dashboard that detects objects with a pre-trained **YOLOv8** model and tracks them with the **SORT** algorithm (Kalman Filter + Hungarian Algorithm). Each object gets a unique ID.

**Key features**
- Webcam or uploaded video input (OpenCV)
- Bounding boxes with labels, confidence scores and tracking IDs
- Motion trails and adjustable detection and tracker settings
- Live metrics (FPS, objects in frame, unique IDs) and snapshot export

**Run:**
```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## 🛠️ Technologies Used

- **Languages:** Python, JavaScript, HTML, CSS
- **Frameworks and libraries:** Flask, SQLAlchemy, Streamlit, OpenCV, Ultralytics YOLOv8, NumPy, SciPy, Pandas
- **APIs:** MyMemory Translation API, Google Gemini API, Web Speech API

## 📌 Internship Details

- **Company:** CodeAlpha
- **Domain:** Artificial Intelligence
- **Tasks completed:** 3 (Task 1, Task 2, Task 4)

## 🙏 Acknowledgement

Thank you to **CodeAlpha** for this hands-on internship opportunity in AI and real-time data processing. #CodeAlpha

## 📬 Connect with Me

- LinkedIn: https://www.linkedin.com/in/zainab-fuzail-977b18331/
- GitHub: https://github.com/zainabfuzail04-coder
