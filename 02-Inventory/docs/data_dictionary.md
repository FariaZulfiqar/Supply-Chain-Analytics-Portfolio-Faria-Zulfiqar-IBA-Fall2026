# Data dictionary

Illustrative model built from public information and synthetic data. Not company internal data.

All operational records are SYNTHETIC (seed 42). Grain stated per file. Provenance tags: REAL / DERIVED / ASSUMED / SYNTHETIC.


## backtest_improved_inventory_daily.csv  (16,440 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| opening_stock | Stock at day start |
| receipts | Supplier/plant receipts (+70% of returns for FG) |
| issues | Shipments (FG) or production issues (materials) |
| adjustments | Cycle-count, damage, expiry, obsolescence (signed) |
| closing_stock | opening + receipts - issues + adjustments |
| inventory_position | closing + on_order - backorders |
| allocated_stock | min(on hand, backorders) |
| on_order | Open order quantity not yet received |
| backorders | FG backorders; materials: unissued released requirement |
| aged_gt_90d | Quantity in FIFO lots older than 90 days |
| closing_value_PKR | closing_stock x unit value |
| policy | Baseline or Improved |

## backtest_improved_orders.csv  (756 rows)

| column | description |
|---|---|
| order_id | PO-/EM-(emergency)/ST- (stock transfer) id |
| order_type | PO, EMERG or STO |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| bom_version | Approved BOM version (1.0) |
| supplier_id | see name; computed in code/s02_generate.py |
| pr_date | Purchase requisition / order date |
| approval_date | Approval = PO date |
| ordered_qty | Quantity ordered |
| uom | Unit of measure: pack, kg, each |
| expected_date | Promised receipt date |
| first_receipt_date | First (possibly partial) receipt |
| first_receipt_qty | see name; computed in code/s02_generate.py |
| actual_receipt_date | Final receipt date; blank = open |
| received_qty | see name; computed in code/s02_generate.py |
| lead_time_days_actual | Calendar days: PO date (STO: order date) to final receipt |
| promised_lead_time_days | see name; computed in code/s02_generate.py |
| partial_delivery | 1 if delivered in parts |
| status | Received / Partially received / Open |
| unit_cost_PKR | see name; computed in code/s02_generate.py |
| order_cost_PKR | see name; computed in code/s02_generate.py |
| expedite_premium | see name; computed in code/s02_generate.py |
| policy | Baseline or Improved |

## breakeven.csv  (2 rows)

| column | description |
|---|---|
| driver | see name; computed in code/s02_generate.py |
| breakeven | see name; computed in code/s02_generate.py |
| base | see name; computed in code/s02_generate.py |
| reading | see name; computed in code/s02_generate.py |

## costs_and_policy.csv  (15 rows)

| column | description |
|---|---|
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| node | see name; computed in code/s02_generate.py |
| description | see name; computed in code/s02_generate.py |
| uom | Unit of measure: pack, kg, each |
| unit_value_PKR | see name; computed in code/s02_generate.py |
| order_cost_PKR | see name; computed in code/s02_generate.py |
| annual_holding_rate | see name; computed in code/s02_generate.py |
| holding_cost_per_unit_year_PKR | see name; computed in code/s02_generate.py |
| storage_cost_per_unit_year_PKR | see name; computed in code/s02_generate.py |
| shortage_cost_per_unit_PKR | see name; computed in code/s02_generate.py |
| MOQ | see name; computed in code/s02_generate.py |
| lot_size | see name; computed in code/s02_generate.py |
| current_ROP | Planner rule-of-thumb reorder point (baseline) |
| current_order_qty | see name; computed in code/s02_generate.py |
| current_review_policy | see name; computed in code/s02_generate.py |
| criticality | see name; computed in code/s02_generate.py |
| shelf_life_days | see name; computed in code/s02_generate.py |
| recommended_ROP | Calibrated ROP (training window) |
| recommended_Q | EOQ within MOQ, lot, shelf-life, campaign cap |
| service_target | see name; computed in code/s02_generate.py |
| provenance | see name; computed in code/s02_generate.py |

## demand_daily.csv  (16,440 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| bom_version | Approved BOM version (1.0) |
| uom | Unit of measure: pack, kg, each |
| gross_demand | Unconstrained demand: FG = customer/distributor demand; materials = requirement released with approved production orders (BOM x net requirement) |
| fulfilled_demand | FG: shipped first time; materials: issued to production |
| lost_sales | FG unmet demand not backordered + cancelled backorders |
| returns | Units returned (70% restocked) |
| promotion_uplift | Promotion multiplier (1 = none) |
| seasonality_index | Seasonal x Ramadan multiplier |
| stockout_flag | 1 if unmet demand (FG) or production blocked by this input |
| unfilled_requirement | Materials: released-but-unissued requirement (FG: 0) |

