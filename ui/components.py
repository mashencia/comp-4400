import html
import streamlit as st

STORY_LABELS = {
    "mountain": "Mountain hike",
    "ski": "Ski slope",
    "water": "Water tank",
    "bakery": "Bakery",
}


def _card(css_class, title, body_html):
    return f'<div class="card {css_class}"><h4>{title}</h4>{body_html}</div>'


def render_answer(resp: dict):
    label = STORY_LABELS.get(resp.get("theme"), "Story")
    st.markdown(f'<span class="chip">{label}</span>', unsafe_allow_html=True)

    story = html.escape(resp["analogy"])
    func = html.escape(resp["function"])
    connection = html.escape(resp["connection"])

    st.markdown(_card("card-story", "The story", story), unsafe_allow_html=True)
    st.markdown(
        _card("card-math", "The math", f'<span class="math-pill">{func}</span>'),
        unsafe_allow_html=True,
    )
    st.markdown(_card("card-connect", "How they connect", connection), unsafe_allow_html=True)

    if resp.get("math_ok"):
        st.markdown('<span class="badge">Math verified</span>', unsafe_allow_html=True)