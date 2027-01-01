"""
Reproducible data cleaning, Power BI theme export, and EDA chart script
for DataX Labs Task 3: Corporate Financial Health & Bankruptcy Risk Dashboard.

Usage:
    Run from the repository root folder containing dataset/data.csv:
        python scripts/prepare_data_and_charts.py
"""

import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_CSV = os.path.join(BASE_DIR, "dataset", "data.csv")
OUT_CSV = os.path.join(BASE_DIR, "dataset", "cleaned_bankruptcy_dashboard.csv")
THEME_JSON = os.path.join(BASE_DIR, "dashboard", "financial_risk_theme.json")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

NAVY = "#0F2942"
TEAL = "#0E9AA7"
GREEN = "#1E8449"
AMBER = "#D97706"
RED = "#C0392B"
SLATE = "#475569"
BG = "#F4F6F9"
CARD_BG = "#FFFFFF"
GRID = "#DCE3EC"


def clean_dataset():
    raw = pd.read_csv(RAW_CSV, encoding="utf-8")
    raw.columns = [c.strip() for c in raw.columns]

    const_cols = [c for c in raw.columns if raw[c].nunique() <= 1]
    scale_anomaly_cols = [c for c in raw.columns if c != "Bankrupt?" and raw[c].max() > 10]
    anomaly_count_per_row = (raw[scale_anomaly_cols] > 10).sum(axis=1)

    df = pd.DataFrame()
    df["Company_ID"] = [f"COMP-{i:04d}" for i in range(1, len(raw) + 1)]
    df["Bankrupt_Flag"] = raw["Bankrupt?"].astype(int)
    df["Status"] = np.where(df["Bankrupt_Flag"] == 1, "Bankrupt", "Healthy")

    debt_bins = [-0.001, 0.05, 0.10, 0.15, 0.20, 1.001]
    debt_labels = ["0-5%", "5-10%", "10-15%", "15-20%", "20%+"]
    df["Debt_Risk_Band"] = pd.cut(raw["Debt ratio %"], bins=debt_bins, labels=debt_labels).astype(str)
    df["Debt_Band_Sort"] = df["Debt_Risk_Band"].map({lbl: i + 1 for i, lbl in enumerate(debt_labels)})

    roa_labels = ["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"]
    df["ROA_Quartile"] = pd.qcut(raw["ROA(A) before interest and % after tax"], q=4, labels=roa_labels).astype(str)
    df["ROA_Quartile_Sort"] = df["ROA_Quartile"].map({lbl: i + 1 for i, lbl in enumerate(roa_labels)})

    cash_bins = [-0.001, 0.05, 0.15, 1.001]
    cash_labels = ["Critical (<5%)", "Moderate (5-15%)", "Strong (15%+)"]
    df["Cash_Cushion_Band"] = pd.cut(raw["Cash/Total Assets"], bins=cash_bins, labels=cash_labels).astype(str)
    df["Cash_Band_Sort"] = df["Cash_Cushion_Band"].map({lbl: i + 1 for i, lbl in enumerate(cash_labels)})

    sig_debt = (raw["Debt ratio %"] >= 0.15).astype(int)
    sig_roa = (df["ROA_Quartile"] == "Q1 (Lowest)").astype(int)
    sig_cash = (raw["Cash/Total Assets"] < 0.05).astype(int)
    df["Warning_Signals"] = sig_debt + sig_roa + sig_cash

    tier_map = {0: "Low Risk (0)", 1: "Watchlist (1)", 2: "High Risk (2)", 3: "Critical Risk (3)"}
    tier_sort_map = {"Low Risk (0)": 1, "Watchlist (1)": 2, "High Risk (2)": 3, "Critical Risk (3)": 4}
    df["Risk_Tier"] = df["Warning_Signals"].map(tier_map)
    df["Risk_Tier_Sort"] = df["Risk_Tier"].map(tier_sort_map)

    df["Liability_Exceeds_Assets"] = np.where(raw["Liability-Assets Flag"] == 1, "Yes (Red Flag)", "No")
    df["Liability_Assets_Flag"] = raw["Liability-Assets Flag"].astype(int)

    rename_map = {
        "ROA(C) before interest and depreciation before interest": "ROA_C",
        "ROA(A) before interest and % after tax": "ROA_A",
        "ROA(B) before interest and depreciation after tax": "ROA_B",
        "Operating Gross Margin": "Operating_Gross_Margin",
        "Operating Profit Rate": "Operating_Profit_Rate",
        "Net Income to Total Assets": "Net_Income_to_Assets",
        "Net Income to Stockholder's Equity": "Net_Income_to_Equity",
        "Persistent EPS in the Last Four Seasons": "Persistent_EPS_4Q",
        "Net Value Per Share (B)": "Net_Value_Per_Share_B",
        "Operating Profit Growth Rate": "Operating_Profit_Growth_Rate",
        "After-tax Net Profit Growth Rate": "After_Tax_Profit_Growth_Rate",
        "Debt ratio %": "Debt_Ratio",
        "Net worth/Assets": "Net_Worth_to_Assets",
        "Borrowing dependency": "Borrowing_Dependency",
        "Liability to Equity": "Liability_to_Equity",
        "Equity to Liability": "Equity_to_Liability",
        "Current Liability to Assets": "Current_Liability_to_Assets",
        "Current Liability to Current Assets": "Current_Liability_to_Current_Assets",
        "Working Capital to Total Assets": "Working_Capital_to_Assets",
        "Retained Earnings to Total Assets": "Retained_Earnings_to_Assets",
        "Cash/Total Assets": "Cash_to_Assets",
        "Cash Reinvestment %": "Cash_Reinvestment_Pct",
        "CFO to Assets": "CFO_to_Assets",
        "Total Asset Turnover": "Total_Asset_Turnover",
        "Degree of Financial Leverage (DFL)": "Financial_Leverage_DFL",
    }

    for src, dst in rename_map.items():
        df[dst] = raw[src].round(6)

    df["Excluded_Scale_Anomaly_Count"] = anomaly_count_per_row.astype(int)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"Cleaned dataset saved: {OUT_CSV} ({df.shape[0]:,} rows x {df.shape[1]} cols)")
    print(f"Constant cols dropped: {const_cols} | Scale-anomaly cols excluded: {len(scale_anomaly_cols)}")
    return df