## exceptions.csv  (316 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| exception_type | stockout, expiry, damage, cycle_count_variance, emergency_purchase, obsolescence |
| quantity | see name; computed in code/s02_generate.py |
| value_PKR | see name; computed in code/s02_generate.py |
| note | see name; computed in code/s02_generate.py |

## fact_daily_dashboard.csv  (16,440 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| bom_version | Approved BOM version (1.0) |
| uom | Unit of measure: pack, kg, each |
| gross_demand | Unconstrained demand: FG = customer/distributor demand; materials = requirement released with approved production orders (BOM x net requirement) |
| fulfilled_demand | FG: shipped first time; materials: issued to production |
| lost_sales | FG unmet demand not backordered + cancelled backorders |
| returns | Units returned (70% restocked) |
| promotion_uplift | Promotion multiplier (1 = none) |
| seasonality_index | Seasonal x Ramadan multiplier |
| stockout_flag | 1 if unmet demand (FG) or production blocked by this input |
| unfilled_requirement | Materials: released-but-unissued requirement (FG: 0) |
| opening_stock | Stock at day start |
| receipts | Supplier/plant receipts (+70% of returns for FG) |
| issues | Shipments (FG) or production issues (materials) |
| adjustments | Cycle-count, damage, expiry, obsolescence (signed) |
| closing_stock | opening + receipts - issues + adjustments |
| inventory_position | closing + on_order - backorders |
| allocated_stock | min(on hand, backorders) |
| on_order | Open order quantity not yet received |
| backorders | FG backorders; materials: unissued released requirement |
| aged_gt_90d | Quantity in FIFO lots older than 90 days |
| current_ROP | Planner rule-of-thumb reorder point (baseline) |
| recommended_ROP | Calibrated ROP (training window) |
| unit_value_PKR | see name; computed in code/s02_generate.py |
| closing_value_PKR | closing_stock x unit value |
| below_current_ROP | see name; computed in code/s02_generate.py |

## fact_weekly_both_policies.csv  (4,680 rows)

| column | description |
|---|---|
| policy | Baseline or Improved |
| week | see name; computed in code/s02_generate.py |
| node | see name; computed in code/s02_generate.py |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| gross_demand | Unconstrained demand: FG = customer/distributor demand; materials = requirement released with approved production orders (BOM x net requirement) |
| fulfilled | see name; computed in code/s02_generate.py |
| lost_sales | FG unmet demand not backordered + cancelled backorders |
| stockout_days | see name; computed in code/s02_generate.py |
| avg_inventory_value_PKR | see name; computed in code/s02_generate.py |
| closing_qty | see name; computed in code/s02_generate.py |
| receipts | Supplier/plant receipts (+70% of returns for FG) |
| aged_gt90_qty | see name; computed in code/s02_generate.py |
| inventory_position | closing + on_order - backorders |
| week_start | see name; computed in code/s02_generate.py |

## inventory_daily.csv  (16,440 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| opening_stock | Stock at day start |
| receipts | Supplier/plant receipts (+70% of returns for FG) |
| issues | Shipments (FG) or production issues (materials) |
| adjustments | Cycle-count, damage, expiry, obsolescence (signed) |
| closing_stock | opening + receipts - issues + adjustments |
| inventory_position | closing + on_order - backorders |
| allocated_stock | min(on hand, backorders) |
| on_order | Open order quantity not yet received |
| backorders | FG backorders; materials: unissued released requirement |
| aged_gt_90d | Quantity in FIFO lots older than 90 days |
| closing_value_PKR | closing_stock x unit value |

## plant_production_daily.csv  (1,096 rows)

| column | description |
|---|---|
| date | Calendar date (YYYY-MM-DD) |
| production_packs_baseline | see name; computed in code/s02_generate.py |
| blocked_packs_baseline | see name; computed in code/s02_generate.py |
| block_cause_baseline | see name; computed in code/s02_generate.py |
| production_packs_improved | see name; computed in code/s02_generate.py |
| blocked_packs_improved | see name; computed in code/s02_generate.py |
| block_cause_improved | see name; computed in code/s02_generate.py |

## policy_analysis.csv  (15 rows)

