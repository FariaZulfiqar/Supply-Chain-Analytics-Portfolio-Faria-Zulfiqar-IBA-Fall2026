> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Public evidence pack
Company: Abbott Laboratories (Pakistan) Limited (PSX: ABOT). Product: Surbex-Z, 30-tablet pack. Accessed 3-6 December 2026.

| Topic | Fact used | Tag | Document / page | URL or file |
|---|---|---|---|---|
| Manufacturing plants | Plot 13, Sector 20, Korangi; Plot 258 & 324 Hyderabad Road, Landhi (Karachi) | REAL | ABOT Annual Report 2025, p.8 (Corporate Information) | https://dps.psx.com.pk/download/document/273772.pdf |
| Warehouses | I-10/3 Islamabad; 16 km Shahpur Kanjran, Multan Road, Lahore; Khanewal Road, Multan | REAL | ABOT Annual Report 2025, p.8 | https://dps.psx.com.pk/download/document/273772.pdf |
| Sales office | University Town, Peshawar (listed as sales office, not warehouse) | REAL | ABOT Annual Report 2025, p.8 | https://dps.psx.com.pk/download/document/273772.pdf |
| Product position | Surbex Z: no.1 vitamin B complex brand; 21.4 million annual prescriptions | REAL | ABOT Annual Report 2025, p.18 (Key Brands) | https://dps.psx.com.pk/download/document/273772.pdf |
| Distribution reach | Over 50 distributors nationwide | REAL | ABOT Annual Report 2025, p.31 (SWOT) | https://dps.psx.com.pk/download/document/273772.pdf |
| Company scale | Net sales 2025 PKR 75,398m; selling & distribution expense PKR 11,086m (company-wide, all products) | REAL | ABOT Annual Report 2025, p.106 | https://dps.psx.com.pk/download/document/273772.pdf |
| Diesel price | High-speed diesel PKR 340/litre from 2 Dec 2026 | REAL | Profit by Pakistan Today, 1 Dec 2026 (news report of government notification) | https://profit.pakistantoday.com.pk/2026/12/01/govt-cuts-diesel-price-by-re1-keeps-petrol-unchanged |
| Pharma distribution rules | Store/transport per labelled conditions; temperature maintained in transport (sec. 11.6, 15) | REAL | DRAP Guidelines on Good Distribution Practices | https://www.dra.gov.pk/wp-content/uploads/2022/05/Guidelines-on-Good-Distribution-Practices-for-Pharamceutical-Products-DRAP-GDP-28-May2020.pdf |
| Product definition | 30-tablet pack, BOM-SBZ30-1.0 | DERIVED/ASSUMED | Assignment 1 approved BOM (illustrative) | data/upstream_assignment1/bom_lines.csv |
| Demand history | Daily demand by DC, Dec 2023-Nov 2026 | SYNTHETIC | Assignment 1 generator | data/upstream_assignment1/demand_daily.csv |

## What the evidence does NOT show
- No public data on Surbex-Z pack volume, which warehouses stock it, lane flows, freight rates, DC costs, capacities or service levels. All of these are ASSUMED or SYNTHETIC.
- 21.4 million annual **prescriptions** is not a pack count, but it suggests real volume is probably far larger than the model's 717k packs a year. See the business-scale reversal test.
- No Karachi warehouse appears in the report. The Karachi DC is carried from Assignment 1 as an assumed plant-adjacent finished-goods store.
- Please open the Annual Report and confirm the page numbers before presenting.

## Network map and labels
- Existing/modelled: Korangi and Landhi plants; Karachi*, Lahore, Islamabad, Peshawar* DCs (*assumed).
- Candidates: Multan (real Abbott warehouse, assumed new for Surbex-Z); **Sukkur (speculative)**.
- Import point: Port Qasim (raw materials only; upstream procurement, no finished-goods flow).
- 13 demand zones (assumed definitions).
