"""Data validation: keys, links, date order, quantity and money reconciliation, units, open cases, BOM tie-out."""
import hashlib, numpy as np, pandas as pd
from params import *

R = lambda n: pd.read_csv(DATA/f"{n}.csv", low_memory=False)
NAMES = ["company_sites_departments","product_bom","materials_machines","supplier_master","contracts_price_agreements","pr_headers","pr_lines","pr_approvals",
 "rfq_events","supplier_bids","bid_evaluations","sourcing_awards","po_headers","po_lines","po_approval_history","shipments_asn","grn_headers","grn_lines",
 "quality_inspections","ncr_cases","supplier_communications","invoice_headers","invoice_lines","three_way_match_exceptions","credit_debit_notes",
 "payment_headers","payment_allocations","p2p_po_line_fact"]
PK = dict(materials_machines=["item_id"], supplier_master=["supplier_id"], contracts_price_agreements=["contract_id"], pr_headers=["pr_id"], pr_lines=["pr_line_id"],
 pr_approvals=["pr_approval_id"], rfq_events=["rfq_id"], supplier_bids=["bid_id"], bid_evaluations=["evaluation_id"], sourcing_awards=["award_id"], po_headers=["po_id"],
 po_lines=["po_line_id"], po_approval_history=["po_approval_id"], shipments_asn=["asn_id"], grn_headers=["grn_id"], grn_lines=["grn_line_id"], quality_inspections=["inspection_id"],
 ncr_cases=["ncr_id"], supplier_communications=["communication_id"], invoice_headers=["invoice_id"], invoice_lines=["invoice_line_id"], three_way_match_exceptions=["exception_id"],
 credit_debit_notes=["note_id"], payment_headers=["payment_id"], payment_allocations=["allocation_id"], p2p_po_line_fact=["po_line_id"], company_sites_departments=["site_id","department_id"],
 product_bom=["component_id"])
FK = [("pr_lines","pr_id","pr_headers","pr_id"),("pr_approvals","pr_id","pr_headers","pr_id"),("pr_lines","item_id","materials_machines","item_id"),
 ("rfq_events","item_id","materials_machines","item_id"),("supplier_bids","rfq_id","rfq_events","rfq_id"),("supplier_bids","supplier_id","supplier_master","supplier_id"),
 ("bid_evaluations","bid_id","supplier_bids","bid_id"),("sourcing_awards","bid_id","supplier_bids","bid_id"),("contracts_price_agreements","award_id","sourcing_awards","award_id"),
 ("contracts_price_agreements","supplier_id","supplier_master","supplier_id"),("po_headers","supplier_id","supplier_master","supplier_id"),("po_lines","po_id","po_headers","po_id"),
 ("po_lines","pr_line_id","pr_lines","pr_line_id"),("po_lines","item_id","materials_machines","item_id"),("po_lines","contract_id","contracts_price_agreements","contract_id"),
 ("po_lines","rfq_id","rfq_events","rfq_id"),("po_lines","award_id","sourcing_awards","award_id"),("po_approval_history","po_id","po_headers","po_id"),("shipments_asn","po_line_id","po_lines","po_line_id"),
 ("grn_lines","grn_id","grn_headers","grn_id"),("grn_lines","po_line_id","po_lines","po_line_id"),("grn_lines","asn_id","shipments_asn","asn_id"),("quality_inspections","grn_line_id","grn_lines","grn_line_id"),
 ("ncr_cases","inspection_id","quality_inspections","inspection_id"),("supplier_communications","ncr_id","ncr_cases","ncr_id"),("invoice_headers","po_id","po_headers","po_id"),
 ("invoice_lines","invoice_id","invoice_headers","invoice_id"),("invoice_lines","po_line_id","po_lines","po_line_id"),("invoice_lines","grn_line_id","grn_lines","grn_line_id"),
 ("three_way_match_exceptions","invoice_line_id","invoice_lines","invoice_line_id"),("credit_debit_notes","exception_id","three_way_match_exceptions","exception_id"),
 ("payment_allocations","payment_id","payment_headers","payment_id"),("payment_allocations","invoice_id","invoice_headers","invoice_id")]

