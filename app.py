import asyncio
import html
import io
import json
import re
import time
from collections import Counter

import httpx
import streamlit as st
import streamlit.components.v1 as components

from mindmap import generate_interactive_map, generate_static_map
from prompt import FLASHCARD_PROMPT, MINDMAP_PROMPT, NOTES_PROMPT, PLAN_PROMPT, QUIZ_PROMPT

st.set_page_config(page_title="NoteMap AI", page_icon="🧠", layout="wide", initial_sidebar_state="collapsed")

st.markdown(
    """
<style>
:root{--bg:#0d1117;--surface:#161b22;--border:#30363d;--muted:#8b949e;--text:#e6edf3;--accent:#ff6b35;--danger:#e63946}
html,body,[data-testid="stAppViewContainer"]{background:var(--bg)!important;color:var(--text)!important}
#MainMenu,footer,header{visibility:hidden}
.stButton>button{transition:all .2s ease!important}
.stButton>button:hover{transform:scale(1.02)!important;box-shadow:0 0 16px rgba(255,107,53,.45)!important}
.card{background:linear-gradient(180deg,rgba(22,27,34,.92),rgba(22,27,34,.75));backdrop-filter:blur(6px);border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:10px;transition:all .2s ease}
.card:hover{transform:translateY(-2px)}
.tag{display:inline-block;border:1px solid var(--border);border-radius:999px;padding:2px 10px;font-size:12px;color:var(--muted)}
.mobile-full .stButton>button{width:100%}
</style>
""",
    unsafe_allow_html=True,
)

