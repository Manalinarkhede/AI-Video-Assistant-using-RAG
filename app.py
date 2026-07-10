import static_ffmpeg
static_ffmpeg.add_paths()

import os
import tempfile
import streamlit as st
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Video Assistant",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── Minimal Black / White / Purple CSS ─────────────────────────────────────
st.markdown("""
<style>
:root { color-scheme: dark !important; }

html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    background-color: #000000 !important;
    color: #ffffff !important;
}

[data-testid="stHeader"] { background: #000000 !important; }

[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }

h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    color: #ffffff !important;
    font-weight: 600;
}

.title {
    font-size: 1.9rem;
    font-weight: 600;
    margin-bottom: 0;
    color: #ffffff !important;
}

.subtitle {
    font-size: 0.9rem;
    color: #a855f7 !important;
    margin-top: 0.2rem;
    margin-bottom: 2rem;
}

.section-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #a855f7 !important;
    margin-bottom: 0.4rem;
    margin-top: 1.5rem;
}

.block {
    border: 1px solid #a855f7;
    border-radius: 4px;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
    background: #000000;
}

.block-title {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #a855f7 !important;
    margin-bottom: 0.6rem;
    border-bottom: 1px solid #a855f7;
    padding-bottom: 0.4rem;
}

.block-content {
    font-size: 0.9rem;
    line-height: 1.6;
    color: #ffffff !important;
}

.transcript-box {
    font-size: 0.85rem;
    line-height: 1.7;
    max-height: 300px;
    overflow-y: auto;
    color: #ffffff !important;
    white-space: pre-wrap;
    word-break: break-word;
}

hr { border: none !important; border-top: 1px solid #a855f7 !important; margin: 1.5rem 0 !important; }

.stTextInput > div > div > input,
.stSelectbox > div > div {
    background: #000000 !important;
    border: 1px solid #a855f7 !important;
    border-radius: 4px !important;
    color: #ffffff !important;
}

[data-baseweb="select"] > div {
    background: #000000 !important;
    border: 1px solid #a855f7 !important;
    color: #ffffff !important;
}
[data-baseweb="select"] * { color: #ffffff !important; }
[data-baseweb="popover"] { background: #000000 !important; }
[data-baseweb="popover"] * { color: #ffffff !important; background: #000000 !important; }
[data-baseweb="popover"] li:hover { background: #a855f7 !important; }

[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background: #000000 !important;
    border: 1px solid #a855f7 !important;
    border-radius: 4px !important;
}
[data-testid="stFileUploaderDropzone"] * { color: #ffffff !important; }
[data-testid="stFileUploaderDropzone"] button {
    background: #a855f7 !important;
    color: #000000 !important;
    border: 1px solid #a855f7 !important;
}
[data-testid="stFileUploaderDropzone"] svg { fill: #a855f7 !important; }
[data-testid="stFileUploaderFile"] {
    background: #000000 !important;
    color: #ffffff !important;
    border: 1px solid #a855f7 !important;
}

input::placeholder { color: #7a5c99 !important; opacity: 1 !important; }

.stButton > button {
    background: #a855f7 !important;
    color: #000000 !important;
    border: 1px solid #a855f7 !important;
    border-radius: 4px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
}

.stButton > button:hover {
    background: #c084fc !important;
    border: 1px solid #c084fc !important;
}

.stButton > button[kind="secondary"] {
    background: #000000 !important;
    color: #a855f7 !important;
    border: 1px solid #a855f7 !important;
}

.chat-msg { margin-bottom: 0.9rem; }
.chat-label { font-size: 0.7rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; color: #a855f7 !important; }
.chat-text { font-size: 0.9rem; line-height: 1.6; margin-top: 0.2rem; color: #ffffff !important; }

label { color: #a855f7 !important; font-size: 0.85rem !important; }
[data-testid="stMarkdownContainer"] p { color: #ffffff !important; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #000000; }
::-webkit-scrollbar-thumb { background: #a855f7; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ─── Session State Init ──────────────────────────────────────────────────────
for key, default in {
    "result": None,
    "chat_history": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown('<div class="title">Video Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Transcribe, summarise, and chat with your recordings</div>', unsafe_allow_html=True)

# ─── Input Section ────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">YouTube URL</div>', unsafe_allow_html=True)
youtube_url = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...", label_visibility="collapsed")

st.markdown('<div class="section-label">Or upload a file</div>', unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "Upload a file",
    type=["mp4", "mov", "mkv", "mp3", "wav", "m4a"],
    label_visibility="collapsed",
)

st.markdown('<div class="section-label">Language</div>', unsafe_allow_html=True)
language = st.selectbox("Language", ["english", "hinglish"], label_visibility="collapsed")

st.markdown("<br>", unsafe_allow_html=True)
generate_btn = st.button("Generate Summary", use_container_width=True)

# ─── Run Pipeline ─────────────────────────────────────────────────────────────
if generate_btn:
    source = None

    if uploaded_file is not None:
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        source = temp_path
    elif youtube_url.strip():
        source = youtube_url.strip()

    if not source:
        st.error("Please enter a YouTube URL or upload a file.")
    else:
        st.session_state.result = None
        st.session_state.chat_history = []

        try:
            with st.spinner("Processing audio..."):
                chunks = process_input(source)

            with st.spinner("Transcribing..."):
                transcript = transcribe_all(chunks, language)

            with st.spinner("Generating title..."):
                title = generate_title(transcript)

            with st.spinner("Summarising..."):
                summary = summarize(transcript)

            with st.spinner("Extracting details..."):
                action_items = extract_action_items(transcript)
                decisions = extract_key_decisions(transcript)
                questions = extract_questions(transcript)

            with st.spinner("Preparing chat engine..."):
                rag_chain = build_rag_chain(transcript)

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": summary,
                "action_items": action_items,
                "key_decisions": decisions,
                "open_questions": questions,
                "rag_chain": rag_chain,
            }
            st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")

# ─── Results ───────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result
    st.markdown("---")

    st.markdown(f"""
    <div class="block">
        <div class="block-title">Title</div>
        <div class="block-content">{r['title']}</div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="block">
        <div class="block-title">Summary</div>
        <div class="block-content">{r['summary']}</div>
    </div>""", unsafe_allow_html=True)

    with st.expander("Full Transcript", expanded=False):
        st.markdown(f'<div class="transcript-box">{r["transcript"]}</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="block">
        <div class="block-title">Action Items</div>
        <div class="block-content">{r['action_items']}</div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="block">
        <div class="block-title">Key Decisions</div>
        <div class="block-content">{r['key_decisions']}</div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="block">
        <div class="block-title">Open Questions</div>
        <div class="block-content">{r['open_questions']}</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Chat Section ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">Chat with the Assistant</div>', unsafe_allow_html=True)

    if st.session_state.chat_history:
        for msg in st.session_state.chat_history:
            label = "You" if msg["role"] == "user" else "Assistant"
            st.markdown(f"""
            <div class="chat-msg">
                <div class="chat-label">{label}</div>
                <div class="chat-text">{msg['content']}</div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown('<div class="block-content" style="color:#555555">Ask a question about your recording.</div>', unsafe_allow_html=True)

    user_input = st.text_input("Your question", placeholder="What were the main decisions made?", label_visibility="collapsed")
    chat_btn = st.button("Chat with Assistant", use_container_width=True)

    if chat_btn and user_input.strip():
        with st.spinner("Thinking..."):
            answer = ask_question(r["rag_chain"], user_input.strip())
        st.session_state.chat_history.append({"role": "user", "content": user_input.strip()})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("Clear Chat", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()