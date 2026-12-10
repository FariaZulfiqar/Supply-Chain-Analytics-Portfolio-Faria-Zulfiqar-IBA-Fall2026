> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Data dictionary
All transactions are SYNTHETIC (seed 42). Grain is stated for every table. Currency is PKR unless a column says otherwise; quantities are in the item's own unit of measure (`uom`). Dates are ISO yyyy-mm-dd; a blank date means the event had not happened by the cut-off 2026-11-30, which is deliberate.

## Tables
| Table | Grain | Rows | Columns |
|---|---|---|---|
| company_sites_departments.csv | One row per site-department | 4 | 9 |
| product_bom.csv | One row per BOM component of SBZ30 (v1.1) | 12 | 25 |
| materials_machines.csv | One row per purchasable item, spare, consumable, service or machine | 94 | 16 |
| supplier_master.csv | One row per supplier | 53 | 15 |
| contracts_price_agreements.csv | One row per supplier-item contract period | 100 | 18 |
| pr_headers.csv | One row per purchase requisition | 6,194 | 10 |
| pr_lines.csv | One row per requisition line | 10,260 | 13 |
| pr_approvals.csv | One row per approval step per requisition | 6,600 | 7 |
| rfq_events.csv | One row per RFQ or tender | 331 | 15 |
| supplier_bids.csv | One row per bid by a supplier to an RFQ | 827 | 13 |
| bid_evaluations.csv | One row per scored bid | 827 | 10 |
| sourcing_awards.csv | One row per RFQ award | 331 | 13 |
| po_headers.csv | One row per purchase order (one supplier, one issue date) | 5,934 | 15 |
| po_lines.csv | One row per PO line (10,000) | 10,000 | 24 |
| po_approval_history.csv | One row per PO approval step | 5,934 | 7 |
| shipments_asn.csv | One row per shipment of a PO line | 9,796 | 12 |
| grn_headers.csv | One row per goods-receipt note (supplier and date) | 8,200 | 6 |
| grn_lines.csv | One row per received quantity against a PO line (one PO line may have several) | 10,357 | 8 |
| quality_inspections.csv | One row per GRN line | 10,357 | 11 |
| ncr_cases.csv | One row per non-conformance report | 240 | 19 |
| supplier_communications.csv | One row per message about a late PO line or an NCR | 968 | 9 |
| invoice_headers.csv | One row per supplier invoice | 9,822 | 15 |
| invoice_lines.csv | One row per invoice line (links PO line and GRN line) | 10,293 | 17 |
| three_way_match_exceptions.csv | One row per mismatch found on an invoice line | 962 | 11 |
| credit_debit_notes.csv | One row per note issued to correct an exception | 719 | 9 |
| payment_headers.csv | One row per payment run to a supplier on a date | 3,362 | 5 |
| payment_allocations.csv | One row per payment-to-invoice allocation | 9,741 | 4 |
| p2p_po_line_fact.csv | One row per PO line; every event table aggregated to PO line BEFORE joining (no double counting) | 10,000 | 98 |
| fx_rates_monthly.csv | One row per month | 24 | 3 |

## company_sites_departments.csv
_Grain: One row per site-department._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| site_id | text/flag | 0 | Site ID | PLT-KOR |
| company | text/flag | 0 | Company name (REAL) | Abbott Laboratories (Pakistan) Limited |
| psx_ticker | text/flag | 0 | PSX ticker (REAL) | ABOT |
| site_name | text/flag | 0 | Plant name | Korangi plant |
| city | text/flag | 0 | City | Karachi |
| site_provenance | text/flag | 0 | Which parts are REAL or ASSUMED | REAL site; line and departments ASSUMED |
| department_id | text/flag | 0 | Department ID | DEP-SCP |
| department_name | text/flag | 0 | Department name | Supply chain planning |
| cost_centre | text/flag | 0 | Cost centre (ASSUMED) | CC-110 |

