"""
AI Career Intelligence Agent — Streamlit Dashboard
BSc Applied Data Science Communication | Assignment II | LB3114
"""

import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from datetime import datetime
from agent.memory import MemoryManager
from agent.reasoning import ReasoningEngine
from agent.job_analyzer import JobAnalyzer
from agent.planner import CareerPlanner
from agent.email_sender import EmailSender

st.set_page_config(
    page_title="ACIA — AI Career Intelligence Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"], .stApp {
  font-family: 'Inter', sans-serif !important;
  background-color: #0c0e16 !important;
  color: #e2e8f0 !important;
}

[data-testid="stSidebar"] {
  background: #080a10 !important;
  border-right: 1px solid #1a1f2e !important;
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
[data-testid="stSidebar"] .stTextInput input,
[data-testid="stSidebar"] .stTextArea textarea {
  background: #0f1218 !important;
  border: 1px solid #1a1f2e !important;
  border-radius: 7px !important;
  color: #e2e8f0 !important;
  font-size: 0.85rem !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: #0f1218 !important;
  border: 1px solid #1a1f2e !important;
  color: #e2e8f0 !important;
  border-radius: 7px !important;
}

.block-container {
  background: #0c0e16 !important;
  padding: 1.5rem 2rem 2rem !important;
  max-width: 1180px !important;
}

/* Cards */
.card {
  background: #12151f;
  border: 1px solid #1a1f2e;
  border-radius: 10px;
  padding: 18px 20px;
  margin-bottom: 12px;
}
.card-blue {
  background: #0d1424;
  border: 1px solid #1e3a5f;
  border-left: 3px solid #3b82f6;
  border-radius: 10px;
  padding: 18px 20px;
  margin-bottom: 12px;
}

/* Tags */
.tag     { display:inline-block; background:#0d1e36; border:1px solid #1e3a5f; color:#60a5fa; border-radius:4px; padding:2px 9px; font-size:0.73rem; margin:2px; font-weight:500; }
.tag-ok  { display:inline-block; background:#071a11; border:1px solid #14532d; color:#4ade80; border-radius:4px; padding:2px 9px; font-size:0.73rem; margin:2px; font-weight:500; }
.tag-bad { display:inline-block; background:#1a0a0a; border:1px solid #7f1d1d; color:#f87171; border-radius:4px; padding:2px 9px; font-size:0.73rem; margin:2px; font-weight:500; }

.big-score { font-size:2.6rem; font-weight:700; font-family:'JetBrains Mono',monospace; line-height:1; }

.metric-box { background:#12151f; border:1px solid #1a1f2e; border-radius:8px; padding:12px 8px; text-align:center; }
.metric-num { font-size:1.4rem; font-weight:700; color:#3b82f6; font-family:'JetBrains Mono',monospace; }
.metric-lbl { font-size:0.65rem; color:#475569; margin-top:3px; text-transform:uppercase; letter-spacing:0.07em; }

/* Chat */
.bubble-user {
  background:linear-gradient(135deg,#1d4ed8,#1e40af);
  color:#fff; border-radius:14px 14px 3px 14px;
  padding:9px 15px; margin:5px 0 5px auto;
  max-width:74%; font-size:0.86rem; line-height:1.55;
  display:block;
}
.bubble-ai {
  background:#12151f; border:1px solid #1a1f2e; color:#e2e8f0;
  border-radius:14px 14px 14px 3px;
  padding:9px 15px; margin:5px 0;
  max-width:80%; font-size:0.86rem; line-height:1.65;
  display:block;
}

/* Roadmap */
.rmap-row { display:flex; gap:12px; align-items:flex-start; padding:10px 0; border-bottom:1px solid #1a1f2e; }
.rmap-num { background:#1d4ed8; color:#fff; min-width:24px; height:24px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:600; margin-top:2px; flex-shrink:0; }

/* Sample items */
.sample-item { background:#0f1218; border:1px solid #1a1f2e; border-radius:7px; padding:8px 12px; font-size:0.78rem; color:#94a3b8; line-height:1.5; margin-bottom:6px; }

/* Info box */
.info-box { background:#0f1218; border:1px solid #1a1f2e; border-radius:8px; padding:13px 15px; font-size:0.78rem; color:#94a3b8; line-height:1.8; }
.info-box a { color:#60a5fa !important; text-decoration:none; }
.info-box code { background:#080a10; border:1px solid #1a1f2e; border-radius:3px; padding:1px 5px; font-family:'JetBrains Mono',monospace; font-size:0.76rem; color:#a5b4fc; }

/* Inputs */
.stTextInput input, .stTextArea textarea {
  background:#12151f !important; border:1px solid #1a1f2e !important;
  border-radius:7px !important; color:#e2e8f0 !important;
  font-family:'Inter',sans-serif !important; font-size:0.87rem !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color:#3b82f6 !important;
  box-shadow:0 0 0 2px rgba(59,130,246,0.15) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color:#334155 !important; }

/* Buttons */
.stButton > button {
  background:#1d4ed8 !important; color:#fff !important;
  border:none !important; border-radius:7px !important;
  font-family:'Inter',sans-serif !important; font-weight:500 !important;
  font-size:0.85rem !important; padding:0.4rem 1rem !important;
  letter-spacing:0.01em !important;
}
.stButton > button:hover { background:#1e40af !important; box-shadow:0 2px 10px rgba(29,78,216,0.4) !important; }

/* Tabs */
[data-baseweb="tab-list"] { border-bottom:1px solid #1a1f2e !important; gap:0 !important; background:transparent !important; }
[data-baseweb="tab"] { font-family:'Inter',sans-serif !important; font-weight:500 !important; font-size:0.84rem !important; color:#475569 !important; padding:8px 18px !important; border-radius:0 !important; background:transparent !important; }
[aria-selected="true"] { color:#3b82f6 !important; border-bottom:2px solid #3b82f6 !important; }

.sec-lbl { font-size:0.65rem; font-weight:600; color:#334155; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:7px; }

hr { border-color:#1a1f2e !important; }
h1,h2,h3,h4 { font-family:'Inter',sans-serif !important; font-weight:600 !important; color:#f1f5f9 !important; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ────────────────────────────────────────────────────
def status_badge(val):
    if val: return '<span style="background:#071a11;border:1px solid #14532d;color:#4ade80;border-radius:4px;padding:2px 8px;font-size:0.71rem;font-weight:500;">Active</span>'
    return '<span style="background:#1a0a0a;border:1px solid #7f1d1d;color:#f87171;border-radius:4px;padding:2px 8px;font-size:0.71rem;font-weight:500;">Not set</span>'

# ── Sample data ────────────────────────────────────────────────
SAMPLE_JOB = """Data Scientist — FinTech Startup (Colombo, Sri Lanka)

We are looking for a passionate Data Scientist to join our growing team.

Requirements:
- 2+ years with Python, Pandas, NumPy
- Machine Learning algorithms (regression, classification, clustering)
- SQL and relational databases
- TensorFlow or PyTorch for deep learning
- Data visualisation (Matplotlib, Seaborn, Tableau)
- Cloud experience (AWS or GCP) is a plus
- Docker, MLflow preferred

Responsibilities:
- Build and deploy ML models to production
- Analyse large datasets to extract business insights
- Collaborate with engineering teams on data pipelines
- Present findings to senior leadership"""

SAMPLE_QUESTIONS = [
    "What skills do I need to become a Machine Learning Engineer?",
    "How do I prepare for a data science technical interview?",
    "What projects should I build for my portfolio?",
    "How long will it take to go from student to junior data scientist?",
    "What is the difference between a data analyst and a data scientist?",
]
SAMPLE_GOALS = [
    "Machine Learning Engineer at a tech company",
    "Data Scientist at a FinTech startup",
    "AI Research Engineer",
    "Backend Software Engineer",
    "Data Analyst at a bank",
    "Full Stack Developer",
]
SAMPLE_PROFILE = {
    "name": "Kavya Perera",
    "career_goal": "Machine Learning Engineer",
    "skills": ["Python", "SQL", "Machine Learning", "TensorFlow", "Pandas", "NumPy", "Git"],
    "experience": "Student",
}

# ── Init ───────────────────────────────────────────────────────
@st.cache_resource
def init_services():
    mem  = MemoryManager()
    reas = ReasoningEngine()
    return mem, reas, JobAnalyzer(mem, reas), CareerPlanner(reas)

memory, reasoning, job_analyzer, planner = init_services()

# Restore sidebar credentials on every rerun
for _env, _ss in [("GROQ_API_KEY","_groq"),("SMTP_USER","_smtp_u"),("SMTP_PASS","_smtp_p")]:
    if st.session_state.get(_ss):
        os.environ[_env] = st.session_state[_ss]

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:14px 0 10px;">
      <div style="font-size:1.1rem;font-weight:700;color:#f1f5f9;letter-spacing:-0.2px;">ACIA</div>
      <div style="font-size:0.71rem;color:#334155;margin-top:2px;text-transform:uppercase;letter-spacing:0.06em;">AI Career Intelligence Agent</div>
    </div>""", unsafe_allow_html=True)
    st.divider()

    # API Keys
    groq_key  = os.getenv("GROQ_API_KEY","")
    smtp_user = os.getenv("SMTP_USER","")
    smtp_pass = os.getenv("SMTP_PASS","")

    with st.expander("API Keys & Credentials", expanded=not bool(groq_key)):
        st.markdown(f'<div style="font-size:0.76rem;margin-bottom:6px;">Groq AI &nbsp; {status_badge(groq_key)}</div>', unsafe_allow_html=True)
        new_groq = st.text_input("Groq API Key", value=groq_key, type="password",
                                 placeholder="gsk_...", label_visibility="collapsed")
        st.markdown('<div class="info-box" style="margin-bottom:10px;">Get free key: <a href="https://console.groq.com" target="_blank">console.groq.com</a> → API Keys → Create API Key</div>', unsafe_allow_html=True)

        st.markdown(f'<div style="font-size:0.76rem;margin-bottom:6px;">Gmail SMTP &nbsp; {status_badge(smtp_user and smtp_pass)}</div>', unsafe_allow_html=True)
        new_smtp_user = st.text_input("Gmail", value=smtp_user, placeholder="you@gmail.com", label_visibility="collapsed")
        new_smtp_pass = st.text_input("App Password", value=smtp_pass, type="password",
                                      placeholder="16-character app password", label_visibility="collapsed")
        st.markdown('<div class="info-box">Generate App Password:<br><a href="https://myaccount.google.com/security" target="_blank">Google Account → Security</a> → 2-Step Verification → <a href="https://myaccount.google.com/apppasswords" target="_blank">App Passwords</a></div>', unsafe_allow_html=True)

        if st.button("Save Credentials", use_container_width=True):
            if new_groq:      os.environ["GROQ_API_KEY"] = new_groq.strip();      st.session_state["_groq"]   = new_groq.strip()
            if new_smtp_user: os.environ["SMTP_USER"]    = new_smtp_user.strip(); st.session_state["_smtp_u"] = new_smtp_user.strip()
            if new_smtp_pass: os.environ["SMTP_PASS"]    = new_smtp_pass.strip(); st.session_state["_smtp_p"] = new_smtp_pass.strip()
            st.cache_resource.clear()
            st.success("Saved.")
            st.rerun()

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    if st.button("Load Sample Profile", use_container_width=True):
        memory.save_profile({**SAMPLE_PROFILE, "updated_at": datetime.now().isoformat()})
        st.success("Sample profile loaded.")
        st.rerun()

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="sec-lbl">Profile</div>', unsafe_allow_html=True)

    profile = memory.get_profile()
    with st.form("profile_form"):
        name        = st.text_input("Full Name",   value=profile.get("name",""), placeholder="Your name")
        career_goal = st.text_input("Career Goal", value=profile.get("career_goal",""), placeholder="e.g. Machine Learning Engineer")
        skills_raw  = st.text_area("Skills (comma-separated)", value=", ".join(profile.get("skills",[])), height=72, placeholder="Python, SQL, Machine Learning...")
        opts = ["Student","Graduate","Junior (0-2 yrs)","Mid (2-5 yrs)","Senior (5+ yrs)"]
        exp  = profile.get("experience","Student")
        experience = st.selectbox("Experience", opts, index=opts.index(exp) if exp in opts else 0)
        if st.form_submit_button("Save Profile", use_container_width=True):
            memory.save_profile({
                "name":name, "career_goal":career_goal,
                "skills":[s.strip() for s in skills_raw.split(",") if s.strip()],
                "experience":experience, "updated_at":datetime.now().isoformat()
            })
            st.success("Saved.")
            st.rerun()

    st.divider()
    stats = memory.get_stats()
    c1, c2 = st.columns(2)
    c1.markdown(f'<div class="metric-box"><div class="metric-num">{stats["analyses"]}</div><div class="metric-lbl">Analyses</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-box"><div class="metric-num">{stats["chats"]}</div><div class="metric-lbl">Chats</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    with st.expander("Delete History"):
        st.markdown('<div style="font-size:0.76rem;color:#f87171;margin-bottom:8px;">Permanently removes selected data.</div>', unsafe_allow_html=True)
        d1 = st.checkbox("Chat history")
        d2 = st.checkbox("Job analyses")
        d3 = st.checkbox("My profile")
        if st.button("Delete Selected", use_container_width=True):
            if d1: memory.save_chat_history([]); st.session_state.pop("chat_history", None)
            if d2: memory.delete_analyses()
            if d3: memory.delete_profile()
            st.success("Done.")
            st.rerun()

    st.divider()
    st.caption("Turning data into direction for your future")

# ── Header ──────────────────────────────────────────────────────
st.markdown("""
<div style="padding:2px 0 18px;">
  <div style="font-size:1.4rem;font-weight:700;color:#f1f5f9;letter-spacing:-0.4px;">AI Career Intelligence Agent</div>
  <div style="font-size:0.81rem;color:#334155;margin-top:4px;">Autonomous career planning · job analysis · AI-powered guidance · daily AI news</div>
</div>""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Chat", "Job Analyzer", "Career Roadmap", "AI News", "Daily Report"])

# ══ TAB 1 — Chat ══════════════════════════════════════════════
with tab1:
    col_chat, col_samples = st.columns([3, 1], gap="large")

    with col_chat:
        st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;margin-bottom:14px;">Career Advisor Chat</div>', unsafe_allow_html=True)

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = memory.get_chat_history()

        if not st.session_state.chat_history:
            st.markdown('<div class="bubble-ai">Hello. I am your AI Career Intelligence Agent.<br>Ask me anything about careers, skills, interviews, or industry trends.<br><span style="color:#334155;font-size:0.78rem;">Use the sample questions on the right to get started.</span></div>', unsafe_allow_html=True)

        for msg in st.session_state.chat_history[-20:]:
            css = "bubble-user" if msg["role"] == "user" else "bubble-ai"
            st.markdown(f'<div class="{css}">{msg["content"]}</div>', unsafe_allow_html=True)

        with st.form("chat_form", clear_on_submit=True):
            ci, cb = st.columns([5, 1])
            with ci: user_msg = st.text_input("", placeholder="Type your question here...", label_visibility="collapsed")
            with cb: send = st.form_submit_button("Send")

        if send and user_msg.strip():
            with st.spinner(""):
                response = reasoning.chat(user_msg, memory.get_profile(), st.session_state.chat_history)
            st.session_state.chat_history.extend([
                {"role":"user","content":user_msg},
                {"role":"assistant","content":response}
            ])
            memory.save_chat_history(st.session_state.chat_history)
            memory.increment_stat("chats")
            st.rerun()

        if st.button("Clear History"):
            st.session_state.chat_history = []
            memory.save_chat_history([])
            st.rerun()

    with col_samples:
        st.markdown('<div style="font-size:0.78rem;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:10px;">Sample Questions</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.74rem;color:#334155;margin-bottom:10px;">Copy and paste into the chat to try the agent.</div>', unsafe_allow_html=True)
        for q in SAMPLE_QUESTIONS:
            st.markdown(f'<div class="sample-item">{q}</div>', unsafe_allow_html=True)

# ══ TAB 2 — Job Analyzer ══════════════════════════════════════
with tab2:
    col_main, col_sample = st.columns([3, 1], gap="large")

    with col_main:
        st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;margin-bottom:4px;">Job Match Analyzer</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.8rem;color:#475569;margin-bottom:14px;">Paste any job description for an AI-powered compatibility analysis against your profile.</div>', unsafe_allow_html=True)

        job_desc = st.text_area("", height=190, placeholder="Paste job description here...", label_visibility="collapsed")
        ca, _ = st.columns([1,3])
        with ca: analyze_btn = st.button("Analyze", use_container_width=True)

        if analyze_btn:
            if not job_desc.strip():
                st.warning("Paste a job description first.")
            elif not memory.get_profile().get("skills"):
                st.warning("Add your skills in the sidebar first.")
            else:
                with st.spinner("Analyzing..."):
                    result = job_analyzer.analyze(job_desc, memory.get_profile())
                memory.save_analysis(result)
                memory.increment_stat("analyses")

                score = result.get("match_score", 0)
                sc    = "#4ade80" if score>=70 else "#fbbf24" if score>=50 else "#f87171"
                sc_bg = "#071a11" if score>=70 else "#1a1500" if score>=50 else "#1a0a0a"

                c1,c2,c3 = st.columns(3)
                with c1:
                    st.markdown(
                        f'<div class="card" style="text-align:center;background:{sc_bg};border-color:{sc}33;">'
                        f'<div class="sec-lbl">Match Score</div>'
                        f'<div class="big-score" style="color:{sc};">{score}%</div>'
                        f'<div style="font-size:0.74rem;color:#475569;margin-top:5px;">{result.get("hiring_likelihood","—")} hiring likelihood</div>'
                        f'</div>', unsafe_allow_html=True)
                with c2:
                    matched = result.get("matched_skills",[])
                    tags = "".join(f'<span class="tag-ok">{s}</span>' for s in matched) or '<span style="color:#334155;font-size:0.8rem;">None matched</span>'
                    st.markdown(f'<div class="card"><div class="sec-lbl">Matched Skills ({len(matched)})</div>{tags}</div>', unsafe_allow_html=True)
                with c3:
                    missing = result.get("missing_skills",[])
                    tags = "".join(f'<span class="tag-bad">{s}</span>' for s in missing) or '<span style="color:#4ade80;font-size:0.8rem;">None missing</span>'
                    st.markdown(f'<div class="card"><div class="sec-lbl">Missing Skills ({len(missing)})</div>{tags}</div>', unsafe_allow_html=True)

                st.markdown('<div class="card-blue">', unsafe_allow_html=True)
                st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#93c5fd;margin-bottom:8px;">AI Suitability Analysis</div>', unsafe_allow_html=True)
                st.write(result.get("explanation",""))
                st.markdown('</div>', unsafe_allow_html=True)

                if result.get("suggestions"):
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#f1f5f9;margin-bottom:8px;">Improvement Suggestions</div>', unsafe_allow_html=True)
                    for i,s in enumerate(result["suggestions"],1): st.markdown(f"{i}. {s}")
                    st.markdown('</div>', unsafe_allow_html=True)

                if result.get("trending_skills"):
                    tags = "".join(f'<span class="tag">{s}</span>' for s in result["trending_skills"])
                    st.markdown(f'<div class="card"><div class="sec-lbl" style="margin-bottom:8px;">Trending Skills in This Role</div>{tags}</div>', unsafe_allow_html=True)

    with col_sample:
        st.markdown('<div style="font-size:0.78rem;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;">Sample Job Posting</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.74rem;color:#334155;margin-bottom:10px;">Copy the text below and paste it into the analyzer.</div>', unsafe_allow_html=True)
        # Show as scrollable text area — properly sized and no cut-off
        st.text_area("", value=SAMPLE_JOB, height=420, disabled=True, label_visibility="collapsed")

# ══ TAB 3 — Roadmap ═══════════════════════════════════════════
with tab3:
    col_main, col_sample = st.columns([3,1], gap="large")

    with col_main:
        st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;margin-bottom:4px;">Career Roadmap Generator</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.8rem;color:#475569;margin-bottom:14px;">Enter a career goal to get a personalised AI-generated phase-by-phase action plan.</div>', unsafe_allow_html=True)

        profile = memory.get_profile()
        cg, cb  = st.columns([3,1])
        with cg: custom_goal = st.text_input("", value=profile.get("career_goal",""), placeholder="e.g. Machine Learning Engineer", label_visibility="collapsed")
        with cb: gen_btn = st.button("Generate", use_container_width=True)

        if gen_btn:
            if not custom_goal.strip():
                st.warning("Enter a career goal.")
            else:
                with st.spinner("Building roadmap..."):
                    roadmap = planner.generate_roadmap(custom_goal, memory.get_profile())

                for pi, phase in enumerate(roadmap.get("phases",[])):
                    st.markdown(
                        f'<div class="card">'
                        f'<div class="sec-lbl">Phase {pi+1} &nbsp;·&nbsp; {phase.get("timeline","")}</div>'
                        f'<div style="font-size:0.9rem;font-weight:600;color:#f1f5f9;margin:5px 0 11px;">{phase.get("title","")}</div>',
                        unsafe_allow_html=True)
                    for si, step in enumerate(phase.get("steps",[])):
                        res = f'<span class="tag" style="margin-top:4px;display:inline-block;">{step["resource"]}</span>' if step.get("resource") else ""
                        st.markdown(
                            f'<div class="rmap-row">'
                            f'<div class="rmap-num">{si+1}</div>'
                            f'<div><div style="font-weight:500;font-size:0.85rem;color:#e2e8f0;">{step.get("action","")}</div>'
                            f'<div style="color:#475569;font-size:0.77rem;margin-top:2px;">{step.get("detail","")}</div>'
                            f'{res}</div></div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                if roadmap.get("summary"):
                    st.markdown(
                        f'<div class="card-blue">'
                        f'<div class="sec-lbl">Strategic Overview</div>'
                        f'<div style="color:#cbd5e1;line-height:1.7;margin-top:6px;font-size:0.86rem;">{roadmap["summary"]}</div>'
                        f'</div>', unsafe_allow_html=True)

        analyses = memory.get_recent_analyses(3)
        if analyses:
            st.divider()
            st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#f1f5f9;margin-bottom:10px;">Recent Analyses</div>', unsafe_allow_html=True)
            for a in analyses:
                s  = a.get("match_score",0)
                sc = "#4ade80" if s>=70 else "#fbbf24" if s>=50 else "#f87171"
                st.markdown(
                    f'<div class="card" style="padding:10px 14px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<div><span style="font-weight:500;font-size:0.85rem;color:#e2e8f0;">{a.get("job_title","Analysis")}</span>'
                    f'<span style="color:#334155;font-size:0.72rem;margin-left:10px;">{str(a.get("analyzed_at",""))[:10]}</span></div>'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-weight:600;font-size:0.9rem;color:{sc};">{s}%</span>'
                    f'</div></div>', unsafe_allow_html=True)

    with col_sample:
        st.markdown('<div style="font-size:0.78rem;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;">Sample Goals</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.74rem;color:#334155;margin-bottom:10px;">Copy any goal into the input above.</div>', unsafe_allow_html=True)
        for g in SAMPLE_GOALS:
            st.markdown(f'<div class="sample-item">{g}</div>', unsafe_allow_html=True)

# ══ TAB 4 — AI News ═══════════════════════════════════════════
with tab4:
    st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;margin-bottom:4px;">Daily AI & Tech News</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.8rem;color:#475569;margin-bottom:16px;">AI-curated industry news relevant to your career. Refreshes on demand.</div>', unsafe_allow_html=True)

    fc, sc, _ = st.columns([1,1,4])
    with fc: fetch_btn = st.button("Fetch News", use_container_width=True)
    with sc: email_btn = st.button("Email to Me", use_container_width=True)

    if fetch_btn or "ai_news" not in st.session_state:
        with st.spinner("Fetching news digest..."):
            st.session_state.ai_news = reasoning.get_ai_news()

    articles = st.session_state.get("ai_news",{}).get("articles",[])

    if articles:
        cats     = list({a.get("category","General") for a in articles})
        selected = st.multiselect("Filter by category", cats, default=cats)
        filtered = [a for a in articles if a.get("category","General") in selected]

        cols = st.columns(2)
        for idx, art in enumerate(filtered):
            imp   = art.get("importance","Medium")
            imp_c = "#f87171" if imp=="High" else "#fbbf24" if imp=="Medium" else "#475569"
            with cols[idx % 2]:
                st.markdown(
                    f'<div class="card" style="margin-bottom:10px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
                    f'<span class="tag">{art.get("category","General")}</span>'
                    f'<span style="font-size:0.7rem;color:{imp_c};font-weight:500;">{imp}</span>'
                    f'</div>'
                    f'<div style="font-weight:600;font-size:0.86rem;color:#f1f5f9;margin-bottom:5px;line-height:1.4;">{art.get("title","")}</div>'
                    f'<div style="font-size:0.79rem;color:#94a3b8;line-height:1.6;margin-bottom:8px;">{art.get("summary","")}</div>'
                    f'<div style="font-size:0.74rem;color:#475569;"><span style="color:#60a5fa;font-weight:500;">Career relevance</span> — {art.get("career_relevance","")}</div>'
                    f'</div>', unsafe_allow_html=True)

        if email_btn:
            prof  = memory.get_profile()
            email = prof.get("email","")
            if not email:
                st.warning("Set your email in the Daily Report tab first.")
            else:
                with st.spinner("Sending..."):
                    result = EmailSender().send_news_digest(email, prof, articles)
                if result["success"]:
                    st.success(f"News digest sent to {email}.")
                else:
                    st.error(result["error"])
    else:
        st.markdown('<div class="card" style="text-align:center;padding:36px;"><div style="color:#334155;font-size:0.85rem;">Click Fetch News to load today\'s digest.</div></div>', unsafe_allow_html=True)

# ══ TAB 5 — Daily Report ══════════════════════════════════════
with tab5:
    col_main, col_info = st.columns([3,1], gap="large")

    with col_main:
        st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f1f5f9;margin-bottom:4px;">Daily Career Intelligence Report</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.8rem;color:#475569;margin-bottom:16px;">Send a professionally formatted HTML career report to your inbox.</div>', unsafe_allow_html=True)

        profile = memory.get_profile()
        ce, c_test, c_send = st.columns([3,1,1])
        with ce: recipient_email = st.text_input("", value=profile.get("email",""), placeholder="your@email.com", label_visibility="collapsed")
        with c_test: test_btn = st.button("Test Email", use_container_width=True)
        with c_send: send_btn = st.button("Send Report", use_container_width=True)

        if test_btn:
            u = os.getenv("SMTP_USER","")
            p = os.getenv("SMTP_PASS","").replace(" ","")
            st.markdown('<div class="card" style="margin-top:8px;">', unsafe_allow_html=True)
            st.markdown(f"""
**Diagnostics**
- Gmail address: `{u if u else "NOT SET"}`
- App Password: `{"SET — " + str(len(p)) + " characters" if p else "NOT SET"}` (must be 16)
""")
            if u and p:
                import smtplib
                try:
                    with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as s:
                        s.ehlo(); s.starttls(); s.ehlo()
                        s.login(u, p)
                    st.success("Gmail connection successful. You can now send emails.")
                except smtplib.SMTPAuthenticationError:
                    st.error("Authentication failed. Your App Password is incorrect or expired. Generate a new one at myaccount.google.com/apppasswords")
                except Exception as e:
                    st.error(f"Connection error: {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#f1f5f9;margin-bottom:12px;">Report Preview</div>', unsafe_allow_html=True)

        with st.spinner(""):
            preview = EmailSender().generate_report_content(profile, memory)

        m = preview.get("metrics",{})
        for col,(lbl,val) in zip(st.columns(4),[
            ("Profile Score", f"{m.get('profile_completeness',0)}%"),
            ("Jobs Analysed", str(m.get("jobs_analyzed",0))),
            ("Avg Match",     f"{m.get('avg_match_score',0)}%"),
            ("Skills",        str(m.get("skills_count",0))),
        ]):
            col.markdown(f'<div class="metric-box"><div class="metric-num">{val}</div><div class="metric-lbl">{lbl}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#f1f5f9;margin-bottom:8px;">Today\'s Insights</div>', unsafe_allow_html=True)
        for ins in preview.get("insights",[]): st.markdown(f"- {ins}")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.82rem;font-weight:600;color:#f1f5f9;margin-bottom:8px;">Recommended Actions</div>', unsafe_allow_html=True)
        for i, act in enumerate(preview.get("actions",[]),1): st.markdown(f"{i}. {act}")
        st.markdown('</div>', unsafe_allow_html=True)

        if send_btn:
            if not recipient_email.strip():
                st.warning("Enter an email address.")
            else:
                profile["email"] = recipient_email
                memory.save_profile(profile)
                with st.spinner("Sending..."):
                    result = EmailSender().send_report(recipient_email, profile, preview)
                if result["success"]:
                    st.success(f"Report sent to {recipient_email}. Check your inbox and spam folder.")
                    st.balloons()
                else:
                    st.error(result["error"])

    with col_info:
        st.markdown('<div style="font-size:0.78rem;font-weight:600;color:#475569;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:10px;">Email Setup Guide</div>', unsafe_allow_html=True)
        st.markdown("""
<div class="info-box">
<strong style="color:#e2e8f0;">Step 1 — Enter credentials</strong><br>
Use the API Keys panel in the sidebar.<br><br>
<strong style="color:#e2e8f0;">Step 2 — Get an App Password</strong><br>
1. Go to <a href="https://myaccount.google.com/security" target="_blank">Google Account → Security</a><br>
2. Enable 2-Step Verification<br>
3. Open <a href="https://myaccount.google.com/apppasswords" target="_blank">App Passwords</a><br>
4. Create → copy the 16-character code<br>
5. Paste it as App Password in sidebar<br><br>
<strong style="color:#f87171;">Do not use your normal Gmail password.</strong><br><br>
<strong style="color:#e2e8f0;">Step 3 — Test</strong><br>
Click "Test Connection" to verify before sending.
</div>
""", unsafe_allow_html=True)