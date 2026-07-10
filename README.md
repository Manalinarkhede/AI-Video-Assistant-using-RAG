# 🎥 AI Video Assistant with RAG

An AI-powered meeting assistant that transforms meeting recordings, YouTube videos, or local audio/video files into structured insights. The application automatically generates transcripts, summaries, action items, key decisions, and enables conversational interaction with meeting content using Retrieval-Augmented Generation (RAG).

---

## 🚀Features

### Flexible Input
- Process YouTube video links
- Upload local audio or video files

### Intelligent Speech Transcription
- **English:** Local OpenAI Whisper model
- **Hindi/Hinglish:** Sarvam AI Speech-to-Text with English translation

### AI-Powered Meeting Analytics
- Automatic meeting title generation
- Concise transcript summarization
- Action item extraction
- Key decision identification
- Unresolved questions and follow-up tracking

### Conversational RAG Chat
- Ask natural language questions about the meeting
- Context-aware responses using Retrieval-Augmented Generation (RAG)
- Local vector database for efficient semantic search

### Multiple Interfaces
- Streamlit Web Dashboard
- Command Line Interface (CLI)

---

# 🏗️ Project Architecture

```
AI-Video-Assistant/
│
├── core/
│   ├── transcriber.py
│   ├── summarizer.py
│   ├── extractor.py
│   ├── vector_store.py
│   └── rag_engine.py
│
├── utils/
│   └── audio_processor.py
│
├── outputs/
│
├── app.py
├── main.py
├── requirements.txt
├── .env
├── README.md
└── .gitignore
```

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI-Video-Assistant.git

cd AI-Video-Assistant
```

---

## 2. Create Virtual Environment

Using **uv**

```bash
uv venv
```

Activate the environment

### Windows

```bash
.venv\Scripts\activate
```

### macOS/Linux

```bash
source .venv/bin/activate
```

---

## 3. Install Dependencies

```bash
uv sync
```

or

```bash
uv pip install -r requirements.txt
```

---

# 🔧 Install FFmpeg

FFmpeg is required for audio extraction and media conversion.

### Windows

1. Download FFmpeg from

https://ffmpeg.org/download.html

2. Extract it.

3. Add the `bin` folder to your system PATH.

### macOS

```bash
brew install ffmpeg
```

### Linux

```bash
sudo apt install ffmpeg
```

---

# Environment Variables

Create a `.env` file in the project root.

```env
MISTRAL_API_KEY=your_mistral_api_key
SARVAM_API_KEY=your_sarvam_api_key
WHISPER_MODEL=small
SARVAM_STT_MODEL=saaras:v3
```

---

# Running the Application

## Streamlit Dashboard

```bash
streamlit run app.py
```

Open

```
http://localhost:8501
```

---

## Command Line Interface

```bash
uv run python main.py
```

The application will prompt for

- YouTube URL or local file path
- Language (English/Hinglish)

Example

```
Enter YouTube URL or local file path:
https://www.youtube.com/watch?v=example

Language:
english
```

---

# Processing Pipeline

```
Input Video/Audio
        │
        ▼
Audio Extraction (FFmpeg + yt-dlp)
        │
        ▼
Speech-to-Text
(Whisper / Sarvam AI)
        │
        ▼
Transcript Generation
        │
        ▼
LLM Processing (Mistral AI)
        │
 ┌──────┼───────────────┐
 │      │               │
 ▼      ▼               ▼
Summary Action Items Decisions
        │
        ▼
Create Vector Embeddings
        │
        ▼
Store in Chroma DB
        │
        ▼
RAG Chat Interface
```

---

# 📦Technologies Used

| Category | Technology |
|----------|------------|
| Language | Python |
| Framework | Streamlit |
| LLM | Mistral AI |
| Speech-to-Text | OpenAI Whisper |
| Translation | Sarvam AI |
| AI Orchestration | LangChain (LCEL) |
| Embeddings | all-MiniLM-L6-v2 |
| Vector Database | Chroma DB |
| Media Processing | yt-dlp |
| Audio Conversion | FFmpeg |
| Audio Processing | pydub |
| Environment | uv |
| Configuration | python-dotenv |

---

#Output

The application generates:

- Meeting Title
- Transcript
- Summary
- Action Items
- Key Decisions
- Follow-up Questions
- RAG-enabled searchable transcript

---

# Future Enhancements

- Speaker Diarization
- Multi-language Support
- Timestamped Summaries
- PDF Report Export
- Cloud Deployment
- Meeting Analytics Dashboard
- Live Meeting Transcription

---


# 📄 License

This project is developed for educational and learning purposes.
