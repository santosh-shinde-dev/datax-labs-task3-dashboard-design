# Power BI Desktop Build Guide (15-Minute Setup)

Use this checklist to save the native Power BI Desktop file (`dashboard/Corporate_Risk_Dashboard.pbix`) and add it to the repository.

## 1. Load & Name Data
1. Open **Power BI Desktop**.
2. Click **Home → Get data → Text/CSV** and select `dataset/cleaned_bankruptcy_dashboard.csv`.
3. Click **Load**.
4. In the right **Data** pane, right-click the table → **Rename** → type **`FinancialData`** (exact spelling required by `dashboard/DAX_Measures.dax`).

## 2. Import Custom Corporate Theme
1. Go to **View → Themes** dropdown → **Browse for themes**.
2. Select `dashboard/financial_risk_theme.json` → **Open**.

## 3. Set Proper Axis Sorting (`Sort by column`)
Switch to **Table/Data view** on the left, click each text column, then click **Column tools → Sort by column**:
- `Debt_Risk_Band` → `Debt_Band_Sort`
- `ROA_Quartile` → `ROA_Quartile_Sort`
- `Cash_Cushion_Band` → `Cash_Band_Sort`
- `Risk_Tier` → `Risk_Tier_Sort`

## 4. Paste the 8 DAX Measures
Right-click `FinancialData` → **New measure** and paste each measure from `dashboard/DAX_Measures.dax`. Format counts as **Whole Number** (with comma) and rates/averages as **Percentage (`0.00%`)**.

Expected unfiltered check values:
- `Total Companies` = **`6,819`**
- `Bankrupt Companies` = **`220`**
- `Healthy Companies` = **`6,599`**
- `Bankruptcy Rate` = **`3.23%`**
- `Avg Debt Ratio` = **`11.32%`**
- `Avg ROA (A)` = **`55.86%`**
- `Avg Cash to Assets` = **`12.41%`**
- `High and Critical Share of Bankruptcies` = **`85.91%`**

## 5. Build 3 Interactive Pages
- **Page 1 — `Executive Overview`:** 5 KPI Cards (`Total Companies`, `Bankrupt Companies`, `Healthy Companies`, `Avg Debt Ratio`, `Avg ROA (A)`), Donut Chart (Legend: `Status`, Values: `Total Companies`), Clustered Column Chart (X: `Risk_Tier`, Y: `Bankruptcy Rate`), Clustered Bar Chart (Y: `Risk_Tier`, X: `Total Companies` & `Bankrupt Companies`).
- **Page 2 — `Risk Drivers`:** Clustered Column Chart (X: `Debt_Risk_Band`, Y: `Bankruptcy Rate`), Matrix Heatmap (Rows: `Debt_Risk_Band`, Columns: `ROA_Quartile`, Values: `Bankruptcy Rate` → **Cell elements → Background color ON**: `#EAF7F0` → `#C0392B`), Clustered Column Chart (X: `Cash_Cushion_Band`, Y: `Bankruptcy Rate`).
- **Page 3 — `Indicator Explorer`:** Clustered Bar/Column Chart (`Status` comparing `Avg Debt Ratio`, `Avg ROA (A)`, `Avg Cash to Assets`) + Table (`Company_ID`, `Status`, `Risk_Tier`, `Debt_Risk_Band`, `ROA_Quartile`, `Debt_Ratio`, `ROA_A`, `Cash_to_Assets`, `Liability_Exceeds_Assets` with red conditional highlight for `"Yes (Red Flag)"`).

## 6. Add Interactivity & Save
1. Add **4 Slicers** (`Risk_Tier`, `Debt_Risk_Band`, `ROA_Quartile`, `Cash_Cushion_Band`) → **View → Sync slicers** across all 3 pages.
2. Add **Insert → Buttons → Navigator → Page navigator** on Page 1 and copy to Pages 2–3.
3. Clear all filters → **View → Bookmarks → Add** (`Reset View`) → add a **Blank button** → **Action → Type: Bookmark → Reset View**.
4. Save as **`dashboard/Corporate_Risk_Dashboard.pbix`** and capture `Win + Shift + S` PNGs into `screenshots/`.
