"""Excel workbook: auditable formulas for Steps 2-5 + KPI SUMIFS + scenarios + reconciliation to Python."""
import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from params import *
O="../data/"; pa=pd.read_csv(O+"policy_analysis.csv"); sc=pd.read_csv(O+"scenario_results.csv"); sens=pd.read_csv(O+"sensitivity_grid.csv"); fw=pd.read_csv(O+"fact_weekly_both_policies.csv"); cp=pd.read_csv(O+"costs_and_policy.csv")
wb=Workbook(); F=lambda **k:Font(**{**dict(name="Arial",size=10),**k}); HF=PatternFill("solid",fgColor="14213D"); BLUE=F(color="0000FF"); thin=Side(style="thin",color="D0D5DD")
def setf(c):
    if c.font.color is None or c.font.color.rgb!="000000FF": c.font=F()
def hdr(ws,row,cols):
    for i,c in enumerate(cols,1):
        x=ws.cell(row,i,c); x.font=F(bold=True,color="FFFFFF"); x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical="center")
    ws.row_dimensions[row].height=42
def banner(ws,title):
    ws["A1"]=title; ws["A1"].font=F(bold=True,size=14); ws["A2"]=LABEL; ws["A2"].font=F(italic=True,color="C0392B")
# ---------------- README
ws=wb.active; ws.title="README"; banner(ws,"Surbex-Z (ABOT) Inventory Analytics - Excel workbook")
rows=["Company: Abbott Laboratories (Pakistan) Limited (PSX: ABOT). Product: Surbex-Z 30-tablet pack (SBZ30). BOM v1.0 (illustrative).",
"Blue font = hard-coded input (from Python generator, seed 42, or an ASSUMED parameter). Black = formula.",
"Sheets: Inputs | Policy_Calc (Steps 2-4, live formulas) | Poisson_M11 (intermittent item) | Three_Checks (independent calculations) | Python_vs_Excel (reconciliation) |",
"        KPI_SUMIFS (Pivot-style KPIs from Fact_Weekly) | Scenarios | Sensitivity | KPI_Catalogue | Fact_Weekly (data).",
"Power Query: see excel/PowerQuery_M_scripts.txt and docs/Power_Query_steps.md to load the CSVs, set types, merge on sku+location and load to the Data Model.",
"Note: PivotTables/slicers must be inserted in desktop Excel on the Data Model; KPI_SUMIFS reproduces the same numbers with auditable formulas.",
"Windows: lead time and demand are in CALENDAR days (demand includes Sundays at a low level); production runs Mon-Sat only."]
for i,r in enumerate(rows,4): ws.cell(i,1,r).font=F()
ws.column_dimensions["A"].width=150
# ---------------- Inputs
wi=wb.create_sheet("Inputs"); banner(wi,"Global inputs")
inp=[("Annual holding rate h",H_RATE,"ASSUMED 16%-28%"),("First test-window week index",53,"week 53 = 2024-12-06"),("Last week index",155,""),("FG margin per pack (PKR)",MARGIN,"288 trade price - 130 standard cost (ASSUMED)"),("Days in year",365,""),("FG max campaign (days of demand)",12,"ASSUMED production lot cap"),("Service target High criticality",0.98,""),("Service target Medium",0.95,""),("Service target Low",0.90,"")]
for i,(a,b,c) in enumerate(inp,4): wi.cell(i,1,a).font=F(); x=wi.cell(i,2,b); x.font=BLUE; wi.cell(i,3,c).font=F(italic=True)
wi.column_dimensions["A"].width=38; wi.column_dimensions["C"].width=50
# ---------------- Poisson M11
wp=wb.create_sheet("Poisson_M11"); banner(wp,"Intermittent item M11 (punch & die set): Poisson demand during lead time (normal approximation invalid)")
m11=pa[pa.sku=="M11"].iloc[0]
wp["A4"]="Mean demand per day"; wp["B4"]=m11.avg_daily_demand; wp["A5"]="Lead time L (days)"; wp["B5"]=m11.lead_time_mean_days; wp["A6"]="Lead-time sd (days)"; wp["B6"]=m11.lead_time_sd_days
wp["A7"]="lambda = d*(L+sigmaL)"; wp["B7"]="=B4*(B5+B6)"; wp["A8"]="Service target"; wp["B8"]=0.98
for r in (4,5,6,8): wp.cell(r,2).font=BLUE
hdr(wp,10,["k","P(D<=k)"])
for k in range(0,11): wp.cell(11+k,1,k); wp.cell(11+k,2,f"=POISSON(A{11+k},$B$7,TRUE)")
wp["D4"]="ROP = smallest k with P(D<=k) >= service"; wp["E4"]="=COUNTIF(B11:B21,\"<\"&B8)"; wp["D5"]="Safety stock = ROP - d*L"; wp["E5"]="=E4-B4*B5"
for r in range(4,9):
    for c in "ABDE": setf(wp[f"{c}{r}"])
