from datetime import date

import streamlit as st
from layouts.summary import render_summary
from layouts.cost import render_cost
from layouts.schedule import render_schedule
from layouts.activities import render_activities


def render_navbar(title: str, reporting_date: date, tabs=None):
    # st.markdown(f"## {title}")
    st.title(f"{title}")

    tabs = tabs or []
    _tabs = st.tabs(tabs)
    render_tab_contents(_tabs, reporting_date)


def render_tab_contents(tabs, reporting_date: date):
    if len(tabs) > 0:
        render_summary(tab=tabs[0], reporting_date=reporting_date)
    if len(tabs) > 1:
        render_cost(tab=tabs[1])
    if len(tabs) > 2:
        render_schedule(tab=tabs[2])
    if len(tabs) > 3:
        render_activities(tab=tabs[3])
