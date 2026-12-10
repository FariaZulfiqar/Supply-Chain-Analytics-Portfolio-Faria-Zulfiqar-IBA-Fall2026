"""Build offline interactive HTML dashboards (three separate files and one combined file)."""
import json, numpy as np, pandas as pd
from params import *

R=lambda n: pd.read_csv(DATA/f"{n}.csv", low_memory=False)
HERE=ROOT/"code"

def payload():
    f=R("p2p_po_line_fact"); sm=R("supplier_master"); mm=R("materials_machines"); card=pd.read_csv(OUT/"supplier_scorecard.csv").set_index("supplier_id")
    months=[str(p) for p in pd.period_range(START.to_period("M"),CUTOFF.to_period("M"),freq="M")]; mi={m:i for i,m in enumerate(months)}
    cats=list(dict.fromkeys(mm[mm.record_type!="MACHINE"].category)); ci={c:i for i,c in enumerate(cats)}
    sups=list(sm.supplier_id); si={s:i for i,s in enumerate(sups)}
    items=mm[mm.record_type!="MACHINE"]; ii={x:i for i,x in enumerate(items.item_id)}
    eqm=mm[mm.record_type=="MACHINE"]; ei={x:i for i,x in enumerate(eqm.item_id)}
    cr={"Low":0,"Medium":1,"High":2}; meth={"CONTRACT_CALLOFF":0,"OFF_CONTRACT":1,"SPOT_RFQ":2,"DIRECT_AWARD":3,"APPROVED_ALTERNATE":4}
    d=lambda c: pd.to_datetime(f[c])
    grn=R("grn_lines").merge(R("grn_headers")[["grn_id","grn_date"]]).merge(R("quality_inspections")[["grn_line_id","inspection_date"]])
    qa=((pd.to_datetime(grn.inspection_date)-pd.to_datetime(grn.grn_date)).dt.days).groupby(grn.po_line_id).mean()
    late=(d("last_grn_date")-d("required_by_date")).dt.days
    full=f.received_quantity>=f.ordered_quantity*.98
    overdue_need=(CUTOFF-d("required_by_date")).dt.days
    # delay vs need date: completed lines use final receipt; incomplete lines already past need count as late to the cut-off
    late=np.where(full, late, np.where((overdue_need>0)&(f.line_status!="Cancelled"), overdue_need, np.nan))
    def col(s, nd=0):
        a=pd.Series(s).astype(float).round(nd)
        return [None if pd.isna(v) else (int(v) if nd==0 else float(v)) for v in a]
    lines=dict(id=list(f.po_line_id), m=[mi[x] for x in f.po_month], s=[si[x] for x in f.supplier_id], c=[ci[x] for x in f.category], it=[ii[x] for x in f.item_id],
        cr=[cr[x] for x in f.criticality], meth=[meth[x] for x in f.sourcing_method], eq=[ei.get(x,-1) for x in f.equipment_id.fillna("")],
        dir=col(f.in_product_bom.astype(int)), sp=col((f.record_type=="SPARE").astype(int)), urg=col((f.priority=="Urgent").astype(int)), cx=col((f.line_status=="Cancelled").astype(int)), ca=col(f.contract_available.astype(int)),
        ov=col(f.ordered_value_PKR), oc=col(f.open_commitment_PKR), oq=col(f.open_quantity,2), od=col(f.days_overdue_open), prom=list(f.promised_date),
        inv=col(f.invoiced_net_PKR), paid=col(f.paid_PKR), op=col(f.open_payable_PKR), ov_=col(f.overdue_PKR),
        neg=col(f.negotiated_on_billed_PKR), real=col(f.realised_saving_PKR), leak=col(f.total_leakage_PKR), off=col(f.offcontract_premium_PKR), ppv=col(f.ppv_PKR), fx=col(f.ppv_fx_PKR),
        el=col(f.otif_eligible), otif=col(f.otif), ltv=col(f.lead_time_variance_days), late=col(late),
        pra=col(f.pr_approval_days), prpo=col(f.pr_to_po_days), sou=col((d("po_issue_date")-d("pr_approval_date")).dt.days), porc=col(f.po_to_receipt_days),
        qa=col(f.po_line_id.map(qa),1), rinv=col((d("first_invoice_date")-d("first_grn_date")).dt.days), ipay=col((d("last_payment_date")-d("first_invoice_date")).dt.days),
        rcv=col((f.received_quantity>0).astype(int)), rej=col((f.rejected_quantity>0).astype(int)), bil=col((f.billed_quantity>0).astype(int)), exc=col((f.exception_count>0).astype(int)), ncr=col(f.ncr_count))
    key=f.set_index("po_line_id")[["category","supplier_id","criticality","item_id"]]
    def dims(pl): k=key.loc[pl]; return dict(c=ci[k.category], s=si[k.supplier_id], cr=cr[k.criticality])
    rfq=R("rfq_events").merge(R("sourcing_awards")[["rfq_id","supplier_id"]],on="rfq_id")
    rfq_l=[dict(m=max(0,mi.get(r.issue_date[:7],0)), c=ci[r.category], s=si[r.supplier_id], b=int(r.bids_received), p=int(r.purpose=="Annual contract")) for r in rfq.itertuples()]
    ncr=R("ncr_cases"); defects=sorted(ncr.defect_code.unique()); names={"ASSAY":"Assay out of spec","MOIST":"Moisture / LOD","COA":"COA mismatch","PSD":"Particle size","CONTAM":"Foreign matter","PACK":"Damaged packaging","DIM":"Dimensional","PRINT":"Print / shade","SEAL":"Seal integrity","FUNC":"Functional failure","WRONG":"Wrong part","DAMAGE":"Transit damage","SPEC":"Wrong grade","EXPIRY":"Short shelf life","REPORT":"Incomplete report","REWORK":"Repeat fault"}
    days=lambda a,b: None if pd.isna(a) or pd.isna(b) else int((pd.Timestamp(a)-pd.Timestamp(b)).days)
    ncr_l=[dict(id=r.ncr_id, m=mi[r.ncr_date[:7]], **dims(r.po_line_id), it=ii[r.item_id], d=defects.index(r.defect_code), sev=r.severity, st=r.status, open=int(r.status!="Closed"),
                rd=days(r.response_date,r.supplier_informed_date), res=days(r.resolution_date,r.ncr_date)) for r in ncr.itertuples()]
    exc=R("three_way_match_exceptions"); et=["Quantity above accepted","Price above PO","Discount missing","Wrong tax rate"]
    emap={"QUANTITY":0,"PRICE":1,"DISCOUNT":2,"TAX":3}
    exc_l=[dict(id=r.exception_id, m=mi[r.raised_date[:7]], **dims(r.po_line_id), t=emap[r.exception_type.split(" ")[0]], v=int(round(r.amount_PKR_incl_tax)), open=int(r.status=="Open"), lk=int(str(r.resolution).startswith("Accepted"))) for r in exc.itertuples()]
    # cash cube: committed by PO month, invoiced by invoice month, paid by payment month
    il=R("invoice_lines").merge(R("invoice_headers")[["invoice_id","invoice_date","due_date"]],on="invoice_id")
    cube={}
    def add(m,pl,k,v):
        x=dims(pl); key_=(mi[m],x["c"],x["s"],x["cr"]); cube.setdefault(key_,dict(o=0,i=0,g=0,p=0)); cube[key_][k]+=v
    for r in f.itertuples(): add(r.po_month, r.po_line_id, "o", r.ordered_value_PKR)
    for r in il.itertuples(): add(r.invoice_date[:7], r.po_line_id, "i", r.line_net_PKR); add(r.invoice_date[:7], r.po_line_id, "g", r.line_gross_PKR)
    notes=R("credit_debit_notes").groupby("invoice_line_id").amount_PKR_incl_tax.sum()
    il["pay"]=il.line_gross_PKR-il.invoice_line_id.map(notes).fillna(0)
    share=il.pay/il.invoice_id.map(il.groupby("invoice_id").pay.sum()).replace(0,np.nan)
    il["share"]=share.fillna(0)
    pa=R("payment_allocations").merge(R("payment_headers")[["payment_id","payment_date"]]).merge(il[["invoice_id","po_line_id","share"]],on="invoice_id")
    for r in pa.itertuples(): add(r.payment_date[:7], r.po_line_id, "p", r.allocated_amount_PKR*r.share)
    cube_l=[dict(m=k[0],c=k[1],s=k[2],cr=k[3],**{a:int(round(b)) for a,b in v.items()}) for k,v in cube.items()]
    age={}
    for r in f[f.open_payable_PKR!=0].itertuples():
        pass
    paid_inv=R("payment_allocations").groupby("invoice_id").allocated_amount_PKR.sum()
    il["open"]=il.pay-il.invoice_id.map(paid_inv).fillna(0)*il.share
    il=il[il.open.abs()>=1]
    for r in il.itertuples():
        dpd=(CUTOFF-pd.Timestamp(r.due_date)).days; b=0 if dpd<=0 else 1 if dpd<=30 else 2 if dpd<=60 else 3
        x=dims(r.po_line_id); m=mi[f.po_month.iat[int(r.po_line_id[4:])-1]]; k=(m,x["c"],x["s"],x["cr"],b); age[k]=age.get(k,0)+r.open
    age_l=[dict(m=k[0],c=k[1],s=k[2],cr=k[3],b=k[4],v=int(round(v))) for k,v in age.items()]
    suppliers=[dict(id=r.supplier_id, name=r.supplier_name, imp=int(r.local_import=="Import"), seg=card.segment.get(r.supplier_id,"Routine"),
                    risk=float(card.supply_risk_index.get(r.supplier_id,0)), score=float(card.score.get(r.supplier_id,0))) for r in sm.itertuples()]
    return dict(months=months, cats=cats, suppliers=suppliers, items=list(items.item_name), equipment=list(eqm.item_name), defects=[names.get(x,x) for x in defects], exctypes=et, hhi_api=json.load(open(OUT/"results.json"))["kpi"]["hhi_api"],
        lines=lines, rfq=rfq_l, ncr=ncr_l, exc=exc_l, cube=cube_l, age=age_l, cutoff_day=str(CUTOFF.date()),
        scen=json.loads(pd.read_csv(OUT/"scenario_results.csv").fillna("").to_json(orient="records")),
        policy=json.loads(pd.read_csv(OUT/"sourcing_policy_by_material.csv").to_json(orient="records")))