| column | description |
|---|---|
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| node | see name; computed in code/s02_generate.py |
| description | see name; computed in code/s02_generate.py |
| kind | see name; computed in code/s02_generate.py |
| uom | Unit of measure: pack, kg, each |
| unit_cost | see name; computed in code/s02_generate.py |
| avg_daily_demand | see name; computed in code/s02_generate.py |
| sd_daily_demand | see name; computed in code/s02_generate.py |
| lead_time_mean_days | see name; computed in code/s02_generate.py |
| lead_time_sd_days | see name; computed in code/s02_generate.py |
| n_lead_time_obs | see name; computed in code/s02_generate.py |
| service_target | see name; computed in code/s02_generate.py |
| Z | see name; computed in code/s02_generate.py |
| sigma_DLT | see name; computed in code/s02_generate.py |
| demand_during_LT | see name; computed in code/s02_generate.py |
| safety_stock | see name; computed in code/s02_generate.py |
| ROP_calc | see name; computed in code/s02_generate.py |
| ROP_current | see name; computed in code/s02_generate.py |
| ROP_recommended | see name; computed in code/s02_generate.py |
| annual_demand | see name; computed in code/s02_generate.py |
| order_cost | see name; computed in code/s02_generate.py |
| holding_cost_unit_year | see name; computed in code/s02_generate.py |
| EOQ | see name; computed in code/s02_generate.py |
| Q_current | see name; computed in code/s02_generate.py |
| Q_recommended | see name; computed in code/s02_generate.py |
| method | see name; computed in code/s02_generate.py |
| ROP_gap | see name; computed in code/s02_generate.py |
| annual_value_PKR | see name; computed in code/s02_generate.py |
| weekly_CV | see name; computed in code/s02_generate.py |
| fill_rate_test | see name; computed in code/s02_generate.py |
| stockout_days_test | see name; computed in code/s02_generate.py |
| avg_inventory_value | see name; computed in code/s02_generate.py |
| turns | see name; computed in code/s02_generate.py |
| days_of_supply | see name; computed in code/s02_generate.py |
| aged_gt90_share | see name; computed in code/s02_generate.py |
| ABC | see name; computed in code/s02_generate.py |
| XYZ | see name; computed in code/s02_generate.py |
| action | see name; computed in code/s02_generate.py |

## product_and_bom.csv  (11 rows)

| column | description |
|---|---|
| product_family | see name; computed in code/s02_generate.py |
| component_id | see name; computed in code/s02_generate.py |
| component_name | see name; computed in code/s02_generate.py |
| material_class | see name; computed in code/s02_generate.py |
| uom | Unit of measure: pack, kg, each |
| usage_rate_per_pack | see name; computed in code/s02_generate.py |
| criticality | see name; computed in code/s02_generate.py |
| supplier_id | see name; computed in code/s02_generate.py |
| storage_location | see name; computed in code/s02_generate.py |
| fg_sku | see name; computed in code/s02_generate.py |
| pack_conversion | see name; computed in code/s02_generate.py |
| bom_version | Approved BOM version (1.0) |

## replenishment_orders.csv  (858 rows)

| column | description |
|---|---|
| order_id | PO-/EM-(emergency)/ST- (stock transfer) id |
| order_type | PO, EMERG or STO |
| sku | SBZ30 finished pack or material id M01-M11 |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |
| bom_version | Approved BOM version (1.0) |
| supplier_id | see name; computed in code/s02_generate.py |
| pr_date | Purchase requisition / order date |
| approval_date | Approval = PO date |
| ordered_qty | Quantity ordered |
| uom | Unit of measure: pack, kg, each |
| expected_date | Promised receipt date |
| first_receipt_date | First (possibly partial) receipt |
| first_receipt_qty | see name; computed in code/s02_generate.py |
| actual_receipt_date | Final receipt date; blank = open |
| received_qty | see name; computed in code/s02_generate.py |
| lead_time_days_actual | Calendar days: PO date (STO: order date) to final receipt |
| promised_lead_time_days | see name; computed in code/s02_generate.py |
| partial_delivery | 1 if delivered in parts |
| status | Received / Partially received / Open |
| unit_cost_PKR | see name; computed in code/s02_generate.py |
| order_cost_PKR | see name; computed in code/s02_generate.py |
| expedite_premium | see name; computed in code/s02_generate.py |

## scenario_results.csv  (16 rows)

