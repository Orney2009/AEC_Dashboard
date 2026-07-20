import streamlit as st
import pandas as pd


def activity_table(df: pd.DataFrame):
    st.markdown("#### Activités récentes")
    st.dataframe(
        df.style.applymap(status_color, subset=["Status"]),
        use_container_width=True,
        hide_index=True
    )


def status_color(val):
    if val == "Critical":
        return "color: #dc2626; font-weight: 600"
    elif val == "Warning":
        return "color: #f59e0b; font-weight: 600"
    else:
        return "color: #16a34a; font-weight: 600"
