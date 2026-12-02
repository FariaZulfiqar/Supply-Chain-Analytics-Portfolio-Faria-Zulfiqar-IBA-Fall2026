# Surbex-Z (Abbott Laboratories Pakistan, PSX: ABOT) - Inventory Management Analytics (MGT-353, Portfolio Milestone 2)

**Illustrative model built from public information and synthetic data. Not company internal data.**

GitHub repository: https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026/tree/main/02-Inventory

## Folder guide
| Folder | Contents |
|---|---|
| 00_BOM | BOM v1.0 tables, process flow, machine/MRO map, 1,000-pack explosion, validation, dialogue and 10 verification items |
| data | Synthetic linked CSVs, backtest outputs, scenarios, sensitivity, validation_report.csv |
| code | Python (seed 42): params, BOM, engine, policy, generate, validate, dashboards, screenshots, Excel, docs, run_all.py, package script |
| dashboards | Three self-contained interactive HTML dashboards (open in any browser, works offline) |
| screenshots | PNG images of each dashboard (default state) plus alternate slicer states |
| excel | Surbex_Z_Inventory_Analytics.xlsx (formulas), Power Query M scripts |
| docs | Evidence pack, assumptions, data dictionary, ERD, wireframes, limitations, AI log, KPI catalogue (in workbook), management recommendation (.docx) |

## Reproduce
`pip install -r requirements.txt` then `cd code && python run_all.py` (about one minute). Same seed + parameters = identical data (md5 of stock path checked in validation).

## Headline (base case, 24-month test window, synthetic)
Fill rate 87.7% -> 99.1%; relevant cost PKR 40.9M -> 15.3M; average inventory PKR 6.7M -> 11.3M. See docs/management_recommendation.docx.
