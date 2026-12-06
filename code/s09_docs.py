"""Documentation, ERD, wireframes, evidence pack, assumptions, Power Query scripts, management recommendation (numbers read from outputs/)."""
import json, subprocess, shutil, tempfile, pandas as pd, numpy as np
from pathlib import Path
from params import *
DOC=ROOT/"docs"; AR="https://dps.psx.com.pk/download/document/273772.pdf"
DIESEL="https://profit.pakistantoday.com.pk/2026/12/01/govt-cuts-diesel-price-by-re1-keeps-petrol-unchanged"
GDP="https://www.dra.gov.pk/wp-content/uploads/2022/05/Guidelines-on-Good-Distribution-Practices-for-Pharamceutical-Products-DRAP-GDP-28-May2020.pdf"
def load(n): return pd.read_csv(OUT/f"{n}.csv")
def md_table(df): 
    f=lambda v:"" if (isinstance(v,float) and np.isnan(v)) else str(v).replace("|","/")
    return "\n".join(["| "+" | ".join(df.columns)+" |","|"+"---|"*len(df.columns)]+["| "+" | ".join(f(v) for v in r)+" |" for r in df.itertuples(index=False)])
def w(name,text): (DOC/name).write_text(f"> **{LABEL}**\n\n"+text.strip()+"\n")
def m(v): return f"PKR {v/1e6:.2f}m"

