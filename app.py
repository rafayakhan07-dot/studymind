import os
import streamlit as st
import anthropic
import json
import re
import io
import urllib.request
import urllib.parse
import urllib.error

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StudyMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# The API key is read from the ANTHROPIC_API_KEY environment variable; never hard-code it here.
if not os.environ.get("ANTHROPIC_API_KEY"):
    st.error("Set the ANTHROPIC_API_KEY environment variable, then restart the app. See README.md.")
    st.stop()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; }

[data-testid="stAppViewContainer"] {
    background: #0a0a0f;
    color: #e8e6f0;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] { background: transparent; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0f0f1a;
    border-right: 1px solid #1e1e30;
}

/* ── Hero Header ── */
.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
}
.hero::before {
    content: '';
    position: absolute;
    top: 0; left: 50%;
    transform: translateX(-50%);
    width: 600px; height: 300px;
    background: radial-gradient(ellipse at center, rgba(139,92,246,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 900;
    background: linear-gradient(135deg, #c4b5fd 0%, #a78bfa 40%, #7c3aed 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.1;
    letter-spacing: -0.02em;
}
.hero-sub {
    font-size: 1.1rem;
    color: #9d93c4;
    margin-top: 0.75rem;
    font-weight: 300;
    letter-spacing: 0.04em;
}

/* ── Step Tabs ── */
.step-bar {
    display: flex;
    justify-content: center;
    gap: 0;
    margin: 2rem auto 2.5rem;
    max-width: 640px;
    border: 1px solid #1e1e30;
    border-radius: 12px;
    overflow: hidden;
}
.step-item {
    flex: 1;
    padding: 0.75rem 1rem;
    text-align: center;
    font-size: 0.82rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #4a4468;
    background: #0f0f1a;
    transition: all 0.2s;
    border-right: 1px solid #1e1e30;
    cursor: default;
}
.step-item:last-child { border-right: none; }
.step-item.active {
    background: linear-gradient(135deg, #2d1f52, #1a1030);
    color: #c4b5fd;
}
.step-item.done {
    color: #7c3aed;
    background: #130f20;
}

/* ── Cards ── */
.card {
    background: #0f0f1a;
    border: 1px solid #1e1e30;
    border-radius: 16px;
    padding: 1.75rem;
    margin-bottom: 1.25rem;
    transition: border-color 0.2s;
}
.card:hover { border-color: #2e2050; }
.card-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.3rem;
    color: #c4b5fd;
    margin: 0 0 0.5rem;
}
.card-sub { font-size: 0.9rem; color: #6b6490; margin: 0; }

/* ── Stat row ── */
.stat-row {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
}
.stat-box {
    flex: 1;
    min-width: 120px;
    background: #0f0f1a;
    border: 1px solid #1e1e30;
    border-radius: 12px;
    padding: 1.25rem 1rem;
    text-align: center;
}
.stat-val {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #c4b5fd;
    line-height: 1;
}
.stat-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #4a4468;
    margin-top: 0.3rem;
}

/* ── Question card ── */
.q-card {
    background: #0f0f1a;
    border: 1px solid #1e1e30;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 1.5rem;
}
.q-num {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #4a4468;
    margin-bottom: 0.5rem;
}
.q-text {
    font-size: 1.15rem;
    color: #e8e6f0;
    font-weight: 500;
    margin-bottom: 1.25rem;
    line-height: 1.5;
}

/* ── Feedback ── */
.feedback-correct {
    background: linear-gradient(135deg, #0a1f0a, #0f2910);
    border: 1px solid #1a4d1a;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    color: #6fcf6f;
    font-size: 0.92rem;
    margin-top: 0.75rem;
}
.feedback-wrong {
    background: linear-gradient(135deg, #1f0a0a, #2d1010);
    border: 1px solid #4d1a1a;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    color: #cf6f6f;
    font-size: 0.92rem;
    margin-top: 0.75rem;
}

/* ── Improvement section ── */
.improve-section {
    background: linear-gradient(135deg, #130f20, #0f0f1a);
    border: 1px solid #2e2050;
    border-radius: 16px;
    padding: 1.75rem;
    margin-top: 1.5rem;
}
.improve-title {
    font-family: 'Playfair Display', serif;
    color: #c4b5fd;
    font-size: 1.4rem;
    margin: 0 0 1rem;
}
.improve-item {
    display: flex;
    gap: 0.75rem;
    align-items: flex-start;
    padding: 0.9rem;
    background: #0a0a0f;
    border-radius: 10px;
    margin-bottom: 0.75rem;
    border-left: 3px solid #7c3aed;
}
.improve-icon { font-size: 1.2rem; flex-shrink: 0; }
.improve-text { font-size: 0.92rem; color: #b0a8d0; line-height: 1.5; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #5b21b6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.95rem !important;
    padding: 0.65rem 1.5rem !important;
    transition: all 0.2s !important;
    letter-spacing: 0.02em !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #8b5cf6, #6d28d9) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(124,58,237,0.35) !important;
}

/* ── Inputs ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] select {
    background: #0f0f1a !important;
    border: 1px solid #1e1e30 !important;
    color: #e8e6f0 !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* ── Radio buttons ── */
[data-testid="stRadio"] label {
    color: #b0a8d0 !important;
    font-size: 0.95rem !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 1.5px dashed #2e2050 !important;
    border-radius: 14px !important;
    background: #0a0a0f !important;
    padding: 1rem !important;
}

/* ── Divider ── */
hr { border-color: #1e1e30 !important; }

/* ── Spinner ── */
[data-testid="stSpinner"] { color: #7c3aed !important; }

/* ── Progress bar ── */
.stProgress > div > div {
    background: linear-gradient(90deg, #7c3aed, #a78bfa) !important;
    border-radius: 99px !important;
}
.stProgress > div {
    background: #1e1e30 !important;
    border-radius: 99px !important;
}

/* ── Score ring ── */
.score-ring {
    width: 160px;
    height: 160px;
    border-radius: 50%;
    background: conic-gradient(#7c3aed var(--pct), #1e1e30 0);
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1.5rem;
    position: relative;
}
.score-ring::after {
    content: '';
    position: absolute;
    width: 120px;
    height: 120px;
    background: #0a0a0f;
    border-radius: 50%;
}
.score-inner {
    position: relative;
    z-index: 1;
    text-align: center;
}
.score-pct {
    font-family: 'Playfair Display', serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: #c4b5fd;
    line-height: 1;
}
.score-label { font-size: 0.72rem; color: #4a4468; letter-spacing: 0.08em; text-transform: uppercase; }

/* ── Source tag ── */
.source-tag {
    display: inline-block;
    background: #130f20;
    border: 1px solid #2e2050;
    border-radius: 6px;
    padding: 0.2rem 0.6rem;
    font-size: 0.75rem;
    color: #7c3aed;
    margin: 0.25rem 0.25rem 0 0;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0a0f; }
::-webkit-scrollbar-thumb { background: #2e2050; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Anthropic client ──────────────────────────────────────────────────────────
@st.cache_resource
def get_client():
    return anthropic.Anthropic()

client = get_client()

# ── Session state init ────────────────────────────────────────────────────────
defaults = {
    "step": 1,           # 1=upload  2=quiz  3=results
    "sources": [],       # list of {name, content, type}
    "combined_text": "",
    "quiz": [],          # list of {question, options, answer, explanation}
    "answers": {},       # {idx: chosen_option}
    "feedback": None,    # AI-generated improvement text
    "num_questions": 5,
    "difficulty": "Medium",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Helpers ───────────────────────────────────────────────────────────────────

def reset_app():
    for k, v in defaults.items():
        st.session_state[k] = v

def extract_text_from_file(uploaded_file) -> str:
    """Extract text from uploaded file (txt, pdf, md, etc.)."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()

    if name.endswith(".txt") or name.endswith(".md"):
        return raw.decode("utf-8", errors="ignore")

    if name.endswith(".pdf"):
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(raw)) as pdf:
                return "\n\n".join(p.extract_text() or "" for p in pdf.pages)
        except ImportError:
            # fallback: send raw bytes decoded
            return raw.decode("latin-1", errors="ignore")

    # Generic fallback
    try:
        return raw.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def fetch_url_text(url: str) -> str:
    """Fetch a web page and strip its HTML down to plain text."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        # Very basic HTML strip
        text = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()[:15000]   # cap at 15k chars
    except Exception as e:
        return f"[Could not fetch URL: {e}]"


def generate_quiz(combined_text: str, num_q: int, difficulty: str) -> list[dict]:
    """Call Claude to produce a JSON quiz."""
    prompt = f"""You are an expert tutor. Based on the study material below, create {num_q} multiple-choice quiz questions at {difficulty} difficulty.

STUDY MATERIAL:
{combined_text[:20000]}

Return ONLY a valid JSON array (no markdown, no preamble) with this exact structure:
[
  {{
    "question": "...",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "answer": "A) ...",
    "explanation": "Brief explanation of why this is correct."
  }}
]
Make questions thought-provoking and directly based on the material."""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.content[0].text.strip()
    # Strip any accidental markdown fences
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)


def generate_feedback(quiz: list[dict], answers: dict, combined_text: str) -> list[dict]:
    wrong_items = []
    for i, q in enumerate(quiz):
        chosen = answers.get(i, "Not answered")
        if chosen != q["answer"]:
            wrong_items.append(
                f"Q: {q['question']}\nCorrect: {q['answer']}\nStudent answered: {chosen}\nExplanation: {q['explanation']}"
            )

    if not wrong_items:
        return []

    wrong_block = "\n\n".join(wrong_items)

    prompt = f"""A student got the following quiz questions wrong. For each incorrect answer:
1. Show a clear step-by-step breakdown of how to arrive at the correct answer
2. Explain exactly where the student went wrong and why their answer was incorrect
3. Give 1-2 practical tips to avoid this mistake in the future
4. Suggest a specific resource or study method for this topic (e.g. Khan Academy, a specific search term, a technique)

Wrong answers:
{wrong_block}

Return ONLY a JSON array where each element is an object with these fields:
- "question": the question text
- "where_wrong": a short explanation of what the student misunderstood
- "steps": an array of strings, each being one step toward the correct answer
- "tips": an array of 1-2 short tip strings
- "resource": a string suggesting a specific resource or search term

Example format:
[
  {{
    "question": "What is 2+2?",
    "where_wrong": "You confused addition with multiplication.",
    "steps": ["Start with 2", "Add 2 more", "2 + 2 = 4"],
    "tips": ["Remember addition combines values, not multiplies them"],
    "resource": "Search: 'basic addition explained' on Khan Academy"
  }}
]

Return ONLY the JSON array, no extra text."""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.content[0].text.strip()
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)


# ── UI Components ─────────────────────────────────────────────────────────────

def render_hero():
    st.markdown("""
    <div class="hero">
        <h1 class="hero-title">StudyMind</h1>
        <p class="hero-sub">Upload your notes · Generate a quiz · Master your material</p>
    </div>
    """, unsafe_allow_html=True)


def render_steps(current: int):
    labels = ["📤 Upload", "✏️ Quiz", "📊 Results"]
    items = ""
    for i, label in enumerate(labels, 1):
        cls = "active" if i == current else ("done" if i < current else "")
        items += f'<div class="step-item {cls}">{label}</div>'
    st.markdown(f'<div class="step-bar">{items}</div>', unsafe_allow_html=True)


# ── Step 1: Upload ────────────────────────────────────────────────────────────

def step_upload():
    st.markdown('<div class="card"><p class="card-title">📁 Your Study Sources</p><p class="card-sub">Upload files or paste URLs — the more material, the better the quiz.</p></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.markdown("#### Upload Documents")
        uploaded = st.file_uploader(
            "Drag & drop files here",
            type=["txt", "pdf", "md", "csv"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if uploaded:
            for f in uploaded:
                if not any(s["name"] == f.name for s in st.session_state.sources):
                    with st.spinner(f"Reading {f.name}…"):
                        text = extract_text_from_file(f)
                    if text.strip():
                        st.session_state.sources.append({"name": f.name, "content": text, "type": "file"})
                        st.success(f"✓ {f.name} added")
                    else:
                        st.warning(f"⚠️ Couldn't extract text from {f.name}")

    with col2:
        st.markdown("#### Add a URL")
        url_input = st.text_input("Paste a URL", placeholder="https://en.wikipedia.org/wiki/…", label_visibility="collapsed")
        if st.button("Fetch Page"):
            if url_input.strip():
                with st.spinner("Fetching…"):
                    text = fetch_url_text(url_input.strip())
                name = urllib.parse.urlparse(url_input).netloc or url_input[:40]
                st.session_state.sources.append({"name": name, "content": text, "type": "url"})
                st.success(f"✓ {name} added")
            else:
                st.warning("Please enter a URL first.")

    # Show loaded sources
    if st.session_state.sources:
        st.markdown("---")
        st.markdown("#### Loaded Sources")
        for i, src in enumerate(st.session_state.sources):
            c1, c2 = st.columns([5, 1])
            icon = "📄" if src["type"] == "file" else "🌐"
            preview = src["content"][:80].replace("\n", " ") + "…"
            c1.markdown(f'{icon} **{src["name"]}** — <span style="color:#4a4468;font-size:0.85rem">{preview}</span>', unsafe_allow_html=True)
            if c2.button("✕", key=f"rm_{i}"):
                st.session_state.sources.pop(i)
                st.rerun()

        st.markdown("---")
        col_q, col_d, _ = st.columns([2, 2, 3])
        with col_q:
            st.session_state.num_questions = st.number_input("Please enter the number of questions you wish to answer", min_value=1, max_value=50, value=5, step=1)
        with col_d:
            st.session_state.difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard", "Mixed"], index=1)

        if st.button("🚀 Generate Quiz →", use_container_width=True):
            combined = "\n\n---\n\n".join(
                f"[SOURCE: {s['name']}]\n{s['content']}" for s in st.session_state.sources
            )
            st.session_state.combined_text = combined
            with st.spinner("Crafting your quiz with AI…"):
                try:
                    quiz = generate_quiz(combined, st.session_state.num_questions, st.session_state.difficulty)
                    st.session_state.quiz = quiz
                    st.session_state.answers = {}
                    st.session_state.feedback = None
                    st.session_state.step = 2
                    st.rerun()
                except Exception as e:
                    st.error(f"Quiz generation failed: {e}")
    else:
        st.info("👆 Add at least one source to continue.")


# ── Step 2: Quiz ──────────────────────────────────────────────────────────────

def step_quiz():
    quiz = st.session_state.quiz
    total = len(quiz)
    answered = len(st.session_state.answers)

    # Progress
    st.markdown(f"<div style='margin-bottom:0.5rem;color:#4a4468;font-size:0.85rem;'>{answered}/{total} answered</div>", unsafe_allow_html=True)
    st.progress(answered / total if total else 0)

    for i, q in enumerate(quiz):
        with st.container():
            st.markdown(f"""
            <div class="q-card">
                <div class="q-num">Question {i+1} of {total}</div>
                <div class="q-text">{q['question']}</div>
            </div>
            """, unsafe_allow_html=True)

            chosen = st.radio(
                f"q_{i}",
                q["options"],
                index=None,
                key=f"radio_{i}",
                label_visibility="collapsed",
            )
            if chosen:
                st.session_state.answers[i] = chosen

    st.markdown("---")
    col_back, _, col_submit = st.columns([1, 2, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 1
            st.rerun()
    with col_submit:
        all_answered = len(st.session_state.answers) == total
        if st.button("Submit Quiz →", disabled=not all_answered, use_container_width=True):
            with st.spinner("Analysing your answers…"):
                try:
                    fb = generate_feedback(quiz, st.session_state.answers, st.session_state.combined_text)
                    st.session_state.feedback = fb
                    st.session_state.step = 3
                    st.rerun()
                except Exception as e:
                    st.error(f"Feedback generation failed: {e}")

    if not all_answered:
        st.caption(f"Answer all {total} questions to submit.")


# ── Step 3: Results ───────────────────────────────────────────────────────────
def generate_weak_area_quiz(weak_topics: str, combined_text: str, num_q: int) -> list[dict]:
    """Generate a new quiz focused entirely on the user's weak areas."""
    prompt = f"""A student struggled with the following topics in a quiz:

{weak_topics}

Using the study material below AND the weak topics above, generate {num_q} brand new multiple-choice questions that:
1. Directly target the concepts the student got wrong
2. Approach the same topics from different angles so it's not just the same question reworded
3. Progressively test deeper understanding of those weak areas
4. Include questions that connect related concepts the student may also be shaky on

STUDY MATERIAL:
{combined_text[:20000]}

Return ONLY a valid JSON array with this exact structure, no markdown or preamble:
[
  {{
    "question": "...",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "answer": "A) ...",
    "explanation": "Brief explanation of why this is correct."
  }}
]"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response.content[0].text.strip()
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)

def step_results():
    quiz = st.session_state.quiz
    answers = st.session_state.answers
    feedback = st.session_state.feedback

    score = sum(1 for i, q in enumerate(quiz) if answers.get(i) == q["answer"])
    total = len(quiz)
    pct = round(score / total * 100) if total else 0

    # Score ring
    grade = "🏆 Excellent!" if pct >= 80 else ("👍 Good Job" if pct >= 60 else "📚 Keep Studying")
    ring_style = f"--pct: {pct * 3.6}deg"  # conic-gradient degrees
    st.markdown(f"""
    <div style="text-align:center;margin-bottom:2rem;">
        <div class="score-ring" style="{ring_style}">
            <div class="score-inner">
                <div class="score-pct">{pct}%</div>
                <div class="score-label">Score</div>
            </div>
        </div>
        <div style="font-family:'Playfair Display',serif;font-size:1.8rem;color:#c4b5fd;">{grade}</div>
        <div style="color:#6b6490;font-size:0.9rem;margin-top:0.3rem;">{score} out of {total} correct</div>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    wrong = total - score
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-box">
            <div class="stat-val" style="color:#6fcf6f;">{score}</div>
            <div class="stat-label">Correct</div>
        </div>
        <div class="stat-box">
            <div class="stat-val" style="color:#cf6f6f;">{wrong}</div>
            <div class="stat-label">Wrong</div>
        </div>
        <div class="stat-box">
            <div class="stat-val">{total}</div>
            <div class="stat-label">Total</div>
        </div>
        <div class="stat-box">
            <div class="stat-val">{st.session_state.difficulty[0]}</div>
            <div class="stat-label">Difficulty</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Answer review
    with st.expander("📋 Review All Answers", expanded=False):
        for i, q in enumerate(quiz):
            chosen = answers.get(i, "Not answered")
            correct = chosen == q["answer"]
            icon = "✅" if correct else "❌"
            cls = "feedback-correct" if correct else "feedback-wrong"
            st.markdown(f"""
            <div class="q-card" style="margin-bottom:1rem;">
                <div class="q-num">Question {i+1}</div>
                <div class="q-text">{q['question']}</div>
                <div class="{cls}">
                    {icon} <strong>Your answer:</strong> {chosen}<br>
                    {"" if correct else f"<strong>Correct answer:</strong> {q['answer']}<br>"}
                    <span style="opacity:0.85">{q['explanation']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Improvement tips
    st.markdown('<div class="improve-section">', unsafe_allow_html=True)
    st.markdown('<p class="improve-title">🎯 Detailed Answer Breakdown</p>', unsafe_allow_html=True)

    if feedback == []:
        st.markdown(
            '<p style="color:#6fcf6f;font-size:1.1rem;">🎉 Perfect score! You got every question correct — nothing to review!</p>',
            unsafe_allow_html=True)
    elif isinstance(feedback, list) and len(feedback) > 0 and isinstance(feedback[0], dict):
        for j, item in enumerate(feedback):
            st.markdown(f"""
               <div class="improve-item" style="flex-direction:column;gap:1rem;padding:1.25rem;">
                   <div style="display:flex;gap:0.75rem;align-items:flex-start;">
                       <span class="improve-icon">❌</span>
                       <div>
                           <div style="font-weight:600;color:#c4b5fd;margin-bottom:0.3rem;">Question: {item.get('question', '')}</div>
                           <div style="color:#cf6f6f;font-size:0.88rem;">Where you went wrong: {item.get('where_wrong', '')}</div>
                       </div>
                   </div>
                   <div style="padding-left:0.5rem;">
                       <div style="font-size:0.82rem;text-transform:uppercase;letter-spacing:0.08em;color:#4a4468;margin-bottom:0.5rem;">Step-by-Step Solution</div>
                       {''.join(f'<div style="display:flex;gap:0.6rem;margin-bottom:0.4rem;"><span style="color:#7c3aed;font-weight:700;min-width:22px;">#{i + 1}</span><span style="color:#b0a8d0;font-size:0.92rem;">{step}</span></div>' for i, step in enumerate(item.get('steps', [])))}
                   </div>
                   <div style="padding-left:0.5rem;">
                       <div style="font-size:0.82rem;text-transform:uppercase;letter-spacing:0.08em;color:#4a4468;margin-bottom:0.5rem;">💡 Tips</div>
                       {''.join(f'<div style="color:#a78bfa;font-size:0.9rem;margin-bottom:0.3rem;">• {tip}</div>' for tip in item.get('tips', []))}
                   </div>
                   <div style="background:#0a0a0f;border-radius:8px;padding:0.75rem 1rem;border-left:3px solid #2e2050;">
                       <span style="font-size:0.78rem;text-transform:uppercase;letter-spacing:0.08em;color:#4a4468;">📚 Resource  </span>
                       <span style="color:#9d93c4;font-size:0.9rem;">{item.get('resource', '')}</span>
                   </div>
               </div>
               """, unsafe_allow_html=True)
    else:
        st.markdown(f'<p style="color:#b0a8d0;">{feedback}</p>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Retake Quiz on Weak Areas", use_container_width=True):
            wrong_questions = [q for i, q in enumerate(quiz) if answers.get(i) != q["answer"]]
            if wrong_questions:
                with st.spinner("Generating a targeted quiz on your weak areas…"):
                    try:
                        weak_topics = "\n".join(f"- {q['question']} (Correct: {q['answer']})" for q in wrong_questions)
                        new_quiz = generate_weak_area_quiz(weak_topics, st.session_state.combined_text, len(wrong_questions))
                        st.session_state.quiz = new_quiz
                        st.session_state.answers = {}
                        st.session_state.feedback = None
                        st.session_state.step = 2
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to generate retake quiz: {e}")
            else:
                st.success("You got everything right — nothing to retake!")
    with col2:
        if st.button("📤 New Study Session", use_container_width=True):
            reset_app()
            st.rerun()


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    render_hero()
    render_steps(st.session_state.step)

    if st.session_state.step == 1:
        step_upload()
    elif st.session_state.step == 2:
        step_quiz()
    elif st.session_state.step == 3:
        step_results()


if __name__ == "__main__":
    main()
