import streamlit as st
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


        
# MOCK DATA
TOTAL_BUDGET = 500_000
ACTUAL_COST = 270_000
EARNED_VALUE = 260_000

CPI = EARNED_VALUE / ACTUAL_COST
SPI = 0.90  # placeholder
        


def render_summary(tab):
    with tab:
        activities_df = load_sheet(sheet_name="aec-dashboard", worksheet="Summary")
        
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
                value=f"XOF {TOTAL_BUDGET:,.0f}"
            )

        with col2:
            metric_card(
                title="Dépenses actuelles",
                value=f"XOF {ACTUAL_COST:,.0f}",
                delta=f"{ACTUAL_COST / TOTAL_BUDGET:.1%} used"
            )

        with col3:
            metric_card(
                title="Valeur Acquise (VA)",
                value=f"XOF {EARNED_VALUE:,.0f}"
            )

        with col4:
            metric_card(
                title="CPI (Cost)",
                value=f"{CPI:.2f}",
                delta="Below Target" if CPI < 1 else "On Target",
                delta_color="positive" if CPI > 1 else "negative"
            )

        st.markdown("### Synthèse planning")
        # ---- KPI CARDS SCHEDULE ----
        col1, col2, col3 = st.columns([1, 1, 3])
        with col1:
            metric_card(
                title="SPI (Schedule)",
                value=f"{SPI:.2f}",
                delta="Below Target" if SPI < 1 else "On Target",
                delta_color="positive" if SPI > 1 else "negative"
            )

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
