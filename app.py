import matplotlib.pyplot as plt
import streamlit as st
from services.api_client import ask_backend
from services.plotting import plot_function, evaluate
from ui.styles import apply_styles
from ui.components import render_answer

st.set_page_config(page_title="Algebro", page_icon="📈", layout="wide")
apply_styles()

EXAMPLES = [
    "What is a tangent line?",
    "What does slope mean?",
    "What is dy/dx?",
]

if "history" not in st.session_state:
    st.session_state["history"] = []

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Explore")
    st.caption("Pick a question, or type your own below.")
    for ex in EXAMPLES:
        if st.button(ex, use_container_width=True):
            st.session_state["pending"] = ex
    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state["history"] = []
        st.rerun()

# ---------- Input ----------
user_input = st.chat_input("Ask Algebro a question...")
if "pending" in st.session_state:
    user_input = st.session_state.pop("pending")

if user_input:
    st.session_state["history"].append({"role": "user", "content": user_input})
    with st.spinner("Algebro is thinking..."):
        try:
            resp = ask_backend(user_input, "derivatives")
        except Exception:
            resp = None
            st.error("Algebro couldn't reach the server. Please try again.")
    if resp:
        st.session_state["history"].append({"role": "assistant", "resp": resp})
        st.toast("New explanation ready")

# ---------- Page ----------
st.title("Algebro: Derivatives Explained as Stories")
st.caption("Every concept gets its own story. Ask a question, then play with the graph.")

history = st.session_state["history"]
if not history:
    st.info("Choose a question in the sidebar to begin.")

for msg in history:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant"):
            render_answer(msg["resp"])

# ---------- Interactive explorer for the latest answer ----------
answers = [m for m in history if m["role"] == "assistant"]
if answers:
    spec = answers[-1]["resp"].get("plot_spec")
    if spec:
        n = len(answers)
        st.subheader("Try it yourself")
        left, right = st.columns([1, 2])

        with left:
            x0 = st.slider("Move the point (x)", -3.0, 5.0,
                           float(spec.get("x0", 1.0)), 0.1, key=f"x0_{n}")
            show_tangent = st.toggle("Show tangent line", value=True, key=f"tan_{n}")

            value, slope = evaluate(spec["expr"], x0)
            a, b = st.columns(2)
            a.metric("Height f(x)", f"{value:.2f}")
            b.metric("Steepness f'(x)", f"{slope:.2f}")

            st.caption("Was this explanation helpful?")
            st.feedback("thumbs", key=f"fb_{n}")

        with right:
            fig = plot_function(spec["expr"], x0, show_tangent)
            st.pyplot(fig)
            plt.close(fig)