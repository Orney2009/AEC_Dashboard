import streamlit as st
import pandas as pd
from components.table import activity_table
from services.google_sheets import load_sheet


def render_activities(tab):
    with tab:
        st.markdown("### Détails des activités")

        try:
            activities_df = load_sheet(sheet_name="aec-dashboard", worksheet="Activities")
        except Exception as exc:
            st.warning(f"Unable to load Activities sheet: {exc}")
            activities_df = pd.DataFrame([
                {
                    "Activity": "Foundation Works",
                    "Progress (%)": 100,
                    "Planned Cost": 120000,
                    "Actual Cost": 125000,
                    "Status": "Critical",
                },
                {
                    "Activity": "Columns & Beams",
                    "Progress (%)": 75,
                    "Planned Cost": 85000,
                    "Actual Cost": 80000,
                    "Status": "OK",
                },
                {
                    "Activity": "Slab Casting",
                    "Progress (%)": 40,
                    "Planned Cost": 95000,
                    "Actual Cost": 98000,
                    "Status": "Warning",
                },
            ])

        activity_table(activities_df)