wp.column_dimensions["A"].width=26; wp.column_dimensions["D"].width=44
# ---------------- Policy_Calc
w=wb.create_sheet("Policy_Calc"); banner(w,"Steps 2-4: safety stock, ROP, EOQ (training-window statistics, Dec-2023 to Nov-2024; no look-ahead)")
cols=["SKU","Location","Item","UOM","Avg daily demand d","Daily sd (sample)","Mean lead time L (cal. days)","Lead-time sd","Service target","Z","sigma_DLT","Demand during LT","Safety stock","ROP (calc)","Annual demand D","Order cost S (PKR)","Unit cost (PKR)","H = h x cost","EOQ","Cap days (campaign/shelf-life)","MOQ","Lot","Q recommended","ROP current","Q current","ROP gap (calc-current)","Action"]
hdr(w,5,cols)
for i,r in enumerate(pa.itertuples(),6):
    nd=r
    vals=[r.sku,r.location,r.description,r.uom,r.avg_daily_demand,r.sd_daily_demand,r.lead_time_mean_days,r.lead_time_sd_days,r.service_target]
    for j,v in enumerate(vals,1): c=w.cell(i,j,v); c.font=BLUE if j>=5 else F()
    if r.sku=="M11":
        w.cell(i,10,"n/a (Poisson)"); w.cell(i,11,"=SQRT(Poisson_M11!B7)"); w.cell(i,12,f"=E{i}*G{i}"); w.cell(i,14,"=Poisson_M11!E4"); w.cell(i,13,f"=N{i}-L{i}")
    else:
        w.cell(i,10,f"=NORMSINV(I{i})"); w.cell(i,11,f"=SQRT(G{i}*F{i}^2+E{i}^2*H{i}^2)"); w.cell(i,12,f"=E{i}*G{i}"); w.cell(i,13,f"=J{i}*K{i}"); w.cell(i,14,f"=L{i}+M{i}")
    w.cell(i,15,f"=E{i}*Inputs!$B$8"); w.cell(i,16,r.order_cost).font=BLUE; w.cell(i,17,r.unit_cost).font=BLUE; w.cell(i,18,f"=Inputs!$B$4*Q{i}")
    w.cell(i,19,f"=SQRT(2*O{i}*P{i}/R{i})" if r.sku!="M11" else 1)
    capd=12 if r.kind=="FG" else 0.5*float(cp.loc[(cp.sku==r.sku)&(cp.location==r.location),"shelf_life_days"].iloc[0]); w.cell(i,20,capd).font=BLUE
    c=cp[(cp.sku==r.sku)&(cp.location==r.location)].iloc[0]; w.cell(i,21,c.MOQ).font=BLUE; w.cell(i,22,c.lot_size).font=BLUE
    w.cell(i,23,f"=MAX(U{i},CEILING(MIN(S{i},T{i}*E{i}),V{i}))" if r.sku!="M11" else 1)
    w.cell(i,24,r.ROP_current).font=BLUE; w.cell(i,25,r.Q_current).font=BLUE; w.cell(i,26,f"=N{i}-X{i}"); w.cell(i,27,f'=IF(N{i}>X{i}*1.05,"RAISE ROP",IF(N{i}<X{i}*0.95,"LOWER ROP","KEEP"))')
    for j in range(1,28):
        setf(w.cell(i,j))
        if j>=5 and j!=9 and j<=26: w.cell(i,j).number_format="#,##0.00"
        if j==9: w.cell(i,j).number_format="0%"
    w.cell(i,9).number_format="0%"
