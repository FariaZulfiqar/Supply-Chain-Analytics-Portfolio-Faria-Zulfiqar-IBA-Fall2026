> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Limitations
1. All transactions, suppliers, prices, quality events and payments are synthetic. Patterns (for example the S01 delivery problem) exist because the generator was set to produce them, so they show how the analysis works, not what ABOT's suppliers do.
2. The forward model's saving (PKR 5.9m a year) is built mostly from lost margin avoided (PKR 6.7m), which depends on assumed outage probabilities, outage lengths, lost margin and, above all, the assumed current safety stock (A16). It is a decision framework, not a forecast.
3. The model uses one product at one site. The real plant makes many products and buys many materials jointly, so real contract leverage and buffers will differ.
4. The BOM is illustrative (Milestone 2). Bottle form is assumed.
5. The optimiser works on a grid (shares 0-50%, safety days 7-60) and treats materials independently; it does not model shared transport, minimum order sizes beyond the BOM, or supplier capacity.
6. Dashboards read an embedded copy of the data; filters change line-level KPIs, but the scenario and policy panels come from the forward model and do not change with line filters.
7. Latest months are incomplete by design (open orders), so recent OTIF and cycle-time points are partial.
8. The Excel workbook uses formulas and a Table with slicer support, but the Power Query steps, Data Model relationships and PivotTables must be created in desktop Excel by the student (see docs/PowerQuery_guide.md); they were not built or tested by the AI.
9. The 15% Sindh services tax rate is an unverified assumption.
