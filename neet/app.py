# ============================================================
#  NoteMap AI — Smart Revision for NEET/JEE Students
#  Single file Streamlit app
#  Requirements: streamlit, groq, PyPDF2
# ============================================================

import json
import time
import io

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

# ── PDF parsing ───────────────────────────────────────────────────
try:
    import PyPDF2
    PDF_OK = True
except ImportError:
    PDF_OK = False

# ============================================================
#  PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="NoteMap AI — NEET/JEE Smart Revision",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
#  GLOBAL CSS
# ============================================================
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=DM+Mono&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"], .main {
    background: #0A0E17 !important;
    color: #E2E8F0 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

/* Hide Streamlit chrome */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu, footer, header {
    visibility: hidden !important;
    display: none !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0A0E17; }
::-webkit-scrollbar-thumb { background: #2D3748; border-radius: 3px; }

/* ── NAV ── */
.nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.85rem 2.5rem;
    background: rgba(13,17,28,0.9);
    backdrop-filter: blur(14px);
    border-bottom: 1px solid #1E2535;
    position: sticky; top: 0; z-index: 200;
}
.nav-brand {
    font-size: 1.2rem; font-weight: 700;
    background: linear-gradient(135deg,#FF6B35,#E63946);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.nav-badge {
    background: #1A2035; border: 1px solid #2D3748;
    border-radius: 20px; padding: .2rem .8rem;
    font-size: .72rem; color: #64748B;
}

/* ── HERO ── */
.hero {
    text-align: center;
    padding: 4rem 1rem 2.5rem;
    position: relative;
}
.hero-glow {
    position: absolute;
    top: 0; left: 50%;
    transform: translateX(-50%);
    width: 800px; height: 400px;
    background: radial-gradient(ellipse,
        rgba(255,107,53,.08) 0%,
        rgba(230,57,70,.05) 40%,
        transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: -.03em;
    background: linear-gradient(135deg, #FF6B35, #E63946 40%, #9B5DE5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: .7rem;
}
.hero-sub {
    font-size: 1.05rem;
    color: #64748B;
    max-width: 520px;
    margin: 0 auto 2rem;
    line-height: 1.65;
}
.pill-row {
    display: flex; gap: .45rem;
    justify-content: center; flex-wrap: wrap;
    margin-bottom: 2.5rem;
}
.pill {
    background: #111827;
    border: 1px solid #1E2535;
    border-radius: 20px;
    padding: .22rem .75rem;
    font-size: .75rem; color: #64748B;
}
.pill b { color: #FF6B35; }

/* ── INPUT CARD ── */
.input-card {
    background: #111827;
    border: 1px solid #1E2535;
    border-radius: 16px;
    padding: 1.6rem;
    max-width: 820px;
    margin: 0 auto 2rem;
    box-shadow: 0 4px 32px rgba(0,0,0,.4);
}

/* ── Inputs ── */
textarea {
    background: #0A0E17 !important;
    color: #E2E8F0 !important;
    border: 1px solid #2D3748 !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: .88rem !important;
    line-height: 1.6 !important;
    transition: border-color .2s !important;
}
textarea:focus {
    border-color: #FF6B35 !important;
    box-shadow: 0 0 0 3px rgba(255,107,53,.12) !important;
}
textarea::placeholder { color: #374151 !important; }

input[type="password"], input[type="text"] {
    background: #0A0E17 !important;
    color: #E2E8F0 !important;
    border: 1px solid #2D3748 !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
}
input:focus {
    border-color: #FF6B35 !important;
    box-shadow: 0 0 0 3px rgba(255,107,53,.1) !important;
}

[data-testid="stFileUploader"] {
    background: #0A0E17 !important;
    border: 1.5px dashed #2D3748 !important;
    border-radius: 12px !important;
    transition: border-color .2s !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
    background: #111827 !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 3px !important;
    border: 1px solid #1E2535 !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px !important;
    color: #64748B !important;
    font-weight: 500 !important;
    font-size: .88rem !important;
    padding: .38rem 1rem !important;
    transition: all .2s !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#FF6B35,#E63946) !important;
    color: white !important;
    box-shadow: 0 2px 10px rgba(255,107,53,.3) !important;
}

/* ── GENERATE BUTTON ── */
.stButton > button {
    background: linear-gradient(135deg,#FF6B35,#E63946) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    width: 100% !important;
    padding: .72rem 2rem !important;
    box-shadow: 0 4px 18px rgba(255,107,53,.3) !important;
    transition: all .2s !important;
    letter-spacing: .01em !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 7px 22px rgba(255,107,53,.42) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── SECTION CARDS ── */
.section-card {
    background: #111827;
    border: 1px solid #1E2535;
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    margin-bottom: 1.1rem;
    box-shadow: 0 2px 16px rgba(0,0,0,.3);
}
.section-header {
    display: flex;
    align-items: center;
    gap: .6rem;
    margin-bottom: 1rem;
    padding-bottom: .7rem;
    border-bottom: 1px solid #1E2535;
}
.section-icon { font-size: 1.3rem; }
.section-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #E2E8F0;
}
.section-count {
    margin-left: auto;
    font-size: .72rem;
    background: #1A2035;
    border: 1px solid #2D3748;
    border-radius: 12px;
    padding: .15rem .55rem;
    color: #64748B;
}

/* ── WEIGHTAGE CHIPS ── */
.chip-high {
    display: inline-block;
    background: rgba(230,57,70,.12);
    border: 1px solid rgba(230,57,70,.35);
    color: #FF6B7A;
    border-radius: 8px;
    padding: .35rem .8rem;
    font-size: .85rem;
    font-weight: 500;
    margin: .25rem .2rem;
    transition: all .2s;
}
.chip-medium {
    display: inline-block;
    background: rgba(249,199,79,.1);
    border: 1px solid rgba(249,199,79,.3);
    color: #F9C74F;
    border-radius: 8px;
    padding: .35rem .8rem;
    font-size: .85rem;
    font-weight: 500;
    margin: .25rem .2rem;
}
.chip-low {
    display: inline-block;
    background: rgba(100,116,139,.1);
    border: 1px solid rgba(100,116,139,.25);
    color: #94A3B8;
    border-radius: 8px;
    padding: .35rem .8rem;
    font-size: .85rem;
    font-weight: 500;
    margin: .25rem .2rem;
}
.wt-label {
    font-size: .72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .07em;
    margin: .8rem 0 .35rem;
}
.wt-high   { color: #E63946; }
.wt-medium { color: #F9C74F; }
.wt-low    { color: #64748B; }

/* ── MCQ CARDS ── */
.mcq-card {
    background: #0D1220;
    border: 1px solid #1E2535;
    border-radius: 12px;
    padding: 1rem 1.1rem;
    margin-bottom: .7rem;
    border-left: 3px solid #FF6B35;
}
.mcq-q {
    font-size: .92rem;
    font-weight: 600;
    color: #E2E8F0;
    margin-bottom: .5rem;
    line-height: 1.5;
}
.mcq-a {
    font-size: .85rem;
    color: #2DC653;
    background: rgba(45,198,83,.08);
    border: 1px solid rgba(45,198,83,.2);
    border-radius: 7px;
    padding: .35rem .7rem;
    display: inline-block;
}

/* ── FLOW NOTE ITEMS ── */
.flow-item {
    background: #0D1220;
    border: 1px solid #1E2535;
    border-radius: 10px;
    padding: .75rem 1rem;
    margin: .4rem 0;
    font-size: .9rem;
    color: #CBD5E1;
    line-height: 1.6;
    border-left: 3px solid #9B5DE5;
}

/* ── REVISION BULLETS ── */
.rev-item {
    display: flex;
    align-items: flex-start;
    gap: .65rem;
    padding: .55rem 0;
    border-bottom: 1px solid #1A2035;
    font-size: .9rem;
    color: #CBD5E1;
    line-height: 1.5;
}
.rev-item:last-child { border-bottom: none; }
.rev-bullet {
    width: 22px; height: 22px;
    background: linear-gradient(135deg,#FF6B35,#E63946);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: .65rem; font-weight: 700; color: white;
    flex-shrink: 0; margin-top: 1px;
}

/* ── COPY BUTTON (inside sections) ── */
.copy-btn {
    background: #1A2035;
    border: 1px solid #2D3748;
    color: #64748B;
    border-radius: 7px;
    padding: .25rem .65rem;
    font-size: .72rem;
    cursor: pointer;
    transition: all .2s;
    font-family: 'Space Grotesk', sans-serif;
}
.copy-btn:hover { border-color: #FF6B35; color: #FF6B35; }

/* ── DOWNLOAD BUTTON ── */
.stDownloadButton > button {
    background: #111827 !important;
    color: #FF6B35 !important;
    border: 1px solid #FF6B35 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    width: 100% !important;
    transition: all .2s !important;
}
.stDownloadButton > button:hover {
    background: #FF6B35 !important;
    color: white !important;
}

/* ── METRICS ── */
[data-testid="stMetric"] {
    background: #111827 !important;
    border: 1px solid #1E2535 !important;
    border-radius: 12px !important;
    padding: .9rem !important;
    text-align: center !important;
}
[data-testid="stMetricValue"] {
    color: #FF6B35 !important;
    font-size: 1.9rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: .72rem !important;
    text-transform: uppercase !important;
    letter-spacing: .06em !important;
}

/* ── PROGRESS BAR ── */
.stProgress > div > div {
    background: linear-gradient(90deg,#FF6B35,#E63946) !important;
    border-radius: 4px !important;
}

/* ── LOADING SCREEN ── */
.loading-wrap {
    text-align: center;
    padding: 3rem 1rem;
}
.loading-title {
    font-size: 1.3rem;
    font-weight: 600;
    color: #E2E8F0;
    margin-bottom: .5rem;
}
.loading-sub { color: #64748B; font-size: .9rem; }

/* ── MERMAID ── */
.mermaid-wrap {
    background: #0A0E17;
    border: 1px solid #1E2535;
    border-radius: 12px;
    padding: 1rem;
    overflow-x: auto;
}

/* ── EXPANDER ── */
.streamlit-expanderHeader {
    background: #111827 !important;
    border: 1px solid #1E2535 !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    font-weight: 500 !important;
}

/* ── ALERTS ── */
.stAlert { border-radius: 10px !important; }

/* ── MOBILE ── */
@media (max-width: 768px) {
    .hero-title { font-size: 2rem !important; }
    .nav { padding: .7rem 1rem !important; }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
#  SESSION STATE
# ============================================================
DEFAULTS = {
    "output":    None,   # parsed JSON from Groq
    "raw_text":  "",     # input text used
    "loading":   False,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ============================================================
#  MASTER AI PROMPT
# ============================================================
MASTER_PROMPT = """You are an expert NEET/JEE teacher and exam strategist with 15 years of experience.
A student has shared their study notes with you. Your job is to transform these notes into a
complete, exam-focused revision package.

STRICT RULES:
- Return ONLY valid JSON. No explanation, no markdown, no code fences.
- Be concise — students need fast revision, not essays.
- Focus on what actually appears in NEET/JEE exams.
- MCQs must be realistic exam-style questions.
- Mind map must be valid Mermaid.js syntax (mindmap format).
- Flow notes must explain concepts like teaching a beginner.
- Quick revision must be ultra-short — max 10 words per bullet.

OUTPUT THIS EXACT JSON:
{
  "topic_title": "Main topic name (3-5 words)",
  "high_weightage": ["topic1", "topic2", "topic3"],
  "medium_weightage": ["topic1", "topic2", "topic3"],
  "low_weightage": ["topic1", "topic2"],
  "mind_map": "mindmap\\n  root((Topic Name))\\n    Branch1\\n      Sub1\\n      Sub2\\n    Branch2\\n      Sub1\\n    Branch3",
  "flashcards": [
    {"q": "Question 1?", "a": "Short answer 1"},
    {"q": "Question 2?", "a": "Short answer 2"},
    {"q": "Question 3?", "a": "Short answer 3"},
    {"q": "Question 4?", "a": "Short answer 4"},
    {"q": "Question 5?", "a": "Short answer 5"},
    {"q": "Question 6?", "a": "Short answer 6"},
    {"q": "Question 7?", "a": "Short answer 7"},
    {"q": "Question 8?", "a": "Short answer 8"}
  ],
  "flow_notes": [
    "Step 1 explanation in simple language",
    "Step 2 — what happens next and why",
    "Step 3 — key mechanism or concept",
    "Step 4 — important exception or rule",
    "Step 5 — how this connects to exam questions"
  ],
  "quick_revision": [
    "Ultra short bullet 1",
    "Ultra short bullet 2",
    "Ultra short bullet 3",
    "Ultra short bullet 4",
    "Ultra short bullet 5",
    "Ultra short bullet 6",
    "Ultra short bullet 7"
  ]
}

STUDENT NOTES:
"""


# ============================================================
#  HELPERS
# ============================================================
def extract_pdf_text(uploaded_file) -> str:
    """Extract text from uploaded PDF using PyPDF2."""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        pages  = []
        for page in reader.pages:
            t = page.extract_text()
            if t and t.strip():
                pages.append(t.strip())
        text = "\n\n".join(pages)
        # Limit to 5000 words
        words = text.split()
        if len(words) > 5000:
            text = " ".join(words[:5000])
        return text
    except Exception as e:
        return f"ERROR: {e}"


def call_groq(api_key: str, notes: str) -> dict:
    """Call Groq API and return parsed JSON."""
    client   = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": MASTER_PROMPT + notes}],
        temperature=0.3,
        max_tokens=3000,
    )
    raw = response.choices[0].message.content.strip()
    # Strip markdown fences if present
    if "```" in raw:
        parts = raw.split("```")
        raw   = parts[1] if len(parts) > 1 else parts[0]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def render_mermaid(mermaid_code: str) -> str:
    """Return HTML that renders a Mermaid diagram."""
    # Escape backticks in the mermaid code
    safe = mermaid_code.replace("`", "'")
    return f"""
<!DOCTYPE html>
<html>
<head>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<style>
  body {{
    background: #0A0E17;
    margin: 0; padding: 16px;
    display: flex; justify-content: center;
    font-family: 'Space Grotesk', sans-serif;
  }}
  .mermaid svg {{
    max-width: 100%;
    border-radius: 8px;
  }}
  /* Override mermaid default text color for dark bg */
  .mermaid .mindmap-node circle,
  .mermaid .mindmap-node rect {{
    fill: #1A2035 !important;
    stroke: #FF6B35 !important;
  }}
</style>
</head>
<body>
<div class="mermaid">
{safe}
</div>
<script>
  mermaid.initialize({{
    startOnLoad: true,
    theme: 'dark',
    themeVariables: {{
      primaryColor: '#FF6B35',
      primaryTextColor: '#E2E8F0',
      primaryBorderColor: '#E63946',
      lineColor:    '#FF6B35',
      secondaryColor: '#111827',
      tertiaryColor:  '#1A2035',
      background:     '#0A0E17',
      mainBkg:        '#111827',
      nodeBorder:     '#FF6B35',
      clusterBkg:     '#1A2035',
      titleColor:     '#E2E8F0',
      edgeLabelBackground: '#111827',
      fontFamily: 'Space Grotesk, sans-serif'
    }},
    mindmap: {{
      padding: 20,
      useMaxWidth: true
    }}
  }});
</script>
</body>
</html>
"""


def make_download_text(output: dict) -> str:
    """Build plain text version for download."""
    lines = []
    title = output.get("topic_title", "Study Notes")
    lines.append(f"NOTEMAP AI — {title.upper()}")
    lines.append("=" * 50)
    lines.append("")

    lines.append("HIGH WEIGHTAGE TOPICS")
    lines.append("-" * 30)
    for t in output.get("high_weightage", []):
        lines.append(f"  ★ {t}")
    lines.append("")

    lines.append("MEDIUM WEIGHTAGE TOPICS")
    lines.append("-" * 30)
    for t in output.get("medium_weightage", []):
        lines.append(f"  ◆ {t}")
    lines.append("")

    lines.append("LOW WEIGHTAGE TOPICS")
    lines.append("-" * 30)
    for t in output.get("low_weightage", []):
        lines.append(f"  ○ {t}")
    lines.append("")

    lines.append("PRACTICE MCQs")
    lines.append("-" * 30)
    for i, fc in enumerate(output.get("flashcards", []), 1):
        lines.append(f"Q{i}: {fc.get('q','')}")
        lines.append(f"A:  {fc.get('a','')}")
        lines.append("")

    lines.append("CONCEPT SIMPLIFIED (FLOW NOTES)")
    lines.append("-" * 30)
    for i, step in enumerate(output.get("flow_notes", []), 1):
        lines.append(f"Step {i}: {step}")
    lines.append("")

    lines.append("30-SECOND QUICK REVISION")
    lines.append("-" * 30)
    for point in output.get("quick_revision", []):
        lines.append(f"• {point}")

    return "\n".join(lines)


# ============================================================
#  NAV BAR
# ============================================================
st.markdown("""
<div class="nav">
  <div class="nav-brand">🧠 NoteMap AI</div>
  <div class="nav-badge">NEET · JEE Smart Revision</div>
</div>
""", unsafe_allow_html=True)


# ============================================================
#  LANDING PAGE  (shown when no output yet)
# ============================================================
if st.session_state.output is None:

    # Hero
    st.markdown("""
    <div class="hero">
      <div class="hero-glow"></div>
      <h1 class="hero-title">Smart Revision<br/>for NEET / JEE</h1>
      <p class="hero-sub">
        Paste your notes or upload a PDF — instantly get high-weightage topics,
        a mind map, MCQs, simplified concepts, and a 30-second revision.
      </p>
      <div class="pill-row">
        <div class="pill">🔴 <b>High Weightage</b> Topics</div>
        <div class="pill">🧠 <b>Mind Map</b></div>
        <div class="pill">❓ <b>MCQ</b> Practice</div>
        <div class="pill">🌊 <b>Concept</b> Simplified</div>
        <div class="pill">⚡ <b>30-sec</b> Revision</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Input section
    _, mid, _ = st.columns([1, 3, 1])
    with mid:

        # API Key
        api_key = st.text_input(
            "🔑 Groq API Key",
            type="password",
            placeholder="gsk_...  (free at console.groq.com)",
            help="Get your free Groq API key at console.groq.com",
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Input tabs
        tab_paste, tab_pdf = st.tabs(["✏️  Paste Notes", "📄  Upload PDF"])

        input_text = ""

        with tab_paste:
            raw = st.text_area(
                "notes",
                placeholder=(
                    "Paste your NEET/JEE notes here...\n\n"
                    "Examples:\n"
                    "• Biology chapter text\n"
                    "• Physics formulas and concepts\n"
                    "• Chemistry reaction notes\n"
                    "• Any textbook excerpt"
                ),
                height=220,
                label_visibility="collapsed",
            )
            if raw.strip():
                wc = len(raw.split())
                st.markdown(
                    f"<div style='text-align:right;font-size:.75rem;color:#374151;"
                    f"font-family:DM Mono,monospace;margin-top:.25rem;'>{wc} words</div>",
                    unsafe_allow_html=True,
                )
                if wc > 5000:
                    st.warning("⚠️ Very long text — trimmed to 5000 words for best results.")
                    raw = " ".join(raw.split()[:5000])
                input_text = raw

        with tab_pdf:
            if not PDF_OK:
                st.warning("⚠️ PyPDF2 not installed. Run: `pip install PyPDF2`")
            else:
                up = st.file_uploader(
                    "pdf",
                    type=["pdf"],
                    label_visibility="collapsed",
                )
                if up:
                    with st.spinner("Reading PDF…"):
                        pdf_text = extract_pdf_text(up)
                    if pdf_text.startswith("ERROR:"):
                        st.error(pdf_text)
                    else:
                        wc = len(pdf_text.split())
                        st.success(f"✅ Extracted **{wc} words** from your PDF")
                        input_text = pdf_text

        st.markdown("<br>", unsafe_allow_html=True)

        # Generate button
        go = st.button("🚀  Generate Smart Notes", use_container_width=True)

        # How it works
        st.markdown("""
        <div style='display:flex;gap:1rem;justify-content:center;
                    flex-wrap:wrap;margin-top:1.8rem;'>
          <div style='text-align:center;'>
            <div style='font-size:1.6rem;'>📝</div>
            <div style='font-size:.78rem;color:#64748B;margin-top:.25rem;'>Paste notes</div>
          </div>
          <div style='color:#FF6B35;line-height:2.8rem;font-size:1.1rem;'>→</div>
          <div style='text-align:center;'>
            <div style='font-size:1.6rem;'>🤖</div>
            <div style='font-size:.78rem;color:#64748B;margin-top:.25rem;'>AI analyses</div>
          </div>
          <div style='color:#FF6B35;line-height:2.8rem;font-size:1.1rem;'>→</div>
          <div style='text-align:center;'>
            <div style='font-size:1.6rem;'>🎯</div>
            <div style='font-size:.78rem;color:#64748B;margin-top:.25rem;'>5 outputs</div>
          </div>
          <div style='color:#FF6B35;line-height:2.8rem;font-size:1.1rem;'>→</div>
          <div style='text-align:center;'>
            <div style='font-size:1.6rem;'>✅</div>
            <div style='font-size:.78rem;color:#64748B;margin-top:.25rem;'>Ace NEET/JEE</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # ── GENERATION LOGIC ─────────────────────────────────────────
    if go:
        if not api_key.strip():
            st.error("⚠️ Enter your Groq API key above. Free at **console.groq.com**")
            st.stop()
        if not input_text.strip():
            st.error("⚠️ Paste your notes or upload a PDF first.")
            st.stop()

        # Loading screen
        st.markdown("""
        <div class="loading-wrap">
          <div style="font-size:3rem;margin-bottom:.8rem;">🧠</div>
          <div class="loading-title">Analysing your notes…</div>
          <div class="loading-sub">This takes about 15–20 seconds</div>
        </div>
        """, unsafe_allow_html=True)

        prog    = st.progress(0)
        status  = st.empty()

        # Animated loading messages
        messages = [
            (0.15, "Analyzing your notes…"),
            (0.30, "Finding high-weightage topics…"),
            (0.50, "Generating mind map…"),
            (0.70, "Creating MCQ flashcards…"),
            (0.85, "Building quick revision…"),
        ]

        try:
            # Show animated progress while API call happens
            for pct, msg in messages[:2]:
                status.markdown(
                    f"<div style='text-align:center;color:#64748B;"
                    f"font-size:.9rem;'>{msg}</div>",
                    unsafe_allow_html=True,
                )
                prog.progress(pct)
                time.sleep(0.4)

            # Actual API call
            output = call_groq(api_key.strip(), input_text)

            # Finish progress animation
            for pct, msg in messages[2:]:
                status.markdown(
                    f"<div style='text-align:center;color:#64748B;"
                    f"font-size:.9rem;'>{msg}</div>",
                    unsafe_allow_html=True,
                )
                prog.progress(pct)
                time.sleep(0.25)

            prog.progress(1.0)
            status.markdown(
                "<div style='text-align:center;color:#2DC653;"
                "font-size:.9rem;'>✅ Done!</div>",
                unsafe_allow_html=True,
            )
            time.sleep(0.4)

            # Store and rerun
            st.session_state.output   = output
            st.session_state.raw_text = input_text
            prog.empty()
            status.empty()
            st.rerun()

        except json.JSONDecodeError:
            st.error("❌ AI returned unexpected output. Please try again or shorten your notes.")
            st.stop()
        except Exception as e:
            st.error(f"❌ Error: {e}")
            st.stop()


# ============================================================
#  OUTPUT DASHBOARD  (shown after generation)
# ============================================================
else:
    out   = st.session_state.output
    title = out.get("topic_title", "Your Notes")

    # ── Top bar ────────────────────────────────────────────────
    st.markdown(
        f"<div style='text-align:center;padding:1.5rem 1rem .5rem;'>"
        f"<div style='font-size:1.8rem;font-weight:700;color:#E2E8F0;"
        f"letter-spacing:-.02em;'>🧠 {title}</div>"
        f"<div style='color:#64748B;font-size:.88rem;margin-top:.3rem;'>"
        f"Your personalised NEET/JEE revision package is ready</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # ── Metrics row ────────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("High Priority", len(out.get("high_weightage", [])))
    m2.metric("MCQ Questions", len(out.get("flashcards", [])))
    m3.metric("Flow Steps",    len(out.get("flow_notes", [])))
    m4.metric("Revision Pts",  len(out.get("quick_revision", [])))
    m5.metric("Total Topics",
              len(out.get("high_weightage", [])) +
              len(out.get("medium_weightage", [])) +
              len(out.get("low_weightage", [])))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Download + Reset ───────────────────────────────────────
    dl_col, reset_col = st.columns([3, 1])
    with dl_col:
        notes_text = make_download_text(out)
        fname      = title.replace(" ", "_") + "_revision.txt"
        st.download_button(
            "⬇️  Download All Notes (.txt)",
            data=notes_text.encode(),
            file_name=fname,
            mime="text/plain",
            use_container_width=True,
        )
    with reset_col:
        if st.button("🔄  New Notes", use_container_width=True):
            st.session_state.output   = None
            st.session_state.raw_text = ""
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════
    #  SECTION 1 — HIGH WEIGHTAGE TOPICS
    # ══════════════════════════════════════════════════════════
    high   = out.get("high_weightage", [])
    medium = out.get("medium_weightage", [])
    low    = out.get("low_weightage", [])

    st.markdown(f"""
    <div class="section-card">
      <div class="section-header">
        <span class="section-icon">🔴</span>
        <span class="section-title">High Weightage Topics</span>
        <span class="section-count">{len(high)+len(medium)+len(low)} topics</span>
      </div>

      <div class="wt-label wt-high">HIGH PRIORITY — Focus here first</div>
      <div>{"".join(f'<span class="chip-high">★ {t}</span>' for t in high)}</div>

      <div class="wt-label wt-medium" style="margin-top:.9rem;">MEDIUM PRIORITY</div>
      <div>{"".join(f'<span class="chip-medium">◆ {t}</span>' for t in medium)}</div>

      <div class="wt-label wt-low" style="margin-top:.9rem;">LOW PRIORITY</div>
      <div>{"".join(f'<span class="chip-low">○ {t}</span>' for t in low)}</div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════
    #  SECTION 2 — MIND MAP
    # ══════════════════════════════════════════════════════════
    mind_map_code = out.get("mind_map", "")

    st.markdown("""
    <div class="section-card">
      <div class="section-header">
        <span class="section-icon">🧠</span>
        <span class="section-title">Quick Revision Mind Map</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if mind_map_code:
        mermaid_html = render_mermaid(mind_map_code)
        components.html(mermaid_html, height=440, scrolling=True)
    else:
        st.info("Mind map not generated — try again with longer notes.")

    # Raw mermaid code (collapsible)
    with st.expander("📋 View raw Mermaid code"):
        st.code(mind_map_code, language="text")

    # ══════════════════════════════════════════════════════════
    #  SECTION 3 — MCQ FLASHCARDS
    # ══════════════════════════════════════════════════════════
    flashcards = out.get("flashcards", [])

    st.markdown(f"""
    <div class="section-card">
      <div class="section-header">
        <span class="section-icon">❓</span>
        <span class="section-title">Practice Questions (MCQ Style)</span>
        <span class="section-count">{len(flashcards)} questions</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Show questions in two columns
    col_a, col_b = st.columns(2)
    for i, fc in enumerate(flashcards):
        target = col_a if i % 2 == 0 else col_b
        with target:
            st.markdown(f"""
            <div class="mcq-card">
              <div class="mcq-q">Q{i+1}. {fc.get('q', '')}</div>
              <div class="mcq-a">✓ {fc.get('a', '')}</div>
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════
    #  SECTION 4 — FLOW NOTES (Concept Simplified)
    # ══════════════════════════════════════════════════════════
    flow_notes = out.get("flow_notes", [])

    st.markdown(f"""
    <div class="section-card">
      <div class="section-header">
        <span class="section-icon">🌊</span>
        <span class="section-title">Concept Simplified</span>
        <span class="section-count">{len(flow_notes)} steps</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    for i, step in enumerate(flow_notes, 1):
        st.markdown(
            f'<div class="flow-item">'
            f'<span style="color:#9B5DE5;font-weight:700;margin-right:.5rem;">Step {i}</span>'
            f'{step}</div>',
            unsafe_allow_html=True,
        )

    # ══════════════════════════════════════════════════════════
    #  SECTION 5 — 30-SECOND REVISION
    # ══════════════════════════════════════════════════════════
    quick = out.get("quick_revision", [])

    st.markdown(f"""
    <div class="section-card" style="border-color:#FF6B35;">
      <div class="section-header">
        <span class="section-icon">⚡</span>
        <span class="section-title">30-Second Quick Revision</span>
        <span class="section-count">{len(quick)} bullets</span>
      </div>
    """, unsafe_allow_html=True)

    for i, point in enumerate(quick, 1):
        st.markdown(
            f'<div class="rev-item">'
            f'<div class="rev-bullet">{i}</div>'
            f'<div>{point}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Footer ─────────────────────────────────────────────────
    st.markdown(
        "<div style='text-align:center;color:#1E2535;font-size:.75rem;"
        "padding:2rem 0 1rem;margin-top:1.5rem;"
        "border-top:1px solid #111827;'>"
        "🧠 NoteMap AI &nbsp;·&nbsp; Built for NEET/JEE students"
        "</div>",
        unsafe_allow_html=True,
    )