def main():
    DOC.mkdir(exist_ok=True)
    ps=load("plan_summary").set_index("plan"); sc=load("scenario_results"); sens=load("sensitivity"); rev=load("reversal_tests"); vr=load("validation_report"); memo=load("min_charge_memo")
    meta=json.load(open(OUT/"meta.json")); A=ps.loc["As-is"]; S=ps.loc["Recommended: Stage 1"]; O=ps.loc["MILP optimum"]
    def sget(sid,design,last=True):
        x=sc[(sc.scenario_id==sid)&(sc.design==design)]; return x.iloc[-1 if last else 0]
    # ---------------- evidence
    ev=pd.DataFrame([
     ("Manufacturing plants","Plot 13, Sector 20, Korangi; Plot 258 & 324 Hyderabad Road, Landhi (Karachi)","REAL","ABOT Annual Report 2025, p.8 (Corporate Information)",AR),
     ("Warehouses","I-10/3 Islamabad; 16 km Shahpur Kanjran, Multan Road, Lahore; Khanewal Road, Multan","REAL","ABOT Annual Report 2025, p.8",AR),
     ("Sales office","University Town, Peshawar (listed as sales office, not warehouse)","REAL","ABOT Annual Report 2025, p.8",AR),
     ("Product position","Surbex Z: no.1 vitamin B complex brand; 21.4 million annual prescriptions","REAL","ABOT Annual Report 2025, p.18 (Key Brands)",AR),
     ("Distribution reach","Over 50 distributors nationwide","REAL","ABOT Annual Report 2025, p.31 (SWOT)",AR),
     ("Company scale","Net sales 2025 PKR 75,398m; selling & distribution expense PKR 11,086m (company-wide, all products)","REAL","ABOT Annual Report 2025, p.106",AR),
     ("Diesel price","High-speed diesel PKR 340/litre from 2 Dec 2026","REAL","Profit by Pakistan Today, 1 Dec 2026 (news report of government notification)",DIESEL),
     ("Pharma distribution rules","Store/transport per labelled conditions; temperature maintained in transport (sec. 11.6, 15)","REAL","DRAP Guidelines on Good Distribution Practices",GDP),
     ("Product definition","30-tablet pack, BOM-SBZ30-1.0","DERIVED/ASSUMED","Assignment 1 approved BOM (illustrative)","data/upstream_assignment1/bom_lines.csv"),
     ("Demand history","Daily demand by DC, Dec 2023-Nov 2026","SYNTHETIC","Assignment 1 generator","data/upstream_assignment1/demand_daily.csv")],
     columns=["Topic","Fact used","Tag","Document / page","URL or file"])
    ev.to_csv(DOC/"evidence_pack.csv",index=False)
    w("evidence_pack.md",f"""# Public evidence pack
Company: Abbott Laboratories (Pakistan) Limited (PSX: ABOT). Product: Surbex-Z, 30-tablet pack. Accessed 3-6 December 2026.

{md_table(ev)}

## What the evidence does NOT show
- No public data on Surbex-Z pack volume, which warehouses stock it, lane flows, freight rates, DC costs, capacities or service levels. All of these are ASSUMED or SYNTHETIC.
- 21.4 million annual **prescriptions** is not a pack count, but it suggests real volume is probably far larger than the model's {A.demand_packs/1e3:,.0f}k packs a year. See the business-scale reversal test.
- No Karachi warehouse appears in the report. The Karachi DC is carried from Assignment 1 as an assumed plant-adjacent finished-goods store.
- Please open the Annual Report and confirm the page numbers before presenting.

## Network map and labels
- Existing/modelled: Korangi and Landhi plants; Karachi*, Lahore, Islamabad, Peshawar* DCs (*assumed).
- Candidates: Multan (real Abbott warehouse, assumed new for Surbex-Z); **Sukkur (speculative)**.
- Import point: Port Qasim (raw materials only; upstream procurement, no finished-goods flow).
- 13 demand zones (assumed definitions).""")
    # ---------------- assumptions
    a=[("Annual demand multiplier",1.0,0.6,1.2,"x planning year","ASSUMED","Assignment 1 volume is itself an estimate","Demand volume"),
       ("DC fixed cost KHI/LHE/ISB/PEW/MUL/SUK","150/140/125/95/90/80","x0.7","x1.3","PKR thousand/month","ASSUMED","Space and staff share allocated to Surbex-Z","DC fixed cost"),
       ("Primary freight rate",PRIMARY_TKM,42,84,"PKR/t-km","ASSUMED","Temperature-controlled part load","Freight rate"),("Secondary freight rate",SECONDARY_TKM,63,126,"PKR/t-km","ASSUMED","Smaller vehicles","Freight rate"),
       ("Handling cost","2.4-2.9","x0.7","x1.3","PKR/pack","ASSUMED","Pick, pack, load","Handling cost"),("Annual holding rate",H_RATE,0.16,0.28,"fraction","ASSUMED","Assignment 1 range","Holding rate"),
       ("Road circuity factor",CIRCUITY,1.10,1.40,"x straight line","ASSUMED","Checked roughly against known city road distances","Road circuity"),
       ("Demand variability",1.0,0.7,1.3,"x A1 sigma","DERIVED","From Assignment 1","Demand variability"),("Fuel price",1.0,0.85,1.15,"x PKR 340/L","REAL base","Scenario range","Fuel price"),
       ("Fuel share of freight rate",FUEL_SHARE,0.35,0.55,"fraction","ASSUMED","Pass-through of diesel","Fuel scenario"),
       ("Pack gross mass",round(PACK_GROSS_KG,4),0.065,0.090,"kg","DERIVED/ASSUMED","BOM tablets + assumed packaging","Not tested: chargeable mass is volumetric"),
       ("Chargeable mass per pack",CHARGE_KG,0.09,0.17,"kg","ASSUMED","0.5 L per pack at 250 kg/m3","Same effect as freight rate"),
       ("Korangi capacity",3600,3000,4200,"packs/day","ASSUMED","Assignment 1","Capacity tests"),("Landhi backup capacity",1000,500,2000,"packs/day","ASSUMED","Real site, assumed line","Outage scenario"),
       ("Landhi minimum commitment",3000,0,6000,"packs/month","ASSUMED","Labour commitment","LP shadow price"),("Variable cost Korangi/Landhi","130/136",120,150,"PKR/pack","ASSUMED","Assignment 1 standard cost","Same for every plan"),
       ("Minimum charge primary/secondary","6000/250","x0.5","x1.5","PKR/trip or drop","ASSUMED","Carrier minimum","Memo only, not in optimiser"),
       ("Service windows","2 days (3 for Sukkur, Quetta)","1-2","3","days","ASSUMED","Distributor promise","Infeasibility tests"),
       ("Lead-time rule","1 + ceil(km/400)","km/300","km/500","days","ASSUMED","Processing plus driving","Service coverage"),
       ("One-off cost: new site / exit",f"{meta['new_dc_setup']}/{meta['exit_cost']}","x0.5","x2","PKR","ASSUMED","Set-up and exit","Payback"),
       ("Volume discount",DISCOUNT_RATE,0.05,0.15,"fraction above 200k packs/lane-year","ASSUMED","Carrier commitment","Scenario S5"),
       ("Zone shares of each A1 demand pool","see params.py",None,None,"share","ASSUMED","Broad population weighting; not census-derived","Allocation"),
       ("Delay probability","min(0.04+km/2500, 0.6)",None,None,"probability","ASSUMED","Generator and expected on-time","On-time"),
       ("Truck / van capacity",f"{PRIMARY_TRUCK_PACKS}/{SECONDARY_VAN_PACKS}",None,None,"packs","ASSUMED","Reefer pickup / van","Fleet utilisation"),
       ("Lost margin",LOST_MARGIN,100,200,"PKR/pack","ASSUMED","Assignment 1","Unmet demand")]
    pd.DataFrame(a,columns=["assumption","base","low","high","unit","tag","rationale","tested_by"]).to_csv(DOC/"assumptions_register.csv",index=False)
    # ---------------- data dictionary
    D={"nodes":("one row per network node","node_id"),"demand_monthly":("month x zone x SKU","month, zone_id, sku"),"supply":("plant x SKU","plant_id"),"lanes_and_distances":("origin-destination-mode","lane_id"),
       "freight_rates":("lane","lane_id"),"dc_costs":("DC site","dc_id"),"shipments":("one shipment / order line","shipment_id"),"inventory_params":("SKU x location","sku, location_id"),
       "constraints":("one constraint","constraint_id"),"scenarios":("one scenario","scenario_id"),"fuel_index_monthly":("month","month")}
    desc={"node_id":"Node key","name":"Name","node_type":"plant / import_point / dc / demand_zone","city":"City","region":"Province","latitude":"Approx. latitude","longitude":"Approx. longitude","capacity_packs_month":"Capacity (packs/month)","status":"State of node or shipment",
     "provenance":"REAL / DERIVED / ASSUMED / SYNTHETIC","note":"Context","month":"YYYY-MM","sku":"Product code","bom_version":"Approved BOM version","zone_id":"Demand zone key","uom":"Unit of measure (pack)","unconstrained_demand":"Demand (packs)","fulfilled_demand":"Delivered under A1 current policy (packs)",
     "seasonality_index":"Daily rate / zone model-year mean daily rate","promotion_flag":"Promotion in month","ramadan_flag":"Ramadan month","winter_flag":"Nov-Feb","source_pool":"A1 DC demand pool","model_year":"Dec-Nov year","plant_id":"Plant key","production_capacity_packs_month":"Production capacity","dispatch_capacity_packs_month":"Dispatch capacity",
     "variable_cost_pkr_per_pack":"Variable cost PKR/pack","minimum_commitment_packs_month":"Contract minimum","lane_id":"Lane key","origin_id":"From node","destination_id":"To node","echelon":"primary (plant-DC) / secondary (DC-zone)","mode":"road / rail","road_km":"Estimated road km","feasible":"1 = usable","lead_time_days":"Planned lead time","service_restriction":"Restriction text",
     "currency":"PKR","pkr_per_unit":"Fixed PKR per pack","pkr_per_unit_km":"PKR per pack-km","pkr_per_unit_total":"All-in PKR per pack on this lane","pkr_per_tonne_km":"Tariff per chargeable tonne-km","base_fuel_index":"Fuel index of rate card","fuel_share_of_rate":"Fuel share","truck_capacity_packs":"Vehicle capacity","minimum_charge_pkr":"Minimum charge","volume_discount_rate":"Discount rate (scenario)","discount_threshold_packs_year":"Annual packs to qualify",
     "dc_id":"DC key","fixed_cost_pkr_month":"Allocated fixed cost","handling_cost_pkr_per_pack":"Handling","throughput_capacity_packs_month":"Throughput capacity","storage_capacity_packs":"Storage capacity","holding_cost_pkr_per_pack_year":"Holding cost","current_status":"open / candidate","optimised_decision":"MILP opening decision","recommended_stage1_decision":"Recommended opening decision",
     "shipment_id":"Shipment key","order_id":"SO (sales order) or STO (stock transfer order)","distributor_id":"Synthetic distributor","dispatch_date":"Dispatched","promised_date":"Promised","delivered_date":"Delivered (blank if in transit)","ordered_qty":"Ordered packs","shipped_qty":"Shipped packs","damaged_qty":"Damaged packs","fuel_index":"Month fuel index","freight_base":"Qty x lane rate","freight_fuel_adj":"Fuel adjustment","freight_min_topup":"Minimum-charge top-up",
     "on_time":"1/0, blank if open","in_full":"1/0 (1% damage tolerance)","otif":"on_time x in_full","freight_pkr":"Total freight","chargeable_tonne_km":"Chargeable t x km","location_id":"Stocking location","service_level_target":"Cycle service target","z_value":"Safety factor","avg_daily_demand":"Mean packs/day","sd_daily_demand":"Std dev packs/day","lead_time_days_mean":"Mean replenishment lead time","lead_time_days_sd":"Std dev","safety_stock_packs":"Safety stock","reorder_point_packs":"ROP","order_qty_packs":"Q","unit_value_pkr":"Unit value","annual_holding_rate":"Holding rate",
     "constraint_id":"Constraint key","constraint_type":"Kind","entity_id":"Applies to","operator":"<=, >=, =","value":"Limit","unit":"Unit","rationale":"Why","scenario_id":"Scenario key","scenario_name":"Name","fuel_price_multiplier":"Diesel multiplier","demand_multiplier":"Demand multiplier","outage_plant":"Plant lost","outage_months":"Months","unavailable_dc":"DC lost","volume_discount":"1 = discount on","description":"Description"}
    out="# Data dictionary\nAll quantities are in finished packs, money in PKR. Distribution carries finished goods only.\n"
    for t,(grain,key) in D.items():
        df=pd.read_csv(DATA/f"{t}.csv")
        out+=f"\n## {t}.csv\nGrain: {grain}. Key: `{key}`. Rows: {len(df):,}.\n\n"+md_table(pd.DataFrame([(c,str(df[c].dtype),desc.get(c,"")) for c in df.columns],columns=["column","type","meaning"]))+"\n"
    out+="\n## outputs/fact_lane_month.csv (dashboard-ready fact)\nGrain: month x lane (echelon, origin, destination). Additive: shipments, ordered/shipped/damaged packs, freight, tonne-km, delivered/on-time/in-full/OTIF counts, vehicle capacity (primary). Ratios must be computed after summing. Never add primary and secondary packs: they are the same goods on two legs.\n"
    w("data_dictionary.md",out)
    # ---------------- ERD
    erd="""erDiagram
 NODES ||--o{ LANES : "origin / destination"
 LANES ||--|| FREIGHT_RATES : "priced by"
 LANES ||--o{ SHIPMENTS : carries
 NODES ||--o{ DEMAND_MONTHLY : "zone demand"
 NODES ||--o| SUPPLY : "plant"
 NODES ||--o| DC_COSTS : "DC site"
 NODES ||--o{ INVENTORY_PARAMS : "stock at"
 NODES ||--o{ CONSTRAINTS : "limits"
 FUEL_INDEX ||--o{ SHIPMENTS : "month"
 SCENARIOS }o..o{ NODES : "outage / loss"
 NODES { string node_id PK
  string node_type
  float latitude
  float longitude }
 LANES { string lane_id PK
  string origin_id FK
  string destination_id FK
  int road_km
  int lead_time_days }
 FREIGHT_RATES { string lane_id PK
  float pkr_per_unit_total }
 SHIPMENTS { string shipment_id PK
  string lane_id FK
  date dispatch_date
  int shipped_qty
  float freight_pkr
  int otif }
 DEMAND_MONTHLY { string month PK
  string zone_id PK
  string sku PK
  int unconstrained_demand }
 SUPPLY { string plant_id PK
  int production_capacity }
 DC_COSTS { string dc_id PK
  int fixed_cost_pkr_month }
 INVENTORY_PARAMS { string sku PK
  string location_id PK
  float safety_stock_packs }
 CONSTRAINTS { string constraint_id PK
  string entity_id }
 FUEL_INDEX { string month PK
  float fuel_index }
 SCENARIOS { string scenario_id PK }
"""
    (DOC/"ERD.mmd").write_text(erd)
    subprocess.run(["mmdc","-i",str(DOC/"ERD.mmd"),"-o",str(DOC/"ERD.png"),"-s","2","-b","white"],check=True,capture_output=True)
    # ---------------- wireframes
    from playwright.sync_api import sync_playwright
    def frame(t,blocks):
        h=f"<div style='border:2px solid #333;padding:10px;width:420px'><b>{t}</b><div style='font-size:10px;color:#a00'>{LABEL}</div>"
        h+="<div style='border:1px dashed #666;margin:6px 0;padding:6px'>Slicers</div><div style='border:1px dashed #666;padding:6px'>KPI tiles</div>"
        h+="<div style='display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px'>"+"".join(f"<div style='border:1px solid #888;height:70px;padding:6px;font-size:12px'>{b}</div>" for b in blocks)+"</div><div style='border:1px solid #888;margin-top:6px;padding:6px'>Insight | Recommendation</div></div>"
        return h
    html="<body style='font-family:Arial;display:flex;gap:16px;padding:16px;width:1340px'>"+frame("Distribution Manager",["OTIF trend","Cost/t-km trend","Lane cost","Fleet utilisation","Shipments by zone","Breaches","Lane exceptions","Late shipments"])+frame("COO",["Flow map","DC/plant utilisation","Monthly trend","Bottlenecks","Scenario chart","Scenario table","DC-loss matrix"])+frame("CEO",["Footprint","Cost by plan","Saving trend","Cost vs service","Cost-to-serve","Resilience","Top-five sensitivity","Reversal tests","Risk register"])+"</body>"
    with sync_playwright() as p:
        b=p.chromium.launch(); html=html.replace("display:flex;","display:flex;align-items:flex-start;"); pg=b.new_page(viewport={"width":1380,"height":600},device_scale_factor=2); pg.set_content(html); pg.screenshot(path=str(DOC/"dashboard_wireframes.png"),full_page=True); b.close()
    # ---------------- KPI, validation
    w("KPI_catalogue.md","# KPI catalogue\n\n"+md_table(load("kpi_catalogue")))
    hc=load("hand_check_instance"); br=load("freight_bridge"); br2=load("freight_bridge_primary"); inf=load("infeasibility_tests")
    w("validation_report.md",f"""# Validation report
**{(vr.result=='PASS').sum()} of {len(vr)} executed tests passed** (code/s03_validate.py).

{md_table(vr.fillna(''))}

## Hand-checked small instance
1 plant, 2 DCs (A, B), 3 zones with demand 100 / 200 / 150. Inbound cost A 2, B 5; handling 1; outbound A (3, 6, 9), B (8, 4, 2); fixed A 500, B 450. Each zone takes the cheaper open DC.

{md_table(hc)}

The minimum equals the solver result.

## Freight cost reconciliation: model to shipment ledger (planning year)
Secondary:
{md_table(br)}

Primary:
{md_table(br2)}

Minimum charges are in the shipment ledger but not in the optimiser's linear rates. Their effect on each plan:

{md_table(memo.fillna(''))}

## Infeasibility tests (reported as found)
{md_table(inf.fillna('-'))}

## Not verified
- The workbook formulas were recalculated in LibreOffice, not Microsoft Excel. Excel Solver was not run; its sheets hold the Python solution and satisfy the constraints as formulas.
- PivotTables were built with LibreOffice and not opened in desktop Excel.""")
    w("three_checks.md",f"""# Three independently checked calculations
Each is a live formula block on the workbook sheet **Three_Checks**; all show PASS after recalculation.

1. **Karachi DC safety stock.** SS = 2.0537 x sqrt(8.15 x 328.93^2 + 743.66^2 x 1.49^2) = about 2,983 packs. Assignment 1 reported 2,981 (the gap is input rounding); the network model gives 2,985 (0.1% higher).
2. **Korangi to Lahore freight.** Haversine 1,005 km x 1.20 = 1,206 km. PKR/pack = 0.60 + 60 x 0.125/1000 x 1,206 = 9.645, equal to the rate card.
3. **Stage 1 saving as a bridge.** Peshawar fixed cost avoided PKR 1,140,000, less extra freight (secondary 107,915; primary 18,898), plus handling 7,705 and holding 8,312 = **PKR {S.annual_saving_vs_asis_pkr:,.0f}**, equal to the difference between the two plan totals.""")
    w("formulation.md",f"""# Model formulation
Sets: plants p (2), DC sites j (6), zones k (13). Planning year Dec 2025 - Nov 2026.

## As-is dispatch rules
- R1 four DCs stock Surbex-Z (KHI, LHE, ISB, PEW).
- R2 each zone is served by its Assignment 1 regional DC.
- R3 if that DC is lost the zone moves to Karachi (to Lahore if Karachi is lost).
- R4 Korangi supplies; Landhi takes its contract minimum plus any overflow.
- R5 demand above peak DC or plant capacity is unmet.
- Shipment history: three order lines per distributor per week; weekly lot-for-lot replenishment, about 5% of trips from Landhi.

## Transportation LP (fixed footprint)
min Σ (v_p + f_pj) x_pj + Σ (h_j + g_jk) z_jk
- Σ_j z_jk = D_k (demand); Σ_p x_pj = Σ_k z_jk (flow balance)
- φ Σ_j x_pj ≤ 12 Cap_p; Σ_j x_pj ≥ 12 Min_p
- φ Σ_k z_jk ≤ 12 Thr_j; z_jk = 0 if the lane breaches the zone window; x, z ≥ 0
- φ = peak month / average month = {meta['peak_factor']:.3f}

## Location-allocation MILP
Adds o_j ∈ {{0,1}} (open) and y_jk ∈ {{0,1}} (single sourcing):

min Σ (v_p + f_pj) x_pj + Σ (h_j + g_jk) D_k y_jk + Σ (12 F_j + H̃_j) o_j
- Σ_j y_jk = 1; y_jk ≤ o_j; φ Σ_k D_k y_jk ≤ 12 Thr_j o_j; plus the LP supply constraints.
- H̃_j is a linear estimate of holding cost. Exact safety stock is concave (square root), so the MILP result is **verified by solving every one of the 63 DC subsets and costing each exactly**.
- Volume-discount scenario adds a binary per primary lane.
- Disruptions allow unmet demand (penalty = lost margin) and out-of-window service (soft penalty).
- Single-DC-loss response, identical for every design: re-optimise and activate the best one unused site as a standby.
- Solver: PuLP 2.9 with CBC, relative gap 0.02% on network cost, 3-second limit per solve. The constant production base is left out of the objective.

## Inventory link (Assignment 1)
SS_j = z sqrt(L_j σ_j² + d_j² σ_L²); σ_j² = Σ zone variances (A1 pool variance split by demand share). Cycle stock Q/2 with Q = min(EOQ, 12 days), rounded up to 100. Holding = (Q/2 + SS) x 130 x 22%. Candidate Multan uses Lahore lead time; Sukkur uses Karachi.
The network plan assumes the Assignment 1 **recommended** inventory policy; the shipment history reflects the **current** policy (hence short shipments).

## Freight, lead time, service
Rate/pack = terminal charge + tariff/t-km x 0.125/1000 x road km. Fuel: rate x (1 + {FUEL_SHARE} x (fuel multiplier - 1)). Road km = haversine x {CIRCUITY}. Lead days = 1 + ceil(km/{KM_PER_DAY}). Expected on-time uses the generator's assumed delay probability and is not observed performance.""")
    # ---------------- results summary
    t=ps.reset_index()[["plan","open_dcs","network_cost_pkr","total_landed_pkr","network_cost_per_pack","landed_cost_per_pack","annual_saving_vs_asis_pkr","service_within_window","expected_on_time","avg_dc_zone_km"]].round(3)
    s5=sc[["scenario_id","scenario","design","response","economic_cost_pkr","network_cost_pkr","fill_rate","service_within_window","open_dcs"]].round(3)
    top=sens[sens["rank"]<=5][["design","rank","parameter","low_multiplier","high_multiplier","saving_low_pkr","saving_base_pkr","saving_high_pkr"]].round(2)
    bom=load("bom_conversions"); mat=load("bom_material_requirements")[["component_id","component","uom","lead_time_days","peak_month_requirement","outage_prebuild_12000_packs"]].round(1)
    w("results_and_scenarios.md",f"""# Results, scenarios and sensitivity
## Plans
{md_table(t)}

Re-allocating flows on the same four DCs (LP) saves only PKR {ps.annual_saving_vs_asis_pkr.iloc[1]:,.0f}: the as-is zone assignment is already close to least cost. Savings come from the footprint.

## Scenarios (baseline vs improved decision)
{md_table(s5)}

Full list of single-DC losses: outputs/dc_loss_matrix.csv.

## Top-five assumption sensitivity
{md_table(top)}

## What reverses the footprint
{md_table(rev.fillna('-'))}

## Trade-offs and risks
- Fewer DCs: lower fixed cost, longer last leg ({A.avg_dc_zone_km:.0f} km as-is, {S.avg_dc_zone_km:.0f} km Stage 1, {O.avg_dc_zone_km:.0f} km optimum) and slightly lower expected on-time.
- Resilience: fewer DCs leave fewer fallbacks. Loss of Karachi is the worst case for the three-DC designs.
- Stage 1 rule is managerial, not purely mathematical: Karachi + Lahore + Peshawar is cheaper than Stage 1 on assumed costs, but it closes the Islamabad site, a real Abbott warehouse whose shared cost may not be released.

## BOM v1.0 linkage
{md_table(bom)}

Material check for the outage pre-build and peak month (BOM v1.0 net requirement incl. scrap):
{md_table(mat)}

Material availability is checked here, not constrained inside the optimiser. The longest lead time is 45 days, so pre-build materials should be ordered in December 2026 to be ready for Ramadan 2027 (expected from about early February).""")
    w("limitations.md",f"""# Limitations
1. Not company data. Volume, flows, costs, capacities and service levels are assumed or synthetic.
2. Real Surbex-Z volume is probably much larger than modelled ({A.demand_packs:,.0f} packs/year) given 21.4 million annual prescriptions.
3. The saving is driven almost entirely by assumed DC fixed costs. A shared multi-product warehouse may release none of the allocated cost.
4. "Closing" a DC means no longer stocking Surbex-Z there, not closing an Abbott building.
5. One product; no truck sharing or consolidation benefit across Abbott's portfolio is modelled.
6. Annual single-period MILP with a peak factor; no month-by-month inventory build except the outage month.
7. Minimum charges are excluded from optimisation (reported as a memo). Order cost is used only to size cycle stock.
8. Distances are straight-line x circuity, not routed. No border, road-closure or temperature-excursion modelling.
9. Single sourcing; only road. Rail excluded by assumption.
10. Demand history embeds Assignment 1 stockouts, which drive the large in-full dips (e.g. March 2026).
11. Delivery-delay probabilities are invented; on-time figures cannot be used as evidence of real performance.
12. Disruption responses assume the Landhi second shift, materials and standby sites can be arranged.
13. One-off costs and payback are rough and undiscounted.""")
    w("real_data_needed.md",f"""# Real company data needed to validate the decision
| Data | Why | Decision it could change |
|---|---|---|
| Surbex-Z packs by distributor and month (24+ months, incl. unfilled orders) | Real volume and seasonality | Whether any DC is worth removing |
| Which warehouses stock Surbex-Z; space, staff, lease and third-party contracts | True avoidable fixed cost | Stage 1 saving (main driver) |
| Freight contracts, invoices, minimum charges, vehicle types | Real lane rates | Footprint and consolidation case |
| Actual routes, transit times, delivery promises | Service windows | Feasibility of serving Peshawar from Islamabad |
| Order, dispatch and proof-of-delivery timestamps | Real OTIF | Pilot baseline and exit criteria |
| DC throughput and storage capacity across all products | Real spare capacity | Whether Islamabad can absorb the volume |
| Line capacity at Korangi and Landhi capability / DRAP licence | Outage response | Plant-outage plan |
| Temperature requirements and cold-chain audit results | Vehicle and DC constraints | Mode and lane feasibility |
| Exit and set-up costs | Payback | Timing |""")
    shipped=len(pd.read_csv(DATA/"shipments.csv",usecols=["shipment_id"]))
    w("AI_use_log.md",f"""# AI-use log
Tool: Claude (Anthropic). It wrote the code, ran it in its own cloud environment, and drafted the documents, 3-6 December 2026.
**The student has not yet independently run or reviewed this work. Complete the last section before submitting.**

## Prompts
1. "Please tell me what outputs are required by this assignment?" (with the assignment PDF)
2. "let's start with milestone 3. produce all the required outputs. make sure it is of high quality. the dashboards should be interactive and made on web browser. make sure to add images of those dashboards separately. Provide everything in a zip file" (with the Assignment 1 zip; sent again the next day to resume)
3. "ok, but the dashboards are weird, they have three things coo and other listed on them but when i click its not working, please make the dashboards beautiful, propely interactive and exactly the way as required"
4. "but didnt the assignment want 3 separate dashboards, please do that if that is what was required"
5. "dont connect the three dashboards"

The assignment's sample prompt asks for clarifying questions and approval between phases. That did not happen: the AI made the design choices itself. They are listed in assumptions_register.csv and need student approval.

## Errors found and corrected
| # | Problem observed | How it was found | Correction |
|---|---|---|---|
| 1 | Four-DC LP infeasible: Sukkur zone could not be reached within 2 days | Solver status not Optimal | Window changed to 3 days (a modelling choice made after seeing infeasibility); the 2-day test is kept and reported |
| 2 | As-is rules crashed when Karachi DC was removed (fallback pointed to itself) | Runtime KeyError | Fallback to Lahore |
| 3 | Response label parsed as a DC name, giving an invalid lane | Runtime KeyError | Parsing fixed |
| 4 | Reversal tests ran past 10 minutes | Timeout | Constant production cost removed from objective; gap and time limit set |
| 5 | Excel safety-stock check failed | Check showed FAIL | Cause was 2-decimal rounding of Assignment 1 inputs; tolerance set to 0.1% |
| 6 | "DC unavailable" compared a different worst case for as-is than for the new designs | Review of dashboard chart | Worst case now defined as highest cost after the response |
| 7 | Material requirements multiplied by 30 twice | Implausible kilograms | BOM values are per pack; assertion added |
| 8 | Scenario table showed outage as cheaper than base | Dashboard review | Table now compares cost including forgone sales |
| 9 | "One DC lost" gave the new designs a standby site but not the current network, flattering the recommendation | Review of scenario matrix | Every design now gets the same standby rule |
| 10 | Action plan timed to a March peak although Ramadan 2027 falls about a month earlier | Review of recommendation | Material orders moved to December 2026 |
| 11 | Dashboard buttons for the other two views did not work for the student | Student reported it, 6 Dec | Navigation buttons removed at the student's request, so the three dashboards are separate files; restyled, with click-to-filter and sortable tables |
| 12 | Capacity-breach column showed a typed-in 0 instead of a calculation | Review while fixing the dashboards | Counted from shipment quantity against vehicle capacity |
| 13 | Chart title clipped; zone shipments, breaches, cost-to-serve and resilience views missing | Screenshot review against the brief | Added |

## Code changes
All code is new for this milestone (code/), except chart.umd.js (Chart.js library) reused from Assignment 1.

## Student verification (to complete)
- [ ] Ran `python code/run_all.py` myself
- [ ] Opened the Annual Report and confirmed pages 8, 18, 31, 106
- [ ] Ran Excel Solver, imported the Power Query scripts, added slicers
- [ ] Re-did the three checks by hand
- [ ] My own further prompts and corrections:""")
    # ---------------- Power Query
    pq='''// Surbex-Z network: Power Query (M) scripts. Create each as: Data > Get Data > From Other Sources > Blank Query > Advanced Editor.
// First create a parameter query named DataFolder (text), e.g. "C:\\\\M3\\\\data\\\\"   (end with a backslash)

// ---- query: fnCsv
(file as text) as table =>
    Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & file), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true])

// ---- query: Lanes
let S = fnCsv("lanes_and_distances.csv"),
    T = Table.TransformColumnTypes(S,{{"lane_id",type text},{"road_km",Int64.Type},{"feasible",Int64.Type},{"lead_time_days",Int64.Type}},"en-US")
in T

// ---- query: Rates
let S = fnCsv("freight_rates.csv"),
    T = Table.TransformColumnTypes(S,{{"lane_id",type text},{"pkr_per_unit_total",type number},{"truck_capacity_packs",Int64.Type},{"minimum_charge_pkr",type number}},"en-US")
in T

// ---- query: Shipments
let S = fnCsv("shipments.csv"),
    T = Table.TransformColumnTypes(S,{{"shipment_id",type text},{"dispatch_date",type date},{"promised_date",type date},{"delivered_date",type date},{"ordered_qty",Int64.Type},{"shipped_qty",Int64.Type},{"damaged_qty",Int64.Type},{"freight_pkr",type number},{"on_time",type number},{"in_full",type number},{"otif",type number},{"chargeable_tonne_km",type number}},"en-US"),
    Blank = Table.ReplaceValue(T,"",null,Replacer.ReplaceValue,{"delivered_date"}),   // open shipments are KEPT
    M = Table.AddColumn(Blank,"month", each Date.ToText([dispatch_date],"yyyy-MM"), type text),
    Z = Table.AddColumn(M,"zone_id", each if [echelon]="secondary" then [destination_id] else null, type text),
    DC = Table.AddColumn(Z,"dc_id", each if [echelon]="secondary" then [origin_id] else [destination_id], type text)
in DC

// ---- query: Demand
let S = fnCsv("demand_monthly.csv"),
    T = Table.TransformColumnTypes(S,{{"month",type text},{"zone_id",type text},{"unconstrained_demand",Int64.Type},{"fulfilled_demand",Int64.Type},{"seasonality_index",type number}},"en-US")
in T

// ---- query: Supply
let S = fnCsv("supply.csv"), T = Table.TransformColumnTypes(S,{{"production_capacity_packs_month",Int64.Type},{"variable_cost_pkr_per_pack",type number},{"minimum_commitment_packs_month",Int64.Type}},"en-US") in T

// ---- query: DCCosts
let S = fnCsv("dc_costs.csv"), T = Table.TransformColumnTypes(S,{{"fixed_cost_pkr_month",Int64.Type},{"handling_cost_pkr_per_pack",type number},{"throughput_capacity_packs_month",Int64.Type}},"en-US") in T

// ---- query: Service
let S = fnCsv("constraints.csv"), F = Table.SelectRows(S, each [constraint_type]="service_window"),
    T = Table.TransformColumnTypes(F,{{"value",Int64.Type}},"en-US"),
    R = Table.SelectColumns(Table.RenameColumns(T,{{"entity_id","zone_id"},{"value","window_days"}}),{"zone_id","window_days"})
in R

// ---- query: ShipmentModel   (many-to-one joins only, so rows and quantities do not inflate)
let J1 = Table.NestedJoin(Shipments,{"lane_id"},Lanes,{"lane_id"},"L",JoinKind.LeftOuter),
    E1 = Table.ExpandTableColumn(J1,"L",{"lead_time_days","mode"}),
    J2 = Table.NestedJoin(E1,{"lane_id"},Rates,{"lane_id"},"R",JoinKind.LeftOuter),
    E2 = Table.ExpandTableColumn(J2,"R",{"pkr_per_unit_total","truck_capacity_packs"}),
    J3 = Table.NestedJoin(E2,{"zone_id"},Service,{"zone_id"},"S",JoinKind.LeftOuter),
    E3 = Table.ExpandTableColumn(J3,"S",{"window_days"}),
    J4 = Table.NestedJoin(E3,{"dc_id"},DCCosts,{"dc_id"},"C",JoinKind.LeftOuter),
    E4 = Table.ExpandTableColumn(J4,"C",{"handling_cost_pkr_per_pack"}),
    Check = if Table.RowCount(E4) = Table.RowCount(Shipments) then E4 else error "Join inflated rows"
in Check

// ---- query: ZoneMonth   (demand vs shipments: aggregate shipments BEFORE joining)
let A = Table.Group(Table.SelectRows(Shipments, each [echelon]="secondary"), {"month","zone_id"}, {{"shipped", each List.Sum([shipped_qty]), Int64.Type},{"freight", each List.Sum([freight_pkr]), type number}}),
    J = Table.NestedJoin(Demand,{"month","zone_id"},A,{"month","zone_id"},"A",JoinKind.LeftOuter),
    E = Table.ExpandTableColumn(J,"A",{"shipped","freight"})
in E

// ---- query: PlantSupply   (primary shipments by plant and month with capacity)
let A = Table.Group(Table.SelectRows(Shipments, each [echelon]="primary"), {"month","origin_id"}, {{"dispatched", each List.Sum([shipped_qty]), Int64.Type}}),
    J = Table.NestedJoin(A,{"origin_id"},Supply,{"plant_id"},"P",JoinKind.LeftOuter),
    E = Table.ExpandTableColumn(J,"P",{"production_capacity_packs_month"})
in E
'''
    (ROOT/"excel"/"PowerQuery_M_scripts.txt").write_text(pq)
    w("PowerQuery_PivotTable_Solver_guide.md","""# Power Query, PivotTable, slicer and Solver steps (about 20 minutes in desktop Excel)
These queries are supplied as scripts. They are **not** embedded in the workbook and have not been executed in Excel.

## Power Query
1. Open `excel/MGT353_M3_Network_SurbexZ.xlsx`.
2. Data > Get Data > Launch Power Query Editor. New parameter `DataFolder` = full path of the `data` folder, ending in a backslash.
3. For each block in `excel/PowerQuery_M_scripts.txt`: New Source > Blank Query > Advanced Editor > paste, and name it as shown.
4. Close & Load To: ShipmentModel, ZoneMonth, PlantSupply as connection + Data Model; others connection only.
5. Check: ShipmentModel has the same row count as shipments.csv. Screenshot Applied Steps as evidence.

## Measures (Data Model)
- Freight := SUM(ShipmentModel[freight_pkr])
- CostPerTkm := DIVIDE([Freight], SUM(ShipmentModel[chargeable_tonne_km]))
- OTIF := DIVIDE(SUM(ShipmentModel[otif]), CALCULATE(COUNTROWS(ShipmentModel), ShipmentModel[status]="Delivered"))

## PivotTables and slicers
`excel/MGT353_M3_Pivot_Analysis.xlsx` holds four PivotTables. Click inside one > PivotTable Analyze > Insert Slicer > echelon, month, origin_id. Use Report Connections to link a slicer to several pivots.

## Solver
1. File > Options > Add-ins > Solver Add-in.
2. Open sheet Solver_LP > Data > Solver. Objective, variables and constraints are pre-filled; engine Simplex LP > Solve > Keep.
3. Repeat on Solver_MILP (set Integer Optimality to 0% under Options).
4. To prove Solver works, set the yellow cells to 0 first, then solve. If the model does not appear, enter it using docs/formulation.md.
5. Expected LP objective: the value already shown. The MILP objective differs slightly from the exact plan cost because holding is linearised.""")
    w("GitHub_upload_steps.md",f"""# Publishing to GitHub (not done yet)
The README and recommendation cite {GITHUB}. **That link will not work until you upload.**
1. Open {REPO} > Add file > Upload files.
2. Drag in a folder named `03-Network` containing everything in this package.
3. Commit, then open the link above in a private window to confirm it is public.
4. Paste the same URL into the LMS submission.""")
    recommendation(ps,sc,rev,memo,meta)
    master_prompt()
    print("docs built")

