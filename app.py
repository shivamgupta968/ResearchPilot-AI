import json
from pathlib import Path
from datetime import datetime
import streamlit as st
from agent.orchestrator import ResearchAgent
from agent.report import to_markdown

st.set_page_config(page_title="ResearchPilot AI", page_icon="🔬", layout="wide")

st.markdown("""
<style>

/* ResearchPilot final UI polish */
.stApp, [data-testid="stAppViewContainer"] {
    color: #f4f7fb !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101522 0%,#0b1020 100%) !important;
    border-right: 1px solid #29334a;
}
[data-testid="stSidebar"] * {
    color: #e5eaf5 !important;
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #cbd5e1 !important;
}
.stRadio label, .stToggle label {
    color: #e5eaf5 !important;
}
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(110deg,#0b9f78,#6850c8) !important;
    color: white !important;
    border: 0 !important;
    border-radius: 11px !important;
    font-weight: 700 !important;
    padding: .55rem 1rem !important;
    transition: .2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    filter: brightness(1.15);
    border: 1px solid #38e0b0 !important;
}
[data-testid="stMetric"] {
    background: #151d2d;
    border: 1px solid #303b53;
    padding: 18px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {
    color: #aebbd0 !important;
}
[data-testid="stMetricValue"] {
    color: #38e0b0 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #303b53 !important;
    border-radius: 14px !important;
}
.stTextArea textarea, .stTextInput input {
    background: #111827 !important;
    color: #f8fafc !important;
    border: 1px solid #3b4963 !important;
    border-radius: 10px !important;
}
.stTextArea label, .stTextInput label {
    color: #e5eaf5 !important;
}
.stMarkdown, .stMarkdown p, .stMarkdown li {
    color: #d8e0ed;
}
.stCaption, [data-testid="stCaptionContainer"] {
    color: #aab7cc !important;
}
a {
    color: #49dfb3 !important;
}
hr {
    border-color: #29354b !important;
}

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp {
 background:radial-gradient(circle at 85% 5%,#39245d55,transparent 35%),
 radial-gradient(circle at 5% 15%,#087b5c33,transparent 30%),#090b12;
 color:#f4f5fb;font-family:'DM Sans',sans-serif;
}
.block-container{max-width:1400px;padding-top:2rem}
[data-testid="stSidebar"]{background:#0d101a;border-right:1px solid #292d40}
.hero{padding:40px;border:1px solid #40365c;border-radius:24px;
 background:linear-gradient(115deg,#142b2b,#241b40);margin-bottom:25px}
.hero h1{font-family:'Space Grotesk';font-size:3rem;color:white}
.hero p{font-size:1.05rem;color:#c2c5d5;max-width:760px}
.green{color:#20d6a0}.purple{color:#aa91ff}
.feature{background:#141a29;border:1px solid #30364b;border-radius:16px;padding:20px;min-height:140px}
.feature h3{font-family:'Space Grotesk';color:#20d6a0}
.feature p{color:#aeb5c7}
div[data-testid="stMetric"]{background:#141a29;border:1px solid #30364b;padding:15px;border-radius:14px}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#0aa879,#20d6a0);color:#07140f;border:0;font-weight:800;border-radius:10px}
.stButton>button,.stDownloadButton>button{border-radius:10px;min-height:2.7rem}
[data-testid="stExpander"]{background:#121827;border:1px solid #30364b;border-radius:12px}

/* Premium top navigation */
.top-brand {
    display:flex;
    align-items:center;
    gap:14px;
    padding:18px 22px;
    margin:4px 0 18px 0;
    background:linear-gradient(110deg,rgba(17,31,43,.96),rgba(35,25,57,.96));
    border:1px solid rgba(111,128,165,.25);
    border-radius:18px;
    box-shadow:0 12px 35px rgba(0,0,0,.22);
}
.brand-mark {
    width:44px;height:44px;
    display:flex;align-items:center;justify-content:center;
    border-radius:13px;
    background:linear-gradient(135deg,#0ba77c,#7651d5);
    color:white;font-size:27px;font-weight:800;
}
.brand-name {
    color:#f7f9ff;font-size:21px;font-weight:800;
    letter-spacing:-.5px;
}
.brand-name span {color:#31d6a4;}
.brand-subtitle {
    color:#98a8bd;font-size:9px;
    letter-spacing:2px;font-weight:700;margin-top:3px;
}
.brand-status {
    margin-left:auto;
    color:#a8b8ca;font-size:10px;font-weight:700;
    letter-spacing:1px;
}
.brand-status span {
    display:inline-block;width:7px;height:7px;
    border-radius:50%;background:#31d6a4;
    margin-right:7px;box-shadow:0 0 10px #31d6a4;
}
div[role="radiogroup"] {
    display:flex !important;
    flex-wrap:wrap !important;
    gap:9px !important;
    padding:9px !important;
    margin:0 0 25px 0 !important;
    background:rgba(18,24,39,.88) !important;
    border:1px solid #303b53 !important;
    border-radius:16px !important;
}
div[role="radiogroup"] label {
    background:transparent !important;
    border:1px solid transparent !important;
    border-radius:11px !important;
    padding:9px 17px !important;
    transition:all .2s ease !important;
}
div[role="radiogroup"] label p {
    color:#b9c5d8 !important;
    font-size:13px !important;
    font-weight:650 !important;
}
div[role="radiogroup"] label:has(input:checked) {
    background:linear-gradient(110deg,#087e62,#5140a0) !important;
    border:1px solid #35d5a7 !important;
    box-shadow:0 4px 16px rgba(20,190,140,.17) !important;
}
div[role="radiogroup"] label:has(input:checked) p {
    color:#ffffff !important;
}
div[role="radiogroup"] label:hover {
    border-color:#53617d !important;
    background:#202a3c !important;
}
[data-testid="stSidebar"] {
    border-right:1px solid #29354b !important;
}
@media(max-width:700px) {
    .top-brand {padding:13px;}
    .brand-status {display:none;}
    div[role="radiogroup"] {gap:4px !important;}
    div[role="radiogroup"] label {padding:7px 9px !important;}
}

</style>
""",unsafe_allow_html=True)

