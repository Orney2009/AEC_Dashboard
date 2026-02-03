# import streamlit as st
from streamlit.components.v1 import html


def metric_card(
    title: str,
    value: str,
    subtitle: str | None = None,
    status: str | None = None,
    delta: str | None = None,
    delta_color: str | None = None
):
    status_color_map = {
        "success": "#16a34a",
        "warning": "#f59e0b",
        "danger": "#dc2626",
    }

    delta_color_map = {
        "positive": "#16a34a",
        "negative": "#dc2626",
        "neutral": "#64748b",
    }

    status_color = status_color_map.get(status, "#64748b")
    delta_color_value = delta_color_map.get(delta_color, "#64748b")

    html(
        f"""
        <div style="
            border-radius:12px;
            padding:16px;
            border:1px solid #e5e7eb;
            background-color:white;
            font-family: system-ui, -apple-system, BlinkMacSystemFont;
        ">
            <div style="font-size:13px;color:#6b7280;">
                {title}
            </div>

            <div style="font-size:28px;font-weight:600;margin-top:6px;">
                {value}
            </div>

            <div style="display:flex;gap:8px;margin-top:6px;">
                {f"<div style='color:{status_color};font-size:13px;'>{subtitle}</div>" if subtitle else ""}
                {f"<div style='color:{delta_color_value};font-size:13px;font-weight:500;'>{delta}</div>" if delta else ""}
            </div>
        </div>
        """,
        height=120
    )