def master_prompt():
    w("AI_master_prompt_filled.md","""# Assignment master prompt with the brackets filled in
Prepared for the record. This text was **not** the prompt actually typed; the real prompts are in AI_use_log.md.

Act as a distribution network optimisation consultant, operations researcher and Python engineer. Company **Abbott Laboratories (Pakistan) Limited / ABOT**, product **Surbex-Z, 30-tablet pack (SBZ30), BOM v1.0**, UOM **finished pack of 30 tablets (0.0745 kg gross, 0.125 kg chargeable, 48 packs per shipper)**, plant/import nodes **Korangi and Landhi plants, Karachi; Port Qasim (raw materials)**, customer level **distributor, grouped into 13 zones**, regions **Sindh, Balochistan, Punjab, Islamabad region, Khyber Pakhtunkhwa**, planning horizon **24 months of shipments, 36 months of demand**, transaction count **at least 15,000**.

The remaining instructions (evidence pack, candidate DCs, linked synthetic CSVs, provenance tags, LP, MILP, scenarios, sensitivity, dashboards, validation, documentation, phased approval) are as printed in Section 5 of the assignment.
""")
def recommendation(ps,sc,rev,memo,meta):
    from docx import Document
    from docx.shared import Pt,Cm,RGBColor
    from docx.oxml.ns import qn
    A=ps.loc["As-is"]; S=ps.loc["Recommended: Stage 1"]; O=ps.loc["MILP optimum"]
    d=Document(); sec=d.sections[0]
    sec.page_height,sec.page_width=Cm(29.7),Cm(21); sec.top_margin=sec.bottom_margin=Cm(1.5); sec.left_margin=sec.right_margin=Cm(1.8)
    st=d.styles["Normal"]; st.font.name="Arial"; st.font.size=Pt(10); st.paragraph_format.space_after=Pt(4)
    for n,s in (("Heading 1",14),("Heading 2",11)): h=d.styles[n]; h.font.name="Arial"; h.font.size=Pt(s); h.font.color.rgb=RGBColor(0x14,0x21,0x3D); h.paragraph_format.space_before=Pt(7); h.paragraph_format.space_after=Pt(3)
    sec.footer.paragraphs[0].text=LABEL
    for r in sec.footer.paragraphs[0].runs: r.font.size=Pt(8)
    def P(text,b=None):
        p=d.add_paragraph(style=b) if b else d.add_paragraph()
        for i,part in enumerate(text.split("**")): p.add_run(part).bold=bool(i%2)
        return p
    def T(rows,widths):
        t=d.add_table(rows=len(rows),cols=len(rows[0])); t.style="Light Grid Accent 1"
        t.autofit=False
        for gc,wd in zip(t._tbl.tblGrid.findall(qn("w:gridCol")),widths): gc.set(qn("w:w"),str(int(wd*567)))
        for i,row in enumerate(rows):
            for j,v in enumerate(row):
                c=t.cell(i,j); c.text=str(v); c.width=Cm(widths[j]); c.paragraphs[0].paragraph_format.space_after=0
                for r in c.paragraphs[0].runs: r.font.size=Pt(8.5)
    d.add_heading("Management recommendation: Surbex-Z distribution network",1)
    p=P("To: CEO and COO, Abbott Laboratories (Pakistan) Limited (course scenario)   From: Faria Zulfiqar (28774)   Date: 4 December 2026   Course: MGT-353, Milestone 3")
    p=P(f"**{LABEL}**")
    d.add_heading("Decision",2)
    P(f"**Pilot Stage 1: stop stocking Surbex-Z in Peshawar and serve its zones from Islamabad.** Keep Karachi and Lahore. Do not move Lahore stock to Multan yet. On model assumptions Stage 1 saves **{m(S.annual_saving_vs_asis_pkr)} a year ({S.saving_pct_network_cost:.1%} of network cost)** for a one-off {m(S.one_off_cost_pkr)}, simple payback {S.payback_years:.1f} years, with all demand still inside its delivery window.")
    d.add_heading("Options compared (planning year Dec 2025 - Nov 2026)",2)
    rows=[["Plan","Stocking DCs","Network cost","Per pack","Saving","One-off","Expected on-time"]]
    for n,r in ps.iterrows(): rows.append([n,r.open_dcs.replace("DC-","").replace(" | ",", "),m(r.network_cost_pkr),f"{r.network_cost_per_pack:.2f}",m(r.annual_saving_vs_asis_pkr) if r.annual_saving_vs_asis_pkr else "-",m(r.one_off_cost_pkr) if r.one_off_cost_pkr else "-",f"{r.expected_on_time:.1%}"])
    T(rows,[4.0,3.2,2.3,1.4,2.0,1.8,1.9])
    P(f"Network cost = freight, handling, DC fixed and inventory holding; production (about {m(A.production_pkr)}) is the same in every plan. Demand: {A.demand_packs:,.0f} packs. Re-routing across today's four DCs saves almost nothing, so the opportunity is the footprint, not the dispatch rules.")
    d.add_heading("Why not the mathematical optimum",2)
    P(f"The optimiser prefers Karachi, Islamabad and Multan ({m(O.annual_saving_vs_asis_pkr)}). The extra {m(O.annual_saving_vs_asis_pkr-S.annual_saving_vs_asis_pkr)} over Stage 1 needs a further {m(O.one_off_cost_pkr-S.one_off_cost_pkr)} one-off, rests on an assumed gap between Lahore and Multan fixed costs, and moves stock away from the largest market (average last leg {O.avg_dc_zone_km:.0f} km against {S.avg_dc_zone_km:.0f} km). It reverses if Lahore's cost is 30% lower or Multan's 50% higher.")
    P("Stage 1 is also a judgement call: closing Islamabad instead and keeping Peshawar is slightly cheaper on assumed costs. Peshawar is preferred because the Annual Report lists a warehouse in Islamabad but only a sales office in Peshawar.")
    d.add_heading("Service and risk under the five scenarios",2)
    def row(sid,label):
        a=sc[(sc.scenario_id==sid)&(sc.design=="As-is rules")].iloc[-1]; s=sc[(sc.scenario_id==sid)&(sc.design=="Recommended: Stage 1")].iloc[-1]
        return [label,m(a.economic_cost_pkr-s.economic_cost_pkr),f"{s.fill_rate:.1%}",f"{s.service_within_window:.1%}"]
    rows=[["Scenario (with response where relevant)","Stage 1 advantage over as-is","Stage 1 fill rate","Within window"],row("S0","Base"),row("S1","Fuel +15%"),row("S2","Demand +20%"),row("S3","Korangi out for one peak month"),row("S4","Worst single DC lost for a year"),row("S5","Volume freight discount")]
    T(rows,[7.0,4.0,2.6,2.6])
    o=sc[(sc.scenario_id=="S3")&(sc.design=="Recommended: Stage 1")]
    s4=sc[(sc.scenario_id=="S4")&(sc.design=="Recommended: Stage 1")].iloc[-1]
    P(f"The largest risk is not the footprint. If Korangi stops in the peak month, only **{o.iloc[0].outage_month_fill_rate:.0%}** of that month's demand is met; a Landhi second shift plus about 12,000 packs of pre-built stock raises it to **{o.iloc[1].outage_month_fill_rate:.1%}**. The worst single-DC loss for Stage 1 is Karachi: with a standby site at {s4.response.split('standby DC-')[1].replace('SUK','Sukkur')}, demand is still met but only {s4.service_within_window:.0%} arrives within its delivery window.")
    d.add_heading("What would change the recommendation",2)
    for t in ["**Avoidable cost at Peshawar.** The saving is almost entirely fixed cost. If the shared site releases none of it, there is no saving: do not proceed.",
              "**Volume.** Demand 20% above plan with current capacities changes the optimal footprint. Real Surbex-Z volume is probably far larger than modelled; at about seven times the volume (with capacity scaled) Lahore is retained in the optimum.",
              "**Service.** If distributors require next-day delivery, no design here is feasible and the network would need more local stock points.",
              "Freight rate, fuel, holding rate and handling cost did not change the optimal footprint in the ranges tested."]: P(t,"List Bullet")
    d.add_heading("Actions, owners and gates",2)
    T([["When","Action","Owner","Gate"],["Dec 2026","Confirm actual Surbex-Z cost and stock at each site; confirm delivery promises","Distribution Manager + Finance","Avoidable Peshawar cost covers the one-off within 2 years"],
       ["Dec 2026","Order materials and plan the Landhi second shift before the Ramadan 2027 peak, about Feb (longest lead time 45 days)","COO + Procurement","Licence and line capability confirmed"],
       ["Jan - Mar 2027","Pilot: serve Peshawar and Mardan-Swat from Islamabad, retain the site as fallback","Distribution Manager","On-time at least 94%; stop if missed two months running"],
       ["Jan - Mar 2027",f"Pilot one weekly drop per distributor (minimum-charge top-ups modelled to fall from {m(memo.min_charge_topup_pkr[0])} to {m(memo.weekly_consolidation_topup_pkr_asis[0])})","Distribution Manager","Distributor agreement; no rise in stockouts"],
       ["Apr 2027","Decide on full Stage 1; re-run the model with real data before any Multan move","CEO","Pilot results"]],[2.6,7.2,3.2,3.8])
    d.add_heading("Real data needed before committing",2)
    P("Surbex-Z shipments and unfilled orders by distributor; site-level space, staff and lease costs; freight contracts and invoices; actual transit times and delivery promises; capacity across all products at Islamabad; Korangi and Landhi line capability.")
    P(f"Model, data and dashboards: {GITHUB}")
    path=DOC/"Management_Recommendation.docx"; d.save(path)
    subprocess.run(["soffice","--headless","--convert-to","pdf","--outdir",str(DOC),str(path)],check=True,capture_output=True)
if __name__=="__main__": main()
