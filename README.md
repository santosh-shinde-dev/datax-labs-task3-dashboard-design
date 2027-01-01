# Corporate Financial Health & Bankruptcy Risk Dashboard (DataX Labs — Task 3)

Stakeholder-ready **Dashboard Design** project analyzing **6,819 companies across 96 financial ratios** to help credit, finance, and portfolio teams spot financial distress early.

Includes:
- **Live Interactive Web Companion Dashboard (`index.html`)** — 100% offline/self-contained HTML + CSS + SVG/JS dashboard across all 6,819 companies (supports GitHub Pages live preview!).
- **Power BI Desktop Asset Pack (`dashboard/`)** — custom corporate theme JSON, 8 ready DAX measures, cleaned modeling dataset, and a 15-minute click-by-click setup guide (`BUILD_POWER_BI.md`).
- **6-Page Stakeholder PDF Report (`report/`)** & **7-Slide Editable PPT Summary (`presentation/`)**.

> **Live Demo (after enabling GitHub Pages):** `Settings → Pages → Deploy from branch (main / root)` publishes `index.html` at `https://santosh-shinde-dev.github.io/datax-labs-task3-dashboard-design/`.

---

## 1. Objective & Scope Adaptation
- **Objective:** Design an interactive dashboard for business stakeholders featuring clear KPIs, synced slicers, consistent corporate theming, and actionable recommendations.
- **No Date Column Adaptation:** The Kaggle bankruptcy source (`dataset/data.csv`) is cross-sectional and contains **no Date, Year, or Quarter column**. Rather than inventing synthetic dates, progression analysis is framed across **Debt Ratio Bands (`0–5%` → `20%+`)**, **ROA(A) Quartiles (`Q1` → `Q4`)**, and an exploratory **3-Signal Warning Tier (`0` → `3` signals)**.

---

## 2. Dataset Audit & Cleaning Summary
Raw source: `dataset/data.csv` — **6,819 rows × 96 columns** (`UTF-8`, `0` missing values, `0` exact duplicate rows).
- **Target Split:** `6,599` Healthy (`96.77%`) vs. `220` Bankrupt (`3.23%`) — rates (%) are emphasized over raw counts due to class imbalance.
- **Cleaning Actions (`dataset/cleaned_bankruptcy_dashboard.csv`, 40 columns):**
  - Trimmed whitespace on **95 of 96 headers** and corrected typo `Working capitcal Turnover Rate`.
  - Dropped constant column **`Net Income Flag`** (all `1`s) and 2 exact duplicate column pairs (`Current Liabilities/Liability` & `Current Liabilities/Equity`).
  - Excluded **24 raw columns with extreme scaling anomalies (`1e9`–`1e10`)** affecting `6,761` rows (`99.1%`) from charts; tracked per-row counts in `Excluded_Scale_Anomaly_Count`.
  - Retained **25 clean `[0, 1]`-bounded financial ratios** and added `Company_ID`, `Status`, `Debt_Risk_Band`, `ROA_Quartile`, `Cash_Cushion_Band`, `Warning_Signals`, `Risk_Tier`, `Liability_Exceeds_Assets`, and numeric `*_Sort` columns.

---

## 3. Core Stakeholder KPIs (Unfiltered Values)
| KPI / Measure | Overall | Healthy (n=6,599) | Bankrupt (n=220) |
| :--- | :---: | :---: | :---: |
| **Total Companies** | `6,819` | `6,599` (`96.77%`) | `220` (`3.23%`) |
| **Bankruptcy Rate** | `3.23%` | — | — |
| **Avg Debt Ratio** | `11.32%` | `11.07%` | `18.70%` |
| **Avg ROA (A)** | `55.86%` | `56.20%` | `45.69%` |
| **Avg Cash / Assets** | `12.41%` | `12.66%` | `4.77%` |
| **High + Critical Share (2–3 signals)** | `1,546` (`22.7%`) | — | `189` (`85.9%` capture) |

---

## 4. Key Insights & Recommendations
- **The 15%+ Debt Ratio Cliff:** Bankruptcy rate jumps **88.1×** from `0–5%` debt (`0.23%`) to `20%+` debt (`20.21%`). Firms at `≥15%` debt (`24.5%` of portfolio) drive **`80.5%` of bankruptcies** (`177/220`).
- **Profitability Shield (`ROA(A)`):** Lowest quartile `Q1` (`≤0.5355`) holds **`78.6%` of bankruptcies** (`173/220`, `10.13%` rate); top quartile `Q4` (`>0.5892`) has **`0` bankruptcies** across `1,705` firms.
- **Cash Cushion Threshold:** `<5%` Cash/Total Assets yields a **`6.25%` bankruptcy rate** (`156/220 = 70.9%` of cases) vs. `0.81%` at `15%+` cash.
- **3-Signal Triage (`Debt ≥15%`, `Q1 ROA`, `Cash <5%`):** `Critical Risk (3 signals)` covers `354` firms (`5.2%`) with **`102` bankrupt (`28.81%` rate — `164.1×` higher than Low Risk `0.18%`)**, capturing **`46.4%`** of all bankruptcies.
- **Extreme Solvency Red Flag:** `8` firms carry `Liability-Assets Flag = 1` (liabilities exceed assets); **`6` of `8` (`75.0%`)** are bankrupt vs. `3.14%` otherwise.
- **Limitations:** Pre-normalized (`0–1`) ratios, no timestamps or raw currency amounts, and exploratory in-sample warning thresholds — validate out-of-sample before production underwriting use.

---

## 5. Repository Structure
```text
datax-labs-task3-dashboard-design/
├── index.html                                    # Live interactive web dashboard (6,819 rows, offline + GitHub Pages)
├── README.md                                     # Project documentation
├── BUILD_POWER_BI.md                             # 15-min click-by-click Power BI Desktop guide
├── .gitignore                                    # Clean repo ignore rules
├── dataset/
│   ├── data.csv                                  # Raw source dataset (6,819 × 96)
│   └── cleaned_bankruptcy_dashboard.csv          # Cleaned Power BI-ready dataset (6,819 × 40)
├── dashboard/
│   ├── financial_risk_theme.json                 # Power BI custom corporate color theme
│   └── DAX_Measures.dax                          # 8 DAX measures & column sort rules
│   # (+ add Corporate_Risk_Dashboard.pbix after saving from Power BI Desktop — see BUILD_POWER_BI.md)
├── scripts/
│   └── prepare_data_and_charts.py                # Reproducible cleaning, theme & EDA chart script
├── screenshots/
│   ├── page1_executive_overview.png              # Page 1 EDA visual (2400×1320)
│   ├── page2_debt_roa_analysis.png               # Page 2 EDA visual (2400×1240)
│   └── page3_driver_comparison.png               # Page 3 EDA visual (2400×1200)
├── presentation/
│   └── Task3_Dashboard_Summary.pptx              # 7-slide editable stakeholder summary PPT
└── report/
    └── Task3_Corporate_Risk_Dashboard_Report.pdf # 6-page stakeholder summary PDF (LinkedIn carousel ready)
```

---

## 6. Reproducing Cleaned Data & Charts
```bash
pip install pandas numpy matplotlib
python scripts/prepare_data_and_charts.py
```

**Author:** Santosh Bhagwan Shinde · [GitHub](https://github.com/santosh-shinde-dev) · [LinkedIn](https://www.linkedin.com/in/santosh-shinde7277/)
