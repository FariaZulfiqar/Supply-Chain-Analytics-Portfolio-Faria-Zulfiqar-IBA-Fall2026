> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Data dictionary
All quantities are in finished packs, money in PKR. Distribution carries finished goods only.

## nodes.csv
Grain: one row per network node. Key: `node_id`. Rows: 22.

| column | type | meaning |
|---|---|---|
| node_id | str | Node key |
| name | str | Name |
| node_type | str | plant / import_point / dc / demand_zone |
| city | str | City |
| region | str | Province |
| latitude | float64 | Approx. latitude |
| longitude | float64 | Approx. longitude |
| capacity_packs_month | float64 | Capacity (packs/month) |
| status | str | State of node or shipment |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |
| note | str | Context |

## demand_monthly.csv
Grain: month x zone x SKU. Key: `month, zone_id, sku`. Rows: 468.

| column | type | meaning |
|---|---|---|
| month | str | YYYY-MM |
| sku | str | Product code |
| bom_version | float64 | Approved BOM version |
| zone_id | str | Demand zone key |
| uom | str | Unit of measure (pack) |
| unconstrained_demand | int64 | Demand (packs) |
| fulfilled_demand | int64 | Delivered under A1 current policy (packs) |
| seasonality_index | float64 | Daily rate / zone model-year mean daily rate |
| promotion_flag | int64 | Promotion in month |
| ramadan_flag | int64 | Ramadan month |
| winter_flag | int64 | Nov-Feb |
| source_pool | str | A1 DC demand pool |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |
| model_year | str | Dec-Nov year |

## supply.csv
Grain: plant x SKU. Key: `plant_id`. Rows: 2.

| column | type | meaning |
|---|---|---|
| plant_id | str | Plant key |
| sku | str | Product code |
| bom_version | float64 | Approved BOM version |
| uom | str | Unit of measure (pack) |
| production_capacity_packs_month | int64 | Production capacity |
| dispatch_capacity_packs_month | int64 | Dispatch capacity |
| variable_cost_pkr_per_pack | float64 | Variable cost PKR/pack |
| minimum_commitment_packs_month | int64 | Contract minimum |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## lanes_and_distances.csv
Grain: origin-destination-mode. Key: `lane_id`. Rows: 93.

| column | type | meaning |
|---|---|---|
| lane_id | str | Lane key |
| origin_id | str | From node |
| destination_id | str | To node |
| echelon | str | primary (plant-DC) / secondary (DC-zone) |
| mode | str | road / rail |
| road_km | float64 | Estimated road km |
| feasible | int64 | 1 = usable |
| lead_time_days | int64 | Planned lead time |
| service_restriction | str | Restriction text |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## freight_rates.csv
Grain: lane. Key: `lane_id`. Rows: 93.

| column | type | meaning |
|---|---|---|
| lane_id | str | Lane key |
| currency | str | PKR |
| pkr_per_unit | float64 | Fixed PKR per pack |
| pkr_per_unit_km | float64 | PKR per pack-km |
| pkr_per_unit_total | float64 | All-in PKR per pack on this lane |
| pkr_per_tonne_km | float64 | Tariff per chargeable tonne-km |
| base_fuel_index | float64 | Fuel index of rate card |
| fuel_share_of_rate | float64 | Fuel share |
| truck_capacity_packs | int64 | Vehicle capacity |
| minimum_charge_pkr | float64 | Minimum charge |
| volume_discount_rate | float64 | Discount rate (scenario) |
| discount_threshold_packs_year | float64 | Annual packs to qualify |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## dc_costs.csv
Grain: DC site. Key: `dc_id`. Rows: 6.

| column | type | meaning |
|---|---|---|
| dc_id | str | DC key |
| fixed_cost_pkr_month | int64 | Allocated fixed cost |
| handling_cost_pkr_per_pack | float64 | Handling |
| throughput_capacity_packs_month | int64 | Throughput capacity |
| storage_capacity_packs | int64 | Storage capacity |
| holding_cost_pkr_per_pack_year | float64 | Holding cost |
| current_status | str | open / candidate |
| optimised_decision | str | MILP opening decision |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |
| recommended_stage1_decision | str | Recommended opening decision |

