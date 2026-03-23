import io
import json

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

from mindmap import generate_interactive_map, generate_static_map
from prompt import MINDMAP_PROMPT, NOTES_PROMPT, FLASHCARD_PROMPT

# ══════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="NoteMap AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════════
#  CSS
# ══════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
    background: #0D1117 !important;
    color: #E6EDF3 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"] {
    background: transparent !important; display: none !important;
}
#MainMenu, footer, header { visibility: hidden !important; }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0D1117; }
::-webkit-scrollbar-thumb { background: #30363D; border-radius: 3px; }

/* NAV */
.navbar {
    display:flex; align-items:center; justify-content:space-between;
    padding:.9rem 2rem;
    background:rgba(22,27,34,0.85); backdrop-filter:blur(12px);
    border-bottom:1px solid #21262D;
    position:sticky; top:0; z-index:100;
}
.nav-logo {
    font-size:1.25rem; font-weight:700;
    background:linear-gradient(135deg,#FF6B35,#E63946);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.nav-pills { display:flex; gap:.5rem; }
.nav-pill {
    background:#161B22; border:1px solid #30363D;
    border-radius:20px; padding:.2rem .75rem;
    font-size:.75rem; color:#8B949E;
}
.nav-pill b { color:#FF6B35; }

/* HERO */
.hero-wrap { text-align:center; padding:3.5rem 1rem 2rem; position:relative; overflow:hidden; }
.hero-glow {
    position:absolute; top:-60px; left:50%; transform:translateX(-50%);
    width:700px; height:350px;
    background:radial-gradient(ellipse,rgba(255,107,53,0.10) 0%,transparent 70%);
    pointer-events:none;
}
.hero-title {
    font-size:clamp(2.2rem,5vw,3.6rem); font-weight:700;
    line-height:1.1; letter-spacing:-.03em;
    background:linear-gradient(135deg,#FF6B35 0%,#E63946 45%,#8338EC 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
    margin-bottom:.7rem;
}
.hero-sub { font-size:1.05rem; color:#8B949E; max-width:520px; margin:0 auto 1.8rem; line-height:1.6; }
.badge-row { display:flex; gap:.45rem; justify-content:center; flex-wrap:wrap; margin-bottom:2rem; }
.badge {
    background:#161B22; border:1px solid #30363D;
    border-radius:20px; padding:.22rem .7rem;
    font-size:.76rem; color:#8B949E;
}
.badge b { color:#FF6B35; }

/* INPUT SECTION */
textarea {
    background:#0D1117 !important; color:#E6EDF3 !important;
    border:1px solid #30363D !important; border-radius:10px !important;
    font-family:'DM Mono',monospace !important; font-size:.88rem !important;
    line-height:1.6 !important;
}
textarea:focus { border-color:#FF6B35 !important; box-shadow:0 0 0 3px rgba(255,107,53,.1) !important; }
textarea::placeholder { color:#4A5568 !important; }

input[type="password"] {
    background:#0D1117 !important; color:#E6EDF3 !important;
    border:1px solid #30363D !important; border-radius:10px !important;
    font-family:'DM Mono',monospace !important;
}
input[type="password"]:focus { border-color:#FF6B35 !important; }

[data-testid="stFileUploader"] {
    background:#0D1117 !important; border:1px dashed #30363D !important;
    border-radius:10px !important;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    background:#161B22 !important; border-radius:12px !important;
    padding:4px !important; gap:3px !important; border:1px solid #30363D !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius:9px !important; color:#8B949E !important;
    font-weight:500 !important; font-size:.88rem !important;
    padding:.35rem 1rem !important;
}
.stTabs [aria-selected="true"] {
    background:linear-gradient(135deg,#FF6B35,#E63946) !important;
    color:white !important;
    box-shadow:0 2px 8px rgba(255,107,53,.3) !important;
}

/* BUTTON */
.stButton > button {
    background:linear-gradient(135deg,#FF6B35,#E63946) !important;
    color:white !important; border:none !important;
    border-radius:12px !important; font-weight:600 !important;
    font-size:.95rem !important; width:100% !important;
    padding:.65rem 2rem !important;
    box-shadow:0 4px 16px rgba(255,107,53,.28) !important;
    transition:all .2s !important;
}
.stButton > button:hover {
    transform:translateY(-1px) !important;
    box-shadow:0 6px 20px rgba(255,107,53,.38) !important;
}

/* METRICS */
[data-testid="stMetric"] {
    background:#161B22 !important; border:1px solid #30363D !important;
    border-radius:12px !important; padding:.9rem !important; text-align:center !important;
}
[data-testid="stMetricValue"] { color:#FF6B35 !important; font-size:1.9rem !important; font-weight:700 !important; }
[data-testid="stMetricLabel"] { color:#8B949E !important; font-size:.75rem !important; text-transform:uppercase !important; letter-spacing:.05em !important; }

/* DOWNLOAD BUTTON */
.stDownloadButton > button {
    background:#161B22 !important; color:#FF6B35 !important;
    border:1px solid #FF6B35 !important; border-radius:10px !important;
    font-weight:600 !important; width:100% !important; transition:all .2s !important;
}
.stDownloadButton > button:hover { background:#FF6B35 !important; color:white !important; }

/* WORD COUNT */
.word-count { font-size:.75rem; color:#4A5568; text-align:right; margin-top:.25rem; font-family:'DM Mono',monospace; }

/* NOTES CARDS */
.section-card {
    background:#161B22; border:1px solid #30363D; border-radius:12px;
    padding:1.2rem 1.3rem; margin-bottom:.8rem;
    transition:border-color .2s;
}
.section-card:hover { border-color:#FF6B35; }
.section-title { font-size:1rem; font-weight:700; color:#E6EDF3; margin-bottom:.3rem; }
.section-summary { font-size:.85rem; color:#8B949E; margin-bottom:.7rem; font-style:italic; }
.section-point {
    font-size:.88rem; color:#C9D1D9;
    padding:.25rem 0 .25rem .9rem;
    border-left:2px solid #30363D; margin:.2rem 0;
    line-height:1.5;
}
.term-row { margin-top:.6rem; }
.term-name { color:#8338EC; font-weight:600; font-size:.85rem; }
.term-def  { color:#8B949E; font-size:.82rem; }

/* TAKEAWAY BOX */
.takeaway-box {
    background:linear-gradient(135deg,#1A0A00,#0D1117);
    border:1px solid #FF6B35; border-radius:12px;
    padding:1.1rem 1.3rem; margin-bottom:1rem;
}
.takeaway-title { color:#FF6B35; font-weight:700; font-size:.9rem; margin-bottom:.6rem; letter-spacing:.05em; text-transform:uppercase; }
.takeaway-item { font-size:.88rem; color:#E6EDF3; padding:.2rem 0; }
.takeaway-item::before { content:"→ "; color:#FF6B35; }

/* QUICK REVISION */
.revision-box {
    background:#0D1A10; border:1px solid #2DC653;
    border-radius:12px; padding:1.1rem 1.3rem; margin-top:1rem;
}
.revision-title { color:#2DC653; font-weight:700; font-size:.9rem; margin-bottom:.6rem; letter-spacing:.05em; text-transform:uppercase; }
.revision-item { font-size:.85rem; color:#C9D1D9; padding:.18rem 0; }
.revision-item::before { content:"✓ "; color:#2DC653; }

/* FLASHCARDS */
.fc-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:.9rem; }
.fc-card {
    background:#161B22; border-radius:12px; padding:1.1rem;
    border:1px solid #30363D; cursor:pointer;
    transition:all .25s; position:relative; overflow:hidden;
}
.fc-card:hover { border-color:#FF6B35; transform:translateY(-2px); box-shadow:0 6px 20px rgba(0,0,0,.4); }
.fc-diff-easy   { border-left:3px solid #2DC653 !important; }
.fc-diff-medium { border-left:3px solid #F9C74F !important; }
.fc-diff-hard   { border-left:3px solid #E63946 !important; }
.fc-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:.6rem; }
.fc-cat  { font-size:.72rem; color:#8B949E; text-transform:uppercase; letter-spacing:.05em; }
.fc-diff { font-size:.7rem; font-weight:700; border-radius:10px; padding:.15rem .5rem; }
.fc-diff-badge-easy   { background:#0F2E14; color:#2DC653; }
.fc-diff-badge-medium { background:#2E1F00; color:#F9C74F; }
.fc-diff-badge-hard   { background:#2E0505; color:#E63946; }
.fc-q { font-size:.92rem; font-weight:600; color:#E6EDF3; margin-bottom:.5rem; line-height:1.5; }
.fc-a { font-size:.85rem; color:#8B949E; line-height:1.5; padding-top:.5rem; border-top:1px solid #30363D; }
.fc-hint { font-size:.75rem; color:#4A5568; margin-top:.4rem; font-style:italic; }
.fc-type { font-size:.7rem; color:#4A5568; text-transform:uppercase; letter-spacing:.04em; margin-top:.3rem; }

/* EXPANDER */
.streamlit-expanderHeader {
    background:#161B22 !important; border:1px solid #30363D !important;
    border-radius:10px !important; color:#E6EDF3 !important;
}

/* PROGRESS */
.stProgress > div > div { background:linear-gradient(90deg,#FF6B35,#E63946) !important; }

/* SPINNER */
.stSpinner > div { border-top-color:#FF6B35 !important; }

/* ALERT */
.stAlert { border-radius:10px !important; }

/* RESULT HEADER */
.result-title { font-size:1.7rem; font-weight:700; color:#E6EDF3; letter-spacing:-.02em; }
.result-summary { color:#8B949E; font-size:.92rem; margin-top:.3rem; }

/* MOBILE */
@media (max-width:768px) {
    .hero-title { font-size:2rem !important; }
    .fc-grid { grid-template-columns:1fr !important; }
}

/* EMPTY STATE */
.empty-wrap { text-align:center; padding:3rem 1rem; color:#4A5568; }
.empty-icon { font-size:3.5rem; margin-bottom:.8rem; }
.step-grid { display:flex; justify-content:center; gap:1.5rem; flex-wrap:wrap; margin-top:1.2rem; }
.step-box { text-align:center; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════════════════
DEFAULTS = {
    "map_data":   None,
    "html_map":   None,
    "static_fig": None,
    "notes_data": None,
    "fc_data":    None,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════════
#  HELPER
# ══════════════════════════════════════════════════════════════════
def call_groq(client: Groq, prompt: str, text: str) -> dict:
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt + text}],
        temperature=0.3,
        max_tokens=3000,
    )
    raw = resp.choices[0].message.content.strip()
    if "```" in raw:
        parts = raw.split("```")
        raw   = parts[1] if len(parts) > 1 else parts[0]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())

# ══════════════════════════════════════════════════════════════════
#  NAV BAR
# ══════════════════════════════════════════════════════════════════
st.markdown("""
<div class="navbar">
  <div class="nav-logo">🧠 NoteMap AI</div>
  <div class="nav-pills">
    <div class="nav-pill">🗺️ <b>Mind Maps</b></div>
    <div class="nav-pill">📋 <b>Notes</b></div>
    <div class="nav-pill">🃏 <b>Flashcards</b></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════
#  HERO
# ══════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-wrap">
  <div class="hero-glow"></div>
  <h1 class="hero-title">From Notes to Knowledge<br/>in 30 Seconds</h1>
  <p class="hero-sub">
    Paste any text or upload a PDF — instantly get a mind map,
    clean revision notes, and flashcards.
  </p>
  <div class="badge-row">
    <div class="badge">🗺️ <b>Mind Map</b></div>
    <div class="badge">📋 <b>Clean Notes</b></div>
    <div class="badge">🃏 <b>15 Flashcards</b></div>
    <div class="badge">📄 <b>PDF Support</b></div>
    <div class="badge">⚡ <b>Groq + Llama 3</b></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════
#  INPUT
# ══════════════════════════════════════════════════════════════════
_, col, _ = st.columns([1, 3, 1])

with col:
    api_key = st.text_input(
        "🔑 Groq API Key",
        type="password",
        placeholder="gsk_...  (free at console.groq.com)",
        help="Free key at console.groq.com — takes 30 seconds",
    )

    st.markdown("<br>", unsafe_allow_html=True)

    tab_text, tab_pdf = st.tabs(["✏️  Paste Text", "📄  Upload PDF"])
    input_text = ""

    with tab_text:
        raw = st.text_area(
            "notes",
            placeholder="Paste anything — lecture notes, textbook chapters, articles, Wikipedia pages…",
            height=200,
            label_visibility="collapsed",
        )
        if raw.strip():
            wc = len(raw.split())
            st.markdown(f'<div class="word-count">{wc} words</div>', unsafe_allow_html=True)
            if wc > 6000:
                st.warning("⚠️ Very long — trimmed to 6000 words for best results.")
                raw = " ".join(raw.split()[:6000])
            input_text = raw

    with tab_pdf:
        up = st.file_uploader("pdf", type=["pdf"], label_visibility="collapsed")
        if up:
            with st.spinner("Reading PDF…"):
                try:
                    import fitz
                    doc   = fitz.open(stream=up.read(), filetype="pdf")
                    pages = [doc[i].get_text("text").strip() for i in range(len(doc))]
                    doc.close()
                    pdf_text = "\n\n".join(p for p in pages if p)
                    if not pdf_text.strip():
                        st.error("No text found — PDF may be scanned. Try copy-pasting instead.")
                    else:
                        wc = len(pdf_text.split())
                        if wc > 6000:
                            pdf_text = " ".join(pdf_text.split()[:6000])
                        st.success(f"✅ {wc} words extracted from {len(pages)} pages")
                        input_text = pdf_text
                except Exception as e:
                    st.error(f"PDF error: {e}")

    st.markdown("<br>", unsafe_allow_html=True)

    # What to generate
    st.markdown(
        "<div style='font-size:.82rem;color:#8B949E;font-weight:600;"
        "text-transform:uppercase;letter-spacing:.06em;margin-bottom:.5rem;'>"
        "Generate</div>",
        unsafe_allow_html=True,
    )
    g1, g2, g3 = st.columns(3)
    with g1: gen_map   = st.checkbox("🗺️ Mind Map",   value=True)
    with g2: gen_notes = st.checkbox("📋 Notes",       value=True)
    with g3: gen_fc    = st.checkbox("🃏 Flashcards",  value=True)

    st.markdown("<br>", unsafe_allow_html=True)
    go = st.button("🚀  Generate", use_container_width=True)


# ══════════════════════════════════════════════════════════════════
#  GENERATION
# ══════════════════════════════════════════════════════════════════
if go:
    if not api_key.strip():
        st.error("⚠️ Enter your Groq API key in the input above. Free at console.groq.com")
        st.stop()
    if not input_text.strip():
        st.error("⚠️ Add your notes first — paste text or upload a PDF.")
        st.stop()
    if not any([gen_map, gen_notes, gen_fc]):
        st.error("⚠️ Select at least one output to generate.")
        st.stop()

    client = Groq(api_key=api_key.strip())
    tasks  = (["map"] if gen_map else []) + \
             (["notes"] if gen_notes else []) + \
             (["fc"] if gen_fc else [])
    total  = len(tasks)

    prog    = st.progress(0)
    status  = st.empty()
    done    = 0

    try:
        if gen_map:
            status.caption("🗺️ Building mind map…")
            data = call_groq(client, MINDMAP_PROMPT, input_text)
            st.session_state.map_data   = data
            st.session_state.html_map   = generate_interactive_map(data)
            st.session_state.static_fig = generate_static_map(data)
            done += 1
            prog.progress(done / total)

        if gen_notes:
            status.caption("📋 Writing clean notes…")
            st.session_state.notes_data = call_groq(client, NOTES_PROMPT, input_text)
            done += 1
            prog.progress(done / total)

        if gen_fc:
            status.caption("🃏 Creating flashcards…")
            st.session_state.fc_data = call_groq(client, FLASHCARD_PROMPT, input_text)
            done += 1
            prog.progress(done / total)

        prog.progress(1.0)
        status.caption("✅ Done!")
        import time; time.sleep(0.4)
        prog.empty(); status.empty()
        st.rerun()

    except json.JSONDecodeError:
        st.error("❌ AI returned unexpected output. Try again or shorten your notes.")
        st.stop()
    except Exception as e:
        st.error(f"❌ Error: {e}")
        st.stop()


# ══════════════════════════════════════════════════════════════════
#  RESULTS
# ══════════════════════════════════════════════════════════════════
has_result = any([
    st.session_state.map_data,
    st.session_state.notes_data,
    st.session_state.fc_data,
])

if has_result:
    # ── Header ────────────────────────────────────────────────────
    topic = ""
    if st.session_state.map_data:
        topic = st.session_state.map_data.get("central_topic", "")
    elif st.session_state.notes_data:
        topic = st.session_state.notes_data.get("title", "")

    st.markdown("---")
    _, hcol, _ = st.columns([1, 3, 1])
    with hcol:
        st.markdown(
            f"<div style='text-align:center;padding:.5rem 0;'>"
            f"<div class='result-title'>🧠 {topic}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # ── Metrics ───────────────────────────────────────────────────
    if st.session_state.map_data:
        branches = st.session_state.map_data.get("branches", [])
        kp_total = sum(len(b.get("key_points", [])) for b in branches)
        fc_count = len((st.session_state.fc_data or {}).get("flashcards", []))

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Branches",    len(branches))
        m2.metric("Key Points",  kp_total)
        m3.metric("Note Sections", len((st.session_state.notes_data or {}).get("sections", [])))
        m4.metric("Flashcards",  fc_count)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Build tab list dynamically ────────────────────────────────
    tab_labels = []
    if st.session_state.map_data:
        tab_labels += ["🌐 Interactive Map", "🖼️ Download PNG"]
    if st.session_state.notes_data:
        tab_labels.append("📋 Clean Notes")
    if st.session_state.fc_data:
        tab_labels.append("🃏 Flashcards")

    tabs = st.tabs(tab_labels)
    ti   = 0

    # ── INTERACTIVE MAP ───────────────────────────────────────────
    if st.session_state.map_data:
        with tabs[ti]:
            st.markdown(
                "<p style='text-align:center;color:#8B949E;font-size:.82rem;margin-bottom:.4rem;'>"
                "Drag nodes &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Hover for details</p>",
                unsafe_allow_html=True,
            )
            components.html(st.session_state.html_map, height=740, scrolling=False)
        ti += 1

        # ── STATIC PNG ────────────────────────────────────────────
        with tabs[ti]:
            st.pyplot(st.session_state.static_fig, use_container_width=True)
            st.markdown("<br>", unsafe_allow_html=True)
            buf = io.BytesIO()
            st.session_state.static_fig.savefig(
                buf, format="png", dpi=200,
                bbox_inches="tight", facecolor="#0D1117",
            )
            buf.seek(0)
            fname = topic.replace(" ", "_") + "_mindmap.png"
            _, dc, _ = st.columns([1, 2, 1])
            with dc:
                st.download_button(
                    "⬇️  Download High Quality PNG",
                    data=buf, file_name=fname,
                    mime="image/png", use_container_width=True,
                )
        ti += 1

    # ── CLEAN NOTES ───────────────────────────────────────────────
    if st.session_state.notes_data:
        with tabs[ti]:
            nd = st.session_state.notes_data

            # Overview
            st.markdown(
                f"<div style='background:#161B22;border:1px solid #30363D;"
                f"border-radius:12px;padding:1.2rem 1.4rem;margin-bottom:1rem;'>"
                f"<div style='font-size:.78rem;color:#8B949E;font-weight:600;"
                f"text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem;'>Overview</div>"
                f"<div style='font-size:.95rem;color:#C9D1D9;line-height:1.7;'>{nd.get('overview','')}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            # Key takeaways
            takeaways = nd.get("key_takeaways", [])
            if takeaways:
                items_html = "".join(
                    f'<div class="takeaway-item">{t}</div>'
                    for t in takeaways
                )
                st.markdown(
                    f'<div class="takeaway-box">'
                    f'<div class="takeaway-title">Key Takeaways</div>'
                    f'{items_html}</div>',
                    unsafe_allow_html=True,
                )

            # Sections
            st.markdown(
                "<div style='font-size:.82rem;color:#8B949E;font-weight:600;"
                "text-transform:uppercase;letter-spacing:.06em;"
                "margin:1rem 0 .6rem;border-left:3px solid #FF6B35;padding-left:.6rem;'>"
                "Detailed Notes</div>",
                unsafe_allow_html=True,
            )

            for sec in nd.get("sections", []):
                s_emoji   = sec.get("emoji", "📌")
                s_title   = sec.get("title", "")
                s_summary = sec.get("summary", "")
                s_points  = sec.get("points", [])
                s_terms   = sec.get("important_terms", {})

                points_html = "".join(
                    f'<div class="section-point">→ {p}</div>'
                    for p in s_points
                )
                terms_html = "".join(
                    f'<div class="term-row">'
                    f'<span class="term-name">{t}: </span>'
                    f'<span class="term-def">{d}</span></div>'
                    for t, d in s_terms.items()
                )

                with st.expander(f"{s_emoji}  {s_title}", expanded=False):
                    st.markdown(
                        f'<div class="section-summary">{s_summary}</div>'
                        f'{points_html}'
                        f'{"<div style=margin-top:.6rem;>" + terms_html + "</div>" if terms_html else ""}',
                        unsafe_allow_html=True,
                    )

            # Quick revision
            revision = nd.get("quick_revision", [])
            if revision:
                rev_html = "".join(
                    f'<div class="revision-item">{r}</div>'
                    for r in revision
                )
                st.markdown(
                    f'<div class="revision-box">'
                    f'<div class="revision-title">Quick Revision</div>'
                    f'{rev_html}</div>',
                    unsafe_allow_html=True,
                )
        ti += 1

    # ── FLASHCARDS ────────────────────────────────────────────────
    if st.session_state.fc_data:
        with tabs[ti]:
            fd    = st.session_state.fc_data
            cards = fd.get("flashcards", [])

            # Stats row
            easy   = sum(1 for c in cards if c.get("difficulty") == "easy")
            medium = sum(1 for c in cards if c.get("difficulty") == "medium")
            hard   = sum(1 for c in cards if c.get("difficulty") == "hard")

            st.markdown(
                f"<div style='display:flex;gap:.6rem;flex-wrap:wrap;margin-bottom:1rem;'>"
                f"<div style='background:#0F2E14;border:1px solid #2DC653;border-radius:20px;"
                f"padding:.2rem .8rem;font-size:.78rem;color:#2DC653;'>Easy: {easy}</div>"
                f"<div style='background:#2E1F00;border:1px solid #F9C74F;border-radius:20px;"
                f"padding:.2rem .8rem;font-size:.78rem;color:#F9C74F;'>Medium: {medium}</div>"
                f"<div style='background:#2E0505;border:1px solid #E63946;border-radius:20px;"
                f"padding:.2rem .8rem;font-size:.78rem;color:#E63946;'>Hard: {hard}</div>"
                f"<div style='background:#161B22;border:1px solid #30363D;border-radius:20px;"
                f"padding:.2rem .8rem;font-size:.78rem;color:#8B949E;'>Total: {len(cards)}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            # Filter
            diff_filter = st.radio(
                "Filter", ["All", "Easy", "Medium", "Hard"],
                horizontal=True, label_visibility="collapsed",
            )

            diff_colors = {"easy": "#2DC653", "medium": "#F9C74F", "hard": "#E63946"}

            # Render cards
            for card in cards:
                diff = card.get("difficulty", "medium").lower()
                if diff_filter != "All" and diff != diff_filter.lower():
                    continue

                dc    = diff_colors.get(diff, "#8B949E")
                ctype = card.get("type", "").replace("_", " ").title()

                st.markdown(
                    f"<div class='fc-card fc-diff-{diff}'>"
                    f"  <div class='fc-header'>"
                    f"    <span class='fc-cat'>{card.get('category','')}</span>"
                    f"    <span class='fc-diff fc-diff-badge-{diff}'>{diff.upper()}</span>"
                    f"  </div>"
                    f"  <div class='fc-q'>Q: {card.get('question','')}</div>"
                    f"  <div class='fc-a'>A: {card.get('answer','')}</div>"
                    f"  <div class='fc-hint'>Hint: {card.get('hint','')}</div>"
                    f"  <div class='fc-type'>{ctype}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

            st.markdown("<br>", unsafe_allow_html=True)
        ti += 1

    # ── Reset button ──────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    _, rc, _ = st.columns([1, 2, 1])
    with rc:
        if st.button("🔄  Generate New", use_container_width=True):
            for k in DEFAULTS:
                st.session_state[k] = None
            st.rerun()

    st.markdown(
        "<div style='text-align:center;color:#4A5568;font-size:.76rem;"
        "padding:2rem 0 1rem;border-top:1px solid #21262D;margin-top:1.5rem;'>"
        "🧠 NoteMap AI &nbsp;·&nbsp; Powered by Groq + Llama 3 &nbsp;·&nbsp;"
        " Built for learners everywhere</div>",
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════════════════════════
#  EMPTY STATE
# ══════════════════════════════════════════════════════════════════
else:
    st.markdown("""
    <div class="empty-wrap">
      <div class="empty-icon">🗺️</div>
      <div style="font-size:1.15rem;font-weight:600;color:#8B949E;margin-bottom:.4rem;">
        Your results will appear here
      </div>
      <div style="font-size:.9rem;">
        Paste notes above → choose outputs → hit Generate
      </div>
      <div class="step-grid">
        <div class="step-box">
          <div style="font-size:1.8rem;">📝</div>
          <div style="font-size:.82rem;color:#8B949E;margin-top:.3rem;">Paste or upload</div>
        </div>
        <div style="color:#FF6B35;line-height:3rem;font-size:1.2rem;">→</div>
        <div class="step-box">
          <div style="font-size:1.8rem;">⚙️</div>
          <div style="font-size:.82rem;color:#8B949E;margin-top:.3rem;">Pick outputs</div>
        </div>
        <div style="color:#FF6B35;line-height:3rem;font-size:1.2rem;">→</div>
        <div class="step-box">
          <div style="font-size:1.8rem;">🚀</div>
          <div style="font-size:.82rem;color:#8B949E;margin-top:.3rem;">Generate</div>
        </div>
        <div style="color:#FF6B35;line-height:3rem;font-size:1.2rem;">→</div>
        <div class="step-box">
          <div style="font-size:1.8rem;">🎯</div>
          <div style="font-size:.82rem;color:#8B949E;margin-top:.3rem;">Study smarter</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)