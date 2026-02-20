"""
UI Components and Styling
Reusable UI elements and CSS for consistent design
"""

import streamlit as st


# CSS STYLES

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

:root {
  --bg-main:      #f6f8fc;
  --bg-card:      rgba(255, 255, 255, 0.75);
  --border-soft:  rgba(15, 23, 42, 0.06);
  --primary:      #6366f1;
  --primary-soft: rgba(99, 102, 241, 0.10);
  --text-main:    #0f172a;
  --text-muted:   #64748b;
  --radius-lg:    18px;
  --radius-md:    12px;
  --shadow-soft:  0 4px 12px rgba(0, 0, 0, 0.05), 0 10px 30px rgba(0, 0, 0, 0.06);
}

html, body, [class*="css"] { font-family: "DM Sans", sans-serif; }
h1, h2, h3 { font-family: "Syne", sans-serif; }
.main { background: var(--bg-main); }
.main .block-container p, .main .block-container span, .main .block-container div,
.main .block-container label, .main .block-container li { color: var(--text-main); }
.block-container { padding-top: 2rem !important; padding-bottom: 2rem !important; }

.stChatMessage {
    border-radius: 20px !important; padding: 16px 18px !important;
    background: white !important; border: 1px solid var(--border-soft) !important;
    box-shadow: var(--shadow-soft) !important; margin-bottom: 0.75rem !important;
    color: var(--text-main) !important; transition: all 0.2s ease !important;
}
.stChatMessage:hover { transform: translateY(-2px) !important; }
.stChatMessage p, .stChatMessage li, .stChatMessage span, .stChatMessage div,
.stChatMessage strong, .stChatMessage em, .stChatMessage code,
.stChatMessage h1, .stChatMessage h2, .stChatMessage h3 { color: var(--text-main) !important; }
.stChatMessage [data-testid="stMarkdownContainer"] {
    line-height: 1.75 !important; font-size: 0.97rem !important; color: var(--text-main) !important;
}
.stChatMessage pre, .stChatMessage code {
    background: #f1f5f9 !important; color: #0f172a !important; border-radius: 6px !important;
}

section[data-testid="stSidebar"] {
    background: #0b1120 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    padding: 1rem;
}
section[data-testid="stSidebar"] > div, section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span:not(.stChatMessage span),
section[data-testid="stSidebar"] small, section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #e5e7eb !important; }
section[data-testid="stSidebar"] .stTextInput input {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    color: #f1f5f9 !important; border-radius: 10px !important;
}
section[data-testid="stSidebar"] .stButton button {
    width: 100% !important; background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    border: none !important; border-radius: 999px !important; font-weight: 600 !important;
    color: white !important; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3) !important;
    padding: 0.5rem 1rem !important; transition: all 0.2s ease !important;
}

.metric-card {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    border-radius: 20px; padding: 1.6rem; text-align: center;
    box-shadow: 0 10px 30px rgba(99, 102, 241, 0.35);
    margin: 0.3rem; transition: all 0.2s ease;
}
.metric-card:hover { transform: translateY(-4px); }
.metric-card .value {
    font-size: 2.2rem; font-weight: 800; font-family: "Syne", sans-serif;
    line-height: 1; color: white;
}
.metric-card .label {
    font-size: 0.78rem; opacity: 0.85; margin-top: 0.4rem;
    text-transform: uppercase; letter-spacing: 0.05em; color: white;
}

.sidebar-card {
    background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px; padding: 1rem; margin-bottom: 1rem;
}
.sidebar-header {
    font-size: 0.75rem; letter-spacing: 1.5px; text-transform: uppercase;
    color: #94a3b8 !important; margin-bottom: 0.75rem; font-weight: 600;
}

.section-header {
    font-family: "Syne", sans-serif; font-weight: 700; font-size: 1.2rem;
    color: var(--text-main); padding: 0.6rem 1rem; border-radius: var(--radius-md);
    background: var(--primary-soft); border-left: 4px solid var(--primary);
    margin: 1.5rem 0 0.8rem; display: block;
}

.input-hint {
    background: white; padding: 0.75rem 1.2rem; border-radius: 20px;
    box-shadow: var(--shadow-soft); margin-bottom: 8px; font-size: 0.88rem;
    color: var(--text-muted); border: 1px solid var(--border-soft);
}

/* ============================================================================
   EXPANDER FIX - NUCLEAR OPTION
   ============================================================================ */

