from pathlib import Path

p = Path("app.py")
s = p.read_text(encoding="utf-8")

# 1. Add Path import
if "from pathlib import Path" not in s:
    s = s.replace("import json", "import json\nfrom pathlib import Path", 1)

# 2. Improve visual contrast and component styling
css = """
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
"""

if "ResearchPilot final UI polish" not in s:
    s = s.replace("<style>", "<style>\n" + css, 1)

# 3. Replace temporary session-only history with persistent JSON history
old_history = '''if "history" not in st.session_state:
    st.session_state.history=[]
if "result" not in st.session_state:
    st.session_state.result=None
'''

new_history = '''HISTORY_FILE = Path("data/research_history.json")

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
'''

if old_history in s:
    s = s.replace(old_history, new_history, 1)
elif "def load_history():" not in s:
    raise SystemExit("Could not find the expected history initialization block. No further changes made.")

# 4. Save history every time a research run completes
old_save = '''    st.session_state.history.insert(0,result)
    st.session_state.history=st.session_state.history[:20]
'''
new_save = '''    st.session_state.history.insert(0,result)
    st.session_state.history=st.session_state.history[:20]
    save_history(st.session_state.history)
'''
if old_save in s:
    s = s.replace(old_save, new_save, 1)
elif "save_history(st.session_state.history)" not in s:
    raise SystemExit("Could not find the expected history-save lines.")

# 5. Update history page description
s = s.replace(
    'st.caption("History is stored for the current Streamlit session.")',
    'st.caption("Your latest 20 research runs are saved locally and remain available after refresh.")'
)

# 6. Update About page limitation
s = s.replace(
    'st.write("- Run history is session-only.")',
    'st.write("- Run history is stored locally in data/research_history.json; it is not cloud-synced.")'
)

p.write_text(s, encoding="utf-8")
print("Final UI polish and persistent history applied successfully.")
