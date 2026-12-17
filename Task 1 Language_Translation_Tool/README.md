# 🌊 LingoWave AI Translator

A premium, modern AI-powered language translation dashboard built for the **CodeAlpha Artificial Intelligence Internship – Task 1: Language Translation Tool**.

Translate text between 25+ languages using the real **MyMemory Translation API**, listen to translations with Text-to-Speech, copy results, and keep a translation history.

## ✨ Features

- Text input panel with live character counter (5000 max)
- Source & target language dropdowns with search and flags
- Real-time translation using the MyMemory Translation API (no fake responses)
- Translate button with loading animation
- Swap languages button
- Copy translation button
- Text-to-Speech (Web Speech API)
- Voice input (microphone) in supported browsers
- Clear text, Download translation (.txt) and Share
- Translation history and favorites saved in `localStorage`
- Dashboard statistics (total translations, saved time, favorites, languages used)
- Dark / Light theme, collapsible sidebar
- Fully responsive (mobile, tablet, desktop)
- Error handling for empty input, network errors, timeouts, API limits and unavailable translations

## 🛠️ Technologies Used

- HTML5
- CSS3 (Grid, Flexbox, animations, CSS variables)
- Vanilla JavaScript (ES6+)
- MyMemory Translation API
- Web Speech API (Speech Synthesis & Recognition)
- Font Awesome icons, Google Fonts (Inter, Noto Nastaliq Urdu)

## 🎨 Color Theme

| Name            | Hex       |
|-----------------|-----------|
| Midnight Indigo | `#10152F` |
| Electric Violet | `#8B5CF6` |
| Neon Cyan       | `#22D3EE` |
| Soft White      | `#F8FAFC` |

## 📁 Folder Structure

```
LingoWave-AI-Translator/
├── index.html
├── style.css
├── script.js
└── README.md
```

## ⚙️ Installation

1. Download or clone the repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/CodeAlpha_LingoWaveAITranslator.git
   ```
2. Open the folder in **VS Code**.
3. Install the **Live Server** extension.

## ▶️ How to Run

1. Open `index.html` in VS Code.
2. Right-click → **Open with Live Server** (or click **Go Live** at the bottom right).
3. The app opens at `http://127.0.0.1:5500`.

An active internet connection is required for translations.

## 🔌 API Information

- **API:** [MyMemory Translation API](https://mymemory.translated.net/doc/spec.php)
- **Endpoint:** `https://api.mymemory.translated.net/get?q=TEXT&langpair=en|ur`
- **Free limit:** ~5,000 characters/day (anonymous), ~50,000 with an email (`de` parameter).
- **Per request limit:** 500 bytes, so long text is automatically split into chunks.
- Set `API_EMAIL` in `script.js` to increase the daily limit.

## 📸 Screenshots

> Add your screenshots here after running the project.

![Dashboard](screenshots/dashboard.png)

## 👨‍💻 Author

Built by **YOUR NAME** as part of the CodeAlpha AI Internship.

## 📄 License

This project is for educational purposes.