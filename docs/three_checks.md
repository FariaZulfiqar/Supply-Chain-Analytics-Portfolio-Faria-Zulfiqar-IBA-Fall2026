> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Three independently checked calculations
Each recomputes a reported number from base rows using a different route. Results are in the workbook sheet `Three_Checks` (formula cells) and in `outputs/excel_check.txt`.

1. **Supplier S01 on-time-in-full.** Python scorecard says 44.0%. Excel counts S01 rows with `otif_eligible = 1` and with `received_by_promise_quantity >= 98% x ordered_quantity` directly (SUMPRODUCT) and gets the same ratio.
2. **One invoice line recomputed by hand.** Billed quantity x invoice price x (1 - realised discount) x (1 + tax) = gross on the invoice, and the discount not received = billed x PO price x (agreed - realised). Both agree with the table to PKR 0.02.
3. **M01 requirement for 1,000 packs.** 170.162 mg x 30 tablets x 1,000 packs / 10^6 / (1 - 4% scrap) = kg required; equals the BOM explosion file.

Further independent checks: 120 validation tests pass (0 fail); fact-table totals equal source-table totals for received quantity, invoiced gross, notes, paid and exceptions; the dashboard's embedded invoiced spend equals the CSV total.