def card(cid,title,unit,w="",kind="chart",tall=False):
    inner = f'<div class="chart{" tall" if tall else ""}"><canvas id="{cid}" role="img" aria-label="{title}"></canvas></div>' if kind=="chart" else f'<div class="scroll" id="{cid}"></div>'
    return f'<div class="card {w}"><h3>{title}</h3><div class="unit">{unit}</div>{inner}</div>'

def view(v, rec):
    body={
 "pm":[card("pm_cycle","Requisition-to-receipt cycle time","Average days by PO issue month; latest month is incomplete (orders still open)","w6"),card("pm_otif","On-time-in-full trend","Due PO lines, %","w6"),
       card("pm_cat","Spend by category","Invoiced, PKR million · click a bar to filter",tall=False),card("pm_sup","Top 10 suppliers","Invoiced, PKR million · click to filter"),card("pm_bids","Sourcing competitiveness","RFQs by number of bids received"),
       card("pm_ppv","Purchase price variance","(PO price − standard) × quantity; exchange-rate part shown separately","w6"),card("pm_sav","Savings: negotiated vs realised vs leakage","PKR million; negotiated and realised on the same matched lines","w6"),
       card("pm_exc","Three-way match exceptions","Count by type; hover for value","w6"),card("pm_ncr","Non-conformance reasons","NCRs by defect type","w6"),
       card("pm_table","Supplier scorecard (selection)","Click a row to filter; click a heading to sort","w12","table"),card("pm_exclist","Invoice exceptions to work","Open first, then largest (top 40)","w12","table")],
 "coo":[card("coo_avail","Material and spare availability","Received in full by need date, % (by PO month; latest months are incomplete)","w8"),card("coo_stage","Cross-functional bottlenecks","Where the days go"),
       card("coo_mat","Procurement delays by material","Share of receipts after need date","w6",tall=True),card("coo_eq","Critical machine exposure","Spare-part days late by equipment · click to filter","w6",tall=True),
       card("coo_dis","Supplier disruptions","Average days late vs promise; spikes mark disruption windows","w6"),card("coo_ncr","Quality recovery","Average days to supplier response and to closure","w6"),
       card("coo_open","Open orders watch-list","Highest criticality and most overdue first (top 60)","w8","table"),card("coo_ncrlist","Quality cases","Open first","","table")],
 "ceo":[card("ceo_spend","Committed vs invoiced vs paid","PKR million by month of each event","w8"),card("ceo_age","Payment exposure","Open payables by age at 30 Nov 2026"),
       card("ceo_sav","Strategic savings","Cumulative, PKR million"),card("ceo_conc","Supplier concentration","Share of invoiced spend · click to filter"),card("ceo_risk","Supply continuity risk","Segment shown by colour and shape"),
       card("ceo_sc_cost","Scenarios: expected annual cost","Forward model; solid bars = selected scenario; click a bar","w6"),card("ceo_sc_av","Scenarios: material availability","Forward model, % of production days with all materials","w6"),
       card("ceo_policy","Recommended sourcing and buffer policy","BOM materials; forward model","w8","table"),card("ceo_gov","Procurement governance","Actual vs target","","table")]}[v]
    return (f'<section class="view" id="view_{v}"><div class="msg"><div class="box"><h4>Managerial insight (updates with filters)</h4><p id="{v}_insight"></p></div>'
            f'<div class="box rec"><h4>Recommendation (full 24 months)</h4><p>{rec}</p></div></div><div class="tiles" id="{v}_tiles"></div><div class="grid">{"".join(body)}</div></section>')

