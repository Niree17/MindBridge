# 🧠 MindBridge — AI-Powered Mental Wellness Companion

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/Google%20Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white"/>
  <img src="https://img.shields.io/badge/HuggingFace-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black"/>
  <img src="https://img.shields.io/badge/DeepFace-FF6B6B?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
</p>

<p align="center">
  <b>A multi-modal AI system that detects early mental health distress in college students by analyzing text, facial expressions, and voice tone simultaneously.</b>
</p>

<p align="center">
  🌐 <a href="https://huggingface.co/spaces/Nireekshanach/MindBridge"><b>Live Demo →</b></a>
</p>

---

## 🎯 Problem Statement

In India, **1 in 5 college students** suffers from anxiety or depression. However, **80% never seek help** due to stigma, lack of awareness, or financial barriers. There is no passive, non-intrusive way for students to monitor their own mental health daily.

**MindBridge** solves this by providing a free, private, AI-powered daily wellness check-in that takes less than 2 minutes.

---

## ✨ Features

- 📝 **Text Analysis** — Sentiment detection + cognitive distortion identification using DistilBERT
- 📸 **Facial Emotion Detection** — Real-time emotion classification using DeepFace (7 emotions)
- 🎤 **Voice Tone Analysis** — Energy, pitch, speech rate analysis using Librosa
- 🧠 **Multi-Modal Fusion** — Weighted combination of all 3 signals for accurate wellness score
- 🤖 **Gemini AI Response** — Personalized, compassionate micro-interventions via Gemini 2.5 Flash
- 📊 **Mood Trend Tracking** — SQLite-powered daily mood history with interactive charts
- 🆘 **Crisis Detection** — Automatic alert with helpline numbers when score drops critically low
- 🌐 **Multi-Language** — Supports English, Telugu (తెలుగు), Hindi (हिंदी), Tamil (தமிழ்)
- 🔒 **Privacy First** — No raw photos or audio stored, only wellness scores saved

---

## 🏗️ System Architecture

```
User Input (3 Channels)
        │
        ├── 📝 Text Journal
        │       └── DistilBERT Sentiment + Distortion Detection
        │               └── Text Wellness Score (weight: 45%)
        │
        ├── 📸 Webcam Selfie  
        │       └── DeepFace Emotion Classification
        │               └── Face Wellness Score (weight: 30%)
        │
        └── 🎤 Voice Note
                └── Librosa Feature Extraction (MFCCs, Pitch, Energy)
                        └── Voice Wellness Score (weight: 25%)
                                │
                        ┌───────▼────────┐
                        │  Fusion Layer  │
                        │ Weighted Score │
                        └───────┬────────┘
                                │
                        ┌───────▼────────┐
                        │  Gemini 2.5    │
                        │  Flash API     │
                        │  Personalized  │
                        │  Response      │
                        └───────┬────────┘
                                │
                        ┌───────▼────────┐
                        │  SQLite DB     │
                        │  Mood Trend    │
                        │  History       │
                        └────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit |
| **Text Analysis** | HuggingFace Transformers (DistilBERT) |
| **Face Analysis** | DeepFace + OpenCV |
| **Voice Analysis** | Librosa + SoundFile |
| **LLM** | Google Gemini 2.5 Flash API |
| **Database** | SQLite3 |
| **Deployment** | Hugging Face Spaces (Docker) |
| **Development** | Google Colab (T4 GPU) |

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.11
- Gemini API Key (free from [aistudio.google.com](https://aistudio.google.com))

### Installation

```bash
# Clone the repository
git clone https://github.com/Nireekshanach/MindBridge.git
cd MindBridge

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the root directory:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

### Run the App

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
MindBridge/
│
├── app.py                      # Main Streamlit application
├── Dockerfile                  # Docker configuration for HF Spaces
├── requirements.txt            # Python dependencies
├── README.md
│
├── modules/
│   ├── text_analysis.py        # Sentiment + distortion detection
│   ├── face_analysis.py        # Facial emotion classification
│   ├── voice_analysis.py       # Voice feature extraction
│   └── fusion.py               # Multi-modal score fusion + Gemini
│
└── database/
    └── wellness.db             # SQLite mood history database
```

---

## 🧪 How It Works

### 1. Text Analysis
- Uses **DistilBERT** fine-tuned on SST-2 for sentiment classification
- Custom keyword-based **cognitive distortion detector** (5 distortion types)
- Wellness score calculated from sentiment + distortion penalty

### 2. Facial Emotion Detection
- **DeepFace** library with pre-trained facial expression model
- Detects 7 emotions: happy, sad, angry, neutral, fear, surprise, disgust
- Maps dominant emotion to wellness score

### 3. Voice Analysis
- **Librosa** extracts MFCCs, pitch, energy, tempo, zero-crossing rate
- Rule-based scoring from acoustic features
- Low energy + low pitch = potential depression signal

### 4. Multi-Modal Fusion
```python
final_score = (text_score * 0.45) + (face_score * 0.30) + (voice_score * 0.25)
```

### 5. Gemini AI Response
- Sends all 3 scores + journal text to Gemini 2.5 Flash
- Prompts for empathetic, personalized micro-interventions
- Detects mismatches between modalities (e.g., sad text but happy face)

---

## 📊 Wellness Score Interpretation

| Score | Status | Meaning |
|---|---|---|
| 8 - 10 | 🌟 Thriving | Excellent mental wellness |
| 6 - 8 | 😊 Doing Well | Good, minor stress |
| 4 - 6 | 😐 Struggling Slightly | Needs attention |
| 2 - 4 | 😔 Needs Support | Reach out for help |
| 0 - 2 | 🆘 Crisis Alert | Immediate support needed |

---

## 🌐 Multi-Language Support

| Language | Script |
|---|---|
| English | Latin |
| Telugu | తెలుగు |
| Hindi | हिंदी |
| Tamil | தமிழ் |

---

## 👩‍💻 Developer

**Nireekshana**
- 🎓 B.Tech CSE (AI/ML) — MLR Institute of Technology, Hyderabad (2026)
- 💼 [LinkedIn](https://linkedin.com/in/your-profile)
- 🐙 [GitHub](https://github.com/Nireekshanach)

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgements

- [DeepFace](https://github.com/serengil/deepface) — Facial analysis library
- [HuggingFace Transformers](https://huggingface.co/transformers/) — NLP models
- [Google Gemini](https://aistudio.google.com) — LLM API
- [Librosa](https://librosa.org/) — Audio analysis
- [Streamlit](https://streamlit.io/) — Web framework

---

<p align="center">
  Built with ❤️ for student mental wellness | 🔒 Privacy First | 🆓 Free Forever
</p>

<img width="922" height="854" alt="image" src="https://github.com/user-attachments/assets/285d14c9-326e-40f1-91b3-526fa9b59b2d" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/2e57ca1b-ab1e-4066-98a5-dab2b1b0fcd1" />


