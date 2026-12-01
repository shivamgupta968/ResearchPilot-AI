from pathlib import Path
import re

p = Path("app.py")
s = p.read_text(encoding="utf-8")

# Remove the old sidebar navigation
s, count = re.subn(
    r'^\s*page\s*=\s*st\.radio\("NAVIGATION",\["Home","New Research","Run History","Architecture","About"\]\)\s*\n',
    '',
    s,
    count=1,
    flags=re.M
)

if count == 0 and 'page=st.radio("NAVIGATION"' not in s:
    raise SystemExit("Old navigation line was not found. No changes made.")

# Add premium horizontal navigation above the page content
nav_code = '''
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

'''

if 'MAIN NAVIGATION' not in s:
    s = s.replace("def execute(goal):", nav_code + "def execute(goal):", 1)

# Add styling inside the existing style block
premium_css = """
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
"""

if "Premium top navigation" not in s:
    s = s.replace("</style>", premium_css + "\n</style>", 1)

p.write_text(s, encoding="utf-8")
print("Premium top navigation applied.")
