> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Validation report
**72 of 72 executed tests passed** (code/s03_validate.py).

| group | test | result | detail |
|---|---|---|---|
| Volume | At least 15,000 shipment transactions | PASS | 18828 |
| Volume | At least 24 months of zone demand | PASS | 36 |
| Volume | 8-15 demand zones and 3-6 candidate DC sites | PASS | 13 zones, 6 DC sites |
| Keys | nodes: primary key unique | PASS | ['node_id'] |
| Keys | lanes: primary key unique | PASS | ['lane_id'] |
| Keys | freight_rates: primary key unique | PASS | ['lane_id'] |
| Keys | shipments: primary key unique | PASS | ['shipment_id'] |
| Keys | demand_monthly: primary key unique | PASS | ['month', 'zone_id', 'sku'] |
| Keys | lanes.origin/destination exist in nodes | PASS |  |
| Keys | shipments.lane_id exists in lanes | PASS |  |
| Keys | every lane has exactly one rate | PASS |  |
| Keys | demand zones exist in nodes | PASS |  |
| Keys | no shipment uses an infeasible (rail) lane | PASS |  |
| Keys | shipment lane endpoints match lane master | PASS |  |
| Values | no negative quantities, freight or distance | PASS |  |
| Values | shipped <= ordered and damaged <= shipped | PASS |  |
| Values | fulfilled <= unconstrained demand | PASS |  |
| Values | single SKU, UOM = pack, BOM version 1.0 | PASS |  |
| Values | BOM version equals Assignment-1 approved BOM header | PASS | BOM-SBZ30-1.0 |
| Dates | dispatch <= promised and dispatch < delivered | PASS |  |
| Dates | all dispatches inside the 24-month window | PASS |  |
| Missing | delivery date blank only for deliberately open (In transit) rows | PASS | 27 open rows preserved |
| Missing | no blanks in mandatory shipment fields | PASS |  |
| Reconciliation | zone demand adds back to Assignment-1 daily demand (every pool-month) | PASS | max abs diff 0.0 |
| Reconciliation | seasonality index averages 1.0 in every zone-year | PASS | range 1.000000-1.000000 |
| Reconciliation | secondary shipments = fulfilled demand (every zone-month) | PASS | 1253325 |
| Reconciliation | primary into each DC = secondary out of it (24 months) | PASS |  |
| Reconciliation | fact table totals = shipment totals (no join inflation) | PASS |  |
| Reconciliation | shipments x lanes x rates join keeps row count and quantity | PASS |  |
| Reconciliation | freight = base + fuel adjustment + minimum top-up on every row | PASS |  |
| Reconciliation | freight bridge model -> shipment ledger closes | PASS | unexplained PKR 11.98 |
| Reconciliation | ledger base freight = shipped quantity x lane rate | PASS |  |
| Flow balance | As-is: DC inflow = outflow | PASS |  |
| Flow balance | As-is: every zone receives its demand | PASS |  |
| Constraints | As-is: DC peak-month throughput within capacity | PASS | max 62.5% |
| Constraints | As-is: plant peak within capacity and annual minimum met | PASS |  |
| Constraints | As-is: all volume inside service window | PASS |  |
| Cost | As-is: components add to total landed cost | PASS |  |
| Cost | As-is: flow-level freight = summary freight | PASS |  |
| Flow balance | LP: re-allocate (same 4 DCs): DC inflow = outflow | PASS |  |
| Flow balance | LP: re-allocate (same 4 DCs): every zone receives its demand | PASS |  |
| Constraints | LP: re-allocate (same 4 DCs): DC peak-month throughput within capacity | PASS | max 62.5% |
| Constraints | LP: re-allocate (same 4 DCs): plant peak within capacity and annual minimum met | PASS |  |
| Constraints | LP: re-allocate (same 4 DCs): all volume inside service window | PASS |  |
| Cost | LP: re-allocate (same 4 DCs): components add to total landed cost | PASS |  |
| Cost | LP: re-allocate (same 4 DCs): flow-level freight = summary freight | PASS |  |
| Flow balance | Recommended: Stage 1: DC inflow = outflow | PASS |  |
| Flow balance | Recommended: Stage 1: every zone receives its demand | PASS |  |
| Constraints | Recommended: Stage 1: DC peak-month throughput within capacity | PASS | max 62.5% |
| Constraints | Recommended: Stage 1: plant peak within capacity and annual minimum met | PASS |  |
| Constraints | Recommended: Stage 1: all volume inside service window | PASS |  |
| Cost | Recommended: Stage 1: components add to total landed cost | PASS |  |
| Cost | Recommended: Stage 1: flow-level freight = summary freight | PASS |  |
| Flow balance | MILP optimum: DC inflow = outflow | PASS |  |
| Flow balance | MILP optimum: every zone receives its demand | PASS |  |
| Constraints | MILP optimum: DC peak-month throughput within capacity | PASS | max 83.7% |
| Constraints | MILP optimum: plant peak within capacity and annual minimum met | PASS |  |
| Constraints | MILP optimum: all volume inside service window | PASS |  |
| Cost | MILP optimum: components add to total landed cost | PASS |  |
| Cost | MILP optimum: flow-level freight = summary freight | PASS |  |
| Optimiser | LP cost <= as-is cost on the same footprint | PASS |  |
| Optimiser | MILP optimum <= every other plan | PASS |  |
| Optimiser | MILP footprint equals exhaustive search of all DC subsets (exact safety stock) | PASS | ['DC-KHI', 'DC-ISB', 'DC-MUL'] |
| Assignment-1 link | DC-KHI: network safety stock within 3% of Assignment-1 value | PASS | M3 2,985 vs A1 2,981 packs |
| Assignment-1 link | DC-LHE: network safety stock within 3% of Assignment-1 value | PASS | M3 2,889 vs A1 2,837 packs |
| Assignment-1 link | DC-ISB: network safety stock within 3% of Assignment-1 value | PASS | M3 1,527 vs A1 1,534 packs |
| Assignment-1 link | DC-PEW: network safety stock within 3% of Assignment-1 value | PASS | M3 1,058 vs A1 1,066 packs |
| Optimiser | Hand-enumerated 2-DC / 3-zone instance equals solver optimum | PASS | hand=4550 solver=4550.0 |
| Reproducibility | shipments.csv: same seed gives identical file | PASS | 0956955a5b67247640a612e69c2c7085 |
| Reproducibility | demand_monthly.csv: same seed gives identical file | PASS | 6823c62a3ccf51b1fe109ef568a0e36c |
| Reproducibility | lanes_and_distances.csv: same seed gives identical file | PASS | 83a33888031cc82d9730bfa1cbe3f73f |
| Reproducibility | freight_rates.csv: same seed gives identical file | PASS | 2e990dcd6f634ca4684cc7e1af4bf32c |

