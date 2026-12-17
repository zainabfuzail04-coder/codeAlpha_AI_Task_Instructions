# 🌊 CodeAlpha_LanguageTranslationTool

**LingoWave AI Translator** is a modern web-based language translation tool built for the **CodeAlpha Artificial Intelligence Internship – Task 1**.

Users enter text, pick the source and target languages, and get the translated text instantly using the **MyMemory Translation API**.

## ✨ Features

- Text input with a live character counter (max 5,000 characters)
- Source and target language dropdowns with search and flags (25+ languages)
- Real-time translation through a REST translation API
- Swap languages button
- **Copy** translation to clipboard
- **Text-to-Speech** using the Web Speech API
- Voice input (microphone) in supported browsers
- Download translation as a `.txt` file
- Translation history and favorites (saved in `localStorage`)
- Dashboard statistics (total translations, favorites, languages used)
- Dark / Light theme and collapsible sidebar
- Fully responsive (mobile, tablet, desktop)
- Error handling for empty input, network errors, timeouts and API limits

## 🛠️ Technologies Used

- HTML5, CSS3, Vanilla JavaScript (ES6+)
- MyMemory Translation API
- Web Speech API (Speech Synthesis and Recognition)
- Font Awesome, Google Fonts

## 📁 Project Structure

```
CodeAlpha_LanguageTranslationTool/
├── index.html    # UI layout
├── style.css     # Styling and themes
├── script.js     # Translation logic, history, TTS, theme
└── README.md
```

## 🚀 How to Run

No installation is needed.

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/CodeAlpha_LanguageTranslationTool.git
   cd CodeAlpha_LanguageTranslationTool
   ```
2. Open `index.html` in your browser.
   (Optional: use the VS Code **Live Server** extension.)

## ⚙️ How It Works

1. The user types text and selects the source and target languages.
2. `script.js` splits long text into chunks (the API accepts about 500 bytes per request).
3. Each chunk is sent to `https://api.mymemory.translated.net/get`.
4. The responses are joined and the translated text is shown on screen.

> **Tip:** Set your email in `API_EMAIL` inside `script.js` to raise the free daily limit of MyMemory.

## 🌍 Supported Languages

English, Urdu, Hindi, Arabic, French, Spanish, German, Chinese, Turkish, Portuguese, Russian, Japanese, Korean, Italian, Bengali, Punjabi, Persian, Indonesian, Malay, Dutch, Swedish, Polish, Vietnamese, Thai, Greek, Hebrew.

## 👤 Author

**Your Name**
CodeAlpha AI Internship – Task 1
LinkedIn: <your-linkedin-link>