## product_bom.csv
_Grain: One row per BOM component of SBZ30 (v1.1)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| bom_id | text/flag | 0 | BOM ID | BOM-SBZ30-1.1 |
| version | number | 0 | BOM version | 1.1 |
| effective_from | date | 0 | BOM start date | 2024-12-01 |
| parent_sku | text/flag | 0 | Parent SKU | SBZ30 |
| component_id | text/flag | 0 | Component ID | SBZ-TAB-FC |
| component_name | text/flag | 0 | Component name | Film-coated tablet |
| level | integer | 0 | BOM level | 1 |
| component_type | text/flag | 0 | Ingredient, packaging or consumable | Subassembly |
| quantity_per_parent | number | 0 | Quantity per finished pack | 30.0 |
| parent_output_uom | text/flag | 0 | Pack | pack |
| component_uom | text/flag | 0 | Component UoM | tablet |
| conversion_factor | number | 0 | Unit conversion factor | 1.0 |
| gross_usage | number | 0 | Usage before scrap per pack | 30.0 |
| scrap_yield_percent | number | 0 | Scrap or yield loss % | 0.0 |
| net_requirement | number | 0 | Gross / (1 - scrap) per pack | 30.0 |
| sourcing_type | text/flag | 0 | Buy or Make | Make |
| lead_time_days | number | 2 | Planning lead time | 10.0 |
| unit_cost_PKR | number | 2 | Unit cost PKR (ASSUMED) | 14.0 |
| MOQ | number | 2 | Minimum order quantity | 20000.0 |
| criticality | text/flag | 0 | High, Medium or Low (stop-production impact) | High |
| provenance_tag | text/flag | 0 | REAL, DERIVED, ASSUMED | DERIVED |
| source_or_assumption | text/flag | 3 | Basis | 30 tablets per pack (REAL) |
| low_base_high_range | text/flag | 10 | Range for sensitivity | 0.5-1.5% scrap -> 1-2.5% |
| primary_supplier_id | text/flag | 2 | Primary supplier | S07 |
| alternate_supplier_id | text/flag | 2 | Approved alternate | S16 |

