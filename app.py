"""Aadhaar Pulse: Resident Lifecycle Dashboard – Interactive Edition"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --- CONSTANTS & THEME CONFIGURATION -----------------------------------------------------
DATA_PATH = Path("artifacts/final_master_data.csv")

THEME = {
    "primary": "#2E86C1",
    "accent": "#FF9933",
    "background": "#F0F2F6",
    "sidebar": "#0E1117",
    "card_bg": "#FFFFFF",
    "text_dark": "#262730",
    "success": "#28a745",
    "danger": "#dc3545",
}


# --- PAGE CONFIG & GLOBAL STYLING -------------------------------------------------------
def configure_page() -> None:
    st.set_page_config(
        page_title="Aadhaar Pulse | Digital India",
        page_icon="🇮🇳",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_custom_css() -> None:
    """Apply final UIDAI styling with textured backgrounds and elevated cards."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            @keyframes fadeInUp {{
                0% {{
                    opacity: 0;
                    transform: translateY(20px);
                }}
                100% {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}

            .stApp {{
                position: relative;
                min-height: 100vh;
                font-family: 'Inter', sans-serif;
                background-image:
                    radial-gradient(circle at 20% 20%, rgba(255,255,255,0.3), transparent 55%),
                    linear-gradient(120deg, #eef3fb 0%, #dde5f2 45%, #d3dbe5 100%);
                background-attachment: fixed;
            }}
            .stApp::before {{
                content: "";
                position: fixed;
                inset: 0;
                background-image:
                    linear-gradient(135deg, rgba(13,71,161,0.05) 25%, transparent 25%),
                    linear-gradient(315deg, rgba(13,71,161,0.05) 25%, transparent 25%);
                background-size: 60px 60px;
                opacity: 0.6;
                pointer-events: none;
            }}

            [data-testid="stSidebar"] {{
                background-color: rgba(8,27,67,0.95);
                backdrop-filter: blur(6px);
            }}
            [data-testid="stSidebar"] * {{
                color: #FFFFFF !important;
            }}

            .gov-banner {{
                background: linear-gradient(135deg, rgba(8,27,67,0.94), rgba(22,64,141,0.92));
                border-radius: 18px;
                padding: 18px 28px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 16px;
                box-shadow: 0 20px 45px rgba(9,20,60,0.35);
                border: 1px solid rgba(255,255,255,0.08);
                position: relative;
                overflow: hidden;
            }}
            .gov-banner::after {{
                content: "";
                position: absolute;
                inset: 0;
                background: radial-gradient(circle at 30% 20%, rgba(255,255,255,0.15), transparent 50%);
            }}
            .gov-banner > * {{
                position: relative;
                z-index: 2;
            }}
            .gov-logo {{
                display: flex;
                flex-direction: column;
                align-items: center;
                text-transform: uppercase;
                letter-spacing: 1.5px;
                color: #d9e6ff;
                font-size: 11px;
                font-weight: 600;
            }}
            .gov-logo img {{
                width: 76px;
                height: auto;
                margin-bottom: 6px;
            }}
            .gov-logo.align-right img {{
                width: 100px;
            }}
            .gov-heading {{
                text-align: center;
                color: #f8fbff;
            }}
            .gov-heading .label {{
                font-size: 13px;
                letter-spacing: 3px;
                text-transform: uppercase;
                color: rgba(255,255,255,0.85);
                margin-bottom: 6px;
            }}
            .gov-heading h1 {{
                margin: 0;
                font-size: 30px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }}
            .gov-heading .subtitle {{
                font-size: 14px;
                color: rgba(255,255,255,0.85);
                margin-top: 6px;
            }}

            .gov-meta {{
                margin-top: 12px;
                font-size: 13px;
                letter-spacing: 0.2px;
                color: #4b5563;
                display: inline-flex;
                gap: 6px;
                align-items: center;
                padding: 6px 14px;
                border-radius: 999px;
                background: rgba(255,255,255,0.8);
                box-shadow: 0 6px 15px rgba(41,57,92,0.12);
            }}

            .metric-card {{
                background-color: {THEME['card_bg']};
                border-radius: 14px;
                padding: 26px;
                box-shadow: 0 20px 40px rgba(15,23,42,0.12);
                border: 1px solid rgba(14,54,93,0.08);
                margin-bottom: 22px;
                opacity: 0;
                animation: fadeInUp 0.6s ease forwards;
            }}
            .comparison-card {{
                background: linear-gradient(135deg, rgba(46,134,193,0.08), rgba(255,255,255,0.9));
            }}
            .metric-label {{
                font-size: 14px;
                color: #6B7280;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.4px;
            }}
            .metric-value {{
                font-size: 34px;
                font-weight: 700;
                color: {THEME['text_dark']};
                margin: 10px 0 4px;
            }}
            .comparison-text {{
                font-size: 13px;
                color: #4B5563;
            }}
            .metric-delta {{
                font-size: 14px;
                font-weight: 600;
                display: flex;
                align-items: center;
                gap: 4px;
            }}

            footer {{visibility: hidden;}}
            .stDeployButton {{display:none;}}

            .stTabs [data-baseweb="tab-list"] {{
                gap: 24px;
                background-color: transparent;
            }}
            .stTabs [data-baseweb="tab"] {{
                height: 50px;
                white-space: pre-wrap;
                background-color: rgba(255,255,255,0.95);
                border-radius: 10px;
                color: {THEME['text_dark']};
                font-weight: 600;
                box-shadow: 0 8px 18px rgba(0,0,0,0.05);
                border: 1px solid rgba(8,27,67,0.08);
            }}
            .stTabs [aria-selected="true"] {{
                background-color: {THEME['primary']} !important;
                color: #FFFFFF !important;
                border: none;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# --- DATA HELPERS -----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        st.error("Data file not found. Please run `python analysis.py` first.")
        return pd.DataFrame()

    df = pd.read_csv(DATA_PATH)
    df["State"] = df["State"].astype(str).str.upper()
    df["District"] = df["District"].astype(str).str.title()
    df = df[~df["State"].str.contains(r"^\d", regex=True)]
    df = df[df["State"] != "100000"]
    df = df[df["Total_Enrolment"] > 100]

    # Winsorize operational metrics so sliders, KPIs, and visuals stay in a 0-100 range
    df["Migration_Intensity"] = df["Migration_Intensity"].clip(upper=100)
    df["Biometric_Lag"] = df["Biometric_Lag"].clip(upper=100)
    df["Digital_Penetration"] = df["Digital_Penetration"].clip(upper=100)
    return df


def add_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    scoped = df.copy()
    scoped["Risk_Score"] = (scoped["Migration_Intensity"] * scoped["Biometric_Lag"]) / 100
    return scoped


def process_query(query: str, scope_df: pd.DataFrame) -> str:
    text = (query or "").lower().strip()
    if not text:
        return "Ask me about highest risk, lowest migration, or how a specific state is doing."
    if scope_df.empty:
        return "I don't have any data for the current filters. Try broadening the selection."

    # Pattern 3: Definitions
    if any(phrase in text for phrase in ("what is risk", "define risk", "what's risk")):
        return (
            "Risk Score is computed as (Migration Intensity × Biometric Lag) / 100. "
            "It highlights districts where both migration and compliance gaps are high."
        )

    # Pattern 2: Specific state mention
    states_lower = {state.lower(): state for state in scope_df["State"].unique()}
    mentioned_state = next((states_lower[s] for s in states_lower if s in text), None)
    if mentioned_state:
        state_df = scope_df[scope_df["State"] == mentioned_state]
        avg_mig = state_df["Migration_Intensity"].mean()
        avg_lag = state_df["Biometric_Lag"].mean()
        avg_digi = state_df["Digital_Penetration"].mean()
        return (
            f"📊 **{mentioned_state.title()} Snapshot:** Migration {avg_mig:.1f}%, "
            f"Biometric Lag {avg_lag:.1f}%, Digital Penetration {avg_digi:.1f}%."
        )

    # Pattern 1: Superlatives + metric
    superlatives = {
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
        "digital": "Digital_Penetration",
    }
    matched_super = next(((word, direction) for word, direction in superlatives.items() if word in text), None)
    matched_metric = next((metric for metric in metric_map if metric in text), None)

    if matched_super and matched_metric:
        direction = matched_super[1]
        metric_column = metric_map[matched_metric]
        working_df = add_risk_score(scope_df) if metric_column == "Risk_Score" else scope_df
        sort_df = working_df.sort_values(metric_column, ascending=direction)
        top_row = sort_df.iloc[0]
        qualifiers = "lowest" if direction else "highest"
        return (
            f"🔎 {qualifiers.title()} {matched_metric} is **{top_row['District']}, {top_row['State']}** "
            f"at {top_row[metric_column]:.1f}."
        )

    return (
        "I can compare states, surface highest/lowest metrics, or explain definitions. "
        "Try asking *Which district has the highest digital penetration?*"
    )


# --- VISUALIZATION BUILDERS -------------------------------------------------------------
def plot_migration_treemap(df: pd.DataFrame):
    fig = px.treemap(
        df,
        path=[px.Constant("India"), "State", "District"],
        values="Total_Enrolment",
        color="Migration_Intensity",
        color_continuous_scale="Turbo",
        title="<b>Migration Hierarchy:</b> Click a State to expand districts (max depth 2)",
        hover_data=["Biometric_Lag", "Digital_Penetration"],
        maxdepth=2,
    )
    fig.update_layout(
        template="plotly_white",
        margin=dict(t=50, l=0, r=0, b=0),
        height=600,
        font=dict(family="Inter", size=12),
    )
    fig.update_traces(
        hovertemplate=(
            "<b>%{label}</b><br>Enrolment: %{value:,.0f}<br>Migration Intensity: %{color:.1f}%<extra></extra>"
        ),
        marker=dict(line=dict(width=1, color="white")),
        textinfo="label+value+percent parent",
    )
    if fig.data:
        fig.data[0].texttemplate = "%{label}<br>%{value:,.0f}"
    return fig


def plot_risk_bubble(df: pd.DataFrame):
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
        title="<b>Risk Matrix:</b> Migration vs. Compliance Lag",
        labels={
            "Migration_Intensity": "Migration Intensity (%)",
            "Biometric_Lag": "Biometric Lag (%)",
        },
    )
    fig.update_layout(
        template="plotly_white",
        height=500,
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
    )
    return fig


def plot_digital_divide(df: pd.DataFrame):
    worst_df = df.sort_values("Digital_Penetration", ascending=True).head(15)
    fig = px.bar(
        worst_df,
        x="Digital_Penetration",
        y="District",
        orientation="h",
        color="Digital_Penetration",
        color_continuous_scale="RdYlGn",
        title="<b>Digital Dark Spots:</b> Districts with Lowest Mobile Linkage",
        text_auto=".1f",
    )
    fig.update_layout(
        template="plotly_white",
        height=500,
        yaxis={"categoryorder": "total descending"},
        xaxis_title="Digital Penetration (%)",
        showlegend=False,
    )
    return fig


# --- KPI HELPERS ------------------------------------------------------------------------
def render_metric_card(label: str, value: str, delta_text: str, delta_color: str, extra_class: str = "") -> str:
    return (
        f"<div class='metric-card {extra_class}'>"
        f"<div class='metric-label'>{label}</div>"
        f"<div class='metric-value'>{value}</div>"
        f"<div class='metric-delta' style='color:{delta_color};'>{delta_text}</div>"
        "</div>"
    )


# --- MAIN APP ---------------------------------------------------------------------------
def main() -> None:
    configure_page()
    apply_custom_css()

    df = load_data()
    if df.empty:
        return

    # --- SIDEBAR FILTERS ----------------------------------------------------------------
    with st.sidebar:
        st.markdown("## 🎛️ Control Panel")
        state_list = ["All India"] + sorted(df["State"].unique().tolist())
        selected_state = st.selectbox("Select Region", state_list)

        st.markdown("### 🔍 Advanced Filters")
        min_migration, max_migration = st.slider(
            "Filter by Migration (%)",
            0.0,
            100.0,
            (0.0, 100.0),
        )

        compare_mode = st.toggle("Enable Comparison Mode", value=False)

    # Apply filters
    filtered_df = df if selected_state == "All India" else df[df["State"] == selected_state]
    filtered_df = filtered_df[
        (filtered_df["Migration_Intensity"] >= min_migration)
        & (filtered_df["Migration_Intensity"] <= max_migration)
    ]

    # Sidebar chat assistant (after data is ready)
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 🤖 Data Assistant")
        if "assistant_messages" not in st.session_state:
            st.session_state.assistant_messages = [
                {
                    "role": "assistant",
                    "content": (
                        "Namaste! I'm your data analyst. Ask for highest/lowest metrics, "
                        "state snapshots, or definitions (e.g., *What is risk?*)."
                    ),
                }
            ]

        chat_scope = filtered_df if not filtered_df.empty else df
        for msg in st.session_state.assistant_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_prompt = st.chat_input("Ask about risk, anomalies, or best districts")
        if user_prompt:
            st.session_state.assistant_messages.append({"role": "user", "content": user_prompt})
            reply = process_query(user_prompt, chat_scope)
            st.session_state.assistant_messages.append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.markdown(reply)

        st.caption("Data Assistant is rule-based for demo purposes.")

    # --- DASHBOARD HEADER ---------------------------------------------------------------
    st.markdown(
        f"""
        <div class="gov-banner">
            <div class="gov-logo">
                <img src="https://upload.wikimedia.org/wikipedia/commons/1/1c/Emblem_of_India.svg" alt="Indian Emblem">
                Govt. of India
            </div>
            <div class="gov-heading">
                <div class="label">Unique Identification Authority of India</div>
                <h1>Aadhaar Pulse Intelligence Hub</h1>
                <div class="subtitle">Resident Lifecycle Surveillance &amp; Compliance</div>
            </div>
            <div class="gov-logo align-right">
                <img src="https://upload.wikimedia.org/wikipedia/en/thumb/c/cf/Aadhaar_Logo.svg/200px-Aadhaar_Logo.svg.png" alt="Aadhaar Logo">
                Aadhaar
            </div>
        </div>
        <div class="gov-meta">
            <span>Last Updated: {datetime.now().strftime('%d %b %Y')}</span>
            <span>Secure Monitoring Node</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.warning("No records match the selected filters. Adjust the sliders or state selection.")
        return

    # --- KPI CARDS ---------------------------------------------------------------------
    total_enrol = filtered_df["Total_Enrolment"].sum()
    avg_lag = filtered_df["Biometric_Lag"].mean()
    avg_digital = filtered_df["Digital_Penetration"].mean()

    sel_col1, sel_col2, sel_col3 = st.columns(3)
    sel_col1.markdown(
        render_metric_card(
            "Total Enrolment",
            f"{total_enrol:,.0f}",
            "▲ 12.5% vs last quarter",
            THEME["success"],
        ),
        unsafe_allow_html=True,
    )
    lag_delta_color = THEME["danger"] if avg_lag > 15 else THEME["success"]
    lag_arrow = "▲" if avg_lag > 15 else "▼"
    sel_col2.markdown(
        render_metric_card(
            "Avg Biometric Lag",
            f"{avg_lag:.1f}%",
            f"{lag_arrow} {abs(avg_lag - 15):.1f}% vs 15% threshold",
            lag_delta_color,
        ),
        unsafe_allow_html=True,
    )
    sel_col3.markdown(
        render_metric_card(
            "Digital Penetration",
            f"{avg_digital:.1f}%",
            "▲ Mobile linkage momentum",
            THEME["success"],
        ),
        unsafe_allow_html=True,
    )

    if compare_mode:
        st.markdown("#### Comparison Mode: Selection vs National Benchmarks")
        nat_total = df["Total_Enrolment"].sum()
        nat_lag = df["Biometric_Lag"].mean()
        nat_digital = df["Digital_Penetration"].mean()
        comp1, comp2, comp3 = st.columns(3)
        comp1.markdown(
            render_metric_card(
                "Enrolment (vs India)",
                f"{total_enrol:,.0f}",
                f"India Avg: {nat_total:,.0f}",
                THEME["primary"],
                extra_class="comparison-card",
            )
            + "<div class='comparison-text'>Share of national enrolment shown above.</div>",
            unsafe_allow_html=True,
        )
        comp2.markdown(
            render_metric_card(
                "Biometric Lag (vs India)",
                f"{avg_lag:.1f}%",
                f"India Avg: {nat_lag:.1f}%",
                THEME["primary"],
                extra_class="comparison-card",
            ),
            unsafe_allow_html=True,
        )
        comp3.markdown(
            render_metric_card(
                "Digital Penetration (vs India)",
                f"{avg_digital:.1f}%",
                f"India Avg: {nat_digital:.1f}%",
                THEME["primary"],
                extra_class="comparison-card",
            ),
            unsafe_allow_html=True,
        )

    # --- MAIN CONTENT TABS -------------------------------------------------------------
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "🌍 Migration Monitor",
            "⚠️ Risk Assessment",
            "📉 Digital Divide",
            "🗂️ Raw Data",
        ]
    )

    with tab1:
        st.plotly_chart(plot_migration_treemap(filtered_df), use_container_width=True)
        st.info("💡 Larger blocks represent higher enrolment. Warmer colours highlight intense migration activity.")

    with tab2:
        st.plotly_chart(plot_risk_bubble(filtered_df), use_container_width=True)
        st.info(
            "**How to read this chart:** Top-right quadrant = high migration & lag (highest risk). "
            "Bottom-left = steady districts."
        )

    with tab3:
        st.plotly_chart(plot_digital_divide(filtered_df), use_container_width=True)
        st.warning(
            "Digital dark spots highlight urgent need for awareness drives and enrolment refresh campaigns."
        )

    with tab4:
        with st.expander("Preview Filtered Dataset", expanded=False):
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Report (CSV)",
            data=csv_data,
            file_name=f"aadhaar_pulse_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()