w["A22"]="Formulas: sigma_DLT = SQRT(L*sd^2 + d^2*sigmaL^2) (independent variable demand and lead time); ROP = d*L + Z*sigma_DLT; EOQ = SQRT(2DS/H); Q = max(MOQ, round-up to lot of min(EOQ, cap days x d))."
w["A23"]="Z targets by criticality: High 98% (Z=2.054), Medium 95% (1.645), Low 90% (1.282). FG DC items are High. Inventory position = on hand + on order - backorders (never compared to ROP using on-hand alone)."
w["A24"]="Lead time includes approval lag for purchased items. Demand and lead time are both in calendar days. For M11 the normal safety-stock formula fails (intermittent) and a Poisson quantile is used."
for r in (22,23,24): w[f"A{r}"].font=F(italic=True)
for j,wd in enumerate([8,11,36,6]+[12]*23,1): w.column_dimensions[L(j)].width=wd
w.freeze_panes="E6"
# ---------------- Python vs Excel
v=wb.create_sheet("Python_vs_Excel"); banner(v,"Reconciliation of Excel formulas with Python (policy_analysis.csv)")
hdr(v,5,["SKU","Location","ROP Excel","ROP Python","Abs diff","EOQ Excel","EOQ Python","Abs diff","Safety stock Excel","SS Python","Abs diff","Match?"])
for i,r in enumerate(pa.itertuples(),6):
    v.cell(i,1,r.sku); v.cell(i,2,r.location); v.cell(i,3,f"=Policy_Calc!N{i}"); v.cell(i,4,r.ROP_calc).font=BLUE; v.cell(i,5,f"=ABS(C{i}-D{i})")
    v.cell(i,6,f"=Policy_Calc!S{i}"); v.cell(i,7,r.EOQ).font=BLUE; v.cell(i,8,f"=ABS(F{i}-G{i})"); v.cell(i,9,f"=Policy_Calc!M{i}"); v.cell(i,10,r.safety_stock).font=BLUE; v.cell(i,11,f"=ABS(I{i}-J{i})")
    v.cell(i,12,f'=IF(AND(E{i}<0.01*MAX(1,D{i}),H{i}<0.01*MAX(1,G{i}),K{i}<0.01*MAX(1,J{i})),"OK","CHECK")')
    for j in range(1,13): v.cell(i,j).number_format="#,##0.000" if j>2 and j<12 else "General"
v["A22"]="All rows should read OK (tolerance 1%). Differences would indicate a transcription or rounding issue."; v["A22"].font=F(italic=True)
for j in range(1,13): v.column_dimensions[L(j)].width=14
# ---------------- Three independent checks
t=wb.create_sheet("Three_Checks"); banner(t,"Three independently checked calculations (hand-entered from first principles; compare with Python)")
def blk(r0,title,items,py,pyname):
    t.cell(r0,1,title).font=F(bold=True,size=11)
    for k,(lab,val,isf) in enumerate(items,1):
        t.cell(r0+k,1,lab).font=F(); c=t.cell(r0+k,2,val); c.font=F() if isf else BLUE; c.number_format="#,##0.0000"
    n=r0+len(items)+1; t.cell(n,1,"Python value ("+pyname+")").font=F(); t.cell(n,2,py).font=BLUE; t.cell(n,3,f'=IF(ABS(B{n-1}-B{n})<=0.005*ABS(B{n}),"MATCH within 0.5%","CHECK")').font=F(bold=True)
    return n+2