def export_theme():
    theme = {
        "name": "Corporate Financial Health & Risk Theme",
        "dataColors": [NAVY, TEAL, GREEN, AMBER, RED, "#5B7A9D", "#6C757D", "#2E86AB"],
        "background": "#FFFFFF",
        "foreground": NAVY,
        "tableAccent": TEAL,
        "good": GREEN,
        "neutral": AMBER,
        "bad": RED,
        "maximum": RED,
        "center": "#F39C12",
        "minimum": "#E8F4F5",
        "textClasses": {
            "callout": {"fontSize": 26, "fontFace": "Segoe UI Semibold", "color": NAVY},
            "title": {"fontSize": 13, "fontFace": "Segoe UI Semibold", "color": NAVY},
            "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": NAVY},
            "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#334155"},
        },
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"color": {"solid": {"color": "#FFFFFF"}}}],
                    "border": [{"show": True, "color": {"solid": {"color": GRID}}, "radius": 8}],
                    "dropShadow": [{"show": False}],
                }
            },
            "page": {
                "*": {
                    "background": [{"color": {"solid": {"color": BG}}, "transparency": 0}]
                }
            },
        },
    }
    os.makedirs(os.path.dirname(THEME_JSON), exist_ok=True)
    with open(THEME_JSON, "w", encoding="utf-8") as f:
        json.dump(theme, f, indent=2)
    print(f"Power BI theme saved: {THEME_JSON}")


