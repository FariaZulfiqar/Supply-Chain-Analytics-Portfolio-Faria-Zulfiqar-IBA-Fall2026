> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Validation report
120 tests run by `code/s03_validate.py`: **120 passed, 0 failed**.

## Primary key
| Test | Failures | Result | Detail |
|---|---|---|---|
| materials_machines: item_id unique and not null | 0 | PASS | 94 rows |
| supplier_master: supplier_id unique and not null | 0 | PASS | 53 rows |
| contracts_price_agreements: contract_id unique and not null | 0 | PASS | 100 rows |
| pr_headers: pr_id unique and not null | 0 | PASS | 6194 rows |
| pr_lines: pr_line_id unique and not null | 0 | PASS | 10260 rows |
| pr_approvals: pr_approval_id unique and not null | 0 | PASS | 6600 rows |
| rfq_events: rfq_id unique and not null | 0 | PASS | 331 rows |
| supplier_bids: bid_id unique and not null | 0 | PASS | 827 rows |
| bid_evaluations: evaluation_id unique and not null | 0 | PASS | 827 rows |
| sourcing_awards: award_id unique and not null | 0 | PASS | 331 rows |
| po_headers: po_id unique and not null | 0 | PASS | 5934 rows |
| po_lines: po_line_id unique and not null | 0 | PASS | 10000 rows |
| po_approval_history: po_approval_id unique and not null | 0 | PASS | 5934 rows |
| shipments_asn: asn_id unique and not null | 0 | PASS | 9796 rows |
| grn_headers: grn_id unique and not null | 0 | PASS | 8200 rows |
| grn_lines: grn_line_id unique and not null | 0 | PASS | 10357 rows |
| quality_inspections: inspection_id unique and not null | 0 | PASS | 10357 rows |
| ncr_cases: ncr_id unique and not null | 0 | PASS | 240 rows |
| supplier_communications: communication_id unique and not null | 0 | PASS | 968 rows |
| invoice_headers: invoice_id unique and not null | 0 | PASS | 9822 rows |
| invoice_lines: invoice_line_id unique and not null | 0 | PASS | 10293 rows |
| three_way_match_exceptions: exception_id unique and not null | 0 | PASS | 962 rows |
| credit_debit_notes: note_id unique and not null | 0 | PASS | 719 rows |
| payment_headers: payment_id unique and not null | 0 | PASS | 3362 rows |
| payment_allocations: allocation_id unique and not null | 0 | PASS | 9741 rows |
| p2p_po_line_fact: po_line_id unique and not null | 0 | PASS | 10000 rows |
| company_sites_departments: site_id+department_id unique and not null | 0 | PASS | 4 rows |
| product_bom: component_id unique and not null | 0 | PASS | 12 rows |

