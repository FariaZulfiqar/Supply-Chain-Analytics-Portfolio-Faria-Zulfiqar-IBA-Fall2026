import pandas as pd, numpy as np, glob, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from params import *
O="../data/"; DOC="../docs/"; BM="../00_BOM/"
sc=pd.read_csv(O+"scenario_results.csv"); val=pd.read_csv(O+"validation_report.csv"); pa=pd.read_csv(O+"policy_analysis.csv"); be=pd.read_csv(O+"breakeven.csv")
b=sc[(sc.scenario=="Base case")&(sc.policy=="Baseline")].iloc[0]; i=sc[(sc.scenario=="Base case")&(sc.policy=="Improved")].iloc[0]
lt=sc[(sc.scenario=="Lead time +30%")]; ltb=lt[lt.policy=="Baseline"].iloc[0]; lti=lt[lt.policy=="Improved"].iloc[0]
# ---------- ERD
def box(ax,x,y,t,fields,w=2.6):
    h=0.28*(len(fields)+1.3); ax.add_patch(FancyBboxPatch((x,y-h),w,h,boxstyle="round,pad=0.02",fc="#eef4ff",ec="#14213d"))
    ax.text(x+0.08,y-0.25,t,fontsize=8.5,weight="bold",color="#14213d")
    for k,f in enumerate(fields): ax.text(x+0.08,y-0.55-0.27*k,f,fontsize=7)
    return (x+w/2,y-h/2)
fig,ax=plt.subplots(figsize=(15,9)); ax.set_xlim(0,15); ax.set_ylim(0,9); ax.axis("off")
pos={}
pos["prod"]=box(ax,0.2,8.8,"product_master / bom_lines",["PK sku, component_id","bom_id, version","quantity_per_parent","net_requirement"])
pos["mat"]=box(ax,0.2,6.4,"material_master",["PK component_id","supplier_id (FK)","MOQ, lot, shelf_life","unit_cost_PKR"])
pos["sup"]=box(ax,0.2,4.0,"suppliers_and_lead_times",["PK supplier_id+material","promised vs actual LT","reliability"])
pos["loc"]=box(ax,0.2,2.0,"sites_and_locations",["PK location_id","type, region, capacity"])
pos["cp"]=box(ax,5.0,8.8,"costs_and_policy",["PK sku+location","unit value, S, h","MOQ, lot","current/recommended ROP, Q"])
pos["dem"]=box(ax,5.0,6.4,"demand_daily",["PK date+sku+location","gross, fulfilled, lost","returns, promo, season","stockout_flag"])
pos["inv"]=box(ax,5.0,3.9,"inventory_daily",["PK date+sku+location","opening, receipts, issues","adjustments, closing","inv. position, on-order, backorders"])
pos["ord"]=box(ax,9.8,8.8,"replenishment_orders",["PK order_id","FK sku+location, supplier_id","pr/approval/expected/actual","partial, status (open kept)"])
pos["exc"]=box(ax,9.8,6.2,"exceptions",["date, sku, location (FK)","type: stockout/expiry/damage/","cycle count/emergency/obsolete"])
pos["fact"]=box(ax,9.8,3.7,"fact_daily_dashboard",["grain: date x sku x location","= demand JOIN inventory (1:1)","JOIN policy (m:1)"],w=3.4)
pos["pa"]=box(ax,9.8,1.6,"policy_analysis",["per SKU-location: d, sd, L, sigmaL","Z, SS, ROP, EOQ, ABC/XYZ","action"],w=3.4)
for a,c in [("prod","mat"),("mat","sup"),("cp","dem"),("dem","inv"),("cp","ord"),("inv","fact"),("dem","fact"),("cp","pa"),("loc","cp"),("ord","exc"),("sup","ord")]:
    ax.annotate("",xy=pos[c],xytext=pos[a],arrowprops=dict(arrowstyle="-|>",color="#8b95a5",lw=1))
