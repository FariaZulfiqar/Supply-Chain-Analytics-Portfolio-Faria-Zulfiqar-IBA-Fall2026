"""Excel workbook with live formulas reconciled to Python, plus Power Query M scripts.
Formulas are recalculated in LibreOffice afterwards and checked (see verify())."""
import json, shutil, subprocess, tempfile, numpy as np, pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.chart import LineChart, BarChart, Reference
from params import *
import s04_analytics as A

NAVY=PatternFill("solid",fgColor="10233F"); INPUT=PatternFill("solid",fgColor="FFF2CC"); HEAD=PatternFill("solid",fgColor="DCE6F5")
BOLD=Font(bold=True); WH=Font(bold=True,color="FFFFFF"); thin=Side(style="thin",color="D0D7E2")
R=lambda n: pd.read_csv(DATA/f"{n}.csv", low_memory=False)
FILE=XL/"MGT353_M4_Procurement_SurbexZ.xlsx"

def title(ws,text,sub=""):
    ws["A1"]=text; ws["A1"].font=Font(bold=True,size=15,color="10233F")
    ws["A2"]=LABEL; ws["A2"].font=Font(italic=True,color="8A5A00")
    if sub: ws["A3"]=sub; ws["A3"].font=Font(color="5B6575")
def header(ws,row,vals,col=1,fill=HEAD):
    for j,v in enumerate(vals):
        c=ws.cell(row,col+j,v); c.font=BOLD; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical="center"); c.border=Border(bottom=thin)
def widths(ws,w):
    for i,x in enumerate(w,1): ws.column_dimensions[L(i)].width=x
def passfail(ws,rng):
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal",formula=['"PASS"'],fill=PatternFill("solid",fgColor="D9F2D9")))
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal",formula=['"FAIL"'],fill=PatternFill("solid",fgColor="F8D0D0")))

