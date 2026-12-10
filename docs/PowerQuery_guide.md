> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Excel steps: Power Query, relationships, PivotTables, Solver
The workbook `excel/MGT353_M4_Procurement_SurbexZ.xlsx` already contains the fact table as a Table (`tblFact`), formula-driven KPIs, trend, scorecard, BOM explosion, forward model, Solver layout and checks. The AI recalculated it in LibreOffice (Workbook recalculated in LibreOffice: 80 checks PASS, 0 FAIL, 0 error cells.). **The Power Query, Data Model and PivotTable parts below were not built by the AI: do them in desktop Excel.**

## A. Power Query import (Data > Get Data > From Text/CSV, or From Folder)
1. Create a text parameter query `DataFolder` = full path of the `data` folder, ending in a backslash.
2. Open `excel/PowerQuery_M_scripts.txt`. For each block: New Source > Blank Query > Advanced Editor > paste > rename the query to the name in the comment. The scripts set column types (dates, numbers, text) and promote headers. Nothing is deleted.
3. Paste the final block `PO_Line_Model` last. It joins PO line to header, supplier, receipts and invoices **after grouping the receipts and invoices to PO line**, so lines are not duplicated.
4. Close & Load To... Only Create Connection for all queries, tick "Add to Data Model".

## B. Relationships (Data Model > Diagram view)
supplier_master[supplier_id] 1-* po_headers[supplier_id]; po_headers[po_id] 1-* po_lines[po_id]; po_lines[po_line_id] 1-* grn_lines, invoice_lines, shipments_asn; grn_lines[grn_line_id] 1-1 quality_inspections; invoice_headers[invoice_id] 1-* invoice_lines; invoice_headers 1-* payment_allocations; payment_headers[payment_id] 1-* payment_allocations; materials_machines[item_id] 1-* po_lines; p2p_po_line_fact[po_line_id] 1-1 po_lines. Use the star around the fact table for PivotTables.
## C. PivotTables and slicers
Insert a PivotTable on `tblFact` (or the Data Model); put category/supplier/month in rows; sum `ordered_value_PKR`, `invoiced_net_PKR`; add slicers on category, supplier_id, local_import, criticality, po_month. Add the measure OTIF = SUM(otif)/SUM(otif_eligible).
## D. Solver
Sheet `Solver_LP` is pre-loaded with the Python optimum. Data > Solver: objective F3 (Min); variables H8:H27; constraints H8:H27 >= F8:F27, <= G8:G27, K8:K17 = J8:J17, F4 <= 0; method Simplex LP. It should return objective F5.