def generate_charts(df):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID, "axes.linewidth": 0.8})
    tot_cos = len(df)
    tot_bk = int(df["Bankrupt_Flag"].sum())
    tot_hl = tot_cos - tot_bk

    # Page 1: Executive Overview
    fig = plt.figure(figsize=(12, 6.6), dpi=200, facecolor=BG)
    gs = GridSpec(2, 3, figure=fig, height_ratios=[0.74, 2.15], hspace=0.44, wspace=0.42,
                  left=0.055, right=0.965, top=0.84, bottom=0.195)
    fig.text(0.055, 0.93, "Page 1 — Executive Overview: Corporate Financial Health & Bankruptcy Risk",
             fontsize=15.5, fontweight="bold", color=NAVY)
    fig.text(0.055, 0.892, "6,819 companies  |  No Date column in source: segmented by Risk Tier, Debt Band & ROA Quartile  |  Python EDA Reference Visual",
             fontsize=9.1, color=SLATE)
    kpis = [
        ("TOTAL COMPANIES", f"{tot_cos:,}", "0 missing values", NAVY),
        ("BANKRUPT COMPANIES", f"{tot_bk:,}", f"{tot_bk / tot_cos * 100:.2f}% overall rate", RED),
        ("HEALTHY COMPANIES", f"{tot_hl:,}", f"{tot_hl / tot_cos * 100:.2f}% solvent", GREEN),
        ("AVG DEBT RATIO", f"{df['Debt_Ratio'].mean() * 100:.2f}%", f"{df[df['Bankrupt_Flag'] == 1]['Debt_Ratio'].mean() * 100:.2f}% if bankrupt", AMBER),
        ("AVG ROA (A)", f"{df['ROA_A'].mean() * 100:.2f}%", f"{df[df['Bankrupt_Flag'] == 1]['ROA_A'].mean() * 100:.2f}% if bankrupt", TEAL),
    ]
    for i, (lbl, val, sub, accent) in enumerate(kpis):
        x = 0.055 + i * (0.170 + 0.015)
        fig.patches.append(mpatches.FancyBboxPatch((x, 0.685), 0.170, 0.155, boxstyle="round,pad=0.004,rounding_size=0.012",
                                                   transform=fig.transFigure, facecolor=CARD_BG, edgecolor=GRID, linewidth=1.0))
        fig.patches.append(mpatches.Rectangle((x, 0.828), 0.170, 0.012, transform=fig.transFigure, facecolor=accent, edgecolor="none"))
        fig.text(x + 0.012, 0.800, lbl, fontsize=7.5, fontweight="bold", color=SLATE)
        fig.text(x + 0.012, 0.737, val, fontsize=18.5, fontweight="bold", color=NAVY)
        fig.text(x + 0.012, 0.703, sub, fontsize=7.8, color=accent, fontweight="bold")

    ax1 = fig.add_subplot(gs[1, 0], facecolor=CARD_BG)
    wedges, _ = ax1.pie([tot_hl, tot_bk], colors=[GREEN, RED], startangle=90, counterclock=False,
                        wedgeprops=dict(width=0.38, edgecolor=CARD_BG, linewidth=2))
    ax1.text(0, 0.07, f"{tot_bk / tot_cos * 100:.2f}%", ha="center", va="center", fontsize=17, fontweight="bold", color=RED)
    ax1.text(0, -0.18, "Bankruptcy\nRate", ha="center", va="center", fontsize=8.2, color=SLATE)
    ax1.set_title("Portfolio Status Split", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax1.legend(wedges, [f"Healthy: {tot_hl:,} (96.8%)", f"Bankrupt: {tot_bk:,} (3.2%)"],
               loc="upper center", bbox_to_anchor=(0.5, -0.02), frameon=False, fontsize=8.2)

    tier_order = ["Low Risk (0)", "Watchlist (1)", "High Risk (2)", "Critical Risk (3)"]
    t_df = df.groupby("Risk_Tier").agg(cos=("Company_ID", "count"), bk=("Bankrupt_Flag", "sum")).reindex(tier_order)
    t_df["rate"] = t_df["bk"] / t_df["cos"] * 100

    ax2 = fig.add_subplot(gs[1, 1], facecolor=CARD_BG)
    bars = ax2.bar(np.arange(4), t_df["rate"], color=[GREEN, TEAL, AMBER, RED], width=0.58, zorder=3)
    ax2.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax2.set_ylim(0, 36)
    ax2.set_xticks(np.arange(4))
    ax2.set_xticklabels(["Low\n(0 sig)", "Watchlist\n(1 sig)", "High\n(2 sig)", "Critical\n(3 sig)"], fontsize=8.2, color=NAVY)
    ax2.set_ylabel("Bankruptcy Rate (%)", fontsize=8.8, color=SLATE)
    ax2.set_title("Bankruptcy Rate by Warning Signals", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, r, bk, co in zip(bars, t_df["rate"], t_df["bk"], t_df["cos"]):
        ax2.text(b.get_x() + b.get_width() / 2, r + 0.8, f"{r:.1f}%\n({int(bk)}/{int(co)})",
                 ha="center", va="bottom", fontsize=7.3, fontweight="bold", color=NAVY)

    ax3 = fig.add_subplot(gs[1, 2], facecolor=CARD_BG)
    t_df["share_cos"] = t_df["cos"] / tot_cos * 100
    t_df["share_bk"] = t_df["bk"] / tot_bk * 100
    y_pos = np.arange(4)
    b1 = ax3.barh(y_pos + 0.175, t_df["share_cos"], 0.35, label="% of Companies", color="#94A3B8", zorder=3)
    b2 = ax3.barh(y_pos - 0.175, t_df["share_bk"], 0.35, label="% of Bankruptcies", color=RED, zorder=3)
    ax3.grid(axis="x", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax3.set_xlim(0, 58)
    ax3.set_yticks(y_pos)
    ax3.set_yticklabels(["Low (0)", "Watch\n(1)", "High (2)", "Critical\n(3)"], fontsize=8.2, color=NAVY)
    ax3.set_xlabel("Share (%)", fontsize=8.8, color=SLATE)
    ax3.set_title("Risk Concentration (Triage Impact)", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.legend(loc="upper center", bbox_to_anchor=(0.46, -0.22), ncol=2, frameon=False, fontsize=7.8)
    for b in b2:
        ax3.text(b.get_width() + 0.9, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=7.3, fontweight="bold", color=RED)
    for b in b1:
        ax3.text(b.get_width() + 0.9, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=7.1, color=SLATE)

    fig.lines.append(plt.Line2D([0.055, 0.965], [0.055, 0.055], transform=fig.transFigure, color=GRID, linewidth=0.8))
    fig.text(0.055, 0.022, "Warning Signals (exploratory): (1) Debt Ratio >= 15%, (2) ROA(A) in Q1 (<=0.5355), (3) Cash/Assets < 5%.   2–3 signals = 22.7% of firms, 85.9% of bankruptcies.",
             fontsize=8.0, color=SLATE, style="italic")
    plt.savefig(os.path.join(SCREENSHOT_DIR, "page1_executive_overview.png"), dpi=200, facecolor=BG)
    plt.close(fig)

    # Page 2: Debt, ROA & Cash Cushion
    fig = plt.figure(figsize=(12, 6.2), dpi=200, facecolor=BG)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.05, 1.35, 0.95], wspace=0.33,
                  left=0.06, right=0.96, top=0.81, bottom=0.17)
    fig.text(0.06, 0.92, "Page 2 — Risk Drivers: Debt Cliff, ROA Quartile & Cash Cushion", fontsize=15.5, fontweight="bold", color=NAVY)
    fig.text(0.06, 0.878, "Bankruptcy risk jumps 88.1x from 0–5% to 20%+ Debt Ratio  |  0 bankruptcies in top profitability quartile (Q4 ROA)", fontsize=9.3, color=SLATE)

    debt_order = ["0-5%", "5-10%", "10-15%", "15-20%", "20%+"]
    d_df = df.groupby("Debt_Risk_Band").agg(cos=("Company_ID", "count"), bk=("Bankrupt_Flag", "sum")).reindex(debt_order)
    d_df["rate"] = d_df["bk"] / d_df["cos"] * 100
    ax1 = fig.add_subplot(gs[0, 0], facecolor=CARD_BG)
    bars = ax1.bar(range(5), d_df["rate"], color=[GREEN, "#52A87A", AMBER, "#E06D3B", RED], width=0.62, zorder=3)
    ax1.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax1.set_ylim(0, 25)
    ax1.set_xticks(range(5))
    ax1.set_xticklabels(debt_order, fontsize=8.8, color=NAVY)
    ax1.set_ylabel("Bankruptcy Rate (%)", fontsize=9, color=SLATE)
    ax1.set_xlabel("Debt Ratio Band", fontsize=9, color=SLATE)
    ax1.set_title("The 15%+ Debt Ratio Cliff", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, r, bk in zip(bars, d_df["rate"], d_df["bk"]):
        ax1.text(b.get_x() + b.get_width() / 2, r + 0.45, f"{r:.2f}%\n(n={int(bk)})", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)

    roa_order = ["Q1 (Lowest)", "Q2", "Q3", "Q4 (Highest)"]
    piv_r = df.pivot_table(index="Debt_Risk_Band", columns="ROA_Quartile", values="Bankrupt_Flag", aggfunc=lambda x: x.mean() * 100).reindex(debt_order)[roa_order]
    piv_n = df.pivot_table(index="Debt_Risk_Band", columns="ROA_Quartile", values="Bankrupt_Flag", aggfunc="sum").reindex(debt_order)[roa_order]
    ax2 = fig.add_subplot(gs[0, 1], facecolor=CARD_BG)
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("risk", ["#EAF7F0", "#FDE68A", "#F59E0B", RED])
    im = ax2.imshow(piv_r.values, cmap=cmap, aspect="auto", vmin=0, vmax=36)
    ax2.set_xticks(range(4))
    ax2.set_xticklabels(["Q1\n(Lowest)", "Q2", "Q3", "Q4\n(Highest)"], fontsize=8.5, color=NAVY)
    ax2.set_yticks(range(5))
    ax2.set_yticklabels(debt_order, fontsize=8.8, color=NAVY)
    ax2.set_xlabel("ROA(A) Profitability Quartile", fontsize=9, color=SLATE)
    ax2.set_ylabel("Debt Ratio Band", fontsize=9, color=SLATE)
    ax2.set_title("Bankruptcy Rate Heatmap: Debt × ROA", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    for i in range(5):
        for j in range(4):
            val, nbk = piv_r.values[i, j], int(piv_n.values[i, j])
            ax2.text(j, i, f"{val:.1f}%\n({nbk} bk)", ha="center", va="center", fontsize=8.0, fontweight="bold", color=("white" if val >= 18 else NAVY))
    cbar = fig.colorbar(im, ax=ax2, fraction=0.045, pad=0.03)
    cbar.set_label("Rate (%)", fontsize=8, color=SLATE)
    cbar.ax.tick_params(labelsize=7.5)

    cash_order = ["Critical (<5%)", "Moderate (5-15%)", "Strong (15%+)"]
    c_df = df.groupby("Cash_Cushion_Band").agg(cos=("Company_ID", "count"), bk=("Bankrupt_Flag", "sum")).reindex(cash_order)
    c_df["rate"] = c_df["bk"] / c_df["cos"] * 100
    c_df["share_bk"] = c_df["bk"] / tot_bk * 100
    ax3 = fig.add_subplot(gs[0, 2], facecolor=CARD_BG)
    bars3 = ax3.bar(range(3), c_df["rate"], color=[RED, AMBER, GREEN], width=0.55, zorder=3)
    ax3.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax3.set_ylim(0, 8.2)
    ax3.set_xticks(range(3))
    ax3.set_xticklabels(["Critical\n(<5%)", "Moderate\n(5–15%)", "Strong\n(15%+)"], fontsize=8.5, color=NAVY)
    ax3.set_ylabel("Bankruptcy Rate (%)", fontsize=9, color=SLATE)
    ax3.set_xlabel("Cash / Total Assets", fontsize=9, color=SLATE)
    ax3.set_title("Cash Cushion Impact", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    for b, r, sh in zip(bars3, c_df["rate"], c_df["share_bk"]):
        ax3.text(b.get_x() + b.get_width() / 2, r + 0.18, f"{r:.2f}%\n({sh:.0f}% of bk)", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)

    fig.text(0.06, 0.045, "Source: data.csv (6,819 companies, 220 bankrupt). Debt >=15% captures 177/220 (80.5%) bankruptcies; Cash <5% captures 156/220 (70.9%).",
             fontsize=8.2, color=SLATE, style="italic")
    plt.savefig(os.path.join(SCREENSHOT_DIR, "page2_debt_roa_analysis.png"), dpi=200, facecolor=BG)
    plt.close(fig)

    # Page 3: Correlations & Healthy vs Bankrupt Comparison
    fig = plt.figure(figsize=(12, 6.0), dpi=200, facecolor=BG)
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.05, 1.15], wspace=0.22,
                  left=0.20, right=0.96, top=0.81, bottom=0.16)
    fig.text(0.045, 0.92, "Page 3 — Key Financial Indicators: Correlations & Ratio Gap", fontsize=15.5, fontweight="bold", color=NAVY)
    fig.text(0.045, 0.878, "Lower profitability/net worth & higher short-term debt liabilities strongly align with bankruptcy  |  Python EDA Reference Visual", fontsize=9.1, color=SLATE)

    corr_items = [
        ("Net Income / Total Assets", "Net_Income_to_Assets"),
        ("ROA (A) After-Tax", "ROA_A"),
        ("ROA (B) Before Dep.", "ROA_B"),
        ("ROA (C) Before Int. & Dep.", "ROA_C"),
        ("Net Worth / Assets", "Net_Worth_to_Assets"),
        ("Persistent EPS (4Q)", "Persistent_EPS_4Q"),
        ("Retained Earnings / Assets", "Retained_Earnings_to_Assets"),
        ("Working Capital / Assets", "Working_Capital_to_Assets"),
        ("Liability-Assets Flag", "Liability_Assets_Flag"),
        ("Current Liab. / Current Assets", "Current_Liability_to_Current_Assets"),
        ("Borrowing Dependency", "Borrowing_Dependency"),
        ("Current Liab. / Assets", "Current_Liability_to_Assets"),
        ("Debt Ratio %", "Debt_Ratio"),
    ]
    vals_c = [df[col].corr(df["Bankrupt_Flag"]) for _, col in corr_items]
    ax1 = fig.add_subplot(gs[0, 0], facecolor=CARD_BG)
    bars_c = ax1.barh(np.arange(len(corr_items)), vals_c, color=[TEAL if v < 0 else RED for v in vals_c], height=0.68, zorder=3)
    ax1.axvline(0, color=NAVY, linewidth=0.9, zorder=4)
    ax1.grid(axis="x", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax1.set_xlim(-0.40, 0.35)
    ax1.set_yticks(np.arange(len(corr_items)))
    ax1.set_yticklabels([lbl for lbl, _ in corr_items], fontsize=8.3, color=NAVY)
    ax1.set_xlabel("Pearson Correlation with Bankrupt_Flag", fontsize=8.9, color=SLATE)
    ax1.set_title("Top Risk & Protection Correlations", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, v in zip(bars_c, vals_c):
        ax1.text(v + (-0.008 if v < 0 else 0.008), b.get_y() + b.get_height() / 2, f"{v:+.2f}",
                 ha=("right" if v < 0 else "left"), va="center", fontsize=7.4, fontweight="bold", color=(TEAL if v < 0 else RED))

    comp_metrics = [
        ("ROA\n(A)", "ROA_A"),
        ("Net Inc.\n/ Assets", "Net_Income_to_Assets"),
        ("Work. Cap.\n/ Assets", "Working_Capital_to_Assets"),
        ("Net Worth\n/ Assets", "Net_Worth_to_Assets"),
        ("Debt\nRatio", "Debt_Ratio"),
        ("Cash\n/ Assets", "Cash_to_Assets"),
    ]
    h_vals = [df[df["Bankrupt_Flag"] == 0][col].mean() * 100 for _, col in comp_metrics]
    b_vals = [df[df["Bankrupt_Flag"] == 1][col].mean() * 100 for _, col in comp_metrics]
    ax2 = fig.add_subplot(gs[0, 1], facecolor=CARD_BG)
    x_m = np.arange(len(comp_metrics))
    bh = ax2.bar(x_m - 0.18, h_vals, 0.36, label="Healthy (n=6,599)", color=GREEN, zorder=3)
    bb = ax2.bar(x_m + 0.18, b_vals, 0.36, label="Bankrupt (n=220)", color=RED, zorder=3)
    ax2.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax2.set_ylim(0, 105)
    ax2.set_xticks(x_m)
    ax2.set_xticklabels([lbl for lbl, _ in comp_metrics], fontsize=8.0, color=NAVY)
    ax2.set_ylabel("Mean Normalized Ratio (×100)", fontsize=8.8, color=SLATE)
    ax2.set_title("Mean Ratio: Healthy vs. Bankrupt", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", frameon=True, facecolor=CARD_BG, edgecolor=GRID, fontsize=8.0)
    for b in bh:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.4, f"{b.get_height():.1f}", ha="center", va="bottom", fontsize=7.0, color=GREEN, fontweight="bold")
    for b in bb:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.4, f"{b.get_height():.1f}", ha="center", va="bottom", fontsize=7.0, color=RED, fontweight="bold")

    fig.text(0.045, 0.038, "Extreme Alert: 8 companies carry Liability-Assets Flag = 1 (liabilities exceed assets); 6 of those 8 (75.0%) are bankrupt vs. 3.14% otherwise.",
             fontsize=8.1, color=RED, style="italic")
    plt.savefig(os.path.join(SCREENSHOT_DIR, "page3_driver_comparison.png"), dpi=200, facecolor=BG)
    plt.close(fig)
    print(f"EDA charts saved inside: {SCREENSHOT_DIR}")


if __name__ == "__main__":
    cleaned = clean_dataset()
    export_theme()
    generate_charts(cleaned)