def build():
    XL.mkdir(exist_ok=True)
    res=json.load(open(OUT/"results.json")); K=res["kpi"]
    f=R("p2p_po_line_fact")
    months=[str(p) for p in pd.period_range(START.to_period("M"),CUTOFF.to_period("M"),freq="M")]
    f.insert(0,"month_no",f.po_month.map({m:i+1 for i,m in enumerate(months)}))
    for c in ["in_product_bom","contract_available"]: f[c]=f[c].astype(int)
    f["contract_value_PKR"]=np.where((f.contract_available==1)&(f.line_status!="Cancelled"), f.ordered_value_PKR, 0)
    f["on_contract_value_PKR"]=np.where(f.sourcing_method=="CONTRACT_CALLOFF", f.contract_value_PKR, 0)
    f["billed_flag"]=(f.billed_quantity>0).astype(int); f["mismatch_flag"]=((f.exception_count>0)&(f.billed_quantity>0)).astype(int)
    f["rejected_flag"]=(f.rejected_quantity>0).astype(int)
    n=len(f); last=n+1
    col={c:L(i+1) for i,c in enumerate(f.columns)}
    rng=lambda c: f"Fact!${col[c]}$2:${col[c]}${last}"
    wb=Workbook()
    ws=wb.active; ws.title="README"
    title(ws,"MGT-353 Milestone 4: Procurement and Sourcing Analytics workbook",f"{STUDENT} ({ERP}) · Abbott Laboratories (Pakistan), ABOT · Surbex-Z 30-tablet bottle · BOM v{BOM_VERSION} · cut-off {CUTOFF.date()}")
    rows=[("Sheet","What it does"),("Fact","p2p_po_line_fact: ONE row per PO line (10,000). Receipts, invoices and payments are summed per line before joining, so totals are not double counted. Formatted as a Table: Table Design > Insert Slicer."),
      ("KPI_Dashboard","Choose category, origin, supplier and month range in the yellow cells; all KPIs recalculate. The reconciliation column compares full-data values with Python."),
      ("Monthly_Trend","Formula-driven monthly trend with charts (follows the same selections)."),("Supplier_Scorecard","COUNTIFS/SUMIFS per supplier, checked against Python."),
      ("BOM_Explosion","Requirements for 1,000 packs from BOM v1.1; change the yellow cell."),("Risk_Scenarios","Auditable version of the forward model. Pick a scenario in B4; current and recommended plans are compared with Python."),
      ("Solver_LP","Sourcing allocation LP laid out for Excel Solver, pre-loaded with the Python optimum."),("Three_Checks","Three calculations re-done from source rows."),
      ("Power Query","M scripts are in excel/PowerQuery_M_scripts.txt; steps in docs/PowerQuery_guide.md. They must be loaded in desktop Excel by the student.")]
    for i,(a,b) in enumerate(rows,5):
        ws.cell(i,1,a); ws.cell(i,2,b).alignment=Alignment(wrap_text=True,vertical="top")
        if i==5: header(ws,5,[a,b])
    widths(ws,[22,120])

    fs=wb.create_sheet("Fact"); fs.append(list(f.columns))
    for row in f.itertuples(index=False):
        fs.append([None if (isinstance(v,float) and np.isnan(v)) else v for v in row])
    t=Table(displayName="tblFact", ref=f"A1:{L(f.shape[1])}{last}"); t.tableStyleInfo=TableStyleInfo(name="TableStyleLight9",showRowStripes=True); fs.add_table(t); fs.freeze_panes="C2"
    for i in range(1,f.shape[1]+1): fs.column_dimensions[L(i)].width=16

    lists=wb.create_sheet("Lists")
    cats=sorted(f.category.unique()); sups=sorted(f.supplier_id.unique())
    for j,(h,v) in enumerate([("Category",["All"]+cats),("Origin",["All","Local","Import"]),("Supplier",["All"]+sups),("Month",list(range(1,25))),("Label",months)],1):
        lists.cell(1,j,h).font=BOLD
        for i,x in enumerate(v,2): lists.cell(i,j,x)

    k=wb.create_sheet("KPI_Dashboard",1)
    title(k,"KPI dashboard (formula driven)","Yellow cells are selectors. Month 1 = Dec 2024, month 24 = Nov 2026.")
    for i,(lab,val,src) in enumerate([("Category","All",f"Lists!$A$2:$A${len(cats)+2}"),("Origin","All","Lists!$B$2:$B$4"),("Supplier","All",f"Lists!$C$2:$C${len(sups)+2}"),("From month",1,"Lists!$D$2:$D$25"),("To month",24,"Lists!$D$2:$D$25")],4):
        k.cell(i,1,lab).font=BOLD; c=k.cell(i,2,val); c.fill=INPUT
        dv=DataValidation(type="list",formula1=src,allow_blank=False); k.add_data_validation(dv); dv.add(c)
    k["C7"]='=INDEX(Lists!$E$2:$E$25,B7)'; k["C8"]='=INDEX(Lists!$E$2:$E$25,B8)'
    k["E4"]="criteria"; k["E4"].font=Font(color="999999")
    k["F4"]='=IF(B4="All","*",B4)'; k["F5"]='=IF(B5="All","*",B5)'; k["F6"]='=IF(B6="All","*",B6)'
    crit=f'{rng("category")},$F$4,{rng("local_import")},$F$5,{rng("supplier_id")},$F$6,{rng("month_no")},">="&$B$7,{rng("month_no")},"<="&$B$8'
    S=lambda c,extra="": f'SUMIFS({rng(c)},{crit}{extra})'
    C=lambda extra="": f'COUNTIFS({crit}{extra})'
    el=f',{rng("otif_eligible")},1'
    spec=[("PO lines",f"={C()}","count","po_lines",1),("Committed PO value (ex tax)",f'={S("ordered_value_PKR")}',"PKR","ordered_value",1),
      ("Open commitment",f'={S("open_commitment_PKR")}',"PKR","open_commitment",1),("Accepted receipt value",f'={S("accepted_value_PKR")}',"PKR","accepted_value",1),
      ("Invoiced (ex tax)",f'={S("invoiced_net_PKR")}',"PKR","invoiced_net",1),("Invoiced (incl. tax)",f'={S("invoiced_gross_PKR")}',"PKR","invoiced_gross",1),
      ("Paid",f'={S("paid_PKR")}',"PKR","paid",1),("Open payables",f'={S("open_payable_PKR")}',"PKR","open_payable",1),("Overdue payables",f'={S("overdue_PKR")}',"PKR","overdue",1),
      ("Negotiated saving (all ordered)",f'={S("negotiated_saving_PKR")}',"PKR","negotiated_saving",1),("Realised saving (matched lines)",f'={S("realised_saving_PKR")}',"PKR","realised_saving",1),
      ("Leakage",f'={S("total_leakage_PKR")}',"PKR","leakage",1),("Purchase price variance",f'={S("ppv_PKR")}',"PKR","ppv",1),("of which FX",f'={S("ppv_fx_PKR")}',"PKR","ppv_fx",1),
      ("OTIF",f'=IFERROR({C(el+","+rng("otif")+",1")}/{C(el)},"-")',"%","otif_pct",100),("On time",f'=IFERROR({C(el+","+rng("on_time")+",1")}/{C(el)},"-")',"%","on_time_pct",100),
      ("In full",f'=IFERROR({C(el+","+rng("in_full")+",1")}/{C(el)},"-")',"%","in_full_pct",100),
      ("Receipt lines with no rejection",f'=IFERROR(1-{C(","+rng("rejected_flag")+",1")}/{C(","+rng("received_quantity")+","+chr(34)+">0"+chr(34))},"-")',"%","acceptance_pct",100),
      ("Contract compliance (value)",f'=IFERROR({S("on_contract_value_PKR")}/{S("contract_value_PKR")},"-")',"%","contract_compliance_pct",100),
      ("PR approval days (average)",f'=IFERROR(AVERAGEIFS({rng("pr_approval_days")},{crit}),"-")',"days","pr_approval_days",1),
      ("PR to PO days (average)",f'=IFERROR(AVERAGEIFS({rng("pr_to_po_days")},{crit}),"-")',"days","pr_to_po_days",1),
      ("PO to final receipt days (average)",f'=IFERROR(AVERAGEIFS({rng("po_to_receipt_days")},{crit}),"-")',"days","po_to_receipt_days",1),
      ("Invoice mismatch rate",f'=IFERROR({S("mismatch_flag")}/{S("billed_flag")},"-")',"%","mismatch_pct",100)]
    header(k,10,["KPI","Selection value","Unit","Full-data value (Excel)","Python value","Check"])
    allc=lambda fml: fml.replace("$F$4",'"*"').replace("$F$5",'"*"').replace("$F$6",'"*"').replace('">="&$B$7','">=1"').replace('"<="&$B$8','"<=24"')
    for i,(lab,fml,unit,key,scale) in enumerate(spec,11):
        k.cell(i,1,lab); a=k.cell(i,2,fml); b=k.cell(i,4,allc(fml)); k.cell(i,3,unit)
        k.cell(i,5,K[key]/scale)
        k.cell(i,6,f'=IF(ABS(D{i}-E{i})<=MAX(0.0001,ABS(E{i})*0.00001),"PASS","FAIL")')
        for c in (a,b,k.cell(i,5)): c.number_format="0.0%" if unit=="%" else ("0.00" if unit=="days" else "#,##0")
    passfail(k,f"F11:F{10+len(spec)}"); widths(k,[36,20,8,24,18,10])

    m=wb.create_sheet("Monthly_Trend",2); title(m,"Monthly trend (follows KPI_Dashboard category, origin and supplier selections)")
    header(m,4,["Month","Label","Committed PKR","Invoiced PKR","Realised saving","Leakage","OTIF","PR to PO days"])
    c2=f'{rng("category")},KPI_Dashboard!$F$4,{rng("local_import")},KPI_Dashboard!$F$5,{rng("supplier_id")},KPI_Dashboard!$F$6'
    for i in range(24):
        r=5+i; mc=f'{c2},{rng("month_no")},$A{r}'
        m.cell(r,1,i+1); m.cell(r,2,months[i])
        for j,c in enumerate(["ordered_value_PKR","invoiced_net_PKR","realised_saving_PKR","total_leakage_PKR"],3):
            m.cell(r,j,f'=SUMIFS({rng(c)},{mc})').number_format="#,##0"
        m.cell(r,7,f'=IFERROR(SUMIFS({rng("otif")},{mc})/SUMIFS({rng("otif_eligible")},{mc}),0)').number_format="0.0%"
        m.cell(r,8,f'=IFERROR(AVERAGEIFS({rng("pr_to_po_days")},{mc}),0)').number_format="0.00"
    for anchor,ttl,cols,yt in [("J4","Committed vs invoiced (PKR)",(3,4),"PKR"),("J21","Realised saving vs leakage (PKR)",(5,6),"PKR"),("J38","OTIF",(7,7),"share")]:
        ch=LineChart(); ch.title=ttl; ch.height=7.5; ch.width=22; ch.y_axis.title=yt
        ch.add_data(Reference(m,min_col=cols[0],max_col=cols[1],min_row=4,max_row=28),titles_from_data=True); ch.set_categories(Reference(m,min_col=2,min_row=5,max_row=28))
        ch.x_axis.delete=False; ch.y_axis.delete=False; m.add_chart(ch,anchor)
    widths(m,[8,10,15,15,15,12,9,14])

    s=wb.create_sheet("Supplier_Scorecard",3); title(s,"Supplier scorecard (24 months)")
    card=pd.read_csv(OUT/"supplier_scorecard.csv")
    header(s,4,["Supplier","Name","Segment","PO lines","Invoiced PKR","Spend share","OTIF","On time","Lines rejected","Leakage PKR","Python spend","Python OTIF","Check","Score (Python)","Action"])
    end=4+len(card)
    for i,row in enumerate(card.itertuples(),5):
        sc=f'{rng("supplier_id")},$A{i}'
        vals=[row.supplier_id,row.supplier_name,row.segment,f'=COUNTIFS({sc})',f'=SUMIFS({rng("invoiced_net_PKR")},{sc})',f'=E{i}/SUM($E$5:$E${end})',
          f'=IFERROR(SUMIFS({rng("otif")},{sc})/SUMIFS({rng("otif_eligible")},{sc}),0)',f'=IFERROR(SUMIFS({rng("on_time")},{sc})/SUMIFS({rng("otif_eligible")},{sc}),0)',
          f'=IFERROR(SUMIFS({rng("rejected_flag")},{sc})/D{i},0)',f'=SUMIFS({rng("total_leakage_PKR")},{sc})',row.invoiced_net_PKR,row.otif_pct/100,
          f'=IF(AND(ABS(E{i}-K{i})<=2,ABS(G{i}-L{i})<=0.001),"PASS","FAIL")',row.score,row.action]
        for j,v in enumerate(vals,1):
            c=s.cell(i,j,v)
            if j in (5,10,11): c.number_format="#,##0"
            if j in (6,7,8,9,12): c.number_format="0.0%"
    s.cell(end+2,1,"HHI (all suppliers)"); s.cell(end+2,5,f"=SUMPRODUCT((F5:F{end}*100)^2)").number_format="#,##0"
    passfail(s,f"M5:M{end}"); widths(s,[10,42,12,9,15,10,8,8,10,12,14,10,8,10,58]); s.freeze_panes="C5"

    b=wb.create_sheet("BOM_Explosion"); title(b,"BOM v1.1 requirements explosion"); b["A4"]="Finished packs"; b["B4"]=1000; b["B4"].fill=INPUT
    header(b,6,["Component","Name","UoM","Gross per pack","Scrap %","Net per pack","Gross requirement","Net requirement","Unit cost PKR","Material cost PKR"])
    bom=R("product_bom"); buy=bom[bom.sourcing_type=="Buy"]
    for i,r in enumerate(buy.itertuples(),7):
        for j,v in enumerate([r.component_id,r.component_name,r.component_uom,r.gross_usage,r.scrap_yield_percent/100,f"=D{i}/(1-E{i})",f"=D{i}*$B$4",f"=F{i}*$B$4",r.unit_cost_PKR,f"=H{i}*I{i}"],1):
            c=b.cell(i,j,v); c.number_format={5:"0.0%",4:"0.000000",6:"0.000000",7:"#,##0.00",8:"#,##0.00",10:"#,##0"}.get(j,"General")
    e=7+len(buy); b.cell(e,1,"Total material cost").font=BOLD; b.cell(e,10,f"=SUM(J7:J{e-1})").number_format="#,##0"; b.cell(e+1,1,"Per pack"); b.cell(e+1,10,f"=J{e}/B4").number_format="0.00"
    widths(b,[18,62,8,14,8,14,16,16,12,16])

    # ---------- forward risk model ----------
    rs=wb.create_sheet("Risk_Scenarios"); title(rs,"Forward sourcing-risk model (one planning year)","Each row = one material under one plan. Formulas mirror code/s04_analytics.py evaluate().")
    mats,packs=A.material_inputs(); pol=pd.read_csv(OUT/"sourcing_policy_by_material.csv").set_index("item_id"); sc=pd.read_csv(OUT/"scenario_results.csv")
    leak,ind=A.leakage_annual()
    codes=list(dict.fromkeys(sc.code)); names={r.code:r.scenario for r in sc.itertuples()}
    fail=mats["M01"]["primary"]["supplier"]
    mult={"S0":(1,1,1,1,""),"S1":(1,1,1,1,fail),"S2":(1.15,1,1,1,""),"S3":(1,1.12,1,1,""),"S4":(1,1,2,1,""),"S5":(1,1,1,1.25,"")}
    header(rs,3,["Code","Scenario","FX mult","Material mult","Defect mult","Lead-time mult","Failed supplier"],col=12)
    for i,c in enumerate(codes,4):
        for j,v in enumerate([c,names[c],*mult[c]],12): rs.cell(i,j,v)
    rs["A4"]="Select scenario"; rs["A4"].font=BOLD; rs["B4"]="S0"; rs["B4"].fill=INPUT
    dv=DataValidation(type="list",formula1="$L$4:$L$9"); rs.add_data_validation(dv); dv.add("B4")
    for i,(lab,colx) in enumerate([("FX multiplier","N"),("Material multiplier","O"),("Defect multiplier","P"),("Lead-time multiplier","Q"),("Failed supplier","R")],5):
        rs.cell(i,1,lab); rs.cell(i,2,f'=INDEX(${colx}$4:${colx}$9,MATCH($B$4,$L$4:$L$9,0))&""' if colx=="R" else f'=INDEX(${colx}$4:${colx}$9,MATCH($B$4,$L$4:$L$9,0))')
    params=[("Holding rate",HOLDING),("Lost margin per pack PKR",LOST_MARGIN_PACK),("Packs per year",packs),("FG cover days",A.FG_COVER),("Delay-to-lost-sales share",A.DELAY_LOSS),
        ("Alternate emergency capacity",A.ALT_CAP),("Ramp days if alternate active",A.RAMP_ACTIVE),("Outage probability import",A.OUT_P_IMPORT),("Outage probability local",A.OUT_P_LOCAL),
        ("Short outage days",90),("Long outage days",180),("Share of outages that are long",1/3),("Reject handling cost share",A.REJECT_HANDLING),("Qualification cost import",A.QUAL_COST[True]),("Qualification cost local",A.QUAL_COST[False]),
        ("Indirect spend per year",ind),("Annual leakage",leak),("Control cost",A.CONTROL_COST),("Leakage removed by controls",A.LEVER)]
    P={}
    for i,(lab,v) in enumerate(params,11):
        rs.cell(i,1,lab); c=rs.cell(i,2,v); c.fill=INPUT; P[lab]=f"$B${i}"
    start=11+len(params)+2
    hdr=["Plan","Item","D (units/yr)","Alt share","Safety days","Price 1","Price 2","Import 1","Import 2","Late mean 1","Late mean 2","Late sd 1","Late sd 2","Reject 1","Reject 2","Lead days","Supplier 1","Supplier 2",
         "Purchase","Holding","Quality","Qualification","Delay days","Reject days","Outage days","Short days","Lost margin","Total cost","SS value"]
    header(rs,start,hdr)
    r=start+1; blocks={}
    for plan,sh,ss in [("Current","current_alt_share","current_safety_days"),("Recommended","recommended_alt_share","recommended_safety_days")]:
        first=r
        for key,mm in mats.items():
            p,a=mm["primary"],mm["alternate"]
            share = mm["current_share"] if plan=="Current" else pol.loc[key,sh]
            vals=[plan,key,mm["D"],float(share),float(pol.loc[key,ss]),p["price"],a["price"],int(p["imp"]),int(a["imp"]),p["mean_late"],a["mean_late"],p["sd_late"],a["sd_late"],p["reject"],a["reject"],p["lead"],p["supplier"],a["supplier"]]
            for j,v in enumerate(vals,1): rs.cell(r,j,v)
            fx1=f"IF(H{r}=1,$B$5,1)*$B$6"; fx2=f"IF(I{r}=1,$B$5,1)*$B$6"
            F={}
            F["S"]=f"=C{r}*((1-D{r})*F{r}*{fx1}+D{r}*G{r}*{fx2})"
            F["T"]=f"={P['Holding rate']}*(S{r}/C{r})*C{r}/365*E{r}"
            F["U"]=f"=C{r}*((1-D{r})*N{r}*$B$7*F{r}*{fx1}+D{r}*O{r}*$B$7*G{r}*{fx2})*{P['Reject handling cost share']}"
            F["V"]=f"=IF(D{r}>0,IF(I{r}=1,{P['Qualification cost import']},{P['Qualification cost local']}),0)"
            def delay(mu,sd,w):
                m_=f"({mu}{r}+0.3*($B$8-1)*P{r})"; s_=f"({sd}{r}*$B$8)"; k_=f"((E{r}-{m_})/{s_})"
                return f"IF({w}>0,12*{w}*{s_}*(_xlfn.NORM.S.DIST({k_},FALSE)-{k_}*(1-_xlfn.NORM.S.DIST({k_},TRUE))),0)"
            F["W"]=f"={delay('J','L',f'(1-D{r})')}+{delay('K','M',f'D{r}')}"
            rej=lambda rr,w: f"12*{w}*MIN(1,{rr}{r}*$B$7)*MAX(0,0.5*P{r}*$B$8-E{r})*0.25"
            F["X"]=f"={rej('N',f'(1-D{r})')}+{rej('O',f'D{r}')}"
            def outage(w,other,sup,imp):
                ramp=f"IF({other}>0,{P['Ramp days if alternate active']},P{r}*$B$8+14)"
                gap=lambda Lc: f"MAX(0,{w}*{Lc}-{P['Alternate emergency capacity']}*{w}*MAX(0,{Lc}-{ramp})-E{r}-{P['FG cover days']})"
                prob=f"IF({imp}{r}=1,{P['Outage probability import']},{P['Outage probability local']})"
                long_=P['Long outage days']; short_=P['Short outage days']; wl=P['Share of outages that are long']
                return f"IF({w}>0,IF($B$9={sup}{r},{gap(long_)},{prob}*((1-{wl})*{gap(short_)}+{wl}*{gap(long_)})),0)"
            F["Y"]=f"={outage(f'(1-D{r})',f'D{r}','Q','H')}+{outage(f'D{r}',f'(1-D{r})','R','I')}"
            F["Z"]=f"={P['Delay-to-lost-sales share']}*(W{r}+X{r})+Y{r}"
            F["AA"]=f"={P['Packs per year']}/365*Z{r}*{P['Lost margin per pack PKR']}"
            F["AB"]=f"=S{r}+T{r}+U{r}+V{r}+AA{r}"
            F["AC"]=f"=(S{r}/C{r})*C{r}/365*E{r}"
            for cc,fm in F.items(): rs[f"{cc}{r}"]=fm; rs[f"{cc}{r}"].number_format="#,##0.00" if cc in "WXYZ" else "#,##0"
            r+=1
        blocks[plan]=(first,r-1)
    s0=r+2
    header(rs,s0,["Portfolio result","Current","Recommended"])
    def tot(c,p): a,bb=blocks[p]; return f"SUM({c}{a}:{c}{bb})"
    ind_f=f"{P['Indirect spend per year']}*IF($B$5<>1,$B$5^0.25,1)"
    rs.cell(s0+1,1,"Expected annual cost PKR"); rs.cell(s0+1,2,f"={tot('AB','Current')}+{ind_f}"); rs.cell(s0+1,3,f"={tot('AB','Recommended')}+{ind_f}+{P['Control cost']}-{P['Annual leakage']}*{P['Leakage removed by controls']}")
    rs.cell(s0+2,1,"Material availability"); rs.cell(s0+2,2,f"=MAX(0,1-{tot('Z','Current')}/312)"); rs.cell(s0+2,3,f"=MAX(0,1-{tot('Z','Recommended')}/312)")
    rs.cell(s0+3,1,"Python annual cost PKR")
    for j,plan in ((2,"Current practice"),(3,"Recommended plan")):
        vals="{"+",".join(str(int(sc[(sc.code==c)&(sc.plan==plan)].annual_cost_PKR.iloc[0])) for c in codes)+"}"
        rs.cell(s0+3,j,f'=INDEX({vals},MATCH($B$4,{{"S0","S1","S2","S3","S4","S5"}},0))')
        rs.cell(s0+4,j,f'=IF(ABS({L(j)}{s0+1}-{L(j)}{s0+3})<=500,"PASS","FAIL")')
    rs.cell(s0+4,1,"Check"); rs.cell(s0+5,1,"Saving of recommended plan"); rs.cell(s0+5,2,f"=B{s0+1}-C{s0+1}")
    for rr in (s0+1,s0+3,s0+5):
        for j in (2,3): rs.cell(rr,j).number_format="#,##0"
    for j in (2,3): rs.cell(s0+2,j).number_format="0.00%"
    passfail(rs,f"B{s0+4}:C{s0+4}")
    widths(rs,[34,18,14,10,10,11,11,8,8,10,10,10,24,10,12,12,12,12,14,12,11,12,11,11,11,11,13,14,12])
    risk_check=(s0+4)

    lp=pd.read_csv(OUT/"sourcing_lp.csv"); sl=wb.create_sheet("Solver_LP")
    title(sl,"Sourcing allocation LP","Solver: Min F3; by changing H8:H27; subject to H>=F, H<=G, K8:K17 = J8:J17, F4<=0. Engine: Simplex LP.")
    header(sl,7,["Item","Role","Supplier","Risk-adj. unit cost","Unit price","Min qty","Max qty","Quantity (variable)","Reject rate","Demand","Allocated"])
    items=list(dict.fromkeys(lp.item_id))
    for i,r_ in enumerate(lp.itertuples(),8):
        for j,v in enumerate([r_.item_id,r_.role,r_.supplier_id,r_.risk_adjusted_unit_cost_PKR,r_.invoice_unit_price_PKR,r_.min_qty,r_.max_qty,r_.optimal_qty,r_.reject_rate],1):
            c=sl.cell(i,j,v); c.number_format="0.0000" if j==9 else ("#,##0.00" if j>3 else "General")
            if j==8: c.fill=INPUT
    for i,it in enumerate(items,8):
        sl.cell(i,13,it); sl.cell(i,10,f"=INDEX({{{','.join(repr(float(lp[lp.item_id==x].demand.iloc[0])) for x in items)}}},{i-7})").number_format="#,##0"
        sl.cell(i,11,f"=SUMIF($A$8:$A$27,M{i},$H$8:$H$27)").number_format="#,##0"
    sl["M7"]="Item"
    sl["E3"]="Total risk-adjusted cost"; sl["F3"]="=SUMPRODUCT(D8:D27,H8:H27)"; sl["F3"].number_format="#,##0"
    sl["E4"]="Quality constraint (must be <= 0)"; sl["F4"]=f"=SUMPRODUCT(E8:E27,I8:I27,H8:H27)-{res['lp']['reject_target']!r}*SUMPRODUCT(E8:E27,H8:H27)"; sl["F4"].number_format="#,##0"
    sl["E5"]="Python objective"; sl["F5"]=res["lp"]["objective"]; sl["F5"].number_format="#,##0"; sl["G5"]='=IF(ABS(F3-F5)<=5,"PASS","FAIL")'
    passfail(sl,"G5"); widths(sl,[8,11,10,18,26,16,14,20,11,14,14,4,8])

    tc=wb.create_sheet("Three_Checks"); title(tc,"Three independent calculations","Each recomputes from base rows, not from the summary being checked.")
    pl=f[(f.exception_count>0)&(f.discount_missed_PKR>0)&(f.receipt_count==1)].iloc[0]
    il=R("invoice_lines"); x=il[il.po_line_id==pl.po_line_id].iloc[0]
    rows=[("Check 1: S01 on-time-in-full",None),("Due lines (eligible)",f'=COUNTIFS({rng("supplier_id")},"S01",{rng("otif_eligible")},1)'),
      ("Lines with >=98% received by promise date",f'=SUMPRODUCT(({rng("supplier_id")}="S01")*({rng("otif_eligible")}=1)*({rng("received_by_promise_quantity")}>=0.98*{rng("ordered_quantity")}))'),
      ("OTIF recomputed","=B6/B5"),("OTIF in scorecard (Python)",float(card.set_index("supplier_id").otif_pct["S01"])/100),("Check",'=IF(ABS(B7-B8)<=0.001,"PASS","FAIL")'),
      (f"Check 2: invoice line for {pl.po_line_id}",None),("Billed quantity",float(x.billed_quantity)),("Invoice unit price PKR",float(x.invoice_unit_price_PKR)),("Realised discount %",float(x.realised_discount_pct)/100),("Tax rate",float(x.tax_rate)),
      ("Gross recomputed","=ROUND(ROUND(B11*B12*(1-B13),2)*(1+B14),2)"),("Gross on invoice",float(x.line_gross_PKR)),("Agreed discount %",float(x.agreed_discount_pct)/100),("Discount not received PKR","=ROUND(B11*B12*0+B11*"+repr(float(x.po_unit_price_PKR))+"*(B17-B13),2)"),("Check",'=IF(ABS(B15-B16)<=0.02,"PASS","FAIL")'),
      ("Check 3: M01 requirement for 1,000 packs",None),("mg per tablet (BOM)",170.162),("Tablets per pack",30),("Scrap",0.04),("kg required","=B21*B22*1000/1000000/(1-B23)"),("kg in BOM explosion",float(buy.set_index("component_id").net_requirement["M01"])*1000),("Check",'=IF(ABS(B24-B25)<=0.0001,"PASS","FAIL")')]
    for i,(a,v) in enumerate(rows,4):
        c=tc.cell(i,1,a)
        if v is None: c.font=BOLD; c.fill=HEAD; tc.cell(i,2).fill=HEAD
        else:
            d=tc.cell(i,2,v)
            if a.startswith("OTIF"): d.number_format="0.00%"
            elif "%" in a or a in ("Tax rate","Scrap"): d.number_format="0.0%"
            else: d.number_format="#,##0.00" if not a.startswith("Due") and not a.startswith("Lines") else "0"
    passfail(tc,"B4:B30"); widths(tc,[48,20])
    for w in wb.worksheets:
        w.sheet_view.zoomScale=95
        w.page_setup.orientation="landscape"
    wb.save(FILE)
    return risk_check

