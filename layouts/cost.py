import altair as alt
import pandas as pd
import streamlit as st
from services.google_sheets import load_sheet


PLANNED_COLS = ["Planned Cost", "Planned", "Planned Budget", "Budget"]
ACTUAL_COLS = ["Actual Cost", "Actual", "Actual Spend", "Spent"]
LABEL_COLS = ["Month", "Period", "Date", "Activity", "Category", "Work Package"]
PROGRESS_COLS = ["Progress (%)", "Progress", "Completion (%)"]
COMPONENTS = {
    "Labor": ["labor", "labour", "main d'oeuvre", "main doeuvre"],
    "Materials": ["material", "materials", "materiau", "materiaux"],
    "Equipment": ["equipment", "equip", "materiel"],
}
PLANNED_KEYWORDS = ["planned", "budget", "baseline", "planifie", "planifiee"]
ACTUAL_KEYWORDS = ["actual", "reel", "reelle", "depense", "spent"]


def _get_first_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for col in candidates:
        if col in df.columns:
            return col
    return None


def _numeric_series(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    col = _get_first_column(df, candidates)
    if not col:
        return pd.Series([0.0] * len(df))
    return pd.to_numeric(df[col], errors="coerce").fillna(0.0)


def _find_component_column(
    df: pd.DataFrame,
    type_keywords: list[str],
    component_keywords: list[str],
) -> str | None:
    for col in df.columns:
        lowered = col.lower()
        if any(keyword in lowered for keyword in type_keywords) and any(
            keyword in lowered for keyword in component_keywords
        ):
            return col
    return None


def _build_timeseries(cost_df: pd.DataFrame) -> pd.DataFrame:
    if cost_df.empty:
        return pd.DataFrame(columns=["Label", "MonthOrder", "Planned", "Actual"])

    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    label_col = _get_first_column(cost_df, LABEL_COLS)
    planned = _numeric_series(cost_df, PLANNED_COLS)
    actual = _numeric_series(cost_df, ACTUAL_COLS)

    if label_col:
        parsed_dates = pd.to_datetime(cost_df[label_col], errors="coerce", dayfirst=True)
        if parsed_dates.notna().mean() >= 0.6:
            monthly = (
                pd.DataFrame(
                    {
                        "Month": parsed_dates.dt.month,
                        "Planned": planned,
                        "Actual": actual,
                    }
                )
                .groupby("Month", as_index=False)
                .sum()
                .set_index("Month")
                .reindex(range(1, 13), fill_value=0)
            )
            monthly["MonthOrder"] = monthly.index
            monthly["Label"] = [month_labels[idx - 1] for idx in monthly.index]
            monthly["Planned"] = monthly["Planned"].cumsum()
            monthly["Actual"] = monthly["Actual"].cumsum()
            return monthly.reset_index(drop=True)[["Label", "MonthOrder", "Planned", "Actual"]]

    month_index = [(idx % 12) + 1 for idx in range(len(cost_df))]
    monthly = (
        pd.DataFrame(
            {
                "Month": month_index,
                "Planned": planned,
                "Actual": actual,
            }
        )
        .groupby("Month", as_index=False)
        .sum()
        .set_index("Month")
        .reindex(range(1, 13), fill_value=0)
    )
    monthly["MonthOrder"] = monthly.index
    monthly["Label"] = [month_labels[idx - 1] for idx in monthly.index]
    monthly["Planned"] = monthly["Planned"].cumsum()
    monthly["Actual"] = monthly["Actual"].cumsum()
    return monthly.reset_index(drop=True)[["Label", "MonthOrder", "Planned", "Actual"]]


def _build_variance(cost_df: pd.DataFrame) -> pd.DataFrame:
    if cost_df.empty:
        return pd.DataFrame(columns=["Activity", "Variance"])

    label_col = _get_first_column(cost_df, ["Activity", "Category", "Work Package"])
    labels = cost_df[label_col].astype(str) if label_col else pd.Series(
        [f"Item {idx + 1}" for idx in range(len(cost_df))]
    )
    planned = _numeric_series(cost_df, PLANNED_COLS)
    actual = _numeric_series(cost_df, ACTUAL_COLS)
    variance = planned - actual

    return pd.DataFrame({"Activity": labels, "Variance": variance})


def _build_monthly_spend(cost_df: pd.DataFrame) -> pd.DataFrame:
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    label_col = _get_first_column(cost_df, LABEL_COLS)

    if cost_df.empty:
        return pd.DataFrame(columns=["Label", "MonthOrder", "Type", "Component", "Cost"])

    if label_col:
        parsed_dates = pd.to_datetime(cost_df[label_col], errors="coerce", dayfirst=True)
        if parsed_dates.notna().mean() >= 0.6:
            month_series = parsed_dates.dt.month
        else:
            month_series = pd.Series([(idx % 12) + 1 for idx in range(len(cost_df))])
    else:
        month_series = pd.Series([(idx % 12) + 1 for idx in range(len(cost_df))])

    rows = []
    component_columns_found = False
    for spend_type, type_keywords in (
        ("Planned", PLANNED_KEYWORDS),
        ("Actual", ACTUAL_KEYWORDS),
    ):
        for component, component_keywords in COMPONENTS.items():
            col = _find_component_column(cost_df, type_keywords, component_keywords)
            component_columns_found = component_columns_found or col is not None
            values = pd.to_numeric(cost_df[col], errors="coerce").fillna(0.0) if col else pd.Series([0.0] * len(cost_df))
            rows.append(
                pd.DataFrame(
                    {
                        "Month": month_series,
                        "Type": spend_type,
                        "Component": component,
                        "Cost": values,
                    }
                )
            )

    if not component_columns_found:
            return pd.DataFrame(columns=["Label", "MonthOrder", "Type", "Component", "Cost"])

    combined = pd.concat(rows, ignore_index=True)
    grouped = (
        combined.groupby(["Month", "Type", "Component"], as_index=False)
        .sum()
        .set_index(["Month", "Type", "Component"])
    )
    full_index = pd.MultiIndex.from_product(
        [range(1, 13), ["Planned", "Actual"], list(COMPONENTS.keys())],
        names=["Month", "Type", "Component"],
    )
    grouped = grouped.reindex(full_index, fill_value=0).reset_index()
    grouped["MonthOrder"] = grouped["Month"]
    grouped["Label"] = [month_labels[idx - 1] for idx in grouped["Month"]]
    return grouped[["Label", "MonthOrder", "Type", "Component", "Cost"]]


def _build_overrun_table(cost_df: pd.DataFrame) -> pd.DataFrame:
    if cost_df.empty:
        return pd.DataFrame(columns=["Activity", "Planned Budget", "Progress", "Actual Cost"])

    label_col = _get_first_column(cost_df, ["Activity", "Category", "Work Package"])
    planned = _numeric_series(cost_df, PLANNED_COLS)
    actual = _numeric_series(cost_df, ACTUAL_COLS)
    progress_col = _get_first_column(cost_df, PROGRESS_COLS)
    progress = (
        pd.to_numeric(cost_df[progress_col], errors="coerce")
        if progress_col
        else pd.Series([None] * len(cost_df))
    )

    return pd.DataFrame(
        {
            "Activity": cost_df[label_col].astype(str) if label_col else [f"Item {idx + 1}" for idx in range(len(cost_df))],
            "Planned Budget": planned,
            "Progress": progress,
            "Actual Cost": actual,
        }
    )


def _variance_style(value: float) -> str:
    if pd.isna(value):
        return ""
    if value < 0:
        return "color: #ef4444; font-weight: 600"
    return "color: #16a34a; font-weight: 600"


def render_cost(tab):
    with tab:
        st.markdown("### Controle des couts")

        try:
            cost_df = load_sheet(sheet_name="aec-dashboard", worksheet="Cost")
        except Exception as exc:
            st.error(f"Unable to load Cost sheet: {exc}")
            cost_df = pd.DataFrame()

        timeseries_df = _build_timeseries(cost_df)
        variance_df = _build_variance(cost_df)

        chart_left, chart_right = st.columns(2)

        with chart_left:
            st.markdown("#### Planned vs. Actual Cost (Cumulative)")
            chart_data = timeseries_df.melt(
                ["Label", "MonthOrder"],
                value_vars=["Planned", "Actual"],
                var_name="Type",
                value_name="Cost",
            )
            cost_chart = (
                alt.Chart(chart_data)
                .mark_line(point=True)
                .encode(
                    x=alt.X(
                        "Label:N",
                        sort=alt.SortField(field="MonthOrder", order="ascending"),
                        title=None,
                        axis=alt.Axis(labelAngle=0),
                    ),
                    y=alt.Y("Cost:Q", title=None),
                    color=alt.Color(
                        "Type:N",
                        scale=alt.Scale(domain=["Actual", "Planned"], range=["#3b82f6", "#94a3b8"]),
                    ),
                )
                .properties(height=260)
            )
            st.altair_chart(cost_chart, use_container_width=True)

        with chart_right:
            st.markdown("#### Cost Variance (CV) by Activity")
            st.caption("Negative values indicate cost overrun (Over Budget).")
            variance_chart = (
                alt.Chart(variance_df)
                .mark_bar()
                .encode(
                    y=alt.Y("Activity:N", sort="-x", title=None),
                    x=alt.X("Variance:Q", title=None),
                    color=alt.condition(
                        alt.datum.Variance < 0,
                        alt.value("#ef4444"),
                        alt.value("#16a34a"),
                    ),
                )
                .properties(height=260)
            )
            st.altair_chart(variance_chart, use_container_width=True)

        monthly_df = _build_monthly_spend(cost_df)
        if cost_df.empty or monthly_df.empty:
            st.info("Le graphique des depenses mensuelles requiert des colonnes par composante (planned/actual pour main d'oeuvre, materiaux, materiel).")
        monthly_df = monthly_df.copy()
        monthly_df["ColorKey"] = monthly_df["Type"] + " - " + monthly_df["Component"]
        color_domain = [
            "Planned - Labor",
            "Actual - Labor",
            "Planned - Materials",
            "Actual - Materials",
            "Planned - Equipment",
            "Actual - Equipment",
        ]
        color_range = [
            "#1d4ed8",
            "#93c5fd",
            "#b91c1c",
            "#fecaca",
            "#0f766e",
            "#99f6e4",
        ]
        st.markdown("#### Monthly Spend (Non Cumulative)")
        monthly_chart = (
            alt.Chart(monthly_df)
            .mark_bar()
            .encode(
                x=alt.X(
                    "Label:N",
                    sort=alt.SortField(field="MonthOrder", order="ascending"),
                    title=None,
                    axis=alt.Axis(labelAngle=0),
                ),
                xOffset=alt.XOffset("Type:N"),
                y=alt.Y("Cost:Q", title=None),
                color=alt.Color(
                    "ColorKey:N",
                    title="Type / Component",
                    scale=alt.Scale(domain=color_domain, range=color_range),
                ),
                tooltip=["Type:N", "Component:N", "Cost:Q"],
            )
            .properties(height=260)
        )
        st.altair_chart(monthly_chart, use_container_width=True)

        st.markdown("#### Top Cost Overruns")
        overrun_df = _build_overrun_table(cost_df)
        overrun_df["Variance"] = overrun_df["Planned Budget"] - overrun_df["Actual Cost"]
        overrun_df["Progress"] = overrun_df["Progress"].fillna(0.0)
        overrun_df["Status"] = overrun_df["Variance"].apply(
            lambda value: "Overrun" if value < 0 else "OK"
        )
        overrun_df = overrun_df.sort_values(by="Variance").head(5)

        styled_overruns = overrun_df.style.format(
            {
                "Planned Budget": "XOF {:,.0f}",
                "Actual Cost": "XOF {:,.0f}",
                "Variance": "{:+,.0f}",
                "Progress": "{:.0%}",
            }
        ).applymap(_variance_style, subset=["Variance"])

        st.dataframe(styled_overruns, use_container_width=True, hide_index=True)