M02=pa[pa.sku=="M02"].iloc[0]; KH=pa[(pa.location=="DC-KHI")].iloc[0]; M01=pa[pa.sku=="M01"].iloc[0]
r=5
r=blk(r,"Check 1 - ROP for M02 ascorbic acid (kg), 98% service",[("d (kg/day)",M02.avg_daily_demand,0),("sd daily (kg)",M02.sd_daily_demand,0),("L (days)",M02.lead_time_mean_days,0),("sigma_L (days)",M02.lead_time_sd_days,0),("Z (98%)","=NORMSINV(0.98)",1),("sigma_DLT","=SQRT(B8*B7^2+B6^2*B9^2)",1),("ROP = d*L + Z*sigma_DLT","=B6*B8+B10*B11",1)],M02.ROP_calc,"ROP_calc")
r2=r; r=blk(r,"Check 2 - Safety stock for SBZ30 at DC-KHI (packs), 98%",[("d (packs/day)",KH.avg_daily_demand,0),("sd daily",KH.sd_daily_demand,0),("L (days)",KH.lead_time_mean_days,0),("sigma_L (days)",KH.lead_time_sd_days,0),("Z (98%)","=NORMSINV(0.98)",1),("SS = Z*SQRT(L*sd^2 + d^2*sigmaL^2)",f"=B{r2+5}*SQRT(B{r2+3}*B{r2+2}^2+B{r2+1}^2*B{r2+4}^2)",1)],KH.safety_stock,"safety_stock")
r3=r; blk(r,"Check 3 - EOQ for M01 B-vitamin blend (kg)",[("Annual demand D = d*365",f"={M01.avg_daily_demand}*365",1),("Order cost S (PKR)",M01.order_cost,0),("Unit cost (PKR/kg)",M01.unit_cost,0),("H = 22% x unit cost",f"=0.22*B{r3+3}",1),("EOQ = SQRT(2DS/H)",f"=SQRT(2*B{r3+1}*B{r3+2}/B{r3+4})",1)],M01.EOQ,"EOQ")
t.column_dimensions["A"].width=46; t.column_dimensions["B"].width=18; t.column_dimensions["C"].width=24
# ---------------- Fact weekly
f=wb.create_sheet("Fact_Weekly"); cols=["policy","week","node","sku","location","gross_demand","fulfilled","lost_sales","stockout_days","avg_inventory_value_PKR","closing_qty","receipts","aged_gt90_qty","inventory_position","week_start"]
for j,c in enumerate(cols,1): f.cell(1,j,c).font=F(bold=True)
for i,row in enumerate(fw[cols].itertuples(index=False),2):
    for j,val in enumerate(row,1): f.cell(i,j,val)
NR=len(fw)+1; f.freeze_panes="A2"
# ---------------- KPI SUMIFS
k=wb.create_sheet("KPI_SUMIFS"); banner(k,"KPIs from Fact_Weekly with SUMIFS (test window = weeks in Inputs!B5:B6). Grain: week x SKU-location. Avoid double counting: filter by policy.")
hdr(k,5,["Policy","Location","Gross demand","Fulfilled","Fill rate (FG)","Lost sales (packs)","Stockout days","Avg inventory value (PKR, sum of weekly avg / weeks)","Inventory turns (annualised)"])
r=6; rng=lambda c:f"Fact_Weekly!${c}$2:${c}${NR}"
for pol in("Baseline","Improved"):
    for loc in["DC-KHI","DC-LHE","DC-ISB","DC-PEW","PLANT-RM","PLANT-PM","PLANT-MRO"]:
        k.cell(r,1,pol); k.cell(r,2,loc); crit=f'{rng("A")},$A{r},{rng("E")},$B{r},{rng("B")},">="&Inputs!$B$5,{rng("B")},"<="&Inputs!$B$6'
        k.cell(r,3,f"=SUMIFS({rng('F')},{crit})"); k.cell(r,4,f"=SUMIFS({rng('G')},{crit})")
        k.cell(r,5,f'=IF(LEFT(B{r},2)="DC",D{r}/C{r},"n/a")'); k.cell(r,6,f"=SUMIFS({rng('H')},{crit})"); k.cell(r,7,f"=SUMIFS({rng('I')},{crit})")
        k.cell(r,8,f"=SUMIFS({rng('J')},{crit})/(Inputs!$B$6-Inputs!$B$5+1)")
        k.cell(r,9,f'=IF(LEFT(B{r},2)="DC",D{r}*{FG_COST}/((Inputs!$B$6-Inputs!$B$5+1)/52)/H{r},"n/a")')
        for j in(3,4,6,7): k.cell(r,j).number_format="#,##0"
        k.cell(r,5).number_format="0.0%"; k.cell(r,8).number_format="#,##0"; k.cell(r,9).number_format="0.0"; r+=1