def powerquery():
    names=[p.stem for p in sorted(DATA.glob("*.csv"))]
    out=["// Power Query M scripts - MGT-353 Milestone 4. Excel: Data > Get Data > Launch Power Query Editor > New Source > Blank Query > Advanced Editor.",
         "// 1) Create a text parameter query named DataFolder holding the full path of the data folder, ending with a backslash, e.g. \"C:\\M4\\data\\\"",""]
    for n in names:
        df=pd.read_csv(DATA/f"{n}.csv", low_memory=False)
        types=[]
        for c,t in df.dtypes.items():
            if c.endswith("_date") or c in ("valid_from","valid_to","effective_from"): m="type date"
            elif t==bool: m="type logical"
            elif np.issubdtype(t,np.integer) if isinstance(t,np.dtype) else False: m="Int64.Type"
            elif isinstance(t,np.dtype) and np.issubdtype(t,np.floating): m="type number"
            else: m="type text"
            types.append(f'{{"{c}", {m}}}')
        out+= [f"// ===== Query: {n} =====", "let", f'    Source = Csv.Document(File.Contents(DataFolder & "{n}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
               "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),", f"    Typed = Table.TransformColumnTypes(Headers, {{{', '.join(types)}}}, \"en-US\")", "in", "    Typed", ""]
    out+=["// ===== Query: PO_Line_Model (joins on stable keys; reference queries above) =====","let",
      '    A = Table.NestedJoin(po_lines, {"po_id"}, po_headers, {"po_id"}, "h", JoinKind.LeftOuter),',
      '    B = Table.ExpandTableColumn(A, "h", {"supplier_id","po_issue_date","priority","payment_terms_days"}),',
      '    C = Table.NestedJoin(B, {"supplier_id"}, supplier_master, {"supplier_id"}, "s", JoinKind.LeftOuter),',
      '    D = Table.ExpandTableColumn(C, "s", {"supplier_name","local_import","category"}, {"supplier_name","local_import","supplier_category"}),',
      '    // aggregate receipts BEFORE joining so PO lines are not duplicated',
      '    G = Table.Group(grn_lines, {"po_line_id"}, {{"received_quantity", each List.Sum([received_quantity]), type number}}),',
      '    E = Table.NestedJoin(D, {"po_line_id"}, G, {"po_line_id"}, "g", JoinKind.LeftOuter),',
      '    F = Table.ExpandTableColumn(E, "g", {"received_quantity"}),',
      '    I = Table.Group(invoice_lines, {"po_line_id"}, {{"invoiced_net_PKR", each List.Sum([line_net_PKR]), type number}, {"billed_quantity", each List.Sum([billed_quantity]), type number}}),',
      '    H = Table.NestedJoin(F, {"po_line_id"}, I, {"po_line_id"}, "i", JoinKind.LeftOuter),',
      '    J = Table.ExpandTableColumn(H, "i", {"invoiced_net_PKR","billed_quantity"}),',
      '    Clean = Table.ReplaceValue(J, null, 0, Replacer.ReplaceValue, {"received_quantity","invoiced_net_PKR","billed_quantity"})',"in","    Clean",""]
    (XL/"PowerQuery_M_scripts.txt").write_text("\n".join(out))