## Hand-checked small instance
1 plant, 2 DCs (A, B), 3 zones with demand 100 / 200 / 150. Inbound cost A 2, B 5; handling 1; outbound A (3, 6, 9), B (8, 4, 2); fixed A 500, B 450. Each zone takes the cheaper open DC.

| open_dcs | workings | variable_cost | fixed_cost | total |
|---|---|---|---|---|
| A | Z1: 100 x 6 via A; Z2: 200 x 9 via A; Z3: 150 x 12 via A | 4200 | 500 | 4700 |
| B | Z1: 100 x 14 via B; Z2: 200 x 10 via B; Z3: 150 x 8 via B | 4600 | 450 | 5050 |
| A+B | Z1: 100 x 6 via A; Z2: 200 x 9 via A; Z3: 150 x 8 via B | 3600 | 950 | 4550 |

The minimum equals the solver result.

## Freight cost reconciliation: model to shipment ledger (planning year)
Secondary:
| step | pkr |
|---|---|
| Model secondary freight, as-is (unconstrained demand, base fuel) | 1650105.34 |
| less: demand not shipped under Assignment-1 current policy | -187125.31 |
| plus: monthly fuel-index adjustment | 10286.86 |
| plus: minimum-charge top-ups | 1053862.43 |
| Bridge result | 2527129.33 |
| Shipment ledger secondary freight, planning year | 2527141.31 |
| Unexplained difference | 11.98 |

Primary:
| step | pkr |
|---|---|
| Model primary freight, as-is (planning-year demand, base rate) | 4685610.18 |
| volume, plant mix and week-timing difference (ledger base - model) | -675220.09 |
| plus: monthly fuel-index adjustment | 28524.09 |
| plus: minimum-charge top-ups | 152563.91 |
| Shipment ledger primary freight, planning year | 4191478.09 |

Minimum charges are in the shipment ledger but not in the optimiser's linear rates. Their effect on each plan:

| plan | min_charge_topup_pkr | saving_vs_asis_incl_topup_pkr | weekly_consolidation_topup_pkr_asis |
|---|---|---|---|
| As-is | 1060110 | 0.0 | 96463.0 |
| LP: re-allocate (same 4 DCs) | 1060110 | 1328.0 |  |
| Recommended: Stage 1 | 982977 | 1106337.0 |  |
| MILP optimum | 851493 | 1963467.0 |  |

## Infeasibility tests (reported as found)
| test | solver_status | open_dcs |
|---|---|---|
| Base MILP (published windows) | Optimal | DC-KHI / DC-ISB / DC-MUL |
| All zones within 2 days, all 6 DCs allowed | Optimal | DC-KHI / DC-ISB / DC-MUL / DC-SUK |
| All zones within 2 days, existing 4 DCs only | Infeasible | - |
| All zones next-day (1 day) | Infeasible | - |
| Demand x2 with current capacities | Infeasible | - |
| Only Karachi DC | Infeasible | - |

## Not verified
- The workbook formulas were recalculated by the AI in LibreOffice. The student then opened the workbook in Microsoft Excel and ran Excel Solver on Solver_LP and Solver_MILP; both reported a solution (the objective did not change, because the sheets already hold the Python optimum). Evidence: excel/Solver_LP_evidence.png and excel/Solver_MILP_evidence.png.
- The AI-built PivotTable workbook was partly repaired by Excel (1 of 4 PivotTables survived). The student then rebuilt three PivotTables in Excel from the Fact sheet (Freight by DC, OTIF_by_Zone, Lane Cost) and added slicers; the workbook now holds four working PivotTables (these three plus the repaired Monthly_Volume). Evidence: excel/Slicer_evidence.png.
