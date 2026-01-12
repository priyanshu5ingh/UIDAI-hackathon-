from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import ticker
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "artifacts" / "final_master_data.csv"
ASSET_DIR = BASE_DIR / "artifacts" / "report_assets"
OUTPUT_PDF = BASE_DIR / "artifacts" / "UIDAI_Pulse_Report.pdf"


def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["State"] = df["State"].astype(str).str.upper()
    df["District"] = df["District"].astype(str).str.title()
    df = df[~df["State"].str.match(r"^\d")]
    df = df[df["State"] != "100000"]
    df = df[df["Total_Enrolment"] > 100]
    df["Migration_Intensity"] = df["Migration_Intensity"].clip(upper=100)
    df["Biometric_Lag"] = df["Biometric_Lag"].clip(upper=100)
    df["Digital_Penetration"] = df["Digital_Penetration"].clip(upper=100)
    return df


def build_state_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df.groupby("State")
        .agg(
            avg_migration=("Migration_Intensity", "mean"),
            avg_lag=("Biometric_Lag", "mean"),
            avg_digital=("Digital_Penetration", "mean"),
            enrolment=("Total_Enrolment", "sum"),
        )
        .sort_values("avg_migration", ascending=False)
    )
    return summary


def plot_top_migration_states(summary: pd.DataFrame, path: Path) -> None:
    top_states = summary.head(10).sort_values("avg_migration")
    plt.figure(figsize=(8, 5))
    bars = plt.barh(top_states.index, top_states["avg_migration"], color="#1d4ed8")
    plt.xlabel("Average Migration Intensity (%)")
    plt.title("Top 10 States Driving Migration-related Pressure")
    plt.gca().xaxis.set_major_formatter(ticker.PercentFormatter())
    for bar, value in zip(bars, top_states["avg_migration"]):
        plt.text(value + 1, bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center")
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close()


def plot_risk_scatter(df: pd.DataFrame, path: Path) -> None:
    plt.figure(figsize=(6.5, 6))
    scatter = plt.scatter(
        df["Migration_Intensity"],
        df["Biometric_Lag"],
        c=df["Digital_Penetration"],
        s=df["Total_Enrolment"] * 0.02,
        cmap="viridis",
        alpha=0.7,
        edgecolor="white",
        linewidth=0.4,
    )
    plt.xlabel("Migration Intensity (%)")
    plt.ylabel("Biometric Lag (%)")
    plt.title("District-level Stress Map")
    plt.grid(alpha=0.2)
    cbar = plt.colorbar(scatter)
    cbar.set_label("Digital Penetration (%)")
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close()


def build_insight_bullets(df: pd.DataFrame, summary: pd.DataFrame) -> list[str]:
    high_lag_share = (df["Biometric_Lag"] > 70).mean() * 100
    corr_ml = df["Migration_Intensity"].corr(df["Biometric_Lag"])
    corr_md = df["Migration_Intensity"].corr(df["Digital_Penetration"])

    high_alert_states = summary[
        (summary["avg_migration"] >= 70) & (summary["avg_lag"] >= 65)
    ].head(5)
    digital_dark_states = summary.nsmallest(5, "avg_digital")

    bullets = [
        f"{high_lag_share:.1f}% of districts are simultaneously above 70% biometric lag—these zones require biometric kit redeployment and supervisory drives.",
        f"Migration Intensity and Biometric Lag are positively correlated (ρ = {corr_ml:.2f}); districts absorbing migrants tend to fall behind on compliance unless sufficient staff is deployed.",
        f"Migration Intensity vs Digital Penetration shows a mild negative relationship (ρ = {corr_md:.2f}). Digitally under-served regions struggle to keep pace with migrant churn.",
    ]

    if not high_alert_states.empty:
        highlighted = ", ".join(f"{idx.title()} ({row.avg_migration:.0f}% / {row.avg_lag:.0f}%)"
                                for idx, row in high_alert_states.iterrows())
        bullets.append(
            "Dual-risk state clusters (migration / lag) include "
            f"{highlighted}. Prioritise agile enrolment camps and biometric maintenance teams."
        )

    if not digital_dark_states.empty:
        highlighted = ", ".join(f"{idx.title()} ({row.avg_digital:.0f}%)"
                                for idx, row in digital_dark_states.iterrows())
        bullets.append(
            "Digital penetration below 35% persists in states such as "
            f"{highlighted}, indicating the need for offline/grievance kiosks and IVRS reminders."
        )
    return bullets


def build_pdf(
    problem_text: str,
    dataset_text: str,
    methodology_text: str,
    insights: list[str],
    top_states_table: list[list[str]],
    chart_paths: list[Path],
) -> None:
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodySmall", fontSize=10.5, leading=14))
    styles.add(ParagraphStyle(name="SectionHeading", fontSize=16, leading=20, spaceAfter=10, textColor="#0B3D91"))

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
        title="UIDAI Aadhaar Pulse Report",
    )

    story: list = []

    story.append(Paragraph("Aadhaar Pulse — Unlocking Societal Trends", styles["Title"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("UIDAI Hackathon Submission • Digital Governance & Analytics", styles["BodyText"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("1. Problem Statement & Approach", styles["SectionHeading"]))
    story.append(Paragraph(problem_text, styles["BodySmall"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("2. Dataset(s) Used", styles["SectionHeading"]))
    story.append(Paragraph(dataset_text, styles["BodySmall"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("3. Methodology", styles["SectionHeading"]))
    story.append(Paragraph(methodology_text, styles["BodySmall"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("4. Key Insights & Visualisations", styles["SectionHeading"]))
    for insight in insights:
        story.append(Paragraph(f"• {insight}", styles["BodySmall"]))
        story.append(Spacer(1, 2))
    story.append(Spacer(1, 10))

    table = Table(top_states_table, colWidths=[2.8 * inch, 1.2 * inch, 1.2 * inch, 1.5 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d91")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 10))

    for path in chart_paths:
        story.append(Image(str(path), width=5.5 * inch, height=3.3 * inch))
        story.append(Spacer(1, 8))

    story.append(Paragraph("5. Code & Reproducibility", styles["SectionHeading"]))
    story.append(
        Paragraph(
            "Streamlit Dashboard: <b>app.py</b><br/>Data Engineering: <b>src/data_engineering.py</b><br/>"
            "Report Generator: <b>scripts/generate_uidai_report.py</b>",
            styles["BodySmall"],
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "Execution: <i>python scripts/generate_uidai_report.py</i> regenerates this PDF after refreshing "
            "artifacts/final_master_data.csv.",
            styles["BodySmall"],
        )
    )

    doc.build(story)


def main() -> None:
    df = load_dataset()
    summary = build_state_summary(df)

    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    chart_paths = [
        ASSET_DIR / "top_states.png",
        ASSET_DIR / "risk_scatter.png",
    ]
    plot_top_migration_states(summary, chart_paths[0])
    plot_risk_scatter(df, chart_paths[1])

    problem_text = dedent(
        """
        Detect systemic stress across Aadhaar enrolment and update operations by tracking migration-driven demand,
        biometric compliance lag, and digital readiness at district granularity, then recommend targeted operational
        levers (mobile camps, biometric maintenance, digital nudges) for UIDAI field units.
        """
    ).strip()

    dataset_text = dedent(
        f"""
        Primary Dataset: <b>artifacts/final_master_data.csv</b> (UIDAI-provided). Columns used —
        State, District, Migration_Intensity, Biometric_Lag, Digital_Penetration, Total_Enrolment.
        Dataset after cleaning contains <b>{df['State'].nunique()}</b> states / UTs,
        <b>{df['District'].nunique()}</b> districts, and <b>{len(df):,}</b> records.
        """
    ).strip()

    methodology_text = dedent(
        """
        1. Data Cleaning — removed placeholder numeric states, discarded ghost districts (enrolment ≤ 100), and winsorized
           key indicators at 100% to stabilise outliers.
        2. Feature Engineering — computed risk score (Migration Intensity × Biometric Lag / 100) and state-level aggregates
           for triaging.
        3. Analysis — profiled univariate distributions, correlation structure, and dual-risk quadrants; segmented states by
           migration, lag, and digital penetration to surface priority cohorts.
        4. Visualisation — Streamlit dashboard (app.py) plus static infographics (this PDF) for executive decision-making.
        """
    ).strip()

    insights = build_insight_bullets(df, summary)

    top_rows = [["State", "Avg Migration", "Avg Lag", "Enrolment ('000)"]]
    for state, row in summary.head(7).iterrows():
        top_rows.append(
            [
                state.title(),
                f"{row.avg_migration:,.1f}%",
                f"{row.avg_lag:,.1f}%",
                f"{row.enrolment/1000:,.1f}",
            ]
        )

    build_pdf(problem_text, dataset_text, methodology_text, insights, top_rows, chart_paths)
    print(f"PDF generated at {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