def verify():
    """Recalculate in LibreOffice and confirm every check passes and no cell holds an error."""
    tmp=Path(tempfile.mkdtemp())
    subprocess.run(["soffice","--headless","--calc","--convert-to","xlsx","--outdir",str(tmp),str(FILE)],check=True,capture_output=True,timeout=900)
    wb=load_workbook(tmp/FILE.name,data_only=True,read_only=True)
    errs=[];counts={"PASS":0,"FAIL":0};fails=[]
    for ws in wb.worksheets:
        if ws.title=="Fact": continue
        for row in ws.iter_rows():
            for c in row:
                v=c.value
                if isinstance(v,str):
                    if v.startswith("#") or v.startswith("Err:"): errs.append((ws.title,c.coordinate,v))
                    if v in counts:
                        counts[v]+=1
                        if v=="FAIL": fails.append((ws.title,c.coordinate))
    msg=f"Workbook recalculated in LibreOffice: {counts['PASS']} checks PASS, {counts['FAIL']} FAIL, {len(errs)} error cells.\n"
    (OUT/"excel_check.txt").write_text(msg); print(msg, fails[:10], errs[:10])
    shutil.rmtree(tmp)
    assert not fails and not errs

from pathlib import Path
def main():
    build(); powerquery(); verify()
if __name__=="__main__": main()
