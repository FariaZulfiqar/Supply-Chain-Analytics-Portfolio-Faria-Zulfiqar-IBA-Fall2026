# Public evidence pack - Abbott Laboratories (Pakistan) Limited (ABOT) / Surbex-Z

Illustrative model built from public information and synthetic data. Not company internal data.

Status key: REAL = fact located in a public document/URL during preparation (search snippets read; **student must open each source and confirm page/figure before submission**). ASSUMED/SYNTHETIC = not public.

| # | Claim used in model | Tag | Source (URL) |
|---|---|---|---|
| 1 | Company is Abbott Laboratories (Pakistan) Limited, PSX ticker ABOT | REAL | PSX: https://dps.psx.com.pk/download/document/228179.pdf ; Business Recorder profile https://brecorder.com/news/amp/4643500 |
| 2 | First Karachi manufacturing facility commissioned 1962; listed 1982 | REAL | PSX company overview https://dps.psx.com.pk/download/document/267925.pdf |
| 3 | Manufacturing sites: Plot 13, Sector 20, Korangi Industrial Area, and Hyderabad Road, Landhi, Karachi | REAL | ABOT Annual Report 2025 https://dps.psx.com.pk/download/document/273772.pdf (registered/plant addresses) |
| 4 | Surbex-Z is an Abbott multivitamin/zinc tablet; pack of 30 tablets (60s also sold) | REAL | https://www.marham.pk/medicines/surbex-z ; https://derma.pk/products/surbex-z-tablets-30s |
| 5 | Per tablet: vitamin C 500 mg; zinc 22.5 mg (as ~100 mg zinc sulfate); vitamin E 30 IU; B1 15 mg; B2 15 mg; B6 20 mg; B12 12 mcg; folic acid 150 mcg; nicotinamide 100 mg; Ca pantothenate 20 mg | REAL | https://oladoc.com/health-zone/surbex-z-uses/ ; https://www.myvitaminstore.pk/products/abbott-surbex-z-60-ct ; https://dawaai.pk/medicine/surbex-z-43290.html (strengths vary slightly between listings) |
| 6 | Retail price about PKR 400 per 30s pack | REAL (retail, varies) | https://oladoc.com/pharmacy/medicine/surbex-z-tablet |
| 7 | Film-coated tablet ("Filmtab") | REAL | myvitaminstore.pk listing above |
| 8 | Rupee devaluation raised raw-material prices (supply-cost risk context) | REAL (2018 context) | https://brecorder.com/news/amp/4643500 |
| 9 | Bottle vs blister, excipients, suppliers, MOQs, lead times, costs, volumes, line capacity, policies | ASSUMED/SYNTHETIC | see assumptions_register.csv |

**Not verified:** ABOT's actual BOM, supplier names, volumes, inventory policy and ERP data are confidential. Supplier names in this model are fictitious (marked synthetic).

## What real data would validate the simulated decision
1. 24+ months of ERP/SAP daily issues and shipments for Surbex-Z by DC (to replace synthetic demand and test negative-binomial fit).
2. PO/GRN history for M01-M11: PR, PO, promised and actual receipt dates, partial receipts, price and MOQ (to replace lead-time distributions and reliability).
3. True cost per pack, trade margin, expedite/air-freight costs, and cost of capital (to replace holding, shortage and order costs).
4. Current planner ROP/min-max settings and approval workflow (to replace baseline rule of thumb).
5. Batch records and QA release times; line OEE and changeover (to replace capacity, yield and 3-day hold).
6. Tooling wear logs for the tablet press (M11).