ax.set_title("ERD - Surbex-Z inventory dataset (SYNTHETIC). Keys: sku + location (+date). "+LABEL,fontsize=9); plt.savefig(DOC+"ERD.png",dpi=130,bbox_inches="tight"); plt.close()
# ---------- process flow
fig,ax=plt.subplots(figsize=(15,4.2)); ax.axis("off"); ax.set_xlim(0,15); ax.set_ylim(0,4)
st=[("Dispensing\n& weighing\nM01-M07","EQ01"),("Sifting &\nblending","EQ02"),("Compression\n(punch & die M11)","EQ03"),("Film coating\nM07","EQ04"),("Counting &\nbottling M08","EQ05"),("Induction seal\n& cap M09","EQ06"),("Labelling &\ncartoning M10","EQ07"),("QA release\n(~3 d hold)","QA")]
for k,(t,e) in enumerate(st):
    x=0.2+k*1.82; ax.add_patch(FancyBboxPatch((x,1.4),1.55,1.5,boxstyle="round,pad=0.03",fc="#e8f6f4",ec="#0b7a75")); ax.text(x+.78,2.15,t,ha="center",va="center",fontsize=8); ax.text(x+.78,1.55,e,ha="center",fontsize=7,color="#5b6678")
    if k<7: ax.annotate("",xy=(x+1.8,2.15),xytext=(x+1.57,2.15),arrowprops=dict(arrowstyle="-|>"))
ax.text(7.5,3.6,"Surbex-Z 30s - ILLUSTRATIVE process map (ASSUMED stages; site Korangi, Karachi is REAL per ABOT annual report)",ha="center",fontsize=10,weight="bold")
ax.text(7.5,0.7,"Machines and spares link to the BOM only through equipment_material_links.csv (M11 punch & die set issued by tablet-press wear), not as product ingredients.",ha="center",fontsize=8.5)
plt.savefig(BM+"process_flow.png",dpi=130,bbox_inches="tight"); plt.close()
# ---------- wireframes
fig,axs=plt.subplots(1,3,figsize=(15,6))
specs=[("Inventory Manager",[("Slicers: period | policy | group | ABC | XYZ | detail item",0,.92,1,.07),("KPI x7",0,.82,1,.08),("Stock vs ROP lines",0,.5,.65,.3),("ABC/XYZ matrix",.67,.5,.33,.3),("Stockout days by item",0,.27,.5,.21),("Supplier LT reliability",.52,.27,.48,.21),("Reorder alert table",0,.05,1,.2)]),
("COO",[("Slicers: period | policy | site",0,.92,1,.07),("KPI x7",0,.82,1,.08),("Weekly fill rate",0,.52,.65,.28),("Root-cause doughnut",.67,.52,.33,.28),("Interruptions by input",0,.3,.5,.21),("Inventory by site",.52,.3,.48,.21),("Exceptions | open orders | insight | rec.",0,.03,1,.25)]),
("CEO",[("Slicers: trend period | scenario",0,.92,1,.07),("KPI x7",0,.82,1,.08),("Inventory value trend",0,.52,.55,.28),("Cost stack",.57,.52,.43,.28),("Service vs cash",0,.27,.45,.23),("Scenario table",.47,.27,.53,.23),("Sensitivity | insight | recommendation",0,.03,1,.22)])]
for a,(t,bl) in zip(axs,specs):
    a.set_xlim(0,1); a.set_ylim(0,1); a.axis("off"); a.set_title(t+" dashboard wireframe",fontsize=10)
    for (n,x,y,w,h) in bl: a.add_patch(plt.Rectangle((x,y),w-.01,h-.01,fc="#f4f6f9",ec="#14213d")); a.text(x+.01,y+h/2,n,fontsize=7,va="center")