HISTORY_FILE = Path("data/research_history.json")

def load_history():
    try:
        if HISTORY_FILE.exists():
            data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        pass
    return []

def save_history(items):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(items[:20], ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

if "history" not in st.session_state:
    st.session_state.history = load_history()
if "result" not in st.session_state:
    st.session_state.result = None

with st.sidebar:
    st.markdown("## ✳ Research<span style='color:#20d6a0'>Pilot</span> AI",unsafe_allow_html=True)
    st.caption("Agentic research workspace")
    st.divider()
    max_results=st.slider("Maximum search results",3,8,5)
    induce_failure=st.toggle("Demonstrate failure recovery",False)
    st.caption("Live web search · Calculator · Retry")


st.markdown("""
<div class="top-brand">
  <div class="brand-mark">✳</div>
  <div>
    <div class="brand-name">ResearchPilot <span>AI</span></div>
    <div class="brand-subtitle">INTELLIGENT RESEARCH WORKSPACE</div>
  </div>
  <div class="brand-status"><span></span> SYSTEM READY</div>
</div>
""", unsafe_allow_html=True)

page = st.radio(
    "MAIN NAVIGATION",
    ["Home", "New Research", "Run History", "Architecture", "About"],
    horizontal=True,
    label_visibility="collapsed"
)

def execute(goal):
    if len(goal.strip())<12:
        st.error("Please enter a more specific research goal.")
        return
    agent=ResearchAgent(max_results=max_results,induce_failure=induce_failure)
    with st.spinner("Planning and executing research tools..."):
        result=agent.run(goal.strip())
    result["created_at"]=datetime.now().strftime("%d %b %Y %I:%M %p")
    st.session_state.result=result
    st.session_state.history.insert(0,result)
    st.session_state.history=st.session_state.history[:20]
    save_history(st.session_state.history)

def show_result(result):
    if not result:
        st.info("Run a research task to see results here.")
        return
    st.markdown("## Research execution")
    a,b,c,d=st.columns(4)
    a.metric("Tool calls",result["metrics"]["tool_calls"])
    b.metric("Sources",len(result["sources"]))
    c.metric("Recoveries",result["metrics"]["recoveries"])
    d.metric("Status",result["status"].upper())

    st.markdown("### 01 · Agent plan")
    for i,step in enumerate(result["plan"],1):
        with st.container(border=True):
            st.markdown(f"**{i:02d} · {step['title']}**")
            st.caption(step["description"])

    st.markdown("### 02 · Tool execution trace")
    for event in result["trace"]:
        with st.expander(f"{event['tool']} · {event['status'].upper()}"):
            st.write(event["message"])
            if event.get("details"):
                st.json(event["details"])

    st.markdown("### 03 · Research brief")
    st.markdown(f"#### {result['report']['title']}")
    st.write(result["report"]["summary"])
    for i,item in enumerate(result["report"]["findings"],1):
        with st.container(border=True):
            st.markdown(f"**{i}. {item['title']}**")
            st.write(item["summary"])
            if item.get("source_url"):
                st.markdown(f"[Open source ↗]({item['source_url']})")

    st.markdown("### Source library")
    for source in result["sources"]:
        st.markdown(f"- [{source['title']}]({source['url']})")

    if result["report"].get("limitations"):
        with st.expander("Methodology and limitations"):
            for item in result["report"]["limitations"]:
                st.write("- "+item)

    x,y=st.columns(2)
    x.download_button("Download JSON",json.dumps(result,indent=2,ensure_ascii=False),
        "researchpilot_run.json","application/json",use_container_width=True)
    y.download_button("Download Markdown",to_markdown(result),
        "researchpilot_brief.md","text/markdown",use_container_width=True)

if page=="Home":
    st.markdown("""
    <div class="hero">
      <div class="green">AGENTIC AI · AUTONOMOUS RESEARCH WORKSPACE</div>
      <h1>Turn complex questions<br>into <span class="green">clear research.</span></h1>
      <p>ResearchPilot AI plans your research, uses live tools, recovers from failures
      and creates structured reports with source links.</p>
      <span class="purple">✦ Live web evidence</span> &nbsp; · &nbsp;
      <span class="green">✦ Visible execution</span> &nbsp; · &nbsp;
      <span class="purple">✦ Failure recovery</span>
    </div>
    """,unsafe_allow_html=True)

    st.markdown("## A smarter research workflow")
    x,y,z=st.columns(3)
    with x:
        st.markdown('<div class="feature"><h3>01 · Plan</h3><p>Break a high-level goal into five visible execution steps.</p></div>',unsafe_allow_html=True)
    with y:
        st.markdown('<div class="feature"><h3>02 · Execute</h3><p>Use live web search and calculator tools to gather evidence.</p></div>',unsafe_allow_html=True)
    with z:
        st.markdown('<div class="feature"><h3>03 · Recover</h3><p>Retry failures and produce an honest structured report.</p></div>',unsafe_allow_html=True)

    st.markdown("## Start your research")
    with st.form("home_form"):
        goal=st.text_area("Research goal",
            "Research the latest developments in agentic AI. Identify three important trends, explain why they matter, and include reliable source links.",
            height=120)
        submit=st.form_submit_button("✦ Start researching",type="primary",use_container_width=True)
    if submit:
        execute(goal)
    show_result(st.session_state.result)

elif page=="New Research":
    st.title("New research")
    with st.form("research_form"):
        goal=st.text_area("Describe your research goal",height=150)
        submit=st.form_submit_button("Run ResearchPilot",type="primary",use_container_width=True)
    if submit:
        execute(goal)
    show_result(st.session_state.result)

elif page=="Run History":
    st.title("Research run history")
    st.caption("Your latest 20 research runs are saved locally and remain available after refresh.")
    if not st.session_state.history:
        st.info("No research runs yet.")
    for i,item in enumerate(st.session_state.history):
        with st.container(border=True):
            st.write(item["goal"])
            st.caption(f"{item.get('created_at','')} · {item['status']} · {len(item['sources'])} sources")
            if st.button("View report",key=f"history_{i}"):
                st.session_state.result=item
    show_result(st.session_state.result)

elif page=="Architecture":
    st.title("System architecture")
    st.markdown("""
    <div class="hero" style="text-align:center">
    <h3>Natural language goal</h3><h2 class="green">↓</h2>
    <h3>Five-step planner</h3><h2 class="green">↓</h2>
    <h3>Live web search + Calculator</h3><h2 class="green">↓</h2>
    <h3>Validation + Retry recovery</h3><h2 class="green">↓</h2>
    <h3>Structured report + Exports</h3>
    </div>
    """,unsafe_allow_html=True)
    st.markdown("### Project modules")
    st.write("- `app.py` — Streamlit user interface")
    st.write("- `agent/planner.py` — Visible execution plan")
    st.write("- `agent/orchestrator.py` — Tool orchestration and recovery")
    st.write("- `agent/tools.py` — Web search and calculator")
    st.write("- `agent/report.py` — Markdown report generation")
    st.info("The current planner is deterministic, not an LLM.")

elif page=="About":
    st.title("About ResearchPilot AI")
    st.markdown('<div class="hero"><h1>Research, with a <span class="green">visible process.</span></h1><p>A transparent tool-using research workflow built to demonstrate planning, orchestration, error recovery and structured reporting.</p></div>',unsafe_allow_html=True)
    st.markdown("### Capabilities")
    st.write("- Natural-language research goals")
    st.write("- Visible five-step plan")
    st.write("- Live web search and calculator tools")
    st.write("- Controlled failure and retry")
    st.write("- Source-linked structured report")
    st.write("- JSON and Markdown exports")
    st.markdown("### Limitations")
    st.write("- Search snippets are not full article verification.")
    st.write("- DuckDuckGo may throttle requests.")
    st.write("- Planner is deterministic and not LLM-powered.")
    st.write("- Run history is stored locally in data/research_history.json; it is not cloud-synced.")

st.divider()
st.caption("RESEARCHPILOT AI · PLAN CLEARLY · USE TOOLS · RECOVER HONESTLY · REPORT WITH SOURCES")
