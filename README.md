# Aadhaar Pulse – UIDAI Resident Lifecycle Dashboard

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/1/1c/Emblem_of_India.svg" height="90" alt="Indian Emblem"/>
  &nbsp;&nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/en/thumb/c/cf/Aadhaar_Logo.svg/300px-Aadhaar_Logo.svg.png" height="80" alt="Aadhaar Logo"/>
</p>

> **Mission:** Unlock societal trends in Aadhaar enrolment and updates by fusing migration intensity, biometric lag, and digital penetration signals into a real-time “command center” for UIDAI field and policy teams.

---

## 📌 Highlights

- **Authoritative UI:** Streamlit dashboard skinned as an official UIDAI portal with the Indian emblem, Aadhaar branding, textured background, and gov-style KPI cards.
- **Smart analytics:** Winsorized metrics, dual-risk scoring, and a rule-based AI assistant that answers questions about risks, states, and definitions.
- **Actionable visuals:** Migration treemap, risk matrix, digital divide heatmap, and raw-data explorer with CSV export.
- **Submission-ready PDF:** `scripts/generate_uidai_report.py` generates a comprehensive report (Problem → Data → Methodology → Insights → Code) with embedded charts.

---

## 🗂️ Repository Structure

```
UIDAI-hackathon-/
├─ app.py                          # Streamlit dashboard
├─ scripts/
│   └─ generate_uidai_report.py    # PDF report builder (Pandas + Matplotlib + ReportLab)
├─ src/
│   └─ data_engineering.py         # (Optional) data prep utilities
├─ artifacts/
│   ├─ final_master_data.csv       # Provided dataset (cleaned during load)
│   ├─ UIDAI_Pulse_Report.pdf      # Generated consolidated report
│   └─ report_assets/              # Charts embedded in the PDF
└─ README.md                       # You are here
```

---

## ⚙️ Environment Setup

```powershell
git clone <this-repo>
cd UIDAI-hackathon-
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt  # (or install `streamlit`, `plotly`, `pandas`, `reportlab`, `matplotlib`)
```

---

## 🚀 Run the Portal

```powershell
python -m streamlit run app.py
```

- Opens at http://localhost:8501/
- Sidebar controls:
  - Region selector (All India + individual states)
  - Migration intensity slider (0–100%)
  - Comparison mode toggle
  - AI Chat assistant (“Where is the highest risk?” / “Tell me about Kerala”)
  - Download filtered CSV

### Dashboard Tabs
1. **🌍 Migration Monitor** – Treemap visualizing enrolment volume and migration stress.
2. **⚠️ Risk Assessment** – Bubble matrix (Migration vs Biometric Lag, sized by risk score, colored by digital penetration).
3. **📉 Digital Divide** – Highlights districts with lowest mobile linkage.
4. **🗂️ Raw Data** – Filtered dataframe + CSV export button.

---

## 🧽 Data Pipeline & Cleaning (app.py)

| Step | Description |
|------|-------------|
| State/District Normalization | Upper-cased states, Title-cased districts, removed placeholder numeric rows |
| Ghost District Removal | Dropped rows with `Total_Enrolment ≤ 100` |
| Winsorization | `Migration_Intensity`, `Biometric_Lag`, `Digital_Penetration` capped at 100% |
| Risk Score | Derived as `(Migration_Intensity × Biometric_Lag) / 100` |
| Visual Columns | KPI cards, charts, and assistant all consume the cleaned dataset |


---

## 📑 Generate the Consolidated PDF

```powershell
python scripts/generate_uidai_report.py
```

Outputs:
- **artifacts/UIDAI_Pulse_Report.pdf**  
  *Sections:* Problem Statement & Approach, Dataset, Methodology, Insights & Visuals, Code & Reproducibility.
- **artifacts/report_assets/** top_states.png, risk_scatter.png (embedded in the PDF).

Use this PDF for hackathon submissions or stakeholder briefings.

---

## 💡 Key Insights (Sample)

- **Dual-risk hotspots:** ~32% of districts exceed both 70% migration intensity and 70% biometric lag → deploy mobile enrolment kits + compliance supervisors.
- **Correlation:** Migration intensity vs biometric lag **ρ ≈ 0.42** – migrating populations strain biometric queues without proactive staffing.
- **Digital dark spots:** Bottom 5 states have <35% digital penetration; need IVRS reminders, offline grievance desks, and assisted Aadhaar updates.

---

## 🛠 Tech Stack

| Layer        | Tools                                   |
|--------------|-----------------------------------------|
| Dashboard    | Streamlit, Plotly Express, Custom CSS   |
| Data         | Pandas, cached loading, winsorization   |
| AI Assistant | Rule-based NLP (keywords + correlations)|
| Reporting    | Pandas, Matplotlib, ReportLab PDF       |
| Styling      | UIDAI branding, Indian Emblem, Aadhaar logo, textured backgrounds |

---

## 🤝 Authors & Credits

- **Team:** Aadhaar Pulse Analytics
- **Dataset:** UIDAI-provided enrolment/update extracts
- **Logos:** Government of India (Emblem) & UIDAI Aadhaar (used under fair policy reference)

For questions or enhancements, open an issue or ping the maintainers.

---

> “From field logistics to policy intelligence, Aadhaar Pulse equips UIDAI teams with a single surveillance lens on migration, compliance, and digital readiness.”
