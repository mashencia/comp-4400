import streamlit as st

NAVY = "#0A1A33"
NAVY_2 = "#102445"
NAVY_3 = "#16305A"
BEIGE = "#F2E8D5"
BLUE = "#A9CCF0"
YELLOW = "#FFF1B8"

CSS = f"""
<style>
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2,
.stApp h3, .stApp h4, .stApp button, .stApp input, .stApp textarea,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
    font-family: 'Times New Roman', Times, serif !important;
}}

.stApp {{
    background: linear-gradient(180deg, {NAVY} 0%, {NAVY_2} 100%);
    color: {BEIGE};
}}
header[data-testid="stHeader"] {{ background: transparent; }}

h1 {{ color: {BEIGE} !important; text-align: center; letter-spacing: 0.5px; }}
h2, h3 {{ color: {YELLOW} !important; }}
[data-testid="stCaptionContainer"] {{ text-align: center; color: {BLUE} !important; }}

[data-testid="stSidebar"] {{
    background: {NAVY_2};
    border-right: 1px solid {NAVY_3};
}}

.stButton > button {{
    border-radius: 12px;
    border: 1.5px solid {BLUE};
    background: transparent;
    color: {BLUE};
    font-size: 1.05rem;
    transition: background 0.2s ease, color 0.2s ease, transform 0.15s ease;
}}
.stButton > button:hover {{
    background: {YELLOW};
    color: {NAVY};
    border-color: {YELLOW};
    transform: translateX(4px);
}}

[data-testid="stChatMessage"] {{
    background: {NAVY_3}55;
    border-radius: 16px;
    padding: 1rem;
}}

.card {{
    border-radius: 14px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
    background: {NAVY_2};
    color: {BEIGE};
    font-size: 1.08rem;
    line-height: 1.55;
    transition: transform 0.2s ease;
}}
.card:hover {{ transform: translateY(-3px); }}
.card h4 {{ margin: 0 0 0.4rem 0; font-size: 1.15rem; }}
.card-story   {{ border-left: 6px solid {YELLOW}; }}
.card-story h4   {{ color: {YELLOW}; }}
.card-math    {{ border-left: 6px solid {BLUE}; }}
.card-math h4    {{ color: {BLUE}; }}
.card-connect {{ border-left: 6px solid {BEIGE}; }}
.card-connect h4 {{ color: {BEIGE}; }}

.math-pill {{
    display: inline-block;
    background: {NAVY};
    border: 1px solid {BLUE};
    border-radius: 10px;
    padding: 0.3rem 0.9rem;
    color: {YELLOW};
    font-size: 1.2rem;
}}
.chip {{
    display: inline-block;
    background: {BLUE};
    color: {NAVY};
    border-radius: 999px;
    padding: 0.1rem 0.8rem;
    font-size: 0.9rem;
    margin-bottom: 0.3rem;
}}
.badge {{
    display: inline-block;
    border-radius: 999px;
    padding: 0.1rem 0.8rem;
    font-size: 0.9rem;
    border: 1px solid {YELLOW};
    color: {YELLOW};
}}

[data-testid="stMetric"] {{
    background: {NAVY_2};
    border: 1px solid {NAVY_3};
    border-radius: 12px;
    padding: 0.6rem 0.8rem;
}}
[data-testid="stMetricValue"] {{ color: {YELLOW}; }}
[data-testid="stMetricLabel"] {{ color: {BLUE}; }}
</style>
"""


def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)