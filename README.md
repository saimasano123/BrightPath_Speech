# 🎤 BrightPath Speech (TalkMetrics)

An **AI-powered speech therapy assistant** designed to help Speech-Language Pathologists (SLPs), clinicians, and students track pronunciation progress through **interactive speech analysis, scoring, and visualization**.

---

## 🚀 Features

- 🎙️ **Voice Recording** – Record and analyze speech samples in real time.  
- 🤖 **AI Pronunciation Analysis** – Transformer-based models evaluate clarity and accuracy.  
- 💾 **SQLite Database Integration** – Store student data, session history, and therapy goals.  
- 📊 **Progress Visualization** – Built-in analytics dashboard using Plotly and Dash.  
- 🧠 **Data Security** – Designed with FERPA-compliant principles for safe educational use.  

---

## 🧩 Tech Stack

| Category | Technologies |
|-----------|--------------|
| **Backend** | Python (Flask, SQLAlchemy) |
| **AI / ML** | PyTorch, Transformers, Torchaudio |
| **Visualization** | Dash, Plotly |
| **Database** | SQLite |
| **Audio Processing** | PyAudio, SoundFile, SciPy |

---

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/saimasano123/BrightPath_Speech.git
   cd BrightPath_Speech
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # On Windows
   source .venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python init_db.py
   ```

5. **Run the app**
   ```bash
   python app.py
   ```

Then open your browser and visit:  
👉 `http://127.0.0.1:5000/`

---

## 📂 Project Structure

```
BrightPath_Speech/
│
├── app.py                   # Flask entry point
├── models.py                # ORM models
├── audio_recorder.py        # Handles recording logic
├── voice_analyzer.py        # AI-based pronunciation analysis
├── visualization.py         # Dash/Plotly visualization
├── database/                # SQLite database + schema
├── demo_recordings/         # Example recordings
└── requirements.txt         # Python dependencies
```

---

## 🌟 Future Enhancements

- 📱 Add web-based dashboard for remote tracking  
- 🗣️ Support for multilingual speech recognition  
- 📈 Advanced analytics with student progress reports  
- ☁️ Cloud-based database integration  

---

## 🤝 Contributing

Contributions are welcome!  
Feel free to **fork** this repo, open an **issue**, or submit a **pull request**.

---

## 🧾 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

### 💬 Contact

**Maintainer:** Saima Sano  
📧 Email: [your-email@example.com](mailto:your-email@example.com)  
🔗 GitHub: [@saimasano123](https://github.com/saimasano123)

---

## 🛠️ Badges

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