def recs():
    K=json.load(open(OUT/"results.json"))["kpi"]
    m=lambda v: f"PKR {v/1e6:.1f}m"
    return {"pm":f"<b>Close the leaks before chasing new price cuts.</b> Block off-contract orders where an agreement exists (off-contract premium {m(K['leakage_offcontract'])}), auto-hold invoices that miss the agreed discount or exceed the PO price, and put the lowest-OTIF strategic suppliers on a monthly recovery plan.",
     "coo":"<b>Raise buffers on the imported vitamin and coating inputs to 30–60 days and activate second sources for M01, M02 and M03.</b> Hold one set of each high-criticality spare with lead time above 30 days, and review open critical lines every week.",
     "ceo":f"<b>Approve a supply-resilience and compliance plan.</b> About {m(K['plan_extra_stock'])} more safety stock and controls costing {m(K['plan_control_cost'])} a year give a modelled saving of {m(K['plan_saving'])} a year and lift material availability from {K['plan_current_avail']:.1f}% to {K['plan_rec_avail']:.1f}%. First confirm today's real stock cover: the saving falls sharply if buffers are already higher than assumed."}

TITLES={"pm":("Procurement Manager Dashboard","Cycle time, spend, competition, savings, delivery, quality and invoice control"),
        "coo":("COO Dashboard","Material availability, delays that touch production, machine spares and open orders"),
        "ceo":("CEO Dashboard","Spend, savings, concentration, continuity risk, cash exposure and governance")}

