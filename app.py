import streamlit as st
from plotting import MAKERS, choose_plot, split_plot_tag
from services.api_client import BackendError, ask_backend
from ui.styles import apply_styles
from ui.components import render_answer

st.set_page_config(page_title="Algebro", page_icon="📈", layout="wide")
apply_styles()

EXAMPLES = [
    "What is a tangent line?",
    "What does slope mean?",
    "What is dy/dx?",
    "What is a secant line?",
    "Show the derivative of x squared.",
    "Show the area under a curve.",
]

PLOT_FUNCTIONS = {
    "x² (parabola)": "x**2",
    "x³ − 3x": "x**3 - 3*x",
    "sin(x)": "sin(x)",
    "x·sin(x²) + 1": "x*sin(x**2) + 1",
}


@st.cache_data(show_spinner=False)
def build_plot(plot_name, expr):
    return MAKERS[plot_name](expr)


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

# ---------- Page ----------
st.title("Algebro")
st.caption("Ask a question, get an explanation, and explore the matching graph.")

history = st.session_state["history"]
if not history:
    st.info("Choose a question in the sidebar to begin.")

for msg in history:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant"):
            render_answer(msg["reply"])

# ---------- Interactive explorer for the latest answer ----------
answers = [m for m in history if m["role"] == "assistant"]
if answers:
    n = len(answers)
    question = answers[-1]["question"]
    # LLM picks plot. keyword fallback
    plot_name, source = choose_plot(question, answers[-1].get("plot"))

    if plot_name is not None:
        st.subheader("Try it yourself")
        left, right = st.columns([1, 2])

        with left:
            selected_function = st.selectbox(
                "Function to plot",
                list(PLOT_FUNCTIONS),
                key=f"plot_function_{n}",
            )
            st.caption("Use the graph slider to explore the selected concept.")
            st.feedback("thumbs", key=f"fb_{n}")

        with right:
            fig = build_plot(plot_name, PLOT_FUNCTIONS[selected_function])
            st.caption(f"Interactive {plot_name} graph")
            st.plotly_chart(fig, width="stretch")

# ---------- Input ----------
# moved this down and made the thinking show up as part of the chat messages
thinking_placeholder = st.empty()
user_input = st.chat_input("Ask Algebro a question...")
if "pending" in st.session_state:
    user_input = st.session_state.pop("pending")

if user_input:
    st.session_state["history"].append({"role": "user", "content": user_input})
    with thinking_placeholder.container():
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant"):
            with st.spinner("Algebro is thinking..."):
                try:
                    reply = ask_backend(user_input)
                except BackendError as exc:
                    st.error(f"Algebro couldn't get a response from the server: {exc}")
                else:
                    reply, plot_tag = split_plot_tag(reply)  # strip [PLOT:...] from the shown text
                    st.session_state["history"].append({
                        "role": "assistant",
                        "reply": reply,
                        "question": user_input,
                        "plot": plot_tag,
                    })
                    st.toast("New explanation ready")
                    st.rerun()