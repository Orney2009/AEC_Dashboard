import streamlit as st
import pandas as pd
from components.metric_card import metric_card
from services.google_sheets import load_sheet


def _avg_delay_days(df: pd.DataFrame, column: str) -> float:
    if column not in df.columns:
        return 0.0
    return pd.to_numeric(df[column], errors="coerce").fillna(0).mean()


def render_schedule(tab):
    with tab:
        st.markdown("### Controle du planning")

        try:
            schedule_df = load_sheet(sheet_name="aec-dashboard", worksheet="Schedule")
        except Exception as exc:
            st.warning(f"Unable to load Schedule sheet: {exc}")
            schedule_df = pd.DataFrame([
                {"Activity": "Foundation Works", "Delay (days)": 0, "Status": "OK"},
                {"Activity": "Roofing", "Delay (days)": 21, "Status": "Critical"},
                {"Activity": "Masonry", "Delay (days)": 7, "Status": "Warning"},
            ])

        avg_delay = _avg_delay_days(schedule_df, "Delay (days)")
        metric_card(
            title="Average delay",
            value=f"{avg_delay:.1f} days",
            delta="Behind" if avg_delay > 0 else "On time",
            delta_color="negative" if avg_delay > 0 else "positive",
        )

        st.markdown("#### Details")
        st.dataframe(schedule_df, use_container_width=True, hide_index=True)