import streamlit as st

def render_answer(reply: str) -> None:
    st.markdown(reply)