for pol in("Baseline","Improved"):
    k.cell(r,1,pol+" - FG total").font=F(bold=True); k.cell(r,3,f'=SUMIFS(C$6:C$19,$A$6:$A$19,"{pol}",$B$6:$B$19,"DC-*")'); k.cell(r,4,f'=SUMIFS(D$6:D$19,$A$6:$A$19,"{pol}",$B$6:$B$19,"DC-*")'); k.cell(r,5,f"=D{r}/C{r}"); k.cell(r,5).number_format="0.0%"
    k.cell(r,8,f'=SUMIFS(H$6:H$19,$A$6:$A$19,"{pol}")'); k.cell(r,8).number_format="#,##0"; k.cell(r,9,f"=D{r}*{FG_COST}/((Inputs!$B$6-Inputs!$B$5+1)/52)/H{r}"); k.cell(r,9).number_format="0.0"
    k.cell(r,7,f'=SUMIFS(G$6:G$19,$A$6:$A$19,"{pol}")'); r+=1
k.cell(r+1,1,"FG total row: inventory value = all 7 locations (FG + materials); turns = FG COGS / total inventory. Cost per pack = PKR 130 (ASSUMED).").font=F(italic=True)
for j,wd in enumerate([22,14,14,14,12,14,12,22,16],1): k.column_dimensions[L(j)].width=wd
# ---------------- Scenarios
s=wb.create_sheet("Scenarios"); banner(s,"Scenario results, test window (24 months). Improved = re-planned (s,Q); Baseline = unchanged policy under same stress.")
cols=["scenario","policy","fill_rate","avg_inv_value","holding","ordering","emerg_prem","shortage","writeoff","total_cost","turns","dio","n_emerg","fg_stockout_days","rm_block_days"]
hdr(s,5,cols+["Total cost check (sum of parts)"])
for i,r_ in enumerate(sc[cols].itertuples(index=False),6):
    for j,val in enumerate(r_,1): c=s.cell(i,j,val); c.font=BLUE if j>2 else F()
    s.cell(i,16,f"=E{i}+F{i}+G{i}+H{i}+I{i}")
    for j,nf in {3:"0.0%",4:"#,##0",5:"#,##0",6:"#,##0",7:"#,##0",8:"#,##0",9:"#,##0",10:"#,##0",11:"0.0",12:"0.0",16:"#,##0"}.items(): s.cell(i,j).number_format=nf
