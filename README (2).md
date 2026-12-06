# MGT-353 Portfolio Milestone 3: Distribution Network Optimisation

> **Illustrative model built from public information and synthetic data. Not company internal data.**

**Student:** Faria Zulfiqar (28774) · **Company:** Abbott Laboratories (Pakistan), PSX: ABOT · **Product:** Surbex-Z 30-tablet pack, BOM v1.0
**GitHub:** https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026

## Result (model, planning year Dec 2025 - Nov 2026)
| Plan | Network cost | Saving vs as-is |
|---|---|---|
| As-is (4 DCs) | PKR 14.85m | - |
| **Recommended pilot: Stage 1** (Karachi, Lahore, Islamabad) | PKR 13.82m | PKR 1.03m |
| Mathematical optimum (Karachi, Islamabad, Multan) | PKR 13.09m | PKR 1.75m |

The saving depends almost entirely on assumed DC fixed costs. Stage 1 is a judgement call, not the mathematical optimum.

## Open these first
1. `dashboards/`: four interactive dashboards, each an HTML file that works offline on its own: `1_Distribution_Manager`, `2_COO`, `3_CEO` (three separate dashboards) and `4_Combined_All_Three` (all three views in one page, with tabs). Open them in Chrome or Edge.
2. `screenshots/` (dashboard images, including the three tabs of the combined dashboard) and `dashboards/Dashboard_export.pdf`
3. `docs/Management_Recommendation.pdf` (editable .docx beside it)
4. `excel/MGT353_M3_Network_SurbexZ.xlsx`

## Folder map
| Folder | Contents |
|---|---|
| data | Required CSVs (18,828 synthetic shipments) and the Assignment 1 inputs |
| code | Generator, optimisation, validation, workbook, dashboards, notebook, packaging |
| outputs | Results, scenarios, sensitivity, validation, fact table |
| excel | Model workbook, PivotTable workbook, Power Query M scripts |
| docs | Evidence pack, assumptions, data dictionary, ERD, KPI catalogue, formulation, validation, three checks, limitations, AI-use log, real data needed, wireframes, guides |

## Run
```
pip install -r requirements.txt
playwright install chromium
python code/run_all.py          # full, about 30 minutes
python code/run_all.py --quick  # re-uses the saved reversal scan
```
Notebook for Google Colab: `code/MGT353_M3_Network.ipynb` (not tested in Colab itself).
PDF and ERD steps in s09 also need LibreOffice and mermaid-cli.
Check performed: a clean quick-mode rebuild reproduced every CSV in data/ and outputs/ byte for byte.

## Notes
- Excel work completed by the student: Power Query import (12 queries), three rebuilt PivotTables with slicers (four working PivotTables in total), and Solver runs. Evidence images are in `excel/`.
- Also completed by the student: running `code/run_all.py` and re-doing the three checks by hand. See `docs/AI_use_log.md`.
- The assumptions in `docs/assumptions_register.csv` are the AI's proposals and should be reviewed.