## Foreign key
| Test | Failures | Result | Detail |
|---|---|---|---|
| pr_lines.pr_id -> pr_headers.pr_id | 0 | PASS | 10260 links checked |
| pr_approvals.pr_id -> pr_headers.pr_id | 0 | PASS | 6600 links checked |
| pr_lines.item_id -> materials_machines.item_id | 0 | PASS | 10260 links checked |
| rfq_events.item_id -> materials_machines.item_id | 0 | PASS | 331 links checked |
| supplier_bids.rfq_id -> rfq_events.rfq_id | 0 | PASS | 827 links checked |
| supplier_bids.supplier_id -> supplier_master.supplier_id | 0 | PASS | 827 links checked |
| bid_evaluations.bid_id -> supplier_bids.bid_id | 0 | PASS | 827 links checked |
| sourcing_awards.bid_id -> supplier_bids.bid_id | 0 | PASS | 331 links checked |
| contracts_price_agreements.award_id -> sourcing_awards.award_id | 0 | PASS | 100 links checked |
| contracts_price_agreements.supplier_id -> supplier_master.supplier_id | 0 | PASS | 100 links checked |
| po_headers.supplier_id -> supplier_master.supplier_id | 0 | PASS | 5934 links checked |
| po_lines.po_id -> po_headers.po_id | 0 | PASS | 10000 links checked |
| po_lines.pr_line_id -> pr_lines.pr_line_id | 0 | PASS | 10000 links checked |
| po_lines.item_id -> materials_machines.item_id | 0 | PASS | 10000 links checked |
| po_lines.contract_id -> contracts_price_agreements.contract_id | 0 | PASS | 5438 links checked |
| po_lines.rfq_id -> rfq_events.rfq_id | 0 | PASS | 3211 links checked |
| po_lines.award_id -> sourcing_awards.award_id | 0 | PASS | 3211 links checked |
| po_approval_history.po_id -> po_headers.po_id | 0 | PASS | 5934 links checked |
| shipments_asn.po_line_id -> po_lines.po_line_id | 0 | PASS | 9796 links checked |
| grn_lines.grn_id -> grn_headers.grn_id | 0 | PASS | 10357 links checked |
| grn_lines.po_line_id -> po_lines.po_line_id | 0 | PASS | 10357 links checked |
| grn_lines.asn_id -> shipments_asn.asn_id | 0 | PASS | 9754 links checked |
| quality_inspections.grn_line_id -> grn_lines.grn_line_id | 0 | PASS | 10357 links checked |
| ncr_cases.inspection_id -> quality_inspections.inspection_id | 0 | PASS | 240 links checked |
| supplier_communications.ncr_id -> ncr_cases.ncr_id | 0 | PASS | 716 links checked |
| invoice_headers.po_id -> po_headers.po_id | 0 | PASS | 9822 links checked |
| invoice_lines.invoice_id -> invoice_headers.invoice_id | 0 | PASS | 10293 links checked |
| invoice_lines.po_line_id -> po_lines.po_line_id | 0 | PASS | 10293 links checked |
| invoice_lines.grn_line_id -> grn_lines.grn_line_id | 0 | PASS | 10293 links checked |
| three_way_match_exceptions.invoice_line_id -> invoice_lines.invoice_line_id | 0 | PASS | 962 links checked |
| credit_debit_notes.exception_id -> three_way_match_exceptions.exception_id | 0 | PASS | 719 links checked |
| payment_allocations.payment_id -> payment_headers.payment_id | 0 | PASS | 9741 links checked |
| payment_allocations.invoice_id -> invoice_headers.invoice_id | 0 | PASS | 9741 links checked |

## Volume
| Test | Failures | Result | Detail |
|---|---|---|---|
| Exactly 10,000 PO lines | 0 | PASS |  |
| At least 130 distinct fields across the schema | 0 | PASS | 266 distinct field names |

## Date order
| Test | Failures | Result | Detail |
|---|---|---|---|
| PR date <= PR approval | 0 | PASS | 10000 rows |
| PR approval <= PO creation | 0 | PASS | 10000 rows |
| PO creation <= PO approval | 0 | PASS | 10000 rows |
| PO approval <= PO issue | 0 | PASS | 10000 rows |
| PO issue <= first receipt | 0 | PASS | 9802 rows |
| PO issue <= promised date | 0 | PASS | 10000 rows |
| Receipt <= inspection | 0 | PASS | 10336 rows |
| NCR raised <= supplier informed | 0 | PASS | 239 rows |
| Informed <= response | 0 | PASS | 238 rows |
| Response <= resolution | 0 | PASS | 235 rows |
| Receipt <= invoice | 0 | PASS | 10293 rows |
| Invoice <= payment | 0 | PASS | 9741 rows |

## Cut-off
| Test | Failures | Result | Detail |
|---|---|---|---|
| No po_headers.po_issue_date after 2026-11-30 | 0 | PASS |  |
| No grn_headers.grn_date after 2026-11-30 | 0 | PASS |  |
| No quality_inspections.inspection_date after 2026-11-30 | 0 | PASS |  |
| No invoice_headers.invoice_date after 2026-11-30 | 0 | PASS |  |
| No payment_headers.payment_date after 2026-11-30 | 0 | PASS |  |
| No ncr_cases.resolution_date after 2026-11-30 | 0 | PASS |  |
| No supplier_communications.comm_date after 2026-11-30 | 0 | PASS |  |

## Quantity
| Test | Failures | Result | Detail |
|---|---|---|---|
| All quantities non-negative | 0 | PASS |  |
| Accepted + rejected + pending = received | 0 | PASS |  |
| Received <= ordered (no over-receipt) | 0 | PASS |  |
| Billed <= received | 0 | PASS |  |
| PO quantity equals linked PR quantity | 0 | PASS |  |

