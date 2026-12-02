# AI-use log and error/correction log
Tool: Claude (Anthropic). The student must still run the code, challenge outputs and keep their own prompt log.

## Prompts (summary)
1. Student asked for all Milestone 2 outputs for Abbott Pakistan / Surbex-Z, interactive browser dashboards, separate dashboard images, ZIP.
2. Claude searched public sources (PSX filings, product listings), built BOM v1.0, simulator, analysis, dashboards, workbook, documents.

## Errors found and corrected during the build
| # | Issue | How detected | Fix |
|---|---|---|---|
| 1 | First baseline policy gave only 81% FG fill (unrealistically poor) | KPI check of first run | Raised planner buffers (9 days FG; 1.25 x promised LT + 7 days for materials) to a plausible rule of thumb |
| 2 | Validation failed 'date order' for one open PO | validation test | Approval date for orders beyond horizon was blank; now always populated; open order preserved |
| 3 | Line capacity 9,000 packs/day gave 23% utilisation, making the 'capacity not binding' insight trivial | dashboard review | Set to 3,600/day (~60%), regenerated everything |
| 4 | JS syntax error (mismatched quote) in COO exception table | headless-browser console check | Corrected; all three dashboards now load with zero console errors |
| 5 | Hard-coded CEO insight numbers (91%, 58%) did not match regenerated data | review | Insight text now computed from scenario data |
| 6 | Break-even text implied shortage assumption was 'robust'; actually savings are almost entirely avoided shortage | reading breakeven.csv | Text rewritten: case rests on shortage exposure being real |
| 7 | 'Payback' KPI was not meaningful | review | Replaced by cost saved per PKR of extra inventory |
| 8 | Excel Check-2 cell references off by one (#VALUE!) | LibreOffice recalc | References fixed; 0 formula errors; all reconciliation rows OK |
| 9 | Open-orders table showed negative 'days overdue' | screenshot review | Column relabelled 'days past expected (negative = not yet due)' |

## Not done / needs student action
- Phase E BOM approval; opening each cited source to confirm; inserting GitHub URL; creating real Power Query connections/PivotTables in Excel; independent re-check of three calculations (provided in Excel sheet Three_Checks).