| column | description |
|---|---|
| scenario | see name; computed in code/s02_generate.py |
| policy | Baseline or Improved |
| fill_rate | see name; computed in code/s02_generate.py |
| fg_stockout_days | see name; computed in code/s02_generate.py |
| rm_block_days | see name; computed in code/s02_generate.py |
| blocked_bottles | see name; computed in code/s02_generate.py |
| lost_units | see name; computed in code/s02_generate.py |
| avg_inv_value | see name; computed in code/s02_generate.py |
| avg_fg_value | see name; computed in code/s02_generate.py |
| holding | see name; computed in code/s02_generate.py |
| ordering | see name; computed in code/s02_generate.py |
| emerg_prem | see name; computed in code/s02_generate.py |
| shortage | see name; computed in code/s02_generate.py |
| writeoff | see name; computed in code/s02_generate.py |
| n_orders | see name; computed in code/s02_generate.py |
| n_emerg | see name; computed in code/s02_generate.py |
| total_cost | see name; computed in code/s02_generate.py |
| turns | see name; computed in code/s02_generate.py |
| dio | see name; computed in code/s02_generate.py |
| rm_value | see name; computed in code/s02_generate.py |
| cycle_service_fg | see name; computed in code/s02_generate.py |

## sensitivity_grid.csv  (25 rows)

| column | description |
|---|---|
| grid | see name; computed in code/s02_generate.py |
| service | see name; computed in code/s02_generate.py |
| lt_mult | see name; computed in code/s02_generate.py |
| fill_rate | see name; computed in code/s02_generate.py |
| fg_stockout_days | see name; computed in code/s02_generate.py |
| rm_block_days | see name; computed in code/s02_generate.py |
| blocked_bottles | see name; computed in code/s02_generate.py |
| lost_units | see name; computed in code/s02_generate.py |
| avg_inv_value | see name; computed in code/s02_generate.py |
| avg_fg_value | see name; computed in code/s02_generate.py |
| holding | see name; computed in code/s02_generate.py |
| ordering | see name; computed in code/s02_generate.py |
| emerg_prem | see name; computed in code/s02_generate.py |
| shortage | see name; computed in code/s02_generate.py |
| writeoff | see name; computed in code/s02_generate.py |
| n_orders | see name; computed in code/s02_generate.py |
| n_emerg | see name; computed in code/s02_generate.py |
| total_cost | see name; computed in code/s02_generate.py |
| turns | see name; computed in code/s02_generate.py |
| dio | see name; computed in code/s02_generate.py |
| rm_value | see name; computed in code/s02_generate.py |
| cycle_service_fg | see name; computed in code/s02_generate.py |
| vol_mult | see name; computed in code/s02_generate.py |
| h_mult | see name; computed in code/s02_generate.py |
| baseline_total_cost | see name; computed in code/s02_generate.py |

## sites_and_locations.csv  (7 rows)

| column | description |
|---|---|
| location_id | see name; computed in code/s02_generate.py |
| site | see name; computed in code/s02_generate.py |
| type | see name; computed in code/s02_generate.py |
| region | see name; computed in code/s02_generate.py |
| bin | see name; computed in code/s02_generate.py |
| storage_type | see name; computed in code/s02_generate.py |
| capacity | see name; computed in code/s02_generate.py |
| capacity_uom | see name; computed in code/s02_generate.py |

## stockout_root_cause.csv  (535 rows)

| column | description |
|---|---|
| d | see name; computed in code/s02_generate.py |
| node | see name; computed in code/s02_generate.py |
| root_cause | see name; computed in code/s02_generate.py |
| date | Calendar date (YYYY-MM-DD) |
| location | DC-* (finished goods) or PLANT-RM/PM/MRO |

## stockout_root_cause_both.csv  (681 rows)

| column | description |
|---|---|
| d | see name; computed in code/s02_generate.py |
| node | see name; computed in code/s02_generate.py |
| root_cause | see name; computed in code/s02_generate.py |
| policy | Baseline or Improved |

## suppliers_and_lead_times.csv  (11 rows)

| column | description |
|---|---|
| supplier_id | see name; computed in code/s02_generate.py |
| supplier_name | see name; computed in code/s02_generate.py |
| material | see name; computed in code/s02_generate.py |
| origin | see name; computed in code/s02_generate.py |
| promised_lead_time_days | see name; computed in code/s02_generate.py |
| historical_lead_time_mean_days | see name; computed in code/s02_generate.py |
| historical_lead_time_sd_days | see name; computed in code/s02_generate.py |
| min_days | see name; computed in code/s02_generate.py |
| max_days | see name; computed in code/s02_generate.py |
| on_time_in_full_rate | see name; computed in code/s02_generate.py |
| on_time_rate | see name; computed in code/s02_generate.py |
| partial_delivery_rate | see name; computed in code/s02_generate.py |
| n_pos | see name; computed in code/s02_generate.py |
| lead_time_cv | see name; computed in code/s02_generate.py |
| provenance | see name; computed in code/s02_generate.py |

## validation_report.csv  (27 rows)

| column | description |
|---|---|
| test | see name; computed in code/s02_generate.py |
| result | see name; computed in code/s02_generate.py |
| detail | see name; computed in code/s02_generate.py |