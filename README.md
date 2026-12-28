# 🌿 ASHA Mitra AI
### Multilingual AI Healthcare Companion for ASHA Workers

ASHA Mitra AI is a multilingual healthcare assistance platform designed to support India's frontline ASHA (Accredited Social Health Activist) workers.

The project uses Sarvam AI's Indian-language AI technologies to improve healthcare awareness, communication, document processing and follow-up management.

## 🎯 Problem Statement

ASHA workers play an important role in connecting communities with healthcare services. Language barriers, difficulty understanding health documents and managing follow-ups can make their work challenging.

ASHA Mitra AI aims to provide accessible AI-powered tools in Indian languages to support their everyday activities.

## ✨ Key Features

1. **AI Healthcare Assistant**
   - Answers general healthcare awareness questions.
   - Supports multilingual communication.
   - Covers maternal health, child nutrition, vaccination and anaemia awareness.

2. **Health Document Scanner**
   - Upload PDF, JPG and PNG documents.
   - Extracts readable information using Sarvam Vision / Document AI.

3. **Voice Assistant**
   - Converts speech into text.
   - Converts written responses into audio.
   - Supports Indian languages through Sarvam speech technologies.

4. **Language Translation**
   - Translates healthcare awareness messages.
   - Helps communicate information across language barriers.

5. **Medicine & Vaccination Reminders**
   - Create and save follow-up reminders.
   - Organise important dates on the user's device.

6. **ASHA Worker Activity Dashboard**
   - Displays activity counts.
   - Tracks questions, scans, translations and saved reminders locally.

7. **Emergency Help**
   - Provides quick access to India's emergency response number 112.

## 🤖 Sarvam AI Products & Models Used

ASHA Mitra AI integrates the following Sarvam AI products:

| Sarvam Product / Model | Purpose in ASHA Mitra AI |
|---|---|
| Sarvam Chat Completions – `sarvam-105b-conversations` | Multilingual healthcare awareness assistant |
| Saaras – `saaras:v4` | Speech-to-text |
| Bulbul – `bulbul:v4-flash` | Text-to-speech |
| Mayura – `mayura:v1` | Indian language translation |
| Sarvam Vision / Document AI | Healthcare document text extraction |

These products help make the platform more accessible to users communicating in Indian languages.

## 🛠️ Technology Stack

- **Backend:** Python, FastAPI
- **AI Integration:** Sarvam AI APIs and SDK
- **Frontend:** HTML, CSS, JavaScript
- **Speech Processing:** Sarvam Saaras and Bulbul
- **Translation:** Sarvam Mayura
- **Document Processing:** Sarvam Vision / Document AI
- **Local Data Storage:** Browser Local Storage
- **Deployment:** Render
- **Version Control:** GitHub

## 📁 Project Structure

```text
Asha-Mitra/
├── app/
│   ├── main.py
│   └── api/
│       └── routes.py
├── templates/
│   └── index.html
├── static/
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## 🚀 Installation and Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/noohik34-cpu/ASHA-mitra-AI.git
cd ASHA-mitra-AI/Asha-Mitra
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API key

Create a `.env` file in the project root:

```env
SARVAM_API_KEY=your_sarvam_api_key_here
```

Replace the placeholder with your actual Sarvam AI API key.

**Important:** Never upload `.env` or expose your API key publicly.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Open the dashboard:

http://127.0.0.1:8000/

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/api/health
🔗 **Live Demo:** https://asha-mitra-ai.onrender.com

## ☁️ Deployment on Render

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Configure the following environment variable in Render:

```text
SARVAM_API_KEY = your_sarvam_api_key
```

Set the Root Directory to `Asha-Mitra` if that is where your `requirements.txt` is located.

## 🔐 Healthcare Safety & Privacy

- This application is designed for healthcare awareness and assistance.
- It does not provide medical diagnosis or prescribe medicines.
- Users should consult qualified healthcare professionals for medical decisions.
- Only upload documents that you are authorised to process.
- Avoid storing or sharing unnecessary personal health information.
- For immediate emergencies in India, call **112**.

## 🌱 Project Vision

Our vision is to support India's frontline healthcare workers with accessible, multilingual AI technology.

ASHA Mitra AI aims to reduce language barriers, simplify health information access and make everyday healthcare support more organised.

## 👩‍💻 Built With

**Sarvam AI | Python | FastAPI | HTML | CSS | JavaScript**

Developed as an AI-powered healthcare assistance project for India's ASHA workers.