def build(fname, views, data, R_):
    css=(HERE/"dash.css").read_text(); js=(HERE/"dash.js").read_text(); lib=(HERE/"chart.umd.js").read_text()
    combined=len(views)>1
    title = "Procurement Analytics: all three views" if combined else TITLES[views[0]][0]
    sub = "Surbex-Z 30-tablet bottle · Abbott Laboratories (Pakistan), PSX: ABOT · " + ("Dec 2024 – Nov 2026" if combined else TITLES[views[0]][1]+" · Dec 2024 – Nov 2026")
    tabs = '<div class="tabs">'+"".join(f'<button data-v="{v}">{TITLES[v][0].replace(" Dashboard","")}</button>' for v in views)+'</div>' if combined else ""
    sel=lambda k,l,only=None: f'<label{f" data-only={only}" if only else ""}>{l}<select id="f_{k}"></select></label>'
    filt=sel("from","From (PO month)")+sel("to","To")+sel("cat","Category")+sel("sup","Supplier")+sel("imp","Origin")+sel("crit","Criticality")
    if "coo" in views: filt+=sel("eq","Equipment","coo" if combined else None)
    if "ceo" in views: filt+=sel("sc","Scenario","ceo" if combined else None)
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · Surbex-Z</title><style>{css}</style></head><body>
<div class="label">{LABEL}</div><header><div><h1>{title}</h1><p>{sub}</p></div>{tabs}</header>
<div class="filters">{filt}<button class="reset" id="reset">Reset filters</button><span class="count" id="count"></span></div>
<main>{"".join(view(v,R_[v]) for v in views)}
<footer>{LABEL} Currency PKR; spend excludes sales tax unless stated; payables include tax. Period filters use PO issue month (RFQ, NCR and exception counts use their own event month). Scenario and policy panels come from a forward model with ASSUMED outage and cost parameters and do not change with the line filters. {STUDENT} ({ERP}) · MGT-353 Milestone 4.</footer></main>
<script>{lib}</script><script>const D={json.dumps({**data,"views":views},separators=(",",":"))};</script><script>{js}</script></body></html>'''
    DASH.mkdir(exist_ok=True); (DASH/fname).write_text(html); print(fname, len(html)//1024,"KB")

def main():
    data=payload(); R_=recs()
    build("1_Procurement_Manager_Dashboard.html",["pm"],data,R_)
    build("2_COO_Dashboard.html",["coo"],data,R_)
    build("3_CEO_Dashboard.html",["ceo"],data,R_)
    build("4_Combined_All_Three.html",["pm","coo","ceo"],data,R_)

if __name__=="__main__": main()