## materials_machines.csv
_Grain: One row per purchasable item, spare, consumable, service or machine._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | M01 |
| item_name | text/flag | 0 | Item name | B-vitamin blend (B1,B2,B6,B12,niacinamid |
| record_type | text/flag | 0 | MATERIAL, SPARE, CONSUMABLE, SERVICE or MACHINE | MATERIAL |
| category | text/flag | 0 | Spend category | Imported API/premix |
| uom | text/flag | 11 | Unit of measure | kg |
| std_price_PKR | number | 11 | Standard (budget) price PKR; basis for price variance | 6000.0 |
| equipment_id | text/flag | 39 | Machine served (if any) | EQ03 |
| criticality | text/flag | 0 | High, Medium or Low (stop-production impact) | High |
| promised_lead_time_days | number | 11 | Promised lead time (days) | 45.0 |
| lot_multiple | number | 11 | Order multiple | 25.0 |
| moq | number | 11 | Minimum order quantity | 25.0 |
| in_product_bom | text/flag | 0 | True if physical input of Surbex-Z BOM | True |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| preferred_supplier_id | text/flag | 11 | Primary supplier | S01 |
| alternate_supplier_id | text/flag | 11 | Approved alternate | S10 |
| provenance | text/flag | 0 | REAL, DERIVED, ASSUMED or SYNTHETIC tag | Quantities from approved BOM; price ASSU |

## supplier_master.csv
_Grain: One row per supplier._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| supplier_id | text/flag | 0 | Supplier ID | S01 |
| supplier_name | text/flag | 0 | Supplier name (synthetic) | Vitamin Blend Supplier A (synthetic) |
| category | text/flag | 0 | Spend category | Imported API/premix |
| country | text/flag | 0 | Supplier country | China |
| local_import | text/flag | 0 | Local or Import | Import |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | USD |
| payment_terms_days | integer | 0 | Payment terms (days from invoice) | 60 |
| incoterm | text/flag | 0 | Delivery term | CIF Karachi |
| qualification_status | text/flag | 0 | Supplier qualification | Approved |
| approval_year | integer | 0 | Year approved | 2022 |
| risk_rating | text/flag | 0 | Supplier risk rating | High |
| financial_health_score | integer | 0 | Score 0-100 (synthetic) | 77 |
| items_as_primary | integer | 0 | Items where primary | 1 |
| drap_or_gmp_audit_status | text/flag | 0 | Audit status (synthetic) | Audited (synthetic) |
| provenance | text/flag | 0 | REAL, DERIVED, ASSUMED or SYNTHETIC tag | SYNTHETIC (seed 42) |

## contracts_price_agreements.csv
_Grain: One row per supplier-item contract period._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| contract_id | text/flag | 0 | Contract ID | CTR-0001 |
| supplier_id | text/flag | 0 | Supplier ID | S01 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | M01 |
| award_id | text/flag | 0 | Award ID | AWD-00001 |
| valid_from | date | 0 | Contract start | 2024-12-01 |
| valid_to | date | 0 | Contract end | 2025-11-30 |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | USD |
| contract_unit_price | number | 0 | Contract price in currency | 20.6301 |
| fx_rate_at_signing | number | 0 | PKR per unit of currency at signing | 278.0 |
| contract_unit_price_PKR | number | 0 | Contract price in PKR at signing | 5735.17 |
| volume_discount_threshold_qty | number | 0 | Order quantity that earns the discount | 50.0 |
| volume_discount_pct | number | 0 | Agreed volume discount % | 1.5 |
| payment_terms_days | integer | 0 | Payment terms (days from invoice) | 60 |
| promised_lead_time_days | integer | 0 | Promised lead time (days) | 45 |
| incoterm | text/flag | 0 | Delivery term | CIF Karachi |
| annual_quantity_estimate | integer | 0 | Estimated annual quantity | 3438 |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| status | text/flag | 0 | Status | Expired |

## pr_headers.csv
_Grain: One row per purchase requisition._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| pr_id | text/flag | 0 | PR ID | PR-000001 |
| site_id | text/flag | 0 | Site ID | PLT-KOR |
| department_id | text/flag | 0 | Department ID | DEP-ENG |
| pr_date | date | 0 | PR raised | 2024-11-22 |
| priority | text/flag | 0 | Normal or Urgent | Normal |
| requester_role | text/flag | 0 | Requester | Maintenance engineer |
| requirement_source | text/flag | 0 | What triggered the PR (MRP, breakdown, plan) | Maintenance plan |
| pr_estimated_value_PKR | number | 0 | Estimated PR value at standard prices | 4800.0 |
| status | text/flag | 0 | Status | Converted to PO |
| final_approval_date | date | 107 | Date last approval given | 2024-11-23 |

## pr_lines.csv
_Grain: One row per requisition line._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| pr_line_id | text/flag | 0 | PR line ID | PRL-000001 |
| pr_id | text/flag | 0 | PR ID | PR-000001 |
| line_no | integer | 0 | Line number | 1 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | SP20 |
| component_id | text/flag | 0 | Component ID | SP20 |
| bom_id | text/flag | 0 | BOM ID | BOM-SBZ30-1.1 |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| equipment_id | text/flag | 5,619 | Machine served (if any) | EQ07 |
| pr_quantity | number | 0 | Requested quantity | 3.0 |
| uom | text/flag | 0 | Unit of measure | set |
| required_by_date | date | 0 | Date material is needed | 2024-12-13 |
| estimated_unit_price_PKR | number | 0 | Standard price used for the estimate | 1600.0 |
| line_status | text/flag | 0 | Open, Partially received, Received - QA pending, Closed, Short closed or Cancelled | Converted |

## pr_approvals.csv
_Grain: One row per approval step per requisition._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| pr_approval_id | text/flag | 0 | PR approval ID | PRA-000001 |
| pr_id | text/flag | 0 | PR ID | PR-000001 |
| approval_level | integer | 0 | Approval step | 1 |
| approver_role | text/flag | 0 | Approver role | Department Head |
| action | text/flag | 0 | Approved, Rejected or Pending | Approved |
| action_date | date | 107 | Date of action | 2024-11-23 |
| days_in_step | number | 107 | Days waiting at this step | 1.0 |

## rfq_events.csv
_Grain: One row per RFQ or tender._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| rfq_id | text/flag | 0 | RFQ ID | RFQ-00001 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | M01 |
| category | text/flag | 0 | Spend category | Imported API/premix |
| issue_date | date | 0 | RFQ issue date | 2024-10-06 |
| close_date | date | 0 | RFQ close date | 2024-11-02 |
| sourcing_method | text/flag | 0 | CONTRACT_CALLOFF, SPOT_RFQ, OFF_CONTRACT, DIRECT_AWARD or APPROVED_ALTERNATE | Contract tender |
| purpose | text/flag | 0 | Spot buy or annual contract | Annual contract |
| suppliers_invited | integer | 0 | Suppliers invited | 3 |
| bids_received | integer | 0 | Bids received | 2 |
| rfq_quantity | integer | 0 | Quantity quoted | 3438 |
| uom | text/flag | 0 | Unit of measure | kg |
| bom_id | text/flag | 0 | BOM ID | BOM-SBZ30-1.1 |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| status | text/flag | 0 | Status | Awarded |
| award_id | text/flag | 0 | Award ID | AWD-00001 |

## supplier_bids.csv
_Grain: One row per bid by a supplier to an RFQ._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| bid_id | text/flag | 0 | Bid ID | BID-000001 |
| rfq_id | text/flag | 0 | RFQ ID | RFQ-00001 |
| supplier_id | text/flag | 0 | Supplier ID | S01 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | M01 |
| bid_date | date | 0 | Bid date | 2024-11-02 |
| bid_currency | text/flag | 0 | Bid currency | USD |
| bid_unit_price | number | 0 | Price in bid currency | 20.6301 |
| fx_rate_at_bid | number | 0 | FX at bid | 278.0 |
| bid_unit_price_PKR | number | 0 | Bid price PKR | 5735.17 |
| offered_lead_time_days | integer | 0 | Offered lead time | 42 |
| offered_payment_terms_days | integer | 0 | Offered terms | 60 |
| validity_days | integer | 0 | Bid validity | 60 |
| technically_compliant | text/flag | 0 | Passes technical screen | True |

## bid_evaluations.csv
_Grain: One row per scored bid._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| evaluation_id | text/flag | 0 | Bid evaluation ID | EVL-000001 |
| rfq_id | text/flag | 0 | RFQ ID | RFQ-00001 |
| bid_id | text/flag | 0 | Bid ID | BID-000002 |
| supplier_id | text/flag | 0 | Supplier ID | S10 |
| technical_score | number | 0 | Technical score 0-100 (compliance, quality history, lead time) | 88.0 |
| commercial_score | number | 0 | 100 x lowest compliant price / this bid price | 95.1 |
| total_score | number | 0 | 0.6 technical + 0.4 commercial | 90.84 |
| rank | integer | 0 | Rank among bids (compliant first) | 1 |
| evaluation_date | date | 0 | Date evaluated | 2024-11-07 |
| evaluator_role | text/flag | 0 | Buyer or sourcing committee | Sourcing committee |

## sourcing_awards.csv
_Grain: One row per RFQ award._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| award_id | text/flag | 0 | Award ID | AWD-00001 |
| rfq_id | text/flag | 0 | RFQ ID | RFQ-00001 |
| bid_id | text/flag | 0 | Bid ID | BID-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S01 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | M01 |
| award_date | date | 0 | Award date | 2024-11-08 |
| awarded_unit_price_PKR | number | 0 | Winning price | 5735.17 |
| baseline_unit_price_PKR | number | 0 | Standard price | 6000.0 |
| awarded_quantity | integer | 0 | Quantity awarded | 3438 |
| negotiated_saving_PKR | number | 0 | (Standard - net price) x ordered quantity | 910486.0 |
| lowest_compliant_bid | text/flag | 0 | True if winner was cheapest compliant | True |
| top_scored | text/flag | 0 | True if winner ranked first | False |
| justification | text/flag | 0 | Reason for award | Validated incumbent retained: source cha |

## po_headers.csv
_Grain: One row per purchase order (one supplier, one issue date)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| po_id | text/flag | 0 | PO ID | PO-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S19 |
| site_id | text/flag | 0 | Site ID | PLT-KOR |
| department_id | text/flag | 0 | Department ID | DEP-ENG |
| po_create_date | date | 0 | PO drafted | 2024-11-28 |
| po_approval_date | date | 0 | PO approved | 2024-11-30 |
| po_issue_date | date | 0 | PO sent | 2024-12-01 |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | EUR |
| fx_rate | number | 0 | PKR per currency unit at PO date | 297.0 |
| payment_terms_days | integer | 0 | Payment terms (days from invoice) | 30 |
| incoterm | text/flag | 0 | Delivery term | CIF Karachi |
| buyer_role | text/flag | 0 | Buyer | Buyer A |
| priority | text/flag | 0 | Normal or Urgent | Normal |
| po_status | text/flag | 0 | Open, Partially open or Closed | Closed |
| po_value_PKR | number | 0 | PO header value | 5027.64 |

## po_lines.csv
_Grain: One row per PO line (10,000)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| po_line_id | text/flag | 0 | PO line ID | POL-000001 |
| po_id | text/flag | 0 | PO ID | PO-000001 |
| line_no | integer | 0 | Line number | 1 |
| pr_line_id | text/flag | 0 | PR line ID | PRL-000001 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | SP20 |
| bom_id | text/flag | 0 | BOM ID | BOM-SBZ30-1.1 |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| ordered_quantity | number | 0 | PO quantity | 3.0 |
| uom | text/flag | 0 | Unit of measure | set |
| unit_price_currency | number | 0 | Price in order currency | 5.6427 |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | EUR |
| fx_rate | number | 0 | PKR per currency unit at PO date | 297.0 |
| unit_price_PKR | number | 0 | PO price in PKR | 1675.88 |
| standard_price_PKR | number | 0 | Standard price PKR | 1600.0 |
| contract_price_PKR | number | 3,714 | Contract price PKR at PO date (blank if none) | 1696.91 |
| agreed_discount_pct | number | 0 | Agreed quantity discount % | 0.0 |
| line_value_PKR | number | 0 | Ordered value after agreed discount | 5027.64 |
| sourcing_method | text/flag | 0 | CONTRACT_CALLOFF, SPOT_RFQ, OFF_CONTRACT, DIRECT_AWARD or APPROVED_ALTERNATE | SPOT_RFQ |
| contract_id | text/flag | 4,562 | Contract ID | CTR-0051 |
| rfq_id | text/flag | 6,789 | RFQ ID | RFQ-00103 |
| award_id | text/flag | 6,789 | Award ID | AWD-00103 |
| contract_available | text/flag | 0 | True if a valid contract existed on PO date | False |
| promised_date | date | 0 | Promised delivery date | 2024-12-11 |
| line_status | text/flag | 0 | Open, Partially received, Received - QA pending, Closed, Short closed or Cancelled | Closed |

## po_approval_history.csv
_Grain: One row per PO approval step._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| po_approval_id | text/flag | 0 | PO approval ID | POA-000001 |
| po_id | text/flag | 0 | PO ID | PO-000001 |
| approval_level | integer | 0 | Approval step | 1 |
| approver_role | text/flag | 0 | Approver role | Procurement Manager |
| action | text/flag | 0 | Approved, Rejected or Pending | Approved |
| action_date | date | 0 | Date of action | 2024-11-30 |
| approved_value_PKR | number | 0 | Value approved | 5027.64 |

## shipments_asn.csv
_Grain: One row per shipment of a PO line._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| asn_id | text/flag | 0 | Shipment notice ID | ASN-000001 |
| po_id | text/flag | 0 | PO ID | PO-000001 |
| po_line_id | text/flag | 0 | PO line ID | POL-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S19 |
| ship_date | date | 0 | Dispatch date | 2024-12-05 |
| expected_arrival_date | date | 0 | Expected arrival | 2024-12-12 |
| shipped_quantity | number | 0 | Quantity shipped | 3.0 |
| uom | text/flag | 0 | Unit of measure | set |
| transport_mode | text/flag | 0 | Air, Sea, Road or Service | Air |
| port_of_entry | text/flag | 7,092 | Port or airport | Karachi airport |
| customs_clearance_days | integer | 0 | Days to clear customs | 7 |
| shipment_status | text/flag | 0 | Delivered or In transit | Delivered |

## grn_headers.csv
_Grain: One row per goods-receipt note (supplier and date)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| grn_id | text/flag | 0 | GRN ID | GRN-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S35 |
| site_id | text/flag | 0 | Site ID | PLT-KOR |
| grn_date | date | 0 | Goods receipt date | 2024-12-04 |
| received_by_role | text/flag | 0 | Receiver role | Stores officer |
| delivery_note_no | text/flag | 0 | Supplier delivery note | DN-000001 |

## grn_lines.csv
_Grain: One row per received quantity against a PO line (one PO line may have several)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| grn_line_id | text/flag | 0 | GRN line ID | GRL-000001 |
| grn_id | text/flag | 0 | GRN ID | GRN-000001 |
| po_id | text/flag | 0 | PO ID | PO-000005 |
| po_line_id | text/flag | 0 | PO line ID | POL-000007 |
| asn_id | text/flag | 603 | Shipment notice ID | ASN-000007 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | CN05 |
| received_quantity | number | 0 | Quantity received (item UoM) | 11.0 |
| uom | text/flag | 0 | Unit of measure | litre |

## quality_inspections.csv
_Grain: One row per GRN line._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| inspection_id | text/flag | 0 | Inspection ID | QI-000001 |
| grn_line_id | text/flag | 0 | GRN line ID | GRL-000001 |
| po_line_id | text/flag | 0 | PO line ID | POL-000007 |
| inspection_type | text/flag | 0 | Incoming QA or service acceptance | Incoming QA |
| inspection_date | date | 21 | Inspection date | 2024-12-04 |
| inspected_quantity | number | 0 | Quantity inspected | 11.0 |
| accepted_quantity | number | 0 | Accepted by QA | 11.0 |
| rejected_quantity | number | 0 | Quantity rejected | 0.0 |
| pending_quantity | number | 0 | Awaiting QA release | 0.0 |
| result | text/flag | 0 | Accepted, Partially rejected, Rejected or Pending | Accepted |
| defect_code | text/flag | 10,117 | Defect code | SPEC |

## ncr_cases.csv
_Grain: One row per non-conformance report._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| ncr_id | text/flag | 0 | NCR ID | NCR-00001 |
| inspection_id | text/flag | 0 | Inspection ID | QI-000016 |
| po_line_id | text/flag | 0 | PO line ID | POL-000081 |
| supplier_id | text/flag | 0 | Supplier ID | S37 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | CN15 |
| ncr_date | date | 0 | NCR raised | 2024-12-08 |
| severity | text/flag | 0 | Critical, Major or Minor | Minor |
| defect_code | text/flag | 0 | Defect code | SPEC |
| defect_narrative | text/flag | 0 | Defect description (synthetic text) | Grade supplied differs from specificatio |
| rejected_quantity | number | 0 | Quantity rejected | 1.0 |
| supplier_informed_date | date | 1 | Date supplier notified | 2024-12-08 |
| acknowledgement_date | date | 1 | Supplier acknowledgement | 2024-12-11 |
| response_date | date | 2 | Supplier response | 2024-12-17 |
| response_narrative | text/flag | 2 | Supplier root-cause statement (synthetic) | Substitute grade shipped without approva |
| corrective_action | text/flag | 2 | Corrective action (synthetic) | No substitution without written approval |
| corrective_action_due_date | date | 2 | Corrective action due | 2025-01-07 |
| resolution_date | date | 5 | Closure date; blank = still open at cut-off | 2024-12-25 |
| disposition | text/flag | 0 | Return, rework or other | Return to supplier |
| status | text/flag | 0 | Status | Closed |

## supplier_communications.csv
_Grain: One row per message about a late PO line or an NCR._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| communication_id | text/flag | 0 | Message ID | COM-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S37 |
| po_line_id | text/flag | 0 | PO line ID | POL-000081 |
| ncr_id | text/flag | 252 | NCR ID | NCR-00001 |
| comm_date | date | 0 | Message date | 2024-12-08 |
| direction | text/flag | 0 | Inbound or Outbound | Outbound |
| channel | text/flag | 0 | Email, phone or portal | Email |
| subject | text/flag | 0 | Subject | NCR notification |
| message_summary | text/flag | 0 | Message text (synthetic) | Grade supplied differs from specificatio |

## invoice_headers.csv
_Grain: One row per supplier invoice._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| invoice_id | text/flag | 0 | Invoice ID | INV-000001 |
| supplier_invoice_no | text/flag | 0 | Supplier's invoice number | S31-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S31 |
| po_id | text/flag | 0 | PO ID | PO-000003 |
| invoice_date | date | 0 | Invoice date | 2024-12-07 |
| received_date | date | 0 | Date invoice received | 2024-12-08 |
| payment_terms_days | integer | 0 | Payment terms (days from invoice) | 30 |
| due_date | date | 0 | Due date = invoice date + terms | 2025-01-06 |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | PKR |
| net_amount_PKR | number | 0 | Invoice net PKR | 9871.79 |
| tax_amount_PKR | number | 0 | Sales tax PKR | 1776.92 |
| gross_amount_PKR | number | 0 | Invoice gross PKR | 11648.71 |
| match_status | text/flag | 0 | Matched or Exception | Matched |
| credit_debit_note_PKR | number | 0 | Notes applied PKR | 0.0 |
| net_payable_PKR | number | 0 | Gross less notes | 11648.71 |

## invoice_lines.csv
_Grain: One row per invoice line (links PO line and GRN line)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| invoice_line_id | text/flag | 0 | Invoice line ID | INL-000001 |
| invoice_id | text/flag | 0 | Invoice ID | INV-000001 |
| po_line_id | text/flag | 0 | PO line ID | POL-000004 |
| grn_line_id | text/flag | 0 | GRN line ID | GRL-000007 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | CN01 |
| billed_quantity | number | 0 | Quantity billed | 9.0 |
| accepted_quantity_at_match | number | 0 | Quantity accepted by QA at matching | 9.0 |
| invoice_unit_price_PKR | number | 0 | Price on invoice | 1124.99 |
| po_unit_price_PKR | number | 0 | Price on PO | 1124.99 |
| agreed_discount_pct | number | 0 | Agreed quantity discount % | 2.5 |
| realised_discount_pct | number | 0 | Discount actually given on invoice % | 2.5 |
| agreed_discount_PKR | number | 0 | Agreed discount PKR | 253.12 |
| realised_discount_PKR | number | 0 | Discount received PKR | 253.12 |
| line_net_PKR | number | 0 | Line net PKR | 9871.79 |
| tax_rate | number | 0 | Tax rate (18% goods ASSUMED-from-REAL; 15% services ASSUMED) | 0.18 |
| tax_amount_PKR | number | 0 | Sales tax PKR | 1776.92 |
| line_gross_PKR | number | 0 | Line gross PKR | 11648.71 |

## three_way_match_exceptions.csv
_Grain: One row per mismatch found on an invoice line._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| exception_id | text/flag | 0 | Exception ID | EXC-00001 |
| invoice_id | text/flag | 0 | Invoice ID | INV-000011 |
| invoice_line_id | text/flag | 0 | Invoice line ID | INL-000011 |
| po_line_id | text/flag | 0 | PO line ID | POL-000081 |
| supplier_id | text/flag | 0 | Supplier ID | S37 |
| exception_type | text/flag | 0 | QUANTITY, PRICE, DISCOUNT or TAX | QUANTITY - billed above accepted |
| amount_PKR_incl_tax | number | 0 | Amount in PKR including tax | 542.35 |
| raised_date | date | 0 | Exception raised | 2024-12-14 |
| resolved_date | date | 18 | Exception resolved | 2024-12-27 |
| resolution | text/flag | 18 | Credit/debit note, or accepted and paid (leakage) | Credit/debit note |
| status | text/flag | 0 | Status | Resolved |

## credit_debit_notes.csv
_Grain: One row per note issued to correct an exception._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| note_id | text/flag | 0 | Note ID | NOTE-00001 |
| note_type | text/flag | 0 | Credit or debit note | Debit note |
| invoice_id | text/flag | 0 | Invoice ID | INV-000011 |
| invoice_line_id | text/flag | 0 | Invoice line ID | INL-000011 |
| exception_id | text/flag | 0 | Exception ID | EXC-00001 |
| supplier_id | text/flag | 0 | Supplier ID | S37 |
| note_date | date | 0 | Note date | 2024-12-27 |
| amount_PKR_incl_tax | number | 0 | Amount in PKR including tax | 542.35 |
| reason | text/flag | 0 | Reason (exception type) | QUANTITY - billed above accepted |

## payment_headers.csv
_Grain: One row per payment run to a supplier on a date._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| payment_id | text/flag | 0 | Payment ID | PAY-000001 |
| supplier_id | text/flag | 0 | Supplier ID | S24 |
| payment_date | date | 0 | Payment date | 2025-01-02 |
| payment_method | text/flag | 0 | Bank transfer or LC | Bank transfer |
| payment_amount_PKR | number | 0 | Payment total | 12951.09 |

## payment_allocations.csv
_Grain: One row per payment-to-invoice allocation._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| allocation_id | text/flag | 0 | Allocation ID | ALC-000001 |
| payment_id | text/flag | 0 | Payment ID | PAY-000001 |
| invoice_id | text/flag | 0 | Invoice ID | INV-000028 |
| allocated_amount_PKR | number | 0 | Part of a payment applied to an invoice | 12951.09 |

## p2p_po_line_fact.csv
_Grain: One row per PO line; every event table aggregated to PO line BEFORE joining (no double counting)._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| po_line_id | text/flag | 0 | PO line ID | POL-000001 |
| po_id | text/flag | 0 | PO ID | PO-000001 |
| line_no | integer | 0 | Line number | 1 |
| pr_line_id | text/flag | 0 | PR line ID | PRL-000001 |
| item_id | text/flag | 0 | Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect) | SP20 |
| bom_id | text/flag | 0 | BOM ID | BOM-SBZ30-1.1 |
| bom_version | number | 0 | BOM version (1.1) | 1.1 |
| ordered_quantity | number | 0 | PO quantity | 3.0 |
| uom | text/flag | 0 | Unit of measure | set |
| unit_price_currency | number | 0 | Price in order currency | 5.6427 |
| currency | text/flag | 0 | Pricing currency (PKR, USD, EUR) | EUR |
| fx_rate | number | 0 | PKR per currency unit at PO date | 297.0 |
| unit_price_PKR | number | 0 | PO price in PKR | 1675.88 |
| standard_price_PKR | number | 0 | Standard price PKR | 1600.0 |
| contract_price_PKR | number | 3,714 | Contract price PKR at PO date (blank if none) | 1696.91 |
| agreed_discount_pct | number | 0 | Agreed quantity discount % | 0.0 |
| line_value_PKR | number | 0 | Ordered value after agreed discount | 5027.64 |
| sourcing_method | text/flag | 0 | CONTRACT_CALLOFF, SPOT_RFQ, OFF_CONTRACT, DIRECT_AWARD or APPROVED_ALTERNATE | SPOT_RFQ |
| contract_id | text/flag | 4,562 | Contract ID | CTR-0051 |
| rfq_id | text/flag | 6,789 | RFQ ID | RFQ-00103 |
| award_id | text/flag | 6,789 | Award ID | AWD-00103 |
| contract_available | text/flag | 0 | True if a valid contract existed on PO date | False |
| promised_date | date | 0 | Promised delivery date | 2024-12-11 |
| line_status | text/flag | 0 | Open, Partially received, Received - QA pending, Closed, Short closed or Cancelled | Closed |
| supplier_id | text/flag | 0 | Supplier ID | S19 |
| department_id | text/flag | 0 | Department ID | DEP-ENG |
| po_create_date | date | 0 | PO drafted | 2024-11-28 |
| po_approval_date | date | 0 | PO approved | 2024-11-30 |
| po_issue_date | date | 0 | PO sent | 2024-12-01 |
| priority | text/flag | 0 | Normal or Urgent | Normal |
| payment_terms_days | integer | 0 | Payment terms (days from invoice) | 30 |
| pr_id | text/flag | 0 | PR ID | PR-000001 |
| required_by_date | date | 0 | Date material is needed | 2024-12-13 |
| equipment_id | text/flag | 5,468 | Machine served (if any) | EQ07 |
| pr_date | date | 0 | PR raised | 2024-11-22 |
| pr_approval_date | date | 0 | PR final approval | 2024-11-23 |
| requirement_source | text/flag | 0 | What triggered the PR (MRP, breakdown, plan) | Maintenance plan |
| supplier_name | text/flag | 0 | Supplier name (synthetic) | Pharma Machinery OEM 1 (synthetic) |
| local_import | text/flag | 0 | Local or Import | Import |
| country | text/flag | 0 | Supplier country | Germany |
| risk_rating | text/flag | 0 | Supplier risk rating | Medium |
| item_name | text/flag | 0 | Item name | Cartoner suction cups |
| record_type | text/flag | 0 | MATERIAL, SPARE, CONSUMABLE, SERVICE or MACHINE | SPARE |
| category | text/flag | 0 | Spend category | MRO spares |
| criticality | text/flag | 0 | High, Medium or Low (stop-production impact) | Medium |
| in_product_bom | text/flag | 0 | True if physical input of Surbex-Z BOM | False |
| bids_received | number | 6,789 | Bids received | 2.0 |
| rfq_issue_date | date | 6,789 | RFQ issued | 2024-11-16 |
| received_quantity | number | 0 | Quantity received (item UoM) | 3.0 |
| receipt_count | number | 0 | Number of receipts | 1.0 |
| first_grn_date | date | 198 | First receipt | 2024-12-12 |
| last_grn_date | date | 198 | Last receipt | 2024-12-12 |
| received_by_promise_quantity | number | 0 | Quantity received on or before promised date | 0.0 |
| accepted_quantity | number | 0 | Accepted by QA | 3.0 |
| rejected_quantity | number | 0 | Quantity rejected | 0.0 |
| pending_quantity | number | 0 | Awaiting QA release | 0.0 |
| ncr_count | number | 0 | NCRs | 0.0 |
| billed_quantity | number | 0 | Quantity billed | 3.0 |
| invoiced_net_PKR | number | 0 | Invoiced net PKR (sum of lines) | 5027.64 |
| invoiced_tax_PKR | number | 0 | Tax invoiced | 904.98 |
| invoiced_gross_PKR | number | 0 | Invoiced gross | 5932.62 |
| credit_debit_note_PKR | number | 0 | Notes applied PKR | 0.0 |
| net_payable_PKR | number | 0 | Gross less notes | 5932.62 |
| paid_PKR | number | 0 | Paid against this line | 5932.62 |
| open_payable_PKR | number | 0 | Net payable not yet paid | 0.0 |
| overdue_PKR | number | 0 | Open payable past due date at cut-off | 0.0 |
| agreed_discount_PKR | number | 0 | Agreed discount PKR | 0.0 |
| discount_missed_PKR | number | 0 | Agreed discount not received | 0.0 |
| first_invoice_date | date | 261 | First invoice | 2024-12-13 |
| first_due_date | date | 261 | First due date | 2025-01-12 |
| last_payment_date | date | 938 | Last payment | 2025-01-23 |
| exception_count | number | 0 | Match exceptions | 0.0 |
| exception_value_PKR | number | 0 | Exception value | 0.0 |
| invoice_leakage_PKR | number | 0 | Exceptions accepted and paid (not recovered) | 0.0 |
| open_exception_PKR | number | 0 | Exceptions still open | 0.0 |
| po_month | text/flag | 0 | PO issue month | 2024-12 |
| pr_approval_days | integer | 0 | PR date to final approval | 1 |
| pr_to_po_days | integer | 0 | PR date to PO issue | 9 |
| po_approval_days | integer | 0 | PO creation to approval | 2 |
| po_to_receipt_days | number | 198 | PO issue to last receipt | 11.0 |
| promised_lead_days | integer | 0 | PO issue to promised date | 10 |
| lead_time_variance_days | number | 198 | Last receipt minus promised date (+ = late) | 1.0 |
| ordered_value_PKR | number | 0 | Committed value, excluding cancelled lines | 5027.64 |
| open_quantity | number | 0 | Ordered minus received on open lines | 0.0 |
| open_commitment_PKR | number | 0 | Value of open quantity | 0.0 |
| accepted_value_PKR | number | 0 | Accepted quantity x net price | 5027.64 |
| days_overdue_open | integer | 0 | Days past promise on open lines | 0 |
| otif_eligible | integer | 0 | 1 if not cancelled and promised date has passed (OTIF denominator) | 1 |
| on_time | integer | 0 | 1 if last receipt on/before promise | 0 |
| in_full | integer | 0 | 1 if >=98% received | 1 |
| otif | integer | 0 | 1 if >=98% of quantity arrived by promised date | 0 |
| ppv_PKR | number | 0 | (PO price - standard) x ordered quantity; negative = below standard | 227.64 |
| ppv_fx_PKR | number | 0 | Part of variance from FX move since contract signing | 0.0 |
| negotiated_saving_PKR | number | 0 | (Standard - net price) x ordered quantity | -227.64 |
| realised_saving_PKR | number | 0 | (Standard - effective paid price) x billed accepted quantity, where no exception is open | -227.64 |
| negotiated_on_billed_PKR | number | 0 | Negotiated saving on the same lines used for realised | -227.64 |
| offcontract_premium_PKR | number | 0 | Excess of off-contract net price over contract price | 0.0 |
| total_leakage_PKR | number | 0 | invoice_leakage + off-contract premium | 0.0 |

## fx_rates_monthly.csv
_Grain: One row per month._

| Field | Type | Missing | Meaning | Example |
|---|---|---|---|---|
| month | text/flag | 0 | Month | 2024-12 |
| usd_pkr | number | 0 | USD/PKR (path ASSUMED; Nov-2026 level REAL) | 278.5 |
| eur_pkr | number | 0 | EUR/PKR (ASSUMED) | 297.0 |

