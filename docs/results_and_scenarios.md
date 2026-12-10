> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Results and scenarios
## Baseline findings (24 months, 10,000 PO lines)
- Committed PKR 237.3m; invoiced PKR 228.7m ex tax; paid PKR 245.5m incl. tax; open payables PKR 20.8m of which overdue PKR 4.7m.
- OTIF is 73.1% against an 85% target. The weakest large suppliers are S01 (B-vitamin blend, 44%, 15% of spend) and S02 (ascorbic acid, 54%).
- Contract compliance 86.7%: buying off contract cost PKR 1.9m in premium. Invoice-side leakage is small (PKR 0.1m) because most price, quantity and discount errors were recovered; PKR 0.2m of agreed discounts were not received on invoice.
- Realised savings PKR 6.7m are 98% of negotiated savings on the same matched lines (PKR 6.8m).
- Imported-input spend is highly concentrated (HHI 3213); overall HHI is only 519. Six suppliers are Strategic, eleven Bottleneck.
- Tablet-line spares: critical spares arrive by need date 86% of the time (COO dashboard).

## Recommended decision
Keep a larger buffer and a live second source on the vitamin inputs, and enforce contract and invoice controls. Per material:

| Material | 2nd source now | Recommended | Safety days now | Recommended | Saving PKR m/yr |
|---|---|---|---|---|---|
| M01 B-vitamin blend | 3% | 10% | 15 | 30 | 1.02 |
| M02 Ascorbic acid, coated | 10% | 50% | 15 | 30 | 0.64 |
| M03 Vitamin E acetate powder 50% | 0% | 50% | 15 | 30 | 1.32 |
| M04 Zinc sulfate monohydrate | 19% | 20% | 7 | 30 | 0.14 |
| M05 Microcrystalline cellulose | 11% | 20% | 7 | 30 | 0.18 |
| M06 Magnesium stearate | 0% | 0% | 7 | 60 | 0.50 |
| M07 Film-coating premix | 0% | 0% | 15 | 60 | 1.60 |
| M08 HDPE bottle, 30-tablet | 20% | 20% | 7 | 15 | 0.15 |
| M09 Cap with induction seal liner | 20% | 20% | 7 | 30 | 0.20 |
| M10 Printed carton + leaflet | 20% | 20% | 7 | 20 | 0.18 |

Plan: PKR 125.7m -> PKR 119.8m expected annual cost (saving PKR 5.9m); material availability 92.1% -> 99.8%; extra stock about PKR 2.8m; holding +PKR 0.6m; qualification +PKR 0.1m; controls PKR 0.6m; leakage avoided PKR 0.6m.

The linear programme (Excel Solver sheet) separately splits volume between primary and alternate suppliers at lowest risk-adjusted cost: objective 64.7m vs 64.1m for today's split. The risk-adjusted unit cost adds expected reject handling, buffer holding and outage cost to price, so the LP will not always favour the cheaper invoice price; it is a cross-check on supplier split, not the headline saving.

## Scenarios (expected annual cost, PKR m; availability; short days)
| Scenario | Plan | Cost | Availability | Short days |
|---|---|---|---|---|
| Baseline assumptions | Current practice | 125.7 | 92.14% | 24.5 |
| Baseline assumptions | Recommended plan | 119.8 | 99.76% | 0.8 |
| Baseline assumptions | Re-optimised for scenario | 119.8 | 99.76% | 0.8 |
| Supplier failure: S01 (B-vitamin blend) out 180 days | Current practice | 131.3 | 85.76% | 44.4 |
| Supplier failure: S01 (B-vitamin blend) out 180 days | Recommended plan | 120.5 | 98.99% | 3.2 |
| Supplier failure: S01 (B-vitamin blend) out 180 days | Re-optimised for scenario | 119.9 | 99.83% | 0.5 |
| Exchange rate +15% | Current practice | 133.5 | 92.14% | 24.5 |
| Exchange rate +15% | Recommended plan | 127.7 | 99.76% | 0.8 |
| Exchange rate +15% | Re-optimised for scenario | 127.7 | 99.76% | 0.8 |
| Material cost +12% | Current practice | 133.3 | 92.14% | 24.5 |
| Material cost +12% | Recommended plan | 127.5 | 99.76% | 0.8 |
| Material cost +12% | Re-optimised for scenario | 127.5 | 99.76% | 0.8 |
| Defect rate doubles | Current practice | 126.1 | 91.91% | 25.2 |
| Defect rate doubles | Recommended plan | 120.0 | 99.76% | 0.8 |
| Defect rate doubles | Re-optimised for scenario | 120.0 | 99.76% | 0.8 |
| Promised lead time +25% | Current practice | 131.9 | 84.96% | 46.9 |
| Promised lead time +25% | Recommended plan | 120.2 | 99.23% | 2.4 |
| Promised lead time +25% | Re-optimised for scenario | 120.1 | 99.64% | 1.1 |

The recommended plan is cheaper in all six scenarios. "Re-optimised" means the optimiser re-ran with the scenario's parameters; it changes the plan in the supplier-failure and lead-time cases only. Under the supplier failure the recommended plan keeps 99.0% availability versus 85.8% today.

## What would reverse the recommendation
| Assumption | Base | Reverses at | Effect |
|---|---|---|---|
| Lost margin per pack (multiple of PKR 158) | 1.00 | 0.10 | Recommended plan stops saving money |
| Supplier outage probability (multiple of base) | 1.00 | none in 0-1 | Plan still saves with no outages at all |
| Holding rate (22% a year) | 22% | above 110% | Extra safety stock no longer pays |
| Price premium of the M01 alternate source | 8.5% | 14% | Optimiser drops the second source for the B-vitamin blend |
| Outage probability at which M01 dual sourcing is dropped | 10% a year | 4.0% a year | Optimiser returns to single sourcing |
| Saving if safety stock is raised but sourcing shares are NOT changed | - | PKR 5.1m | Compare with full plan saving PKR 5.9m |
| Saving if shares change but safety stock does NOT | - | PKR 1.5m | Shows which lever carries the result |
| Safety stock actually held today (assumed 15 days imports, 7 local) | 15 / 7 days | at 30 / 14 days the saving is PKR 1.9m | MOST IMPORTANT: the headline saving of PKR 5.9m rests on today's buffers being thin; verify with stock records |
| Share of leakage removed by controls | 50% | none in 0-100% | Result does not depend on leakage recovery |

Reading: the decision is robust to outage probability, holding rate and leakage recovery over the ranges tested, but it **depends on today's real safety stock** and on lost margin per pack not being close to zero. Raising buffers without changing suppliers delivers most of the saving; changing supplier shares alone delivers little.
