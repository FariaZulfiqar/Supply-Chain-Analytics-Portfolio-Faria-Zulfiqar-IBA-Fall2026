> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Power Query, PivotTable, slicer and Solver steps (about 20 minutes in desktop Excel)
The queries were supplied as scripts and were imported in Microsoft Excel by the student on 6 December 2026: 12 queries (connection only), now saved inside excel/MGT353_M3_Network_SurbexZ.xlsx. Evidence: excel/PowerQuery_evidence.png. The steps below are kept so the work can be repeated.

## Power Query
1. Open `excel/MGT353_M3_Network_SurbexZ.xlsx`.
2. Data > Get Data > Launch Power Query Editor. New parameter `DataFolder` = full path of the `data` folder, ending in a backslash.
3. For each block in `excel/PowerQuery_M_scripts.txt`: New Source > Blank Query > Advanced Editor > paste, and name it as shown.
4. Close & Load To: ShipmentModel, ZoneMonth, PlantSupply as connection + Data Model; others connection only.
5. Check: ShipmentModel has the same row count as shipments.csv. Screenshot Applied Steps as evidence.

## Measures (Data Model)
- Freight := SUM(ShipmentModel[freight_pkr])
- CostPerTkm := DIVIDE([Freight], SUM(ShipmentModel[chargeable_tonne_km]))
- OTIF := DIVIDE(SUM(ShipmentModel[otif]), CALCULATE(COUNTROWS(ShipmentModel), ShipmentModel[status]="Delivered"))

## PivotTables and slicers
The AI-built `excel/MGT353_M3_Pivot_Analysis.xlsx` originally held four PivotTables; Excel repaired the file and kept one (Monthly_Volume). The student rebuilt three PivotTables in Excel from the Fact sheet (Freight by DC, OTIF_by_Zone, Lane Cost) and added slicers, so the file now holds four working PivotTables (evidence: excel/Slicer_evidence.png). Click inside one > PivotTable Analyze > Insert Slicer > echelon, month, origin_id. Use Report Connections to link a slicer to several pivots.

## Solver
1. File > Options > Add-ins > Solver Add-in.
2. Open sheet Solver_LP > Data > Solver. Objective, variables and constraints are pre-filled; engine Simplex LP > Solve > Keep.
3. Repeat on Solver_MILP (set Integer Optimality to 0% under Options).
4. To prove Solver works, set the yellow cells to 0 first, then solve. If the model does not appear, enter it using docs/formulation.md.
5. Expected LP objective: the value already shown. The MILP objective differs slightly from the exact plan cost because holding is linearised.
