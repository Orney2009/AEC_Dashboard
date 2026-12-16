"""
ProControl - AEC Project Dashboard
Main entry point for the Streamlit application.
"""

import streamlit as st
from components.sidebar import render_sidebar
from components.navbar import render_navbar


# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="ProControl | Project Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -------------------------
# APP ENTRY POINT
# -------------------------
def main():
    reporting_date = render_sidebar()

    render_navbar(
        "Dashboard Overview",
        reporting_date=reporting_date,
        tabs=[
            "Sythèse globale",
            "Contrôle des coûts",
            "Contrôle du planning",
            "Détails des activités",
        ],
    )


if __name__ == "__main__":
    main()