fig.suptitle(LABEL,fontsize=8); plt.savefig(DOC+"dashboard_wireframes.png",dpi=130,bbox_inches="tight"); plt.close()
# ---------- data dictionary
desc={"date":"Calendar date (YYYY-MM-DD)","sku":"SBZ30 finished pack or material id M01-M11","location":"DC-* (finished goods) or PLANT-RM/PM/MRO","bom_version":"Approved BOM version (1.0)","uom":"Unit of measure: pack, kg, each",
"gross_demand":"Unconstrained demand: FG = customer/distributor demand; materials = requirement released with approved production orders (BOM x net requirement)","fulfilled_demand":"FG: shipped first time; materials: issued to production","lost_sales":"FG unmet demand not backordered + cancelled backorders","returns":"Units returned (70% restocked)","promotion_uplift":"Promotion multiplier (1 = none)","seasonality_index":"Seasonal x Ramadan multiplier","stockout_flag":"1 if unmet demand (FG) or production blocked by this input",
"unfilled_requirement":"Materials: released-but-unissued requirement (FG: 0)","opening_stock":"Stock at day start","receipts":"Supplier/plant receipts (+70% of returns for FG)","issues":"Shipments (FG) or production issues (materials)","adjustments":"Cycle-count, damage, expiry, obsolescence (signed)","closing_stock":"opening + receipts - issues + adjustments","inventory_position":"closing + on_order - backorders",
"allocated_stock":"min(on hand, backorders)","on_order":"Open order quantity not yet received","backorders":"FG backorders; materials: unissued released requirement","aged_gt_90d":"Quantity in FIFO lots older than 90 days","closing_value_PKR":"closing_stock x unit value","order_id":"PO-/EM-(emergency)/ST- (stock transfer) id","order_type":"PO, EMERG or STO","pr_date":"Purchase requisition / order date","approval_date":"Approval = PO date","ordered_qty":"Quantity ordered","expected_date":"Promised receipt date","first_receipt_date":"First (possibly partial) receipt","actual_receipt_date":"Final receipt date; blank = open","lead_time_days_actual":"Calendar days: PO date (STO: order date) to final receipt","partial_delivery":"1 if delivered in parts","status":"Received / Partially received / Open",
"current_ROP":"Planner rule-of-thumb reorder point (baseline)","recommended_ROP":"Calibrated ROP (training window)","recommended_Q":"EOQ within MOQ, lot, shelf-life, campaign cap","exception_type":"stockout, expiry, damage, cycle_count_variance, emergency_purchase, obsolescence","policy":"Baseline or Improved"}
L=["# Data dictionary\n",LABEL+"\n","All operational records are SYNTHETIC (seed 42). Grain stated per file. Provenance tags: REAL / DERIVED / ASSUMED / SYNTHETIC.\n"]
for f in sorted(glob.glob(O+"*.csv")):
    df=pd.read_csv(f,nrows=3); n=sum(1 for _ in open(f))-1
    L.append(f"\n## {os.path.basename(f)}  ({n:,} rows)\n\n| column | description |\n|---|---|")
    for c in df.columns: L.append(f"| {c} | {desc.get(c,'see name; computed in code/s02_generate.py')} |")
