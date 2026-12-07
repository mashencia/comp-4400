# streamlit run test.py

import streamlit as st
from plotting import pick_plot

st.title("demo")

PRESETS = {
    "x² (parabola)": "x**2",
    "x³ − 3x": "x**3 - 3*x",
    "sin(x)": "sin(x)",
    "x·sin(x²) + 1": "x*sin(x**2) + 1",
}
expr = PRESETS[st.selectbox("Function", list(PRESETS))]
question = st.text_input("Ask something", "What is a tangent line?")
st.caption("Try: tangent line · secant / limit · instantaneous rate of change · "
           "derivative · integral / area under the curve · Riemann sum")


@st.cache_data  # building the frames takes a moment, so only do it once per question + function
def build(question, expr):
    return pick_plot(question, expr)


name, fig = build(question, expr)
if fig is None:
    st.info("No plot for that question (the chat answer would still show).")
else:
    st.plotly_chart(fig, use_container_width=True)