"""Excel workbook with live formulas: plan cost calculators, Solver-ready LP and MILP, KPI SUMIFS, three checks, reconciliation."""
import json, math, numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.formatting.rule import CellIsRule
from model import *
from s02_optimise import PLANS

XL=ROOT/"excel"/"MGT353_M3_Network_SurbexZ.xlsx"
def F(**k): return Font(**{**dict(name="Arial",size=10),**k})
BLUE=F(color="0000FF"); BOLD=F(bold=True); HF=PatternFill("solid",fgColor="14213D"); YEL=PatternFill("solid",fgColor="FFF2CC"); GRN=PatternFill("solid",fgColor="E2F0D9")
PKR='#,##0;(#,##0);-'; DEC='#,##0.00'; PCT='0.0%'

def put(ws,r,c,v,fmt=None,font=None,fill=None):
    x=ws.cell(r,c,v); x.font=font or F()
    if fmt: x.number_format=fmt
    if fill: x.fill=fill
    return x
def head(ws,r,cols,c0=1):
    for i,t in enumerate(cols):
        x=put(ws,r,c0+i,t,font=F(bold=True,color="FFFFFF"),fill=HF); x.alignment=Alignment(wrap_text=True,vertical="center")
    ws.row_dimensions[r].height=30
def title(ws,t,sub=None):
    put(ws,1,1,t,font=F(bold=True,size=14)); put(ws,2,1,LABEL,font=F(italic=True,color="C0392B"))
    if sub: put(ws,3,1,sub,font=F(italic=True,color="555555"))
def widths(ws,w):
    for i,v in enumerate(w,1): ws.column_dimensions[L(i)].width=v
def data_sheet(wb,name,df,tname,note):
    ws=wb.create_sheet(name); head(ws,1,list(df.columns))
    for r,row in enumerate(df.itertuples(index=False),2):
        for c,v in enumerate(row,1):
            if isinstance(v,float) and math.isnan(v): v=None
            ws.cell(r,c,v.item() if hasattr(v,"item") else v).font=BLUE
    t=Table(displayName=tname,ref=f"A1:{L(df.shape[1])}{len(df)+1}"); t.tableStyleInfo=TableStyleInfo(name="TableStyleLight9",showRowStripes=True); ws.add_table(t)
    for i,c in enumerate(df.columns,1): ws.column_dimensions[L(i)].width=max(12,min(len(c)+3,34))
    ws.freeze_panes="A2"; return ws

