import streamlit as st
from datetime import date


def render_sidebar():
    st.sidebar.title("🏗 ProControl")
    st.sidebar.page_link("main.py", label="Overview")

    st.sidebar.caption("Pour une meilleure gestion de vos projets")

    st.sidebar.markdown("### PROJET")
    st.sidebar.write("**Villa L'aurore**")
    st.sidebar.caption("ID: LCT-2023-004")

    st.sidebar.markdown("### REPORTING DATE")
    st.sidebar.date_input(
        " ",
        value=date.today()
    )

    st.sidebar.markdown("### DATA IMPORT")
    st.sidebar.file_uploader("BOQ / Budget", type=["csv", "xlsx"])
    st.sidebar.file_uploader("Progress & Actuals", type=["csv", "xlsx"])

    st.sidebar.markdown("---")
    st.sidebar.caption("Made by • Overwatch2009")
