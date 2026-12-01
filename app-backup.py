import json
import streamlit as st
from agent.orchestrator import ResearchAgent
from agent.report import to_markdown

st.set_page_config(page_title="ResearchPilot AI", page_icon="🧭", layout="wide")
st.markdown("""
<style>
:root{color-scheme:dark}
.stApp{background:linear-gradient(135deg,#07111f 0%,#0b1425 52%,#101b30 100%);color:#e8f0ff}
.block-container{max-width:1240px;padding-top:2rem;padding-bottom:3rem}
.hero{padding:30px 34px;border:1px solid #263b59;border-radius:24px;background:linear-gradient(115deg,rgba(18,38,66,.96),rgba(13,24,42,.92));box-shadow:0 18px 50px #0004}
.eyebrow{color:#67e8f9;letter-spacing:2px;font-weight:800;font-size:.78rem}
.hero h1{font-size:2.65rem;color:#f8fbff;margin:.35rem 0}
.hero p{color:#afc2df;font-size:1.04rem;max-width:760px}
.panel{padding:18px;border:1px solid #263b59;border-radius:16px;background:#0e1a2d}
div[data-testid="stMetric"]{background:#0e1a2d;border:1px solid #263b59;padding:14px;border-radius:14px}
.stButton>button{background:#67e8f9;color:#07111f;border:0;border-radius:10px;font-weight:800;min-height:2.8rem}
a{color:#67e8f9!important}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><div class="eyebrow">AUTONOMOUS RESEARCH WORKSPACE</div><h1>🧭 ResearchPilot AI</h1><p>Give the agent a goal. Watch it plan, call independent tools, recover from failures, and deliver an auditable research brief with source links.</p></div>', unsafe_allow_html=True)
st.write("")
with st.sidebar:
    st.markdown("## ⚙️ Run configuration")
    max_results = st.slider("Maximum search results", 3, 8, 5)
    induce_failure = st.toggle("Demonstrate failure recovery", False, help="Injects one controlled timeout before the live search retry.")
    st.caption("No API key or bundled dataset required. Web evidence is fetched live when you run the agent.")
    st.divider()
    st.markdown("### Agent capabilities")
    st.markdown("✓ Goal decomposition  \n✓ Live web search  \n✓ Calculator tool  \n✓ Retry + validation  \n✓ JSON / Markdown export")
    st.caption("The app shows an execution trace, not private chain-of-thought.")

st.markdown("### Define your research goal")
goal = st.text_area("Describe the outcome you want", "Research the latest developments in agentic AI. Identify three important trends, explain why they matter, and include reliable source links.", height=115, label_visibility="collapsed")
c1,c2 = st.columns([1,4])
with c1:
    run = st.button("▶ Run agent", use_container_width=True)
with c2:
    st.caption("Example: Compare three project-management platforms by core features, pricing evidence, and ideal use cases.")

if run:
    if len(goal.strip()) < 12:
        st.error("Please enter a more specific research goal (at least 12 characters).")
    else:
        agent = ResearchAgent(max_results=max_results, induce_failure=induce_failure)
        with st.spinner("Planning research and executing tools..."):
            st.session_state["result"] = agent.run(goal.strip())

if "result" not in st.session_state:
    st.info("Your research workspace is ready. Enter a goal and run the agent to begin.")
else:
    result = st.session_state["result"]
    st.divider()
    st.markdown("## 01 · Agent plan")
    for i, step in enumerate(result["plan"], 1):
        with st.container(border=True):
            st.markdown(f"**{i:02d}  {step['title']}**")
            st.caption(step["description"])
    st.markdown("## 02 · Tool execution trace")
    for event in result["trace"]:
        icon = {"success":"✅","recovered":"🛟","failed":"⚠️","skipped":"⏭️"}.get(event["status"],"•")
        with st.expander(f"{icon} {event['tool']} · {event['status'].upper()}", expanded=event["status"] != "success"):
            st.write(event["message"])
            if event.get("details"):
                st.json(event["details"])
    a,b,c,d = st.columns(4)
    a.metric("Tool calls", result["metrics"]["tool_calls"])
    b.metric("Unique sources", len(result["sources"]))
    c.metric("Recoveries", result["metrics"]["recoveries"])
    d.metric("Run status", result["status"].upper())
    st.markdown("## 03 · Research brief")
    st.markdown(f"### {result['report']['title']}")
    st.write(result["report"]["summary"])
    for n,item in enumerate(result["report"]["findings"],1):
        with st.container(border=True):
            st.markdown(f"**{n}. {item['title']}**")
            st.write(item["summary"])
            if item.get("source_url"):
                st.markdown(f"[Open source ↗]({item['source_url']})")
    if result["sources"]:
        st.markdown("### Source library")
        for source in result["sources"]:
            st.markdown(f"- [{source['title']}]({source['url']})")
    if result["report"].get("limitations"):
        with st.expander("Methodology & limitations"):
            for limitation in result["report"]["limitations"]:
                st.write(f"- {limitation}")
    st.download_button("⬇ Download full JSON run", json.dumps(result, indent=2, ensure_ascii=False), "researchpilot_run.json", "application/json")
    st.download_button("⬇ Download Markdown brief", to_markdown(result), "researchpilot_brief.md", "text/markdown")
    st.caption("Review primary sources before using findings for high-stakes decisions.")
