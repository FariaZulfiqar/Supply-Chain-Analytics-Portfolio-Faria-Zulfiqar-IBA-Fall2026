# Excel Power Query import and relationship steps
1. Data > Get Data > From File > From Folder (or From Text/CSV per file) > point to /data.
2. Row grain: demand_daily and inventory_daily = date x SKU x location (16,440 rows each); replenishment_orders = one row per order; costs_and_policy = SKU x location; suppliers_and_lead_times = supplier x material.
3. Set types: dates -> Date; quantities/costs -> Decimal; flags -> Whole number; keys -> Text. Missing values: blank actual_receipt_date / first_receipt_date mean OPEN orders - keep them (do not delete or fill). No other missing values exist (see validation_report.csv).
4. Merge demand_daily with inventory_daily on date+sku+location (inner, 1:1), then load as fact. Merge costs_and_policy on sku+location (many-to-one). Never merge orders at daily grain (one-to-many would duplicate stock totals) - aggregate orders to order-date first.
5. Load to the Data Model; create relationships: fact[sku,location] -> costs_and_policy; fact[location] -> sites_and_locations[location_id]; replenishment_orders[supplier_id,sku] -> suppliers_and_lead_times.
6. Add DAX measures: Fill Rate = DIVIDE(SUM(fulfilled_demand),SUM(gross_demand)) filtered to sku="SBZ30"; Avg Inventory Value = AVERAGEX(VALUES(date),SUM(closing_value_PKR)); Stockout Days = SUM(stockout_flag).
7. Insert PivotTables + slicers (location, sku, ABC, period) and save the query steps. M code for each query is in excel/PowerQuery_M_scripts.txt.
Note: this package ships the workbook with formula-driven KPI sheets; the Power Query connections themselves must be created in desktop Excel (they cannot be authored by the generator).
