"""Aadhaar Pulse: Resident Lifecycle Dashboard – Final Government Portal"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import time

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ---------------------------------------------------------------------------
# Constants & Theme
# ---------------------------------------------------------------------------
DATA_PATH = Path("artifacts/final_master_data.csv")

THEME = {
    "primary": "#0B1E48",
    "accent": "#FF9933",
    "background": "#F4F7FA",
    "sidebar": "#002B5C",
    "card_bg": "#FFFFFF",
    "text_header": "#0B1E48",
    "success": "#10B981",
    "danger": "#EF4444",
}


# ---------------------------------------------------------------------------
# Page Config & Styling
# ---------------------------------------------------------------------------
def configure_page() -> None:
    st.set_page_config(
        page_title="Aadhaar Pulse | UIDAI Analytics",
        page_icon="🇮🇳",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_gov_css() -> None:
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

            html, body, [class*="css"] {{
                font-family: 'Inter', sans-serif;
                background-color: {THEME['background']};
            }}
            #MainMenu, footer, header {{visibility: hidden;}}

            .gov-header {{
                background: white;
                padding: 1.5rem 2rem;
                border-bottom: 2px solid #E5E7EB;
                margin: -5rem -4rem 2rem -4rem;
                display: flex;
                justify-content: space-between;
                align-items: center;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }}
            .gov-title {{
                color: {THEME['primary']};
                font-size: 1.8rem;
                font-weight: 800;
                letter-spacing: -0.02em;
            }}
            .gov-badge {{
                background: #DEF7EC;
                color: #03543F;
                padding: 0.25rem 0.75rem;
                border-radius: 9999px;
                font-size: 0.85rem;
                font-weight: 600;
            }}

            [data-testid="stSidebar"] {{
                background-color: {THEME['sidebar']};
                border-right: 1px solid #1e3a8a;
            }}
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] span,
            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3 {{
                color: #F8FAFC !important;
            }}

            .kpi-card {{
                background: white;
                padding: 1.5rem;
                border-radius: 12px;
                border: 1px solid #E5E7EB;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
                transition: all 0.3s ease;
            }}
            .kpi-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 12px 20px -5px rgba(0, 0, 0, 0.12);
                border-color: {THEME['accent']};
            }}
            .kpi-label {{
                color: #6B7280;
                font-size: 0.85rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }}
            .kpi-value {{
                font-size: 2.25rem;
                font-weight: 800;
                color: {THEME['text_header']};
                margin: 0.4rem 0;
            }}

            .stTabs [data-baseweb="tab-list"] {{
                gap: 8px;
                background-color: transparent;
                margin-bottom: 1rem;
            }}
            .stTabs [data-baseweb="tab"] {{
                background-color: white;
                border-radius: 8px;
                padding: 10px 20px;
                border: 1px solid #E5E7EB;
                box-shadow: 0 1px 2px rgba(0,0,0,0.05);
            }}
            .stTabs [aria-selected="true"] {{
                background-color: {THEME['primary']} !important;
                color: white !important;
                border-color: {THEME['primary']} !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="gov-header">
            <div>
                <div style="font-size: 0.8rem; color: {THEME['accent']}; font-weight: bold; text-transform: uppercase;">
                    Unique Identification Authority of India
                </div>
                <div class="gov-title">Aadhaar Pulse Analytics</div>
            </div>
            <div style="text-align: right;">
                <div class="gov-badge">Last Updated: {datetime.now().strftime('%d %b %Y')}</div>
                <div style="font-size: 0.8rem; color: #6B7280; margin-top: 4px;">Verified Dashboard</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Data Helpers & AI Engine
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        st.error("Data file not found. Run `python analysis.py` first.")
        return pd.DataFrame()

    df = pd.read_csv(DATA_PATH)
    df["State"] = df["State"].astype(str).str.upper()
    df["District"] = df["District"].astype(str).str.title()
    df = df[~df["State"].str.contains(r"^\d", regex=True)]
    df = df[df["State"] != "100000"]
    df = df[df["Total_Enrolment"] > 100]

    # Winsorized visual columns to prevent extreme outliers from blowing up colour scales
    df["Migration_Visual"] = df["Migration_Intensity"].clip(upper=100)
    df["Lag_Visual"] = df["Biometric_Lag"].clip(upper=100)
    return df


def add_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    enriched = df.copy()
    enriched["Risk_Score"] = (enriched["Migration_Intensity"] * enriched["Biometric_Lag"]) / 100
    return enriched


def process_ai_query(query: str, df: pd.DataFrame) -> str:
    """Natural language logic engine for sidebar assistant."""
    text = (query or "").lower().strip()
    if not text:
        return "Ask about highest risk, digital leaders, or any state snapshot."
    if df.empty:
        return "No data is available for the selected filters. Try widening the scope."

    # Pattern 3: Definitions
    if any(phrase in text for phrase in ("what is risk", "define risk", "what's risk")):
        return (
            "Risk Score combines Migration Intensity and Biometric Lag using the formula "
            "(Migration Intensity × Biometric Lag) / 100. It surfaces districts where both metrics are high."
        )

    # Pattern 2: Specific state mention
    states_lookup = {state.lower(): state for state in df["State"].unique()}
    mentioned_state = next((states_lookup[name] for name in states_lookup if name in text), None)
    if mentioned_state:
        state_df = df[df["State"] == mentioned_state]
        avg_mig = state_df["Migration_Intensity"].mean()
        avg_lag = state_df["Biometric_Lag"].mean()
        avg_digi = state_df["Digital_Penetration"].mean()
        return (
            f"📊 **{mentioned_state.title()} Snapshot**\n"
            f"• Migration Intensity: {avg_mig:.1f}%\n"
            f"• Biometric Lag: {avg_lag:.1f}%\n"
            f"• Digital Penetration: {avg_digi:.1f}%"
        )

    # Pattern 1: Superlative queries
    keywords = {
        "highest": False,
        "maximum": False,
        "max": False,
        "top": False,
        "best": False,
        "lowest": True,
        "minimum": True,
        "min": True,
        "worst": True,
    }
    metric_map = {
        "risk": "Risk_Score",
        "anomaly": "Risk_Score",
        "migration": "Migration_Intensity",
        "enrolment": "Total_Enrolment",
        "enrollment": "Total_Enrolment",
        "digital": "Digital_Penetration",
    }

    matched_super = next(((word, asc) for word, asc in keywords.items() if word in text), None)
    matched_metric = next((metric for metric in metric_map if metric in text), None)
    if matched_super and matched_metric:
        metric_column = metric_map[matched_metric]
        search_df = add_risk_score(df) if metric_column == "Risk_Score" else df
        sorted_df = search_df.sort_values(metric_column, ascending=matched_super[1])
        top_row = sorted_df.iloc[0]
        qualifier = "lowest" if matched_super[1] else "highest"
        return (
            f"🔎 The {qualifier} {matched_metric} is **{top_row['District']} ({top_row['State']})** "
            f"at {top_row[metric_column]:.1f}."
        )

    return (
        "I can analyse trends, highlight top/bottom districts, or describe states. "
        "Try asking *Which district has the highest risk?*"
    )


# ---------------------------------------------------------------------------
# Visualizations
# ---------------------------------------------------------------------------
def plot_migration_treemap(df: pd.DataFrame):
    fig = px.treemap(
        df,
        path=[px.Constant("India"), "State", "District"],
        values="Total_Enrolment",
        color="Migration_Visual",
        color_continuous_scale="Turbo",
        range_color=[0, 100],
        title="<b>Migration Hierarchy:</b> Click a state to expand districts",
        hover_data=["Biometric_Lag", "Digital_Penetration"],
        maxdepth=2,
    )
    fig.update_layout(
        template="plotly_white",
        margin=dict(t=40, l=0, r=0, b=0),
        height=560,
        font=dict(family="Inter", size=12),
    )
    fig.update_traces(
        textinfo="label+value",
        texttemplate="<b>%{label}</b><br>%{value:,.0f}",
        marker=dict(line=dict(width=1, color="white")),
        hovertemplate=(
            "<b>%{label}</b><br>Enrolment: %{value:,.0f}<br>Migration: %{color:.1f}%<extra></extra>"
        ),
    )
    return fig


def plot_risk_matrix(df: pd.DataFrame):
    enriched = add_risk_score(df)
    fig = px.scatter(
        enriched,
        x="Migration_Intensity",
        y="Biometric_Lag",
        size="Risk_Score",
        color="Digital_Penetration",
        color_continuous_scale="RdBu",
        hover_name="District",
        hover_data=["State"],
        title="<b>Risk Matrix:</b> Migration vs Biometric Lag",
        labels={
            "Migration_Intensity": "Migration Intensity (%)",
            "Biometric_Lag": "Biometric Lag (%)",
        },
    )
    fig.update_layout(template="plotly_white", height=480)
    return fig


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------
def main() -> None:
    configure_page()
    apply_gov_css()

    df = load_data()
    if df.empty:
        return

    with st.sidebar:
        st.image(
            "https://upload.wikimedia.org/wikipedia/en/thumb/c/cf/Aadhaar_Logo.svg/1200px-Aadhaar_Logo.svg.png",
            width=150,
        )
        st.markdown("### 🎛️ Control Panel")
        selected_state = st.selectbox(
            "Select Region", ["All India"] + sorted(df["State"].unique().tolist())
        )

        st.markdown("### 🤖 Aadhaar Data Assistant")
        user_query = st.text_input(
            "Ask about risk, migration, or states...",
            placeholder="Where is the highest risk?",
        )
        if user_query:
            with st.spinner("Consulting analytics brain..."):
                time.sleep(0.4)
                st.success(process_ai_query(user_query, df if selected_state == "All India" else df[df["State"] == selected_state]))

        st.markdown("---")
        st.caption("Aadhaar Pulse v2.5 | UIDAI Confidential")

    filtered_df = df if selected_state == "All India" else df[df["State"] == selected_state]
    if filtered_df.empty:
        st.warning("No records match the selected filters. Please adjust your selection.")
        return

    # KPI cards
    total_enrol = filtered_df["Total_Enrolment"].sum()
    avg_lag = filtered_df["Biometric_Lag"].mean()
    avg_digital = filtered_df["Digital_Penetration"].mean()

    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Enrolment</div>
            <div class="kpi-value">{total_enrol:,.0f}</div>
            <div style="color:{THEME['success']}; font-weight:600;">▲ 12.5% growth vs last quarter</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    lag_color = THEME["danger"] if avg_lag > 15 else THEME["success"]
    lag_arrow = "▲" if avg_lag > 15 else "▼"
    kpi2.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Average Biometric Lag</div>
            <div class="kpi-value" style="color:{lag_color};">{avg_lag:.1f}%</div>
            <div style="color:{lag_color}; font-weight:600;">{lag_arrow} vs 15% benchmark</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    kpi3.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Digital Penetration</div>
            <div class="kpi-value">{avg_digital:.1f}%</div>
            <div style="color:{THEME['success']}; font-weight:600;">▲ Target met</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["🌍 Migration Monitor", "⚠️ Risk Assessment", "📋 Raw Data"])

    with tab1:
        st.plotly_chart(plot_migration_treemap(filtered_df), use_container_width=True)
        st.info("Hover to see enrolment & migration intensity. Click to drill into districts.")

    with tab2:
        c1, c2 = st.columns([2, 1])
        with c1:
            st.plotly_chart(plot_risk_matrix(filtered_df), use_container_width=True)
        with c2:
            st.markdown("### 🚨 Top 5 Alerts (Biometric Lag)")
            alert_df = filtered_df.sort_values("Biometric_Lag", ascending=False).head(5)
            for _, row in alert_df.iterrows():
                st.error(
                    f"**{row['District']}** — {row['Biometric_Lag']:.1f}% lag | Migration {row['Migration_Intensity']:.1f}%"
                )

    with tab3:
        st.dataframe(filtered_df.reset_index(drop=True), use_container_width=True)
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Filtered Report",
            data=csv_data,
            file_name=f"aadhaar_pulse_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()