import streamlit as st

import pandas as pd

activities_df = pd.DataFrame([
    {
        "Activity": "Foundation Works",
        "Progress (%)": 100,
        "Planned Cost": 120000,
        "Actual Cost": 125000,
        "Status": "Critical"
    },
    {
        "Activity": "Columns & Beams",
        "Progress (%)": 75,
        "Planned Cost": 85000,
        "Actual Cost": 80000,
        "Status": "OK"
    },
    {
        "Activity": "Slab Casting",
        "Progress (%)": 40,
        "Planned Cost": 95000,
        "Actual Cost": 98000,
        "Status": "Warning"
    },
    {
        "Activity": "Masonry",
        "Progress (%)": 20,
        "Planned Cost": 60000,
        "Actual Cost": 55000,
        "Status": "OK"
    },
    {
        "Activity": "Roofing",
        "Progress (%)": 10,
        "Planned Cost": 70000,
        "Actual Cost": 82000,
        "Status": "Critical"
    },
])


def status_color(val):
    if val == "Critical":
        return "color: #dc2626; font-weight: 600"
    elif val == "Warning":
        return "color: #f59e0b; font-weight: 600"
    else:
        return "color: #16a34a; font-weight: 600"


styled_df = activities_df.style.applymap(
    status_color,
    subset=["Status"]
)


# #  Add a markdown
# st.markdown("Tableau de bord")

# # Add a metric
# st.metric(
#     label="Budget Total",
#     value=10000000,
#     delta=-2.4
#     )

# # Add a picture
# # st.file_uploader(la)

# import pandas as pd
from datetime import date
from components.metric_card import metric_card

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="ProControl | Project Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------
# SIDEBAR
# -------------------------
st.sidebar.title("🏗 ProControl")
st.sidebar.caption("Pour une meilleure gestion de vos projets")

st.sidebar.markdown("### PROJET")
st.sidebar.write("**Villa L'aurore**")
st.sidebar.caption("ID: LCT-2023-004")


st.sidebar.markdown("### REPORTING DATE")
report_date = st.sidebar.date_input(
    " ",
    value=date.today()
)

st.sidebar.markdown("### DATA IMPORT")
boq_file = st.sidebar.file_uploader("BOQ / Budget", type=["csv", "xlsx"])
actuals_file = st.sidebar.file_uploader("Progress & Actuals", type=["csv", "xlsx"])

st.sidebar.markdown("---")
st.sidebar.caption("Made by • Overwatch2009")

# -------------------------
# HEADER
# -------------------------
st.title("Tableau de bord")


tabs = st.tabs([
    "Sythèse globale",
    "Contrôle des coûts",
    "Contrôle du planning",
    "Détails des activités"
])

# -------------------------
# MOCK DATA (replace later)
# -------------------------
TOTAL_BUDGET = 500_000
ACTUAL_COST = 270_000
EARNED_VALUE = 260_000

CPI = EARNED_VALUE / ACTUAL_COST
SPI = 0.90  # placeholder

# -------------------------
# EXECUTIVE SUMMARY TAB
# -------------------------
with tabs[0]:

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
        col3.dataframe(
            styled_df,
            use_container_width=True,
            hide_index=True
        )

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
