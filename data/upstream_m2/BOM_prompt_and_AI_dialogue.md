# BOM discovery - prompt, AI dialogue and approval status

Illustrative model built from public information and synthetic data. Not company internal data.

## Prompt used
The standalone BOM DISCOVERY PROMPT from the Milestone 2 brief (Phases A-E) with inputs: Abbott Laboratories (Pakistan) Limited (PSX: ABOT); Surbex-Z, 30-tablet pack; pharmaceutical (nutritional supplement) sector; Korangi, Karachi plant (assumed site); unit of output = 1,000 finished packs; process = dispensing, blending, compression, film coating, bottling, sealing, cartoning, QA release.

## Dialogue summary (Claude)
- **Phase A evidence:** public product strengths, pack size, price, plant sites located (see ../docs/evidence_pack.md). No clarifying questions were put to the student in this session; defaults were taken and labelled ASSUMED.
- **Phase B-D:** multilevel BOM (3 levels), material/equipment masters, routing, MRO link, cost roll-up and 1,000-pack explosion produced by code/s01_bom.py; checks in bom_validation.csv (no negatives, no circularity, net>=gross, roll-up PKR 102.8 materials/pack).
- **Phase E (STUDENT APPROVAL) - COMPLETED by Faria Zulfiqar (see Student review at the end of this file).** BOM v1.0 was approved without changes. Note: the data was generated from v1.0 before the review; since no change was made, no regeneration was needed. If the BOM is ever changed, edit code/params.py and re-run code/run_all.py.

## Ten items requiring verification
1. Pack is a bottle (not blister/strip) - check a physical pack or Abbott leaflet.
2. Exact B-vitamin set and strengths per current Pakistani registration.
3. Vitamin E form (acetate, 50% powder assumed).
4. Whether B vitamins are sourced as a premix or as separate actives.
5. Excipient list and quantities (MCC, magnesium stearate).
6. Film-coating material and 8% spray loss.
7. Overages (extra vitamin added to cover degradation) - not modelled beyond scrap %.
8. Which Karachi plant (Korangi vs Landhi) makes the tablet.
9. Source country and lead times of imported vitamin inputs.
10. Tablet press tooling life and whether tooling is kept as a stocked spare.


## Student review
**Review (Faria Zulfiqar):** Items 1 and 2 verified against Dawaai.pk and Dvago.pk listings for Surbex-Z 30s. Item 1: pack is a bottle of 30 filmtab tablets (Dvago: "1 Bottle = 30 Tablets"). Item 2: all nine vitamin strengths and zinc 22.5 mg match BOM v1.0 on both sites. Item 3: vitamin E form is not stated publicly, so it remains ASSUMED. Items 4-10 are confidential or internal and remain ASSUMED. Retail prices vary from Rs. 335 to 510 across pharmacies, so the PKR 288 trade price is an assumption. I approve BOM v1.0 without changes.
