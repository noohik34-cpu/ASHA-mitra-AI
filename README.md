ASHA Mitra AI 🇮🇳

A Multilingual AI Healthcare Assistant for ASHA Workers

ASHA Mitra AI is an AI-powered healthcare awareness assistant designed to support ASHA workers in India. It helps make basic health information more accessible through multilingual chat, voice interaction, translation, and document understanding.

🚀 Day 3 Progress – Sarvam AI Integration

On Day 3, we worked on expanding the backend capabilities of ASHA Mitra AI using Sarvam AI services.

✅ Features Implemented

1. Sarvam AI Chat

- Integrated Sarvam Chat API.
- Provides healthcare awareness responses.
- Supports language-based responses.
- Designed for simple and easy-to-understand communication.

2. Saaras Speech-to-Text

- Integrated Saaras v4.
- Converts uploaded audio into text.
- Tested Hindi audio transcription successfully.

3. Bulbul Text-to-Speech

- Integrated Bulbul v4 Flash.
- Converts text into speech.
- Successfully tested the API and received audio output.

4. Mayura Translation

- Added a multilingual translation endpoint.
- Integrated Mayura v1.
- Supports translation between configured Indian languages.

5. Sarvam Vision – Document AI

- Added document upload and parsing endpoint.
- Supports PDF, JPG and PNG uploads.
- Added document processing status endpoint.
- Added document result retrieval endpoint.
- Successfully tested document processing through Swagger UI.
- Received a completed response with extracted document content.

🛠️ Technology Stack

- Python
- FastAPI
- Sarvam AI
- Sarvam Chat
- Saaras v4
- Bulbul v4 Flash
- Mayura v1
- Sarvam Document AI
- HTML, CSS and JavaScript
- Swagger UI

🧪 API Endpoints

Method| Endpoint| Purpose
GET| "/api/health"| Health check
GET| "/api/languages"| Supported languages
POST| "/api/chat"| AI healthcare chat
POST| "/api/speech-to-text"| Audio transcription
POST| "/api/text-to-speech"| Text-to-speech
POST| "/api/translate"| Language translation
POST| "/api/vision/parse"| Upload and parse documents
GET| "/api/vision/status/{job_id}"| Check document processing status
GET| "/api/vision/result/{job_id}"| Retrieve processed document results

📸 Day 3 Testing

The following backend features were tested using FastAPI Swagger UI:

- Chat API response
- Speech-to-text transcription
- Text-to-speech audio generation
- Document upload and processing
- Document job status
- Document result retrieval

🔐 Security

- API keys are stored in environment variables.
- The ".env" file is excluded from GitHub.
- No API keys should be shared publicly.

🩺 Healthcare Safety

ASHA Mitra AI provides general healthcare awareness and educational information. It does not diagnose diseases or prescribe medicines. Users should consult qualified healthcare professionals for medical decisions and urgent medical assistance.

🎯 Project Vision

Our vision is to empower ASHA workers with accessible, multilingual AI tools that can support healthcare awareness and communication in communities across India.

Built with ❤️ for the Sarvam AI Year-End Hackathon.