open(DOC+"data_dictionary.md","w").write("\n".join(L))
# ---------- assumptions register
A=[("Pack format","30-tablet HDPE bottle in carton","REAL pack size 30s (marham.pk, derma.pk); bottle/carton ASSUMED","blister pack"),
("Tablet composition","Vit C 500 mg; niacinamide 100; Ca-pantothenate 20; B1 15; B2 15; B6 20; B12 12 mcg; folic 150 mcg; Vit E 30 IU; zinc 22.5 mg (100 mg ZnSO4)","REAL (public product listings, see evidence pack)","label versions differ"),
("Excipients: MCC 150 mg, Mg stearate 8 mg, coating 30 mg","per tablet","ASSUMED","100-250 / 5-12 / 20-40 mg"),
("Retail price PKR 400 / trade price PKR 288","per 30s pack","REAL retail (oladoc.com); trade = 72% ASSUMED","60-80% of retail"),
("Standard cost PKR 130/pack","materials roll-up 102.8 + conversion ~27","DERIVED+ASSUMED","110-150"),
("Demand 700/650/300/200 packs/day at Karachi/Lahore/Islamabad/Peshawar DCs","~1,850/day national","ASSUMED","+-40%"),
("Demand noise","Negative binomial k=10 (CV ~32% at 700/day); Sundays 35% of weekday; winter +12%; Ramadan +10%; 4 promos/yr/DC uplift 1.2-1.4","SYNTHETIC","k 6-20"),
("Supplier lead times","Imports 35-60 d promised, actual ratio 1.10-1.15 with CV 12-25%; 5 disruption windows","ASSUMED / SYNTHETIC","+-30%"),
("Holding rate 22%/yr","cost of capital + storage + insurance + obsolescence","ASSUMED","16%-28%"),
("Order cost","PKR 12,000 imports; 3,500 local; 18,000 FG transfer/campaign; 25,000 OEM tooling","ASSUMED","+-50%"),
("Shortage cost","FG lost margin PKR 158/pack; delayed output PKR 60/pack","DERIVED/ASSUMED","50%-150%"),
("Line capacity","3,600 packs per working day (Mon-Sat), 3% random downtime days","ASSUMED","2,500-6,000"),
("Unmet FG demand","60% lost, 40% backordered; backorders cancel at 12%/day","ASSUMED","40-80% lost"),
("QA release hold","3 calendar days (+0-2) after production; transit 1-3 d","ASSUMED","2-5 d"),
("Tooling (M11)","punch & die life ~7.0M tablets (CV 12%), 60-day OEM lead time, PKR 480,000/set","ASSUMED","5-9M tablets"),
("Carton artwork change on 2025-06-01","stock above 15 days written off","SYNTHETIC event","-"),
("Service targets","High 98% / Medium 95% / Low 90%","Management policy choice","90/95/98 scenarios"),
("Policy calibration","first 12 months only; evaluation on last 24 months","Method (no look-ahead)","-")]
pd.DataFrame(A,columns=["assumption","value","provenance_tag","low_base_high_or_alternative"]).to_csv(DOC+"assumptions_register.csv",index=False)
pd.DataFrame(A,columns=["assumption","value","provenance_tag","range"]).to_csv(BM+"evidence_assumption_register.csv",index=False)
# ---------- evidence pack
EV="""# Public evidence pack - Abbott Laboratories (Pakistan) Limited (ABOT) / Surbex-Z

"""+LABEL+"""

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
"""
open(DOC+"evidence_pack.md","w").write(EV)
open(BM+"evidence_pack_pointer.md","w").write("See ../docs/evidence_pack.md and evidence_assumption_register.csv in this folder.\n")
# ---------- BOM dialogue / approval
_bomtxt=(f"""# BOM discovery - prompt, AI dialogue and approval status

{LABEL}

## Prompt used
The standalone BOM DISCOVERY PROMPT from the Milestone 2 brief (Phases A-E) with inputs: Abbott Laboratories (Pakistan) Limited (PSX: ABOT); Surbex-Z, 30-tablet pack; pharmaceutical (nutritional supplement) sector; Korangi, Karachi plant (assumed site); unit of output = 1,000 finished packs; process = dispensing, blending, compression, film coating, bottling, sealing, cartoning, QA release.

## Dialogue summary (Claude)
- **Phase A evidence:** public product strengths, pack size, price, plant sites located (see ../docs/evidence_pack.md). No clarifying questions were put to the student in this session; defaults were taken and labelled ASSUMED.
- **Phase B-D:** multilevel BOM (3 levels), material/equipment masters, routing, MRO link, cost roll-up and 1,000-pack explosion produced by code/s01_bom.py; checks in bom_validation.csv (no negatives, no circularity, net>=gross, roll-up PKR 102.8 materials/pack).
- **Phase E (STUDENT APPROVAL) - NOT YET DONE.** The brief requires you to review and approve BOM v1.0 before data synthesis. Data in this package was generated from v1.0 to save time; **you must review the ten items below and, if you change the BOM, edit code/params.py and re-run code/run_all.py** (all dependent data regenerates).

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
""")
if not (os.path.exists(BM+"BOM_prompt_and_AI_dialogue.md") and "Student review" in open(BM+"BOM_prompt_and_AI_dialogue.md").read()): open(BM+"BOM_prompt_and_AI_dialogue.md","w").write(_bomtxt)
open(BM+"machine_MRO_map.md","w").write("""# Machine / MRO map
| Equipment | Process step | Spare / MRO | Treatment |
|---|---|---|---|
| EQ03 Rotary tablet press | Compression | M11 punch & die set | Inventory node; issued when cumulative tablets pressed exceed ~7.0M (+/-12%); intermittent demand |
| EQ04 Coating pan | Film coating | Spray nozzle kit (MRO-X1) | Listed, not modelled |
| EQ06 Induction sealer | Sealing | Sealer coil (MRO-X2) | Listed, not modelled |
Machines and services are never BOM ingredients; they link through equipment_material_links.csv.
""")
# ---------- Power Query
files=["demand_daily","inventory_daily","replenishment_orders","costs_and_policy","suppliers_and_lead_times","exceptions","sites_and_locations","product_and_bom","fact_weekly_both_policies"]
M=["// Power Query M. Replace <PATH> with the folder containing the CSVs. Paste each block into a blank query (Data > Get Data > From Other Sources > Blank Query > Advanced Editor).\n"]
for f in files:
    dt={"demand_daily":'{{"date",type date},{"gross_demand",type number},{"fulfilled_demand",type number},{"lost_sales",type number},{"returns",type number},{"promotion_uplift",type number},{"seasonality_index",type number},{"stockout_flag",Int64.Type},{"unfilled_requirement",type number}}',
        "inventory_daily":'{{"date",type date},{"opening_stock",type number},{"receipts",type number},{"issues",type number},{"adjustments",type number},{"closing_stock",type number},{"inventory_position",type number},{"allocated_stock",type number},{"on_order",type number},{"backorders",type number},{"aged_gt_90d",type number},{"closing_value_PKR",type number}}',
        "replenishment_orders":'{{"pr_date",type date},{"approval_date",type date},{"expected_date",type date},{"first_receipt_date",type date},{"actual_receipt_date",type date},{"ordered_qty",type number},{"received_qty",type number},{"lead_time_days_actual",Int64.Type},{"partial_delivery",Int64.Type}}'}.get(f,"{}")
    M.append(f'\n// ---- {f}\nlet\n  Source = Csv.Document(File.Contents("<PATH>\\{f}.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),\n  Hdr = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),\n  Typed = Table.TransformColumnTypes(Hdr,{dt},"en-US")\nin\n  Typed\n')