def main():
    net=Net(); meta=json.load(open(OUT/"meta.json"))
    wb=Workbook(); readme=wb.active; readme.title="README"
    inp=wb.create_sheet("Inputs"); title(inp,"Global parameters","Blue = typed input; black = formula. Change a blue cell and every calculator sheet recalculates.")
    rows=[("Annual holding rate",H_RATE,"ASSUMED, carried from Assignment 1 (16%-28%)"),("Unit value PKR/pack",FG_COST,"Assignment 1 standard cost"),("Z (98% service)",Z98,"Assignment 1"),
          ("Replenishment order cost PKR (EOQ only)",18000,"Assignment 1; used to size cycle stock, not added to network cost"),("Max cycle (days of demand)",12,"Assignment 1 campaign cap"),
          ("Peak month factor",net.peak,"DERIVED: peak month / average month of planning year"),("Chargeable kg per pack",CHARGE_KG,"DERIVED/ASSUMED: volumetric 0.5 L x 250 kg/m3"),
          ("Lost margin PKR/pack",LOST_MARGIN,"Assignment 1"),("Days per year",365,"")]
    head(inp,5,["Parameter","Value","Source"])
    for i,(a,b,c) in enumerate(rows,6): put(inp,i,1,a); put(inp,i,2,b,'#,##0.0000',BLUE); put(inp,i,3,c)
    widths(inp,[40,16,70]); H_,V_,Z_,S_,CY_,PK_,KG_,LM_,DY_=[f"Inputs!$B${i}" for i in range(6,15)]

    # ---- data sheets
    nodes=pd.read_csv(DATA/"nodes.csv"); data_sheet(wb,"Nodes",nodes,"tblNodes","")
    lr=pd.read_csv(DATA/"lanes_and_distances.csv").merge(pd.read_csv(DATA/"freight_rates.csv")[["lane_id","pkr_per_unit","pkr_per_unit_km","truck_capacity_packs","minimum_charge_pkr"]],on="lane_id",validate="1:1")
    lr=lr[["lane_id","origin_id","destination_id","echelon","mode","road_km","feasible","lead_time_days","pkr_per_unit","pkr_per_unit_km","truck_capacity_packs","minimum_charge_pkr"]]
    lr["pkr_per_unit_total"]=0.0
    ws=data_sheet(wb,"Lanes_Rates",lr,"tblLanes","")
    for r in range(2,len(lr)+2): put(ws,r,13,f"=I{r}+J{r}*F{r}",'0.0000')
    nL=len(lr)+1
    dm=pd.read_csv(DATA/"demand_monthly.csv")[["month","zone_id","source_pool","unconstrained_demand","fulfilled_demand","seasonality_index","promotion_flag","ramadan_flag","winter_flag"]]
    data_sheet(wb,"Demand_Monthly",dm,"tblDemand",""); nD=len(dm)+1
    dcc=pd.read_csv(DATA/"dc_costs.csv")[["dc_id","fixed_cost_pkr_month","handling_cost_pkr_per_pack","throughput_capacity_packs_month","storage_capacity_packs","current_status","optimised_decision","recommended_stage1_decision"]]
    data_sheet(wb,"DC_Costs",dcc,"tblDC","")
    sup=pd.read_csv(DATA/"supply.csv")[["plant_id","production_capacity_packs_month","variable_cost_pkr_per_pack","minimum_commitment_packs_month"]]; data_sheet(wb,"Supply",sup,"tblSupply","")
    inv=pd.read_csv(DATA/"inventory_params.csv")[["location_id","avg_daily_demand","sd_daily_demand","lead_time_days_mean","lead_time_days_sd","safety_stock_packs","reorder_point_packs","order_qty_packs"]]
    data_sheet(wb,"Inventory_A1",inv,"tblInv","")
    fact=pd.read_csv(OUT/"fact_lane_month.csv"); data_sheet(wb,"Fact_Lane_Month",fact,"tblFact",""); nF=len(fact)+1

    # ---- zone parameters
    zp=wb.create_sheet("Zones",2); title(zp,"Planning-year zone demand and variability","Demand: SUMIFS over Demand_Monthly. Variance: Assignment-1 pool sigma^2 split by demand share.")
    head(zp,5,["Zone","A1 pool","Service window (days)","Annual demand (packs)","Mean/day","Pool sigma/day (A1)","Zone variance"])
    zr={}
    for i,z in enumerate(ZONES):
        r=6+i; zr[z[0]]=r; put(zp,r,1,z[0]); put(zp,r,2,z[5],font=BLUE); put(zp,r,3,z[7],font=BLUE)
        put(zp,r,4,f'=SUMIFS(Demand_Monthly!$D$2:$D${nD},Demand_Monthly!$B$2:$B${nD},A{r},Demand_Monthly!$A$2:$A${nD},">={PLAN_START[:7]}")',PKR)
        # SUMIFS cannot compare text months, so use SUMPRODUCT
        zp.cell(r,4).value=f'=SUMPRODUCT((Demand_Monthly!$B$2:$B${nD}=A{r})*(Demand_Monthly!$A$2:$A${nD}>="{PLAN_START[:7]}")*Demand_Monthly!$D$2:$D${nD})'
        put(zp,r,5,f"=D{r}/{DY_}",DEC); put(zp,r,6,f"=INDEX(Inventory_A1!$C$2:$C$7,MATCH(B{r},Inventory_A1!$A$2:$A$7,0))",DEC)
        put(zp,r,7,f"=F{r}^2*E{r}/SUMIF($B$6:$B$18,B{r},$E$6:$E$18)",DEC)
    put(zp,19,1,"Total",font=BOLD); put(zp,19,4,"=SUM(D6:D18)",PKR,BOLD); widths(zp,[12,12,16,20,12,18,16])

    J=net.J; lt_src={j:(j if j in EXISTING else ("DC-LHE" if j=="DC-MUL" else "DC-KHI")) for j in J}
    def rate_f(lane_cell): return f"INDEX(Lanes_Rates!$M$2:$M${nL},MATCH({lane_cell},Lanes_Rates!$A$2:$A${nL},0))"
    flows=pd.read_csv(OUT/"plan_flows.csv"); summ=pd.read_csv(OUT/"plan_summary.csv").set_index("plan")
    total_cells={}
    def calc_sheet(name,plan):
        ws=wb.create_sheet(name,3+len(total_cells)); title(ws,f"Cost calculator: {plan}","Change a zone's DC (blue) and costs, capacity use, service and safety stock recalculate.")
        head(ws,5,["Zone","Served by DC","Annual demand","Lane","Road km","Lead days","Window","Within window?","Freight PKR/pack","Secondary freight PKR","Handling PKR","Variance","Daily demand"])
        asg=flows[(flows.plan==plan)&(flows.echelon=="secondary")].set_index("destination_id").origin_id
        for i,k in enumerate(net.K):
            r=6+i; z=zr[k]
            put(ws,r,1,k); put(ws,r,2,asg[k],font=BLUE,fill=YEL); put(ws,r,3,f"=Zones!D{z}",PKR); put(ws,r,4,f'="L-"&B{r}&"-"&A{r}')
            put(ws,r,5,f"=INDEX(Lanes_Rates!$F$2:$F${nL},MATCH(D{r},Lanes_Rates!$A$2:$A${nL},0))",PKR); put(ws,r,6,f"=INDEX(Lanes_Rates!$H$2:$H${nL},MATCH(D{r},Lanes_Rates!$A$2:$A${nL},0))")
            put(ws,r,7,f"=Zones!C{z}"); put(ws,r,8,f'=IF(F{r}<=G{r},"Yes","NO")'); put(ws,r,9,"="+rate_f(f"D{r}"),'0.0000'); put(ws,r,10,f"=C{r}*I{r}",PKR)
            put(ws,r,11,f"=C{r}*INDEX(DC_Costs!$C$2:$C$7,MATCH(B{r},DC_Costs!$A$2:$A$7,0))",PKR); put(ws,r,12,f"=Zones!G{z}",DEC); put(ws,r,13,f"=C{r}/{DY_}",DEC)
        head(ws,21,["DC","Throughput packs","Open?","Annual capacity","Avg utilisation","Peak utilisation","Daily demand d","Sigma d","LT mean","LT sd","Safety stock","Order qty Q","Holding PKR","Fixed PKR","Korangi rate","Landhi rate","Korangi packs","Landhi packs","Primary freight PKR"])
        for i,j in enumerate(J):
            r=22+i; a=lt_src[j]
            put(ws,r,1,j); put(ws,r,2,f"=SUMIF($B$6:$B$18,A{r},$C$6:$C$18)",PKR); put(ws,r,3,f"=IF(B{r}>0,1,0)")
            put(ws,r,4,f"=12*INDEX(DC_Costs!$D$2:$D$7,MATCH(A{r},DC_Costs!$A$2:$A$7,0))",PKR); put(ws,r,5,f"=B{r}/D{r}",PCT); put(ws,r,6,f"=E{r}*{PK_}",PCT)
            put(ws,r,7,f"=B{r}/{DY_}",DEC); put(ws,r,8,f"=SQRT(SUMIF($B$6:$B$18,A{r},$L$6:$L$18))",DEC)
            put(ws,r,9,f'=INDEX(Inventory_A1!$D$2:$D$7,MATCH("{a}",Inventory_A1!$A$2:$A$7,0))',DEC); put(ws,r,10,f'=INDEX(Inventory_A1!$E$2:$E$7,MATCH("{a}",Inventory_A1!$A$2:$A$7,0))',DEC)
            put(ws,r,11,f"={Z_}*SQRT(I{r}*H{r}^2+G{r}^2*J{r}^2)*C{r}",PKR)
            put(ws,r,12,f"=IF(G{r}>0,CEILING(MIN(SQRT(2*G{r}*{DY_}*{S_}/({V_}*{H_})),{CY_}*G{r}),100),0)",PKR)
            put(ws,r,13,f"=(L{r}/2+K{r})*{V_}*{H_}",PKR); put(ws,r,14,f"=C{r}*12*INDEX(DC_Costs!$B$2:$B$7,MATCH(A{r},DC_Costs!$A$2:$A$7,0))",PKR)
            put(ws,r,15,"="+rate_f(f'"L-PLT-KOR-"&A{r}'),'0.0000'); put(ws,r,16,"="+rate_f(f'"L-PLT-LAN-"&A{r}'),'0.0000')
            for col,p in ((17,"PLT-KOR"),(18,"PLT-LAN")):
                q=flows[(flows.plan==plan)&(flows.origin_id==p)&(flows.destination_id==j)].packs.sum()
                put(ws,r,col,float(q),PKR,BLUE)
            put(ws,r,19,f"=O{r}*Q{r}+P{r}*R{r}",PKR)
        put(ws,28,1,"Total",font=BOLD)
        for c in (2,11,13,14,17,18,19): put(ws,28,c,f"=SUM({L(c)}22:{L(c)}27)",PKR,BOLD)
        head(ws,31,["Cost component","PKR per year"])
        items=[("Production",f"=Q28*Supply!C2+R28*Supply!C3"),("Primary freight","=S28"),("Secondary freight","=SUM(J6:J18)"),("Handling","=SUM(K6:K18)"),("DC fixed","=N28"),("Inventory holding","=M28"),
               ("Network cost (excl. production)","=SUM(B33:B37)"),("Total landed cost","=B32+B38"),("Network cost per pack","=B38/B28"),("Demand within service window",'=SUMIF(H6:H18,"Yes",C6:C18)/SUM(C6:C18)'),
               ("Flow balance check: plant dispatch - zone demand","=ROUND(Q28+R28-SUM(C6:C18),0)"),("Capacity check (max peak utilisation <= 100%)",'=IF(MAX(F22:F27)<=1,"OK","BREACH")')]
        for i,(a,f) in enumerate(items):
            r=32+i; put(ws,r,1,a,font=BOLD if a.startswith(("Network cost (","Total")) else None); put(ws,r,2,f,PCT if "window" in a else (DEC if "per pack" in a else PKR))
        put(ws,45,1,"Note: plant-to-DC split (blue, columns Q:R) is the optimiser's solution; if you move zones, re-balance it (or use the Solver sheets).",font=F(italic=True))
        for r in range(22,28):
            put(ws,r,20,f'=IF(ROUND(Q{r}+R{r}-B{r},0)=0,"balanced","re-balance Q:R")')
        widths(ws,[44,16,14,18,14,14,14,12,15,18,13,13,13,13,12,12,13,13,18,16])
        total_cells[plan]=name
    calc_sheet("Calc_AsIs",PLANS[0]); calc_sheet("Calc_Stage1",PLANS[2]); calc_sheet("Calc_MILP",PLANS[3])

    # ---- Solver sheets
    def solver_sheet(name,dcs,sol_plan,milp):
        ws=wb.create_sheet(name,6+int(milp))
        title(ws,"Location-allocation MILP (Excel Solver, Simplex LP)" if milp else "Transportation LP, existing four DCs (Excel Solver, Simplex LP)",
              "Data > Solver > Solve. The model is pre-loaded; yellow cells are the decision variables, shown here at the Python optimum.")
        n=len(dcs); K=net.K; nk=len(K)
        P=["PLT-KOR","PLT-LAN"]
        # cost blocks
        def block(r0,label,rows,cols,formula,fmt='0.0000'):
            put(ws,r0,1,label,font=BOLD); head(ws,r0+1,[""]+cols)
            for i,rw in enumerate(rows):
                put(ws,r0+2+i,1,rw)
                for c,cl in enumerate(cols): put(ws,r0+2+i,2+c,formula(i,c,rw,cl),fmt)
            return r0+2, r0+1+len(rows)
        a1,a2=block(5,"Inbound unit cost: production + primary freight (PKR/pack)",P,dcs,lambda i,c,p,j:f"=Supply!C{2+i}+"+rate_f(f'"L-{p}-{j}"'))
        b1,b2=block(a2+2,"Outbound unit cost: handling + secondary freight (PKR/pack)",dcs,K,lambda i,c,j,k:f"=INDEX(DC_Costs!$C$2:$C$7,MATCH(\"{j}\",DC_Costs!$A$2:$A$7,0))+"+rate_f(f'"L-{j}-{k}"'))
        m1,m2=block(b2+2,"Service-window mask (1 = lane breaches the zone's window)",dcs,K,lambda i,c,j,k:int(not net.ok(j,k)),'0')
        # decisions
        xv=flows[(flows.plan==sol_plan)&(flows.echelon=="primary")]
        x1,x2=block(m2+2,"DECISION: plant to DC flow (packs/year)",P,dcs,lambda i,c,p,j:float(xv[(xv.origin_id==p)&(xv.destination_id==j)].packs.sum()),PKR)
        yv=flows[(flows.plan==sol_plan)&(flows.echelon=="secondary")]
        if milp:
            y1,y2=block(x2+2,"DECISION: zone assignment (binary, 1 = DC serves zone)",dcs,K,lambda i,c,j,k:int(((yv.origin_id==j)&(yv.destination_id==k)).any()),'0')
        else:
            y1,y2=block(x2+2,"DECISION: DC to zone flow (packs/year)",dcs,K,lambda i,c,j,k:float(yv[(yv.origin_id==j)&(yv.destination_id==k)].packs.sum()),PKR)
        for r in list(range(x1,x2+1)):
            for c in range(2,2+n): ws.cell(r,c).fill=YEL
        for r in range(y1,y2+1):
            for c in range(2,2+nk): ws.cell(r,c).fill=YEL
        r=y2+2; put(ws,r,1,"Zone demand (packs/year)",font=BOLD)
        for c,k in enumerate(K): put(ws,r,2+c,f"=Zones!D{zr[k]}",PKR)
        dem=r
        r+=1; put(ws,r,1,"Zone supplied" if not milp else "Zone assignments (must equal 1)")
        for c in range(nk): put(ws,r,2+c,f"=SUM({L(2+c)}{y1}:{L(2+c)}{y2})",PKR)
        sup_r=r
        r+=1; put(ws,r,1,"Required"); 
        for c in range(nk): put(ws,r,2+c,1 if milp else f"={L(2+c)}{dem}",PKR)
        req_r=r
        r+=2; head(ws,r,["DC","Inbound packs","Outbound packs","Balance (in-out)","Peak-month load","Month capacity x 12","Open (binary)","Zones assigned","13 x open","Fixed + inventory PKR/yr if open"])
        d1=r+1
        last=L(1+nk)
        for i,j in enumerate(dcs):
            r=d1+i; put(ws,r,1,j); put(ws,r,2,f"=SUM({L(2+i)}{x1}:{L(2+i)}{x2})",PKR)
            out=f"SUMPRODUCT(B{y1+i}:{last}{y1+i},$B${dem}:${last}${dem})" if milp else f"SUM(B{y1+i}:{last}{y1+i})"
            put(ws,r,3,"="+out,PKR); put(ws,r,4,f"=B{r}-C{r}",PKR); put(ws,r,5,f"=C{r}*{PK_}",PKR)
            op=f"G{r}" if milp else "1"
            put(ws,r,6,f"=12*INDEX(DC_Costs!$D$2:$D$7,MATCH(A{r},DC_Costs!$A$2:$A$7,0))*{op}",PKR)
            if milp:
                put(ws,r,7,int(j in meta["opt_set"]),'0',fill=YEL); put(ws,r,8,f"=SUM(B{y1+i}:{last}{y1+i})"); put(ws,r,9,f"={nk}*G{r}")
                typical=[k for k in K if net.parent[k]==lt_src[j]]
                h=inventory(net,{k:1 for k in typical},j,mults(),net.D)["cost"]*(0.6 if j not in EXISTING else 1)
                put(ws,r,10,f"=12*INDEX(DC_Costs!$B$2:$B$7,MATCH(A{r},DC_Costs!$A$2:$A$7,0))+{h:.0f}",PKR)
        d2=d1+n-1
        r=d2+2; head(ws,r,["Plant","Dispatched","Peak load","Month capacity x 12","Annual contract minimum"]); p1=r+1
        for i,p in enumerate(P):
            r=p1+i; put(ws,r,1,p); put(ws,r,2,f"=SUM(B{x1+i}:{L(1+n)}{x1+i})",PKR); put(ws,r,3,f"=B{r}*{PK_}",PKR); put(ws,r,4,f"=12*Supply!B{2+i}",PKR); put(ws,r,5,f"=12*Supply!D{2+i}",PKR)
        r=p1+3; put(ws,r,1,"Flow on window-breaching lanes (must be 0)"); put(ws,r,2,f"=SUMPRODUCT(B{m1}:{last}{m2},B{y1}:{last}{y2})",PKR); brk=r
        obj=r+2
        inbound=f"SUMPRODUCT(B{a1}:{L(1+n)}{a2},B{x1}:{L(1+n)}{x2})"
        if milp:
            terms="+".join(f"SUMPRODUCT(B{b1+i}:{last}{b1+i},B{y1+i}:{last}{y1+i},$B${dem}:${last}${dem})" for i in range(n))
            formula=f"={inbound}+{terms}+SUMPRODUCT(G{d1}:G{d2},J{d1}:J{d2})"
        else:
            formula=f"={inbound}+SUMPRODUCT(B{b1}:{last}{b2},B{y1}:{last}{y2})"
        put(ws,obj,1,"OBJECTIVE: minimise (PKR/year)",font=BOLD); put(ws,obj,2,formula,PKR,BOLD,GRN)
        put(ws,obj+1,1,"MILP objective uses a linear inventory term; exact cost is on Calc_MILP." if milp else "LP objective = production + freight + handling (fixed and holding are constant for a fixed footprint).",font=F(italic=True))
        ref=lambda a,b=None:f"'{name}'!{a}" + (f":{b}" if b else "")
        def abs_(c,r): return f"${c}${r}"
        adj=f"'{name}'!{abs_('B',x1)}:{abs_(L(1+n),x2)},'{name}'!{abs_('B',y1)}:{abs_(last,y2)}"
        if milp: adj+=f",'{name}'!{abs_('G',d1)}:{abs_('G',d2)}"
        cons=[(f"{abs_('D',d1)}:{abs_('D',d2)}",2,"0"),(f"{abs_('B',sup_r)}:{abs_(last,sup_r)}",2,f"{abs_('B',req_r)}:{abs_(last,req_r)}"),
              (f"{abs_('E',d1)}:{abs_('E',d2)}",1,f"{abs_('F',d1)}:{abs_('F',d2)}"),(f"{abs_('C',p1)}:{abs_('C',p1+1)}",1,f"{abs_('D',p1)}:{abs_('D',p1+1)}"),
              (f"{abs_('B',p1)}:{abs_('B',p1+1)}",3,f"{abs_('E',p1)}:{abs_('E',p1+1)}"),(abs_('B',brk),2,"0")]
        if milp:
            cons+=[(f"{abs_('H',d1)}:{abs_('H',d2)}",1,f"{abs_('I',d1)}:{abs_('I',d2)}"),(f"{abs_('B',y1)}:{abs_(last,y2)}",5,"binary"),(f"{abs_('G',d1)}:{abs_('G',d2)}",5,"binary")]
        names={"solver_adj":adj,"solver_opt":f"'{name}'!$B${obj}","solver_typ":"2","solver_eng":"2","solver_neg":"1","solver_ver":"3","solver_num":str(len(cons)),"solver_lin":"1","solver_tol":"0","solver_val":"0"}
        for i,(lhs,rel,rhs) in enumerate(cons,1):
            names[f"solver_lhs{i}"]=f"'{name}'!{lhs}"; names[f"solver_rel{i}"]=str(rel)
            names[f"solver_rhs{i}"]=rhs if rhs in("0","binary") else f"'{name}'!{rhs}"
        for k,v in names.items(): ws.defined_names[k]=DefinedName(k,attr_text=v,hidden=True)
        widths(ws,[52]+[15]*13); return f"'{name}'!B{obj}"
    lp_obj=solver_sheet("Solver_LP",EXISTING,PLANS[1],False)
    milp_obj=solver_sheet("Solver_MILP",net.J,PLANS[3],True)

    # ---- comparison
    cmp=wb.create_sheet("Plan_Comparison",3); title(cmp,"Baseline vs optimised plans (linked to the calculator sheets)")
    head(cmp,5,["Measure","As-is","Recommended: Stage 1","MILP optimum","Stage 1 minus as-is","MILP minus as-is"])
    ms=["Production","Primary freight","Secondary freight","Handling","DC fixed","Inventory holding","Network cost (excl. production)","Total landed cost","Network cost per pack","Demand within service window"]
    for i,m in enumerate(ms):
        r=6+i; fmt=PCT if "window" in m else (DEC if "per pack" in m else PKR); put(cmp,r,1,m)
        for c,sh in enumerate(["Calc_AsIs","Calc_Stage1","Calc_MILP"],2): put(cmp,r,c,f"={sh}!B{32+i}",fmt)
        put(cmp,r,5,f"=C{r}-B{r}",fmt); put(cmp,r,6,f"=D{r}-B{r}",fmt)
    put(cmp,17,1,"Annual saving vs as-is",font=BOLD); put(cmp,17,3,"=B12-C12",PKR,BOLD,GRN); put(cmp,17,4,"=B12-D12",PKR,BOLD,GRN)
    put(cmp,18,1,"One-off exit/set-up cost (ASSUMED)"); put(cmp,18,3,float(summ.one_off_cost_pkr[PLANS[2]]),PKR,BLUE); put(cmp,18,4,float(summ.one_off_cost_pkr[PLANS[3]]),PKR,BLUE)
    put(cmp,19,1,"Simple payback (years)"); put(cmp,19,3,"=C18/C17",DEC); put(cmp,19,4,"=D18/D17",DEC)
    put(cmp,20,1,"Stage 2 only (Lahore to Multan): extra saving"); put(cmp,20,4,"=D17-C17",PKR); put(cmp,21,1,"Stage 2 only: payback on extra one-off (years)"); put(cmp,21,4,"=(D18-C18)/D20",DEC)
    widths(cmp,[46,18,22,18,20,18])

    # ---- scenarios & sensitivity
    sc=pd.read_csv(OUT/"scenario_results.csv")[["scenario_id","scenario","design","response","network_cost_pkr","economic_cost_pkr","fill_rate","service_within_window","unmet_packs","open_dcs"]]
    ws=data_sheet(wb,"Scenarios",sc,"tblScen",""); n=len(sc)+1; put(ws,1,11,"vs base case, same design",font=F(bold=True,color="FFFFFF"),fill=HF)
    for r in range(2,n+1):
        put(ws,r,11,f'=F{r}-SUMIFS($F$2:$F${n},$A$2:$A${n},"S0",$C$2:$C${n},C{r})' if sc.design.iloc[r-2]!="Full redesign for scenario" else f'=F{r}-SUMIFS($F$2:$F${n},$A$2:$A${n},"S0",$D$2:$D${n},"Footprint and flows re-optimised")',PKR)
        for c,f in ((5,PKR),(6,PKR),(7,PCT),(8,PCT),(9,PKR)): ws.cell(r,c).number_format=f
    ws.column_dimensions["K"].width=24
    se=pd.read_csv(OUT/"sensitivity.csv")[["design","parameter","low_multiplier","high_multiplier","saving_low_pkr","saving_base_pkr","saving_high_pkr"]]
    ws=data_sheet(wb,"Sensitivity",se,"tblSens",""); n=len(se)+1
    put(ws,1,8,"Swing PKR",font=F(bold=True,color="FFFFFF"),fill=HF); put(ws,1,9,"Rank within design",font=F(bold=True,color="FFFFFF"),fill=HF); put(ws,1,10,"Top five?",font=F(bold=True,color="FFFFFF"),fill=HF)
    for r in range(2,n+1):
        put(ws,r,8,f"=ABS(G{r}-E{r})",PKR); put(ws,r,9,f'=COUNTIFS($A$2:$A${n},A{r},$H$2:$H${n},">"&H{r})+1'); put(ws,r,10,f'=IF(I{r}<=5,"TOP 5","")')
        for c in (5,6,7): ws.cell(r,c).number_format=PKR
    for c,w in zip("HIJ",(14,18,10)): ws.column_dimensions[c].width=w
    data_sheet(wb,"Reversal_Tests",pd.read_csv(OUT/"reversal_tests.csv").fillna("-"),"tblRev","")

    # ---- KPI SUMIFS
    k=wb.create_sheet("KPI_Summary",4); title(k,"Operational KPIs from the shipment fact table (24 months)","All figures are SUMIFS on Fact_Lane_Month (grain: month x lane).")
    rng=lambda c:f"Fact_Lane_Month!${c}$2:${c}${nF}"
    col={c:L(i+1) for i,c in enumerate(fact.columns)}
    def kpi_block(r0,label,field,keys,extra):
        put(k,r0,1,label,font=BOLD)
        head(k,r0+1,[field,"Shipments","Packs shipped","Freight PKR","Tonne-km","PKR per tonne-km","PKR per pack","On-time %","In-full %","OTIF %"])
        for i,v in enumerate(keys):
            r=r0+2+i; put(k,r,1,v)
            crit=f"{rng(col[field])},$A{r},{rng(col['echelon'])},\"{extra}\""
            for c,m,fmt in ((2,"shipments",PKR),(3,"shipped_packs",PKR),(4,"freight_pkr",PKR),(5,"tonne_km",PKR)): put(k,r,c,f"=SUMIFS({rng(col[m])},{crit})",fmt)
            put(k,r,6,f"=IFERROR(D{r}/E{r},0)",DEC); put(k,r,7,f"=IFERROR(D{r}/C{r},0)",DEC)
            for c,m in ((8,"on_time"),(9,"in_full"),(10,"otif")): put(k,r,c,f"=IFERROR(SUMIFS({rng(col[m])},{crit})/SUMIFS({rng(col['delivered_shipments'])},{crit}),0)",PCT)
        return r0+len(keys)+4
    r=kpi_block(5,"Secondary deliveries by zone","destination_id",net.K,"secondary")
    r=kpi_block(r,"Secondary deliveries by DC","origin_id",EXISTING,"secondary")
    r=kpi_block(r,"Secondary deliveries by month","month",sorted(fact.month.unique()),"secondary")
    put(k,r,1,"Primary fleet utilisation by DC",font=BOLD); head(k,r+1,["DC","Trips","Packs","Vehicle capacity","Utilisation"])
    for i,j in enumerate(EXISTING):
        q=r+2+i; put(k,q,1,j); crit=f"{rng(col['destination_id'])},A{q},{rng(col['echelon'])},\"primary\""
        for c,m in ((2,"shipments"),(3,"shipped_packs"),(4,"vehicle_capacity_packs")): put(k,q,c,f"=SUMIFS({rng(col[m])},{crit})",PKR)
        put(k,q,5,f"=C{q}/D{q}",PCT)
    widths(k,[18,12,15,15,12,17,14,11,11,10])

    # ---- Three checks
    t=wb.create_sheet("Three_Checks",5); title(t,"Three independently checked calculations","Each is rebuilt from raw inputs by a route different from the Python code path.")
    put(t,5,1,"CHECK 1 - Karachi DC safety stock must reproduce Assignment 1",font=BOLD)
    for i,(a,f,fmt) in enumerate([("A1 mean daily demand","=Inventory_A1!B2",DEC),("A1 sigma daily demand","=Inventory_A1!C2",DEC),("A1 lead time mean (days)","=Inventory_A1!D2",DEC),("A1 lead time sd","=Inventory_A1!E2",DEC),
        ("Z","="+Z_,'0.0000'),("SS = Z*SQRT(L*sd^2 + d^2*sL^2)","=B10*SQRT(B8*B7^2+B6^2*B9^2)",PKR),("Assignment-1 reported SS","=Inventory_A1!F2",PKR),("M3 network model SS (planning-year demand)","=Calc_AsIs!K22",PKR),("Difference M3 vs A1","=B13/B12-1",PCT),("Result",'=IF(AND(ABS(B11/B12-1)<0.001,ABS(B14)<0.03),"PASS","FAIL")',None)]):
        put(t,6+i,1,a); put(t,6+i,2,f,fmt)
    put(t,17,1,"CHECK 2 - Korangi to Lahore freight from coordinates",font=BOLD)
    kor=PLANTS[0]; lhe=DCS[1]
    for i,(a,f,fmt,fn) in enumerate([("Korangi latitude",kor[5],'0.000',BLUE),("Korangi longitude",kor[6],'0.000',BLUE),("Lahore DC latitude",lhe[5],'0.000',BLUE),("Lahore DC longitude",lhe[6],'0.000',BLUE),
        ("Straight-line km (haversine)","=2*6371*ASIN(SQRT(SIN(RADIANS(B20-B18)/2)^2+COS(RADIANS(B18))*COS(RADIANS(B20))*SIN(RADIANS(B21-B19)/2)^2))",PKR,None),("Circuity factor",CIRCUITY,DEC,BLUE),("Road km","=ROUND(B22*B23,0)",PKR,None),
        ("PKR per tonne-km",PRIMARY_TKM,DEC,BLUE),("Terminal charge PKR/pack",PRIMARY_TERMINAL,DEC,BLUE),("PKR/pack = terminal + t-km rate x kg/1000 x km",f"=B26+B25*{KG_}/1000*B24",'0.0000',None),("Rate card (Lanes_Rates)","="+rate_f('"L-PLT-KOR-DC-LHE"'),'0.0000',None),("Result",'=IF(ABS(B27-B28)<0.01,"PASS","FAIL")',None,None)]):
        put(t,18+i,1,a); put(t,18+i,2,f,fmt,fn)
    put(t,31,1,"CHECK 3 - Stage-1 saving rebuilt as a bridge of cost differences",font=BOLD)
    asg=lambda sh,col_:f"SUM({sh}!{col_}6:{col_}18)"
    for i,(a,f) in enumerate([("DC fixed avoided: Peshawar 12 months","=12*INDEX(DC_Costs!$B$2:$B$7,MATCH(\"DC-PEW\",DC_Costs!$A$2:$A$7,0))"),
        ("less: extra secondary freight (zones now served from Islamabad)",f"=-({asg('Calc_Stage1','J')}-{asg('Calc_AsIs','J')})"),
        ("less: extra primary freight","=-(Calc_Stage1!S28-Calc_AsIs!S28)"),("plus: handling difference",f"={asg('Calc_AsIs','K')}-{asg('Calc_Stage1','K')}"),
        ("plus: holding saving from pooling","=Calc_AsIs!M28-Calc_Stage1!M28"),("Bridge total","=SUM(B32:B36)"),("Plan comparison saving","=Plan_Comparison!C17"),("Python saving",float(summ.annual_saving_vs_asis_pkr[PLANS[2]])),
        ("Result",'=IF(AND(ABS(B37-B38)<1,ABS(B37-B39)<5),"PASS","FAIL")')]):
        put(t,32+i,1,a); put(t,32+i,2,f,PKR,BLUE if isinstance(f,float) else None)
    widths(t,[62,18])

    # ---- reconciliation
    rc=wb.create_sheet("Python_vs_Excel",6); title(rc,"Excel formulas reconciled to Python outputs")
    head(rc,5,["Measure","Excel (formula)","Python (value)","Difference","Result"])
    pairs=[]
    for plan,sh in ((PLANS[0],"Calc_AsIs"),(PLANS[2],"Calc_Stage1"),(PLANS[3],"Calc_MILP")):
        for lab,cell,key in (("network cost","B38","network_cost_pkr"),("total landed cost","B39","total_landed_pkr"),("secondary freight","B34","secondary_freight_pkr"),("DC fixed","B36","dc_fixed_pkr"),("holding","B37","holding_pkr")):
            pairs.append((f"{plan}: {lab}",f"={sh}!{cell}",float(summ[key][plan]),5))
    r_=pd.read_csv(OUT/"plan_flows.csv"); lpf=r_[r_.plan==PLANS[1]]
    s_=summ.loc[PLANS[1]]; pairs.append(("LP objective (production + freight + handling)","="+lp_obj,float(s_.production_pkr+s_.primary_freight_pkr+s_.secondary_freight_pkr+s_.handling_pkr),20))
    pairs.append(("Planning-year demand (packs)","=Zones!D19",float(summ.demand_packs.iloc[0]),0.5))
    fct=pd.read_csv(OUT/"fact_lane_month.csv")
    pairs.append(("Shipment freight, 24 months",f"=SUM({rng(col['freight_pkr'])})",float(fct.freight_pkr.sum()),1))
    pairs.append(("Shipment count",f"=SUM({rng(col['shipments'])})",float(fct.shipments.sum()),0))
    for i,(a,f,v,tol) in enumerate(pairs,6):
        put(rc,i,1,a); put(rc,i,2,f,PKR); put(rc,i,3,v,PKR,BLUE); put(rc,i,4,f"=B{i}-C{i}",DEC); put(rc,i,5,f'=IF(ABS(D{i})<={tol},"PASS","CHECK")')
    widths(rc,[56,18,18,14,10])
    for ws_ in (rc,t):
        ws_.conditional_formatting.add("A1:E60",CellIsRule(operator="equal",formula=['"PASS"'],fill=GRN))

    cat=pd.read_csv(OUT/"kpi_catalogue.csv"); ws=data_sheet(wb,"KPI_Catalogue",cat,"tblKPI","")
    for i,w in enumerate([30,60,34,40,50],1): ws.column_dimensions[L(i)].width=w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    vr=pd.read_csv(OUT/"validation_report.csv").fillna(""); ws=data_sheet(wb,"Validation",vr,"tblVal",""); ws.column_dimensions["B"].width=75; ws.column_dimensions["D"].width=60

    title(readme,"Surbex-Z (ABOT) Distribution Network Optimisation - MGT-353 Portfolio Milestone 3","Faria Zulfiqar (28774)")
    guide=[("Sheet","What it does"),("Inputs / Zones","Global parameters (blue) and planning-year demand by zone (formulas)."),("Plan_Comparison","As-is vs Stage 1 vs MILP optimum, saving, payback."),
        ("Calc_AsIs / Calc_Stage1 / Calc_MILP","Auditable cost, flow, capacity, service and safety-stock calculation per plan."),("KPI_Summary","Pivot-style KPIs with SUMIFS on the fact table."),
        ("Three_Checks","Three independent calculation checks."),("Python_vs_Excel","Reconciliation to the Python results."),("Solver_LP / Solver_MILP","Solver models, pre-loaded. Data > Solver > Solve (enable the Solver add-in first)."),
        ("Scenarios / Sensitivity / Reversal_Tests","Python results with Excel delta, swing and rank formulas."),("Nodes ... Fact_Lane_Month","Source tables (Excel Tables, ready for PivotTables)."),
        ("KPI_Catalogue / Validation","KPI definitions and executed test results."),("Power Query","Queries are NOT embedded. Import with excel/PowerQuery_M_scripts.txt; steps in docs/PowerQuery_PivotTable_Solver_guide.md."),
        ("PivotTables","See excel/MGT353_M3_Pivot_Analysis.xlsx. Add slicers in desktop Excel (PivotTable Analyze > Insert Slicer)."),("GitHub",GITHUB)]
    for i,(a,b) in enumerate(guide,5):
        put(readme,i,1,a,font=F(bold=True,color="FFFFFF") if i==5 else BOLD,fill=HF if i==5 else None); put(readme,i,2,b,font=F(bold=True,color="FFFFFF") if i==5 else None,fill=HF if i==5 else None)
        readme.cell(i,2).alignment=Alignment(wrap_text=True,vertical="top")
    widths(readme,[42,110])
    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage=True; ws.page_setup.orientation="landscape"; ws.page_setup.fitToHeight=0
        ws.oddFooter.center.text=LABEL; ws.oddFooter.center.size=8
    wb.save(XL); print("saved",XL)
if __name__=="__main__":
    main()