n0=6+len(sc)+2; s.cell(n0,1,"Saving of improved vs baseline (PKR) by scenario").font=F(bold=True)
for q,i in enumerate(range(6,6+len(sc),2)): s.cell(n0+1+q,1,f"=A{i}"); s.cell(n0+1+q,2,f"=J{i}-J{i+1}"); s.cell(n0+1+q,3,f"=I{i+1}-I{i}"); s.cell(n0+1+q,2).number_format="#,##0"; s.cell(n0+1+q,3).number_format="#,##0"
s.cell(n0,2,"Total-cost saving").font=F(bold=True); s.cell(n0,3,"(extra write-off)").font=F(bold=True)
for j,wd in enumerate([46,10]+[14]*14,1): s.column_dimensions[L(j)].width=wd
# ---------------- Sensitivity
z=wb.create_sheet("Sensitivity"); banner(z,"Sensitivity of improved policy (single seed 42; non-monotone cells reflect disruption timing, not a modelling error)")
g=sens[sens.grid=="service_x_leadtime"]; hdr(z,5,["service","lead-time x","fill_rate","total_cost","avg_inv_value"])
for i,r_ in enumerate(g[["service","lt_mult","fill_rate","total_cost","avg_inv_value"]].itertuples(index=False),6):
    for j,val in enumerate(r_,1): z.cell(i,j,val).font=BLUE
g2=sens[sens.grid=="volatility_x_holding"]; hdr(z,25,["vol x","holding x","fill_rate","improved total_cost","baseline total_cost"])
for i,r_ in enumerate(g2[["vol_mult","h_mult","fill_rate","total_cost","baseline_total_cost"]].itertuples(index=False),26):
    for j,val in enumerate(r_,1): z.cell(i,j,val).font=BLUE
for j in range(1,6): z.column_dimensions[L(j)].width=20
# ---------------- KPI catalogue
kc=wb.create_sheet("KPI_Catalogue"); banner(kc,"KPI formulas, grain, filters, exclusions, double-counting risks")
hdr(kc,4,["KPI","Formula","Grain","Filters","Exclusions","Double-counting risk"])
K=[("Fill rate (FG)","SUM(fulfilled first-time)/SUM(gross demand)","day (or week) x SKU-location","FG DC locations only","Backorder fills and cancelled backorders excluded from numerator","Do not sum with component rows (materials are dependent demand)"),
("Cycle service / in-stock days","1 - stockout days/(SKU-location days)","day x SKU-location","selected nodes","","Stockout days counted once per node-day"),
("Average daily demand","AVERAGE(gross demand)","day","training window for policy","Zero days included","Calendar days incl. Sundays"),
("Sigma_DLT","SQRT(L*sd^2 + d^2*sigmaL^2)","SKU-location","training window","","Lead-time sd from completed orders only"),
("Safety stock","Z*sigma_DLT","SKU-location","","","-"),("ROP","d*L + SS","SKU-location","","","Compare with inventory position, not on-hand"),
("Inventory position","on hand + on order - backorders","day x SKU-location","","","On-order counted once (partial receipts reduce it)"),
("EOQ","SQRT(2DS/H), H = h x unit cost","SKU-location","","Capped by MOQ, lot multiples, shelf life/campaign","-"),
("Inventory turns","annualised FG COGS / average total inventory value","period","","Material flows excluded from aggregate numerator","Material issues are already inside FG COGS"),
("Days inventory (DIO)","365 / turns","period","","",""),
("Days of supply","on hand / average daily demand","SKU-location","","",""),
("Aged stock","value of FIFO lots older than 90 days","day x SKU-location","","","Lot age by receipt date"),
("Working capital","average closing stock x unit cost","week x SKU-location","","","Sum nodes once; FG cost includes material cost, so FG+RM overlaps conceptually: report both views separately where needed"),
("Relevant cost","holding + ordering + expedite premium + shortage + write-off","scenario window","24-month test window","Purchase price of regular goods excluded (same under both policies)","Shortage cost = lost margin + delayed-output penalty")]
for i,r_ in enumerate(K,5):
    for j,val in enumerate(r_,1): c=kc.cell(i,j,val); c.font=F(); c.alignment=Alignment(wrap_text=True,vertical="top")
for j,wd in enumerate([26,44,26,24,34,44],1): kc.column_dimensions[L(j)].width=wd
wb.move_sheet("Fact_Weekly",offset=20)
wb.save("../excel/Surbex_Z_Inventory_Analytics.xlsx"); print("saved")