/* Force white background on ALL expander elements */
details,
details summary,
[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stExpander"] summary,
div[data-testid="stExpander"] > details > summary {
    background: white !important;
    background-color: white !important;
}

/* Collapsed expander header styling */
div[data-testid="stExpander"] > details > summary {
    color: var(--text-main) !important;
    padding: 0.75rem 1rem !important;
    border-radius: 12px !important;
    border: 1px solid var(--border-soft) !important;
    transition: all 0.2s ease !important;
}

/* Hover effect */
div[data-testid="stExpander"] > details > summary:hover {
    background-color: var(--primary-soft) !important;
    border-color: var(--primary) !important;
}

/* ALL text inside expander headers */
details summary *,
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] p,
[data-testid="stExpander"] span,
[data-testid="stExpander"] div {
    color: var(--text-main) !important;
}

/* Icons (wrench, arrow, etc.) */
[data-testid="stExpander"] svg,
[data-testid="stExpander"] button svg {
    stroke: var(--text-main) !important;
    fill: var(--text-main) !important;
    color: var(--text-main) !important;
}

/* Expanded content area */
[data-testid="stExpander"] > details > div {
    background-color: white !important;
    border: 1px solid var(--border-soft) !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
    padding: 1rem !important;
}

/* Code blocks inside expanders */
[data-testid="stExpander"] pre,
[data-testid="stExpander"] code {
    background: #f1f5f9 !important;
    color: #0f172a !important;
    border-radius: 6px !important;
}

/* Override Streamlit's internal CSS classes */
.st-emotion-cache-p5msec,
.st-emotion-cache-1wmy9hl,
.st-emotion-cache-16idsys,
.st-emotion-cache-10oheav {
    background-color: white !important;
    color: var(--text-main) !important;
}

</style>
"""


# HERO HEADER

def render_hero_header():
    """Render the main hero header with app title and features."""
    st.markdown("""
<div style="
    background:
        radial-gradient(circle at top left, rgba(99,102,241,0.25), transparent 60%),
        linear-gradient(135deg, #1e1b4b, #312e81);
    border-radius: 24px;
    padding: 2.5rem;
    color: white;
    text-align: center;
    margin-bottom: 1.5rem;
    box-shadow: 0 20px 60px rgba(0,0,0,0.2);
">
  <h1 style="margin:0; font-size:2.4rem; font-family:'Syne',sans-serif; letter-spacing:-0.5px;">
     AI Career Consultant
  </h1>
  <p style="opacity:0.88; margin-top:0.6rem; font-size:1.05rem; font-weight:300;">
    Personalised career intelligence powered by AI + real job data
  </p>
  <div style="display:flex; justify-content:center; gap:1rem; margin-top:1rem; flex-wrap:wrap;">
    <span style="background:rgba(255,255,255,0.12); backdrop-filter:blur(8px); padding:0.3rem 0.9rem; border-radius:999px; font-size:0.82rem; border:1px solid rgba(255,255,255,0.15);">🔍 Job Market Insights</span>
    <span style="background:rgba(255,255,255,0.12); backdrop-filter:blur(8px); padding:0.3rem 0.9rem; border-radius:999px; font-size:0.82rem; border:1px solid rgba(255,255,255,0.15);">💰 Salary Analysis</span>
    <span style="background:rgba(255,255,255,0.12); backdrop-filter:blur(8px); padding:0.3rem 0.9rem; border-radius:999px; font-size:0.82rem; border:1px solid rgba(255,255,255,0.15);">📊 Skills Gap Assessment</span>
    <span style="background:rgba(255,255,255,0.12); backdrop-filter:blur(8px); padding:0.3rem 0.9rem; border-radius:999px; font-size:0.82rem; border:1px solid rgba(255,255,255,0.15);">🎯 Career Transitions</span>
  </div>
</div>
""", unsafe_allow_html=True)


# SIDEBAR BRAND

def render_sidebar_brand():
    """Render the sidebar brand header."""
    st.markdown("""
<div style="text-align:center; padding:0.5rem 0 1.2rem; border-bottom:1px solid rgba(255,255,255,0.07); margin-bottom:1rem;">
  <div style="font-size:2rem;">💼</div>
  <h2 style="margin:0.2rem 0 0; font-family:'Syne',sans-serif; font-size:1.2rem; color:#f1f5f9;">Career AI</h2>
  <p style="opacity:0.5; font-size:0.78rem; margin:0.2rem 0 0; color:#94a3b8;">Intelligent Career Assistant</p>
</div>
""", unsafe_allow_html=True)


# INPUT HINT

def render_input_hint():
    """Render the input hint above the chat input."""
    st.markdown("""
<div class="input-hint">
  ✨ <strong>Ask anything</strong> — Try: "What salary should I expect as an AI engineer with 3 years experience?"
  &nbsp;&nbsp;|&nbsp;&nbsp; "Analyze my skills gap: Python, SQL → Data Scientist"
  &nbsp;&nbsp;|&nbsp;&nbsp; "Job market for ML engineers"
</div>
""", unsafe_allow_html=True)