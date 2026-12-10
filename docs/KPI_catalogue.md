> **Illustrative model built from public information and synthetic data. Not company internal data.**

# KPI catalogue
Grain for every KPI is the PO line in `p2p_po_line_fact.csv` unless stated. Period = PO issue month. "Cancelled" lines are excluded from value and OTIF. Values below are for all 10,000 lines.

| KPI | Formula | Filters / exclusions | Double-counting risk and control | Value |
|---|---|---|---|---|
| Committed spend | sum(ordered_value_PKR) | cancelled lines excluded; ex tax; after agreed discount | counts the order, not what arrived | PKR 237.3m |
| Open commitment | open_quantity x net price on Open/Partially received lines | | | PKR 6.6m |
| Invoiced spend | sum(invoice line net) | ex tax | invoices aggregated per PO line before join | PKR 228.7m |
| Paid | sum(payment allocations) | includes tax; net of notes | one payment can cover many invoices: allocate, never sum headers per line | PKR 245.5m |
| Open payables / overdue | net payable - allocated; overdue if due date < 30 Nov 2026 | | | PKR 20.8m / PKR 4.7m |
| Days payable outstanding | open payables / (gross invoiced in last 90 days / 90) | | | 52.8 days |
| Average days to pay | allocation-weighted (payment date - invoice date) | paid only | | 54.4 |
| OTIF | lines with >=98% of quantity received by promised date / due lines | only lines not cancelled and promised date <= cut-off | a part-delivery after promise does not count; late partials not counted twice | 73.1% |
| On time / in full | last receipt <= promise; received >= 98% | same | | 73.3% / 99.5% |
| Lead-time variance | last receipt - promised date (days) | received lines | | see supplier scorecard |
| Quality acceptance | share of receipt lines with zero rejected quantity | lines with receipts | | 97.6% |
| PR approval / PR to PO | days from PR date | | | 1.5 / 5.0 days |
| Contract compliance | CONTRACT_CALLOFF value / value of lines where a valid contract existed | contract_available = true | | 86.7% |
| Purchase price variance | (PO price - standard) x ordered quantity; FX part = price in currency x (FX at PO - FX at signing) x quantity | negative = favourable | FX part is a subset, shown separately | PKR -4.1m (FX PKR 0.6m) |
| Negotiated saving | (standard - net price) x ordered quantity | all ordered | | PKR 7.4m |
| Realised saving | (standard - effective paid net price) x billed accepted quantity | lines with no open exception | compare with negotiated on the **same lines** (PKR 6.8m) | PKR 6.7m |
| Leakage | invoice exceptions accepted and paid + off-contract premium | | the two parts do not overlap | PKR 2.0m (invoice PKR 0.1m, off-contract PKR 1.9m) |
| Invoice mismatch rate | invoiced lines with >=1 exception / invoiced lines | | exception amounts summed once per line | 9.5% |
| NCR response / resolution | supplier informed to response; NCR date to closure (days) | | | 5.8 / 20.6 |
| Supplier concentration | HHI = sum(share%^2) of invoiced spend | | | all 519; imported inputs 3213 |
| Supplier score | 30% OTIF + 30% quality + 20% price index + 10% NCR response + 10% invoice accuracy (each scaled 0-1) | | | see supplier_scorecard.csv |
| Supply-risk index | 0.30 import + 0.25 high-criticality share + 0.20 lead time/45 + 0.15 risk rating + 0.10 sole BOM source | | | |
| Segmentation | spend share >= 3% = high impact; risk >= 0.5 = high risk -> Strategic / Leverage / Bottleneck / Routine | | | |
| Material availability (forward model) | 1 - short days / 312 production days | modelled, not observed | | 92.1% now, 99.8% recommended |