def main():
    T = {n:R(n) for n in NAMES}
    res=[]
    def check(group,name,bad,detail=""):
        bad=int(bad); res.append(dict(group=group, test=name, failures=bad, result="PASS" if bad==0 else "FAIL", detail=detail))
    for n,k in PK.items():
        check("Primary key", f"{n}: {'+'.join(k)} unique and not null", T[n].duplicated(k).sum()+T[n][k].isna().any(axis=1).sum(), f"{len(T[n])} rows")
    for c,cc,p,pc in FK:
        v=T[c][cc].dropna(); v=v[v!=""]
        check("Foreign key", f"{c}.{cc} -> {p}.{pc}", (~v.isin(T[p][pc])).sum(), f"{len(v)} links checked")
    check("Volume","Exactly 10,000 PO lines", abs(len(T["po_lines"])-10000))
    check("Volume","At least 130 distinct fields across the schema", max(0,130-len(set(c for n in NAMES for c in T[n].columns))), f"{len(set(c for n in NAMES for c in T[n].columns))} distinct field names")
    f=T["p2p_po_line_fact"]; pol=T["po_lines"]
    cut=CUTOFF.strftime("%Y-%m-%d")
    def order(df,a,b,label):
        m=df[a].notna()&df[b].notna(); check("Date order",label,(df.loc[m,a]>df.loc[m,b]).sum(),f"{int(m.sum())} rows")
    order(f,"pr_date","pr_approval_date","PR date <= PR approval"); order(f,"pr_approval_date","po_create_date","PR approval <= PO creation")
    order(f,"po_create_date","po_approval_date","PO creation <= PO approval"); order(f,"po_approval_date","po_issue_date","PO approval <= PO issue")
    order(f,"po_issue_date","first_grn_date","PO issue <= first receipt"); order(f,"po_issue_date","promised_date","PO issue <= promised date")
    x=T["quality_inspections"].merge(T["grn_lines"][["grn_line_id","grn_id"]]).merge(T["grn_headers"][["grn_id","grn_date"]]); order(x,"grn_date","inspection_date","Receipt <= inspection")
    n=T["ncr_cases"]; order(n,"ncr_date","supplier_informed_date","NCR raised <= supplier informed"); order(n,"supplier_informed_date","response_date","Informed <= response"); order(n,"response_date","resolution_date","Response <= resolution")
    x=T["invoice_lines"].merge(T["invoice_headers"][["invoice_id","invoice_date"]]).merge(T["grn_lines"][["grn_line_id","grn_id"]]).merge(T["grn_headers"][["grn_id","grn_date"]]); order(x,"grn_date","invoice_date","Receipt <= invoice")
    x=T["payment_allocations"].merge(T["payment_headers"][["payment_id","payment_date"]]).merge(T["invoice_headers"][["invoice_id","invoice_date"]]); order(x,"invoice_date","payment_date","Invoice <= payment")
    for t,c in [("po_headers","po_issue_date"),("grn_headers","grn_date"),("quality_inspections","inspection_date"),("invoice_headers","invoice_date"),("payment_headers","payment_date"),("ncr_cases","resolution_date"),("supplier_communications","comm_date")]:
        check("Cut-off",f"No {t}.{c} after {cut}", (T[t][c].dropna()>cut).sum())
    check("Quantity","All quantities non-negative", sum((T[t][c]<0).sum() for t,c in [("pr_lines","pr_quantity"),("po_lines","ordered_quantity"),("grn_lines","received_quantity"),("quality_inspections","accepted_quantity"),("quality_inspections","rejected_quantity"),("invoice_lines","billed_quantity")]))
    q=T["quality_inspections"].merge(T["grn_lines"][["grn_line_id","received_quantity"]])
    check("Quantity","Accepted + rejected + pending = received", (abs(q.accepted_quantity+q.rejected_quantity+q.pending_quantity-q.received_quantity)>.01).sum())
    check("Quantity","Received <= ordered (no over-receipt)", (f.received_quantity>f.ordered_quantity+.01).sum())
    check("Quantity","Billed <= received", (f.billed_quantity>f.received_quantity+.01).sum())
    check("Quantity","PO quantity equals linked PR quantity", (abs(pol.merge(T["pr_lines"][["pr_line_id","pr_quantity"]]).eval("ordered_quantity-pr_quantity"))>.01).sum())
    m=pol.merge(T["materials_machines"][["item_id","uom"]],on="item_id",suffixes=("","_master"))
    check("Units","PO unit of measure matches item master", (m.uom!=m.uom_master).sum())
    check("Units","BOM version and component recorded on every PO line", pol.bom_version.isna().sum()+(pol.bom_id!=BOM_ID).sum())
    check("Money","unit_price_PKR = currency price x FX (within PKR 0.01)", (abs(pol.unit_price_currency*pol.fx_rate-pol.unit_price_PKR)>.011).sum())
    il,ih=T["invoice_lines"],T["invoice_headers"]
    check("Money","Invoice header gross = sum of lines", (abs(il.groupby("invoice_id").line_gross_PKR.sum().reindex(ih.invoice_id).values-ih.gross_amount_PKR.values)>.05).sum())
    pa,ph=T["payment_allocations"],T["payment_headers"]
    check("Money","Payment header = sum of allocations", (abs(pa.groupby("payment_id").allocated_amount_PKR.sum().reindex(ph.payment_id).values-ph.payment_amount_PKR.values)>.05).sum())
    check("Money","Allocations never exceed invoice net payable", (pa.groupby("invoice_id").allocated_amount_PKR.sum()-ih.set_index("invoice_id").net_payable_PKR).dropna().gt(.05).sum())
    def tot(label,a,b,tol=5): check("No double counting",f"Fact total = source total: {label}", abs(a-b)>tol, f"fact {a:,.0f} | source {b:,.0f}")
    tot("received quantity", f.received_quantity.sum(), T["grn_lines"].received_quantity.sum())
    tot("invoiced gross PKR", f.invoiced_gross_PKR.sum(), ih.gross_amount_PKR.sum())
    tot("credit/debit notes PKR", f.credit_debit_note_PKR.sum(), T["credit_debit_notes"].amount_PKR_incl_tax.sum())
    tot("paid PKR", f.paid_PKR.sum(), pa.allocated_amount_PKR.sum(), 50)
    tot("open payable PKR", f.open_payable_PKR.sum(), ih.net_payable_PKR.sum()-pa.allocated_amount_PKR.sum(), 6000)
    tot("exception value PKR", f.exception_value_PKR.sum(), T["three_way_match_exceptions"].amount_PKR_incl_tax.sum())
    req=pd.read_csv(BOMDIR/"monthly_material_requirements.csv")
    for mid in [c for c in req.columns if c.startswith("M")]:
        r=f.loc[f.item_id==mid,"ordered_quantity"].sum()/req[mid].sum()
        check("BOM tie-out",f"{mid}: ordered / BOM requirement within 0.95-1.08", not .95<=r<=1.08, f"ratio {r:.3f}")
    for label,cnt in [("open PO lines",(f.line_status=="Open").sum()),("partially received lines",(f.line_status=="Partially received").sum()),("QA-pending quantity lines",(f.pending_quantity>0).sum()),
        ("open NCRs",(n.status!="Closed").sum()),("open match exceptions",(T["three_way_match_exceptions"].status=="Open").sum()),("unpaid invoice value lines",(f.open_payable_PKR>0).sum()),("PRs not yet converted",(T["pr_headers"].status!="Converted to PO").sum())]:
        check("Open cases preserved",f"Dataset keeps {label}", cnt==0, f"{int(cnt)} found")
    check("Missingness","Mandatory PO-line fields complete", pol[["po_line_id","po_id","pr_line_id","item_id","ordered_quantity","unit_price_PKR","promised_date","sourcing_method","line_status"]].isna().sum().sum())
    check("Missingness","Missing receipt date only where nothing received", ((f.last_grn_date.isna())!=(f.received_quantity==0)).sum())
    check("Missingness","Contract call-off lines carry a contract", ((pol.sourcing_method=="CONTRACT_CALLOFF")&pol.contract_id.isna()).sum())
    check("Missingness","Spot RFQ lines carry RFQ and award", ((pol.sourcing_method=="SPOT_RFQ")&(pol.rfq_id.isna()|pol.award_id.isna())).sum())

    rep=pd.DataFrame(res); OUT.mkdir(exist_ok=True); rep.to_csv(OUT/"validation_report.csv",index=False)
    man=pd.DataFrame([dict(file=f"{n}.csv", rows=len(T[n]), columns=T[n].shape[1], md5=hashlib.md5((DATA/f"{n}.csv").read_bytes()).hexdigest()) for n in NAMES])
    man.to_csv(OUT/"data_manifest.csv",index=False)
    fails=rep[rep.result=="FAIL"]
    md=f"> **{LABEL}**\n\n# Validation report\n{len(rep)} tests run by `code/s03_validate.py`: **{(rep.result=='PASS').sum()} passed, {len(fails)} failed**.\n\n"
    for g,d in rep.groupby("group",sort=False):
        md+=f"## {g}\n| Test | Failures | Result | Detail |\n|---|---|---|---|\n"+"".join(f"| {r.test} | {r.failures} | {r.result} | {r.detail} |\n" for r in d.itertuples())+"\n"
    md+="## Table manifest\n| File | Rows | Columns |\n|---|---|---|\n"+"".join(f"| {r.file} | {r.rows:,} | {r.columns} |\n" for r in man.itertuples())
    DOCS.mkdir(exist_ok=True); (DOCS/"validation_report.md").write_text(md)
    print(len(rep),"tests;",len(fails),"fail"); print(fails.to_string() if len(fails) else "")

if __name__=="__main__": main()