DEFAULTS = {
    "map_data": None,
    "html_map": None,
    "static_fig": None,
    "notes_data": None,
    "fc_data": None,
    "quiz_data": None,
    "plan_data": None,
    "last_input": "",
    "error_payload": None,
    "theme": "dark",
    "generation_lock": False,
    "generation_count": 0,
    "feature_counter": Counter(),
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


def sanitize_text(raw: str) -> str:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", raw)
    return html.escape(cleaned.strip())


def parse_json_relaxed(raw: str):
    candidate = raw.strip()
    if "```" in candidate:
        parts = candidate.split("```")
        candidate = parts[1] if len(parts) > 1 else parts[0]
        candidate = candidate.removeprefix("json").strip()
    return json.loads(candidate)


async def call_groq_json_async(api_key: str, prompt: str, text: str) -> dict:
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt + text}],
        "temperature": 0.2,
        "max_tokens": 2200,
    }
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    timeout = httpx.Timeout(9.0, connect=3.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        for attempt in range(2):
            resp = await client.post("https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers)
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
            try:
                return parse_json_relaxed(raw)
            except json.JSONDecodeError:
                if attempt == 1:
                    return {"error": "AI response parsing failed"}
        return {"error": "AI response parsing failed"}


async def generate_selected(api_key: str, text: str, selected: dict) -> dict:
    jobs = {}
    if selected.get("map"):
        jobs["map"] = call_groq_json_async(api_key, MINDMAP_PROMPT, text)
    if selected.get("notes"):
        jobs["notes"] = call_groq_json_async(api_key, NOTES_PROMPT, text)
    if selected.get("cards"):
        jobs["cards"] = call_groq_json_async(api_key, FLASHCARD_PROMPT, text)
    if selected.get("quiz"):
        jobs["quiz"] = call_groq_json_async(api_key, QUIZ_PROMPT, text)
    if selected.get("plan"):
        jobs["plan"] = call_groq_json_async(api_key, PLAN_PROMPT, text)

    keys = list(jobs.keys())
    vals = await asyncio.gather(*jobs.values(), return_exceptions=True)
    out = {}
    for k, v in zip(keys, vals):
        out[k] = {"error": str(v)} if isinstance(v, Exception) else v
    return out


def copy_button(text: str, key: str, label: str):
    safe_text = text.replace("`", "\\`")
    components.html(
        f"""
<button style="padding:6px 10px;border-radius:8px;border:1px solid #30363d;background:#161b22;color:#e6edf3;cursor:pointer" onclick="navigator.clipboard.writeText(`{safe_text}`)">{label}</button>
""",
        height=40,
        key=f"copy_{key}",
    )


def validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


st.title("🧠 NoteMap AI")
st.caption("Based on common NEET/JEE patterns")

with st.sidebar:
    st.subheader("Settings")
    email = st.text_input("Email", placeholder="student@example.com")
    dark_mode = st.toggle("Dark mode", value=st.session_state.theme == "dark")
    st.session_state.theme = "dark" if dark_mode else "light"
    st.caption(f"Generations: {st.session_state.generation_count}")
    if st.session_state.feature_counter:
        st.caption(f"Most used feature: {st.session_state.feature_counter.most_common(1)[0][0]}")

api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
input_method = st.radio("Input type", ["Paste Text", "Upload PDF"], horizontal=True)
source_text = ""

if input_method == "Paste Text":
    raw = st.text_area("Notes", height=180, placeholder="Paste your chapter/notes")
    source_text = raw
else:
    uploaded = st.file_uploader("Upload PDF", type=["pdf"])
    if uploaded:
        if uploaded.size > 5 * 1024 * 1024:
            st.error("Max file size is 5MB.")
            st.stop()
        with st.spinner("Reading PDF..."):
            import fitz

            doc = fitz.open(stream=uploaded.read(), filetype="pdf")
            pages = [doc[i].get_text("text").strip() for i in range(len(doc))]
            doc.close()
            source_text = "\n\n".join(p for p in pages if p)
            st.success(f"Extracted text from {len(pages)} pages")

s1, s2, s3, s4, s5 = st.columns(5)
with s1:
    gen_map = st.checkbox("🗺️ Mind Map", True)
with s2:
    gen_notes = st.checkbox("🧾 Summary", True)
with s3:
    gen_cards = st.checkbox("🃏 Quick Revision Cards", True)
with s4:
    gen_quiz = st.checkbox("❓ MCQ Practice", True)
with s5:
    gen_plan = st.checkbox("📅 7-Day Revision Plan", True)

selected = {"map": gen_map, "notes": gen_notes, "cards": gen_cards, "quiz": gen_quiz, "plan": gen_plan}

if st.session_state.generation_count >= 1:
    st.warning("Daily free limit reached. Unlock unlimited maps for ₹49")
    with st.expander("Free vs Premium"):
        st.markdown("- Free: 1 map/day\n- Premium: unlimited\n- Free: No PDF\n- Premium: PDF upload\n- Free: No quiz\n- Premium: MCQ practice")

if st.button("Generate", disabled=st.session_state.generation_lock):
    if not validate_email(email):
        st.error("Enter a valid email address.")
        st.stop()
    if not api_key.strip():
        st.error("API key required.")
        st.stop()
    if not source_text.strip():
        st.error("Please provide input notes.")
        st.stop()
    if not any(selected.values()):
        st.error("Select at least one feature.")
        st.stop()

    st.session_state.generation_lock = True
    clean_text = sanitize_text(source_text)[:25000]
    st.session_state.last_input = clean_text

    start = time.time()
    with st.spinner("Generating..."):
        result = asyncio.run(generate_selected(api_key.strip(), clean_text, selected))

    st.session_state.error_payload = None
    if "map" in result:
        st.session_state.map_data = result["map"]
        if isinstance(result["map"], dict) and result["map"].get("error"):
            st.session_state.error_payload = result["map"]
        else:
            st.session_state.html_map = generate_interactive_map(result["map"])
            st.session_state.static_fig = generate_static_map(result["map"])
    if "notes" in result:
        st.session_state.notes_data = result["notes"]
    if "cards" in result:
        st.session_state.fc_data = result["cards"]
    if "quiz" in result:
        st.session_state.quiz_data = result["quiz"]
    if "plan" in result:
        st.session_state.plan_data = result["plan"]

    st.session_state.generation_count += 1
    for k, v in selected.items():
        if v:
            st.session_state.feature_counter[k] += 1

    elapsed = time.time() - start
    if elapsed > 10:
        st.warning(f"Generation took {elapsed:.1f}s (target <10s).")
    st.session_state.generation_lock = False
    st.rerun()


if st.session_state.error_payload:
    st.error(json.dumps(st.session_state.error_payload))

has_result = any(
    [
        st.session_state.map_data,
        st.session_state.notes_data,
        st.session_state.fc_data,
        st.session_state.quiz_data,
        st.session_state.plan_data,
    ]
)

if not has_result:
    st.info("Generate to see exam-focused outputs.")
    st.stop()

if st.session_state.map_data and not st.session_state.map_data.get("error"):
    st.subheader("🗺️ Mind Map")
    st.caption("⭐ = High Weightage | ❓ = Exam questions")
    t1, t2 = st.columns(2)
    show_defs = t1.toggle("Show Definitions", value=True)
    show_q = t2.toggle("Show Exam Questions", value=True, help="Focus here first during revision")
    components.html(st.session_state.html_map, height=720, scrolling=False)

    if st.session_state.static_fig:
        b = io.BytesIO()
        st.session_state.static_fig.savefig(b, format="png", dpi=180, bbox_inches="tight", facecolor="#0D1117")
        b.seek(0)
        st.download_button("Download PNG", data=b, file_name="mindmap.png", mime="image/png")

    if st.button("Regenerate Mind Map"):
        res = asyncio.run(generate_selected(api_key.strip(), st.session_state.last_input, {"map": True}))
        st.session_state.map_data = res["map"]
        if not st.session_state.map_data.get("error"):
            st.session_state.html_map = generate_interactive_map(st.session_state.map_data)
            st.session_state.static_fig = generate_static_map(st.session_state.map_data)
        st.rerun()

if st.session_state.notes_data:
    st.subheader("🧾 Summary")
    notes = st.session_state.notes_data
    if notes.get("error"):
        st.error(json.dumps(notes))
    else:
        st.write(notes.get("overview", ""))
        copy_button(notes.get("overview", ""), "summary", "Copy Summary")
        for sec in notes.get("sections", [])[:6]:
            st.markdown(f"<div class='card'><b>{sec.get('emoji','📌')} {sec.get('title','')}</b><br>{sec.get('summary','')}</div>", unsafe_allow_html=True)
        if st.button("Regenerate Summary"):
            st.session_state.notes_data = asyncio.run(generate_selected(api_key.strip(), st.session_state.last_input, {"notes": True}))["notes"]
            st.rerun()

if st.session_state.fc_data:
    st.subheader("🃏 Quick Revision Cards")
    cards = st.session_state.fc_data
    if cards.get("error"):
        st.error(json.dumps(cards))
    else:
        for c in cards.get("flashcards", [])[:10]:
            st.markdown(f"<div class='card'><b>Q:</b> {c.get('question','')}<br><b>A:</b> {c.get('answer','')}</div>", unsafe_allow_html=True)
        copy_button("\n".join([f"Q: {c.get('question','')} A: {c.get('answer','')}" for c in cards.get("flashcards", [])]), "cards", "Copy Flashcards")
        if st.button("Regenerate Quick Revision Cards"):
            st.session_state.fc_data = asyncio.run(generate_selected(api_key.strip(), st.session_state.last_input, {"cards": True}))["cards"]
            st.rerun()

if st.session_state.quiz_data:
    st.subheader("❓ MCQ Practice")
    qd = st.session_state.quiz_data
    if qd.get("error"):
        st.error(json.dumps(qd))
    else:
        score = 0
        for q in qd.get("questions", [])[:8]:
            st.markdown(f"<div class='card'><b>❓ {q.get('question','')}</b></div>", unsafe_allow_html=True)
            choice = st.radio(f"q_{q.get('id')}", q.get("options", []), key=f"quiz_{q.get('id')}")
            if q.get("options", []).index(choice) == q.get("answer_index"):
                score += 1
        st.metric("Score", f"{score}/8")
        copy_button("\n".join([q.get("question", "") for q in qd.get("questions", [])]), "quiz", "Copy Questions")
        if st.button("Regenerate MCQ Practice"):
            st.session_state.quiz_data = asyncio.run(generate_selected(api_key.strip(), st.session_state.last_input, {"quiz": True}))["quiz"]
            st.rerun()

if st.session_state.plan_data:
    st.subheader("📅 7-Day Revision Plan")
    pd = st.session_state.plan_data
    if pd.get("error"):
        st.error(json.dumps(pd))
    else:
        for day in pd.get("days", [])[:7]:
            tasks = "".join([f"<li>{t}</li>" for t in day.get("tasks", [])])
            st.markdown(f"<div class='card'><b>Day {day.get('day')}: {day.get('focus','')}</b><ul>{tasks}</ul></div>", unsafe_allow_html=True)
        if st.button("Regenerate 7-Day Revision Plan"):
            st.session_state.plan_data = asyncio.run(generate_selected(api_key.strip(), st.session_state.last_input, {"plan": True}))["plan"]
            st.rerun()

if st.button("Reset"):
    for k, v in DEFAULTS.items():
        if k in ("theme", "generation_count", "feature_counter"):
            continue
        st.session_state[k] = v
    st.rerun()