## Units
| Test | Failures | Result | Detail |
|---|---|---|---|
| PO unit of measure matches item master | 0 | PASS |  |
| BOM version and component recorded on every PO line | 0 | PASS |  |

## Money
| Test | Failures | Result | Detail |
|---|---|---|---|
| unit_price_PKR = currency price x FX (within PKR 0.01) | 0 | PASS |  |
| Invoice header gross = sum of lines | 0 | PASS |  |
| Payment header = sum of allocations | 0 | PASS |  |
| Allocations never exceed invoice net payable | 0 | PASS |  |

## No double counting
| Test | Failures | Result | Detail |
|---|---|---|---|
| Fact total = source total: received quantity | 0 | PASS | fact 4,007,115 | source 4,007,115 |
| Fact total = source total: invoiced gross PKR | 0 | PASS | fact 269,277,742 | source 269,277,742 |
| Fact total = source total: credit/debit notes PKR | 0 | PASS | fact 2,967,772 | source 2,967,772 |
| Fact total = source total: paid PKR | 0 | PASS | fact 245,526,625 | source 245,526,625 |
| Fact total = source total: open payable PKR | 0 | PASS | fact 20,783,345 | source 20,783,345 |
| Fact total = source total: exception value PKR | 0 | PASS | fact 3,124,931 | source 3,124,931 |

## BOM tie-out
| Test | Failures | Result | Detail |
|---|---|---|---|
| M08: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.012 |
| M09: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.012 |
| M10: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.012 |
| M07: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.011 |
| M01: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.010 |
| M02: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.011 |
| M03: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.014 |
| M04: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.014 |
| M05: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.009 |
| M06: ordered / BOM requirement within 0.95-1.08 | 0 | PASS | ratio 1.030 |

## Open cases preserved
| Test | Failures | Result | Detail |
|---|---|---|---|
| Dataset keeps open PO lines | 0 | PASS | 138 found |
| Dataset keeps partially received lines | 0 | PASS | 13 found |
| Dataset keeps QA-pending quantity lines | 0 | PASS | 21 found |
| Dataset keeps open NCRs | 0 | PASS | 5 found |
| Dataset keeps open match exceptions | 0 | PASS | 18 found |
| Dataset keeps unpaid invoice value lines | 0 | PASS | 640 found |
| Dataset keeps PRs not yet converted | 0 | PASS | 260 found |

## Missingness
| Test | Failures | Result | Detail |
|---|---|---|---|
| Mandatory PO-line fields complete | 0 | PASS |  |
| Missing receipt date only where nothing received | 0 | PASS |  |
| Contract call-off lines carry a contract | 0 | PASS |  |
| Spot RFQ lines carry RFQ and award | 0 | PASS |  |

## Table manifest
| File | Rows | Columns |
|---|---|---|
| company_sites_departments.csv | 4 | 9 |
| product_bom.csv | 12 | 25 |
| materials_machines.csv | 94 | 16 |
| supplier_master.csv | 53 | 15 |
| contracts_price_agreements.csv | 100 | 18 |
| pr_headers.csv | 6,194 | 10 |
| pr_lines.csv | 10,260 | 13 |
| pr_approvals.csv | 6,600 | 7 |
| rfq_events.csv | 331 | 15 |
| supplier_bids.csv | 827 | 13 |
| bid_evaluations.csv | 827 | 10 |
| sourcing_awards.csv | 331 | 13 |
| po_headers.csv | 5,934 | 15 |
| po_lines.csv | 10,000 | 24 |
| po_approval_history.csv | 5,934 | 7 |
| shipments_asn.csv | 9,796 | 12 |
| grn_headers.csv | 8,200 | 6 |
| grn_lines.csv | 10,357 | 8 |
| quality_inspections.csv | 10,357 | 11 |
| ncr_cases.csv | 240 | 19 |
| supplier_communications.csv | 968 | 9 |
| invoice_headers.csv | 9,822 | 15 |
| invoice_lines.csv | 10,293 | 17 |
| three_way_match_exceptions.csv | 962 | 11 |
| credit_debit_notes.csv | 719 | 9 |
| payment_headers.csv | 3,362 | 5 |
| payment_allocations.csv | 9,741 | 4 |
| p2p_po_line_fact.csv | 10,000 | 98 |
