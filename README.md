> **Illustrative model built from public information and synthetic data. Not company internal data.**

# README: MGT-353 Milestone 4 - Procurement and Sourcing Analytics
**Student:** Faria Zulfiqar (28774) · **Company:** Abbott Laboratories (Pakistan) Limited (PSX: ABOT) · **Product:** Surbex-Z, 30-tablet bottle (SKU SBZ30) · **Plant:** Korangi, Karachi (REAL site; line assumed) · **BOM:** v1.1 · **Period:** 1 Dec 2024 - 30 Nov 2026 · **Seed:** 42
**GitHub:** https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026 · Team members: add names here.

## What this is
A reconstructed source-to-pay process for one product: 10,000 PO lines, 53 suppliers, 28 linked tables, three audience dashboards (plus a combined one), an Excel workbook, Python analytics and a recommendation. **Illustrative model built from public information and synthetic data. Not company internal data.**

## Start here
1. `docs/Management_Recommendation.docx` (or PDF): 1-2 page decision memo.
2. `dashboards/`: open the HTML files in any browser (offline). `1_Procurement_Manager`, `2_COO`, `3_CEO`, and `4_Combined_All_Three`. Images of each, plus filtered views, are in `screenshots/`.
3. `excel/MGT353_M4_Procurement_SurbexZ.xlsx`: formulas, slicer-ready table, reconciliation to Python.

## Folder map
| Folder | Contents |
|---|---|
| 00_BOM | BOM v1.1 tables, tree, process flow, machine/MRO map, validation, explosion for 1,000 packs, BOM dialogue |
| data | 28 CSVs (+fx rates); `upstream_m2/` holds inputs from Milestone 2 |
| code | generator, validation, analytics, dashboards, screenshots, Excel, docs, `run_all.py`, `package.py` |
| outputs | validation report, KPI summary, scorecard, scenarios, reversal tests, policy, LP |
| docs | evidence pack, assumptions, data dictionary, ERD, KPI catalogue, limitations, validation, AI log, guides |

## Reproduce
`pip install -r requirements.txt` then `python code/run_all.py` (about 3 minutes; screenshots need `playwright install chromium`, Excel recalculation check needs LibreOffice). Same seed and parameters give identical CSVs: compare `outputs/data_manifest.csv` (MD5 per file).

## Headline results (synthetic data)
- OTIF 73.1% vs 85% target; contract compliance 86.7% vs 95%; invoice mismatch 9.5% of lines.
- Leakage PKR 2.0m; realised savings PKR 6.7m of PKR 6.8m negotiated on the same lines.
- Recommended plan: modelled saving PKR 5.9m a year, availability 92.1% -> 99.8%, subject to the caveat that today's real safety stock is unknown (see docs/results_and_scenarios.md).

## Validation
120 automated tests, 0 failures (docs/validation_report.md). Excel: Workbook recalculated in LibreOffice: 80 checks PASS, 0 FAIL, 0 error cells. Dashboards: slicer states rendered 120, script errors 0.

## What the student must still do
Review/approve BOM v1.1, run the code, build the Power Query/Data Model/PivotTable steps in Excel, check evidence URLs, upload to GitHub, submit to the LMS. See docs/AI_use_log.md.