M.append('\n// ---- fact_inventory (merge demand + inventory 1:1 on date+sku+location; DO NOT merge orders at daily grain - one-to-many)\nlet\n  D = demand_daily, I = inventory_daily,\n  J = Table.NestedJoin(D,{"date","sku","location"},I,{"date","sku","location"},"inv",JoinKind.Inner),\n  X = Table.ExpandTableColumn(J,"inv",{"opening_stock","receipts","issues","adjustments","closing_stock","inventory_position","on_order","backorders","aged_gt_90d","closing_value_PKR"})\nin\n  X\n')
os.makedirs("../excel",exist_ok=True); open("../excel/PowerQuery_M_scripts.txt","w").write("".join(M))
open(DOC+"Power_Query_steps.md","w").write("""# Excel Power Query import and relationship steps
1. Data > Get Data > From File > From Folder (or From Text/CSV per file) > point to /data.
2. Row grain: demand_daily and inventory_daily = date x SKU x location (16,440 rows each); replenishment_orders = one row per order; costs_and_policy = SKU x location; suppliers_and_lead_times = supplier x material.
3. Set types: dates -> Date; quantities/costs -> Decimal; flags -> Whole number; keys -> Text. Missing values: blank actual_receipt_date / first_receipt_date mean OPEN orders - keep them (do not delete or fill). No other missing values exist (see validation_report.csv).
4. Merge demand_daily with inventory_daily on date+sku+location (inner, 1:1), then load as fact. Merge costs_and_policy on sku+location (many-to-one). Never merge orders at daily grain (one-to-many would duplicate stock totals) - aggregate orders to order-date first.
5. Load to the Data Model; create relationships: fact[sku,location] -> costs_and_policy; fact[location] -> sites_and_locations[location_id]; replenishment_orders[supplier_id,sku] -> suppliers_and_lead_times.
6. Add DAX measures: Fill Rate = DIVIDE(SUM(fulfilled_demand),SUM(gross_demand)) filtered to sku="SBZ30"; Avg Inventory Value = AVERAGEX(VALUES(date),SUM(closing_value_PKR)); Stockout Days = SUM(stockout_flag).
7. Insert PivotTables + slicers (location, sku, ABC, period) and save the query steps. M code for each query is in excel/PowerQuery_M_scripts.txt.
Note: this package ships the workbook with formula-driven KPI sheets; the Power Query connections themselves must be created in desktop Excel (they cannot be authored by the generator).
""")
# ---------- limitations
open(DOC+"limitations.md","w").write("""# Limitations
- All operational data are synthetic; conclusions illustrate method, not ABOT performance.
- Single simulation seed (42): results are one realisation; non-monotone cells in the sensitivity grid reflect disruption timing. Run multiple seeds before relying on any number.
- BOM is illustrative; strengths are from public listings that differ slightly; excipients, overages and supply forms are assumed.
- Savings are dominated by avoided shortage cost, which uses an assumed margin (PKR 158/pack) and delay penalty; with shortage excluded, the policies cost about the same.
- Demand is a single-SKU model; no cross-SKU line scheduling, batch-size constraints, expiry-driven FEFO at DCs, or regulatory holds beyond a 3-day QA lag.
- Normal-demand safety stock and EOQ fail for intermittent items (M11 handled with Poisson), perishable items (shelf-life cap only), and when demand and lead time are correlated (here disruptions raise lead time independently of demand). The improved policy is calibrated on 12 months that already contain one supplier disruption, which inflates lead-time variance for M01.
- Production demand for materials depends on the finished-goods policy (dependent demand), so material statistics from the baseline understate lumpiness if FG lot sizes grow.
- Scenario 'improved' parameters are re-planned analytically using the stressed assumptions (management responds); the baseline is left unchanged.
- Power Query connections and PivotTables must be created in desktop Excel; KPI_SUMIFS reproduces them with formulas.
""")
# ---------- AI use log
open(DOC+"AI_use_log_and_error_correction.md","w").write("""# AI-use log and error/correction log
Tool: Claude (Anthropic). The student must still run the code, challenge outputs and keep their own prompt log.

## Prompts (summary)
1. Student asked for all Milestone 2 outputs for Abbott Pakistan / Surbex-Z, interactive browser dashboards, separate dashboard images, ZIP.
2. Claude searched public sources (PSX filings, product listings), built BOM v1.0, simulator, analysis, dashboards, workbook, documents.

## Errors found and corrected during the build
| # | Issue | How detected | Fix |
|---|---|---|---|
| 1 | First baseline policy gave only 81% FG fill (unrealistically poor) | KPI check of first run | Raised planner buffers (9 days FG; 1.25 x promised LT + 7 days for materials) to a plausible rule of thumb |
| 2 | Validation failed 'date order' for one open PO | validation test | Approval date for orders beyond horizon was blank; now always populated; open order preserved |
| 3 | Line capacity 9,000 packs/day gave 23% utilisation, making the 'capacity not binding' insight trivial | dashboard review | Set to 3,600/day (~60%), regenerated everything |
| 4 | JS syntax error (mismatched quote) in COO exception table | headless-browser console check | Corrected; all three dashboards now load with zero console errors |
| 5 | Hard-coded CEO insight numbers (91%, 58%) did not match regenerated data | review | Insight text now computed from scenario data |
| 6 | Break-even text implied shortage assumption was 'robust'; actually savings are almost entirely avoided shortage | reading breakeven.csv | Text rewritten: case rests on shortage exposure being real |
| 7 | 'Payback' KPI was not meaningful | review | Replaced by cost saved per PKR of extra inventory |
| 8 | Excel Check-2 cell references off by one (#VALUE!) | LibreOffice recalc | References fixed; 0 formula errors; all reconciliation rows OK |
| 9 | Open-orders table showed negative 'days overdue' | screenshot review | Column relabelled 'days past expected (negative = not yet due)' |

## Not done / needs student action
- Phase E BOM approval; opening each cited source to confirm; inserting GitHub URL; creating real Power Query connections/PivotTables in Excel; independent re-check of three calculations (provided in Excel sheet Three_Checks).
""")
# ---------- README
open("../README.md","w").write(f"""# Surbex-Z (Abbott Laboratories Pakistan, PSX: ABOT) - Inventory Management Analytics (MGT-353, Portfolio Milestone 2)

**{LABEL}**

GitHub repository: https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026

## Folder guide
| Folder | Contents |
|---|---|
| 00_BOM | BOM v1.0 tables, process flow, machine/MRO map, 1,000-pack explosion, validation, dialogue and 10 verification items |
| data | Synthetic linked CSVs, backtest outputs, scenarios, sensitivity, validation_report.csv |
| code | Python (seed 42): params, BOM, engine, policy, generate, validate, dashboards, screenshots, Excel, docs, run_all.py, package script |
| dashboards | Three self-contained interactive HTML dashboards (open in any browser, works offline) |
| screenshots | PNG images of each dashboard (default state) plus alternate slicer states |
| excel | Surbex_Z_Inventory_Analytics.xlsx (formulas), Power Query M scripts |
| docs | Evidence pack, assumptions, data dictionary, ERD, wireframes, limitations, AI log, KPI catalogue (in workbook), management recommendation (.docx) |

## Reproduce
`pip install -r requirements.txt` then `cd code && python run_all.py` (about one minute). Same seed + parameters = identical data (md5 of stock path checked in validation).

## Headline (base case, 24-month test window, synthetic)
Fill rate {b.fill_rate:.1%} -> {i.fill_rate:.1%}; relevant cost PKR {b.total_cost/1e6:.1f}M -> {i.total_cost/1e6:.1f}M; average inventory PKR {b.avg_inv_value/1e6:.1f}M -> {i.avg_inv_value/1e6:.1f}M. See docs/management_recommendation.docx.
""")
open("../requirements.txt","w").write("pandas\nnumpy\nscipy\nopenpyxl\nmatplotlib\nplaywright\npython-docx\n")
open("../code/run_all.py","w").write('''"""Runs the full pipeline in order (seed 42). Requires: pip install -r ../requirements.txt; playwright install chromium (for screenshots)."""
import subprocess,sys
for s in ["s01_bom.py","s02_generate.py","s03_validate.py","s04_dashboards.py","s05_screenshots.py","s06_excel.py","s07_docs.py","s08_memo.py"]:
    print("running",s); subprocess.run([sys.executable,s],check=True)
''')
open("../code/package_zip.py","w").write('''"""ZIP packaging script: creates Milestone2_Submission.zip from the project folder."""
import zipfile,os
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
with zipfile.ZipFile(os.path.join(root,"..","Milestone2_Submission.zip"),"w",zipfile.ZIP_DEFLATED) as z:
    for d,_,fs in os.walk(root):
        if "__pycache__" in d: continue
        for f in fs: z.write(os.path.join(d,f),os.path.relpath(os.path.join(d,f),os.path.dirname(root)))
print("done")
''')
print("docs ok")
