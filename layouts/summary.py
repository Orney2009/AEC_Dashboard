from datetime import date

import pandas as pd
import streamlit as st
from analytics.evm import compute_evm
from components.metric_card import metric_card
from components.table import activity_table
from services.google_sheets import load_sheet

# activities_df = pd.DataFrame([
#     {
#         "Activity": "Foundation Works",
#         "Progress (%)": 100,
#         "Planned Cost": 120000,
#         "Actual Cost": 125000,
#         "Status": "Critical"
#     },
#     {
#         "Activity": "Columns & Beams",
#         "Progress (%)": 75,
#         "Planned Cost": 85000,
#         "Actual Cost": 80000,
#         "Status": "OK"
#     },
#     {
#         "Activity": "Slab Casting",
#         "Progress (%)": 40,
#         "Planned Cost": 95000,
#         "Actual Cost": 98000,
#         "Status": "Warning"
#     },
#     {
#         "Activity": "Masonry",
#         "Progress (%)": 20,
#         "Planned Cost": 60000,
#         "Actual Cost": 55000,
#         "Status": "OK"
#     },
#     {
#         "Activity": "Roofing",
#         "Progress (%)": 10,
#         "Planned Cost": 70000,
#         "Actual Cost": 82000,
#         "Status": "Critical"
#     },
# ])


        
UNAVAILABLE = "—"


def _performance_index_card(title: str, index: float | None):
    if index is None:
        metric_card(title=title, value=UNAVAILABLE)
        return
    metric_card(
        title=title,
        value=f"{index:.2f}",
        delta="Below Target" if index < 1 else "On Target",
        delta_color="negative" if index < 1 else "positive",
    )


def render_summary(tab, reporting_date: date):
    with tab:
        activities_df = load_sheet(sheet_name="aec-dashboard", worksheet="Summary")

        try:
            cost_df = load_sheet(sheet_name="aec-dashboard", worksheet="Cost")
        except Exception as exc:
            st.error(f"Unable to load Cost sheet: {exc}")
            cost_df = pd.DataFrame()
        evm = compute_evm(cost_df, reporting_date)

        # ---- STATUS BANNER ----
        status_col1, status_col2 = st.columns([3, 1])
        with status_col1:
            st.subheader("Etat global du projet")
            st.success("✅ Project is on track.")

        st.markdown("---")

        st.markdown("### Synthèse budget")
        # ---- KPI CARDS BUDGET ----
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            metric_card(
                title="Total",
                value=f"XOF {evm.bac:,.0f}"
            )

        with col2:
            metric_card(
                title="Dépenses actuelles",
                value=f"XOF {evm.ac:,.0f}",
                delta=f"{evm.ac / evm.bac:.1%} used" if evm.bac else None
            )

        with col3:
            metric_card(
                title="Valeur Acquise (VA)",
                value=f"XOF {evm.ev:,.0f}"
            )

        with col4:
            _performance_index_card("CPI (Cost)", evm.cpi)

        st.markdown("### Synthèse planning")
        # ---- KPI CARDS SCHEDULE ----
        col1, col2, col3 = st.columns([1, 1, 3])
        with col1:
            _performance_index_card("SPI (Schedule)", evm.spi)

        with col2:
            metric_card(
                title="Covariance (Schedule)",
                value="2 jours"
            )

        with col3:
            activity_table(activities_df)

        st.markdown("Chemin critique")
        st.markdown(" ")

        st.markdown("### Notes importantes ")

        # ---- INSIGHTS & ACTIONS ----
        left, right = st.columns(2)

        with left:
            st.markdown("#### 🔍 Key Insights")
            st.markdown("""
            - 🔴 **Roofing installation** is delayed by **3 weeks** due to material supply shortages.  
            - 🟠 **Concrete pouring** costs are **5% under budget**, but **foundation excavation exceeded estimates**.  
            - 🟢 **Site clearing** completed **on time and within budget**.
            """)

        with right:
            st.markdown("#### 🧭 Actions recommandées")
            st.markdown("""
            - 🚚 Expedite roofing materials to mitigate further schedule slippage.  
            - 👷 Review resource allocation for the upcoming **Brickwork phase** to recover SPI.  
            """)