## shipments.csv
Grain: one shipment / order line. Key: `shipment_id`. Rows: 18,828.

| column | type | meaning |
|---|---|---|
| shipment_id | str | Shipment key |
| order_id | str | SO (sales order) or STO (stock transfer order) |
| sku | str | Product code |
| bom_version | float64 | Approved BOM version |
| uom | str | Unit of measure (pack) |
| echelon | str | primary (plant-DC) / secondary (DC-zone) |
| lane_id | str | Lane key |
| origin_id | str | From node |
| destination_id | str | To node |
| distributor_id | str | Synthetic distributor |
| dispatch_date | str | Dispatched |
| promised_date | str | Promised |
| delivered_date | str | Delivered (blank if in transit) |
| ordered_qty | int64 | Ordered packs |
| shipped_qty | int64 | Shipped packs |
| damaged_qty | int64 | Damaged packs |
| road_km | float64 | Estimated road km |
| fuel_index | float64 | Month fuel index |
| freight_base | float64 | Qty x lane rate |
| freight_fuel_adj | float64 | Fuel adjustment |
| freight_min_topup | float64 | Minimum-charge top-up |
| status | str | State of node or shipment |
| on_time | float64 | 1/0, blank if open |
| in_full | float64 | 1/0 (1% damage tolerance) |
| otif | float64 | on_time x in_full |
| freight_pkr | float64 | Total freight |
| chargeable_tonne_km | float64 | Chargeable t x km |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## inventory_params.csv
Grain: SKU x location. Key: `sku, location_id`. Rows: 6.

| column | type | meaning |
|---|---|---|
| sku | str | Product code |
| location_id | str | Stocking location |
| service_level_target | float64 | Cycle service target |
| z_value | float64 | Safety factor |
| avg_daily_demand | float64 | Mean packs/day |
| sd_daily_demand | float64 | Std dev packs/day |
| lead_time_days_mean | float64 | Mean replenishment lead time |
| lead_time_days_sd | float64 | Std dev |
| safety_stock_packs | float64 | Safety stock |
| reorder_point_packs | float64 | ROP |
| order_qty_packs | float64 | Q |
| unit_value_pkr | float64 | Unit value |
| annual_holding_rate | float64 | Holding rate |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## constraints.csv
Grain: one constraint. Key: `constraint_id`. Rows: 28.

| column | type | meaning |
|---|---|---|
| constraint_id | str | Constraint key |
| constraint_type | str | Kind |
| entity_id | str | Applies to |
| operator | str | <=, >=, = |
| value | int64 | Limit |
| unit | str | Unit |
| rationale | str | Why |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## scenarios.csv
Grain: one scenario. Key: `scenario_id`. Rows: 6.

| column | type | meaning |
|---|---|---|
| scenario_id | str | Scenario key |
| scenario_name | str | Name |
| fuel_price_multiplier | float64 | Diesel multiplier |
| demand_multiplier | float64 | Demand multiplier |
| outage_plant | str | Plant lost |
| outage_months | int64 | Months |
| unavailable_dc | str | DC lost |
| volume_discount | int64 | 1 = discount on |
| description | str | Description |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## fuel_index_monthly.csv
Grain: month. Key: `month`. Rows: 24.

| column | type | meaning |
|---|---|---|
| month | str | YYYY-MM |
| fuel_index | float64 | Month fuel index |
| provenance | str | REAL / DERIVED / ASSUMED / SYNTHETIC |

## outputs/fact_lane_month.csv (dashboard-ready fact)
Grain: month x lane (echelon, origin, destination). Additive: shipments, ordered/shipped/damaged packs, freight, tonne-km, delivered/on-time/in-full/OTIF counts, vehicle capacity (primary). Ratios must be computed after summing. Never add primary and secondary packs: they are the same goods on two legs.
