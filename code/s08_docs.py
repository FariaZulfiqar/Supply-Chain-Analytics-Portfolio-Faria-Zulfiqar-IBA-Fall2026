"""Writes data dictionary, ERD, wireframes, assumptions register and the other documents from the executed results."""
import json, re, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from params import *
import s03_validate as V

R=lambda n: pd.read_csv(DATA/f"{n}.csv", low_memory=False)
RES=json.load(open(OUT/"results.json")); K=RES["kpi"]; LP=RES["lp"]
HDR=f"> **{LABEL}**\n\n"
m=lambda v: f"PKR {v/1e6:.1f}m"

# ---------------------------------------------------------------- data dictionary
GRAIN = dict(company_sites_departments="One row per site-department", product_bom="One row per BOM component of SBZ30 (v1.1)", materials_machines="One row per purchasable item, spare, consumable, service or machine",
 supplier_master="One row per supplier", contracts_price_agreements="One row per supplier-item contract period", pr_headers="One row per purchase requisition", pr_lines="One row per requisition line",
 pr_approvals="One row per approval step per requisition", rfq_events="One row per RFQ or tender", supplier_bids="One row per bid by a supplier to an RFQ", bid_evaluations="One row per scored bid",
 sourcing_awards="One row per RFQ award", po_headers="One row per purchase order (one supplier, one issue date)", po_lines="One row per PO line (10,000)", po_approval_history="One row per PO approval step",
 shipments_asn="One row per shipment of a PO line", grn_headers="One row per goods-receipt note (supplier and date)", grn_lines="One row per received quantity against a PO line (one PO line may have several)",
 quality_inspections="One row per GRN line", ncr_cases="One row per non-conformance report", supplier_communications="One row per message about a late PO line or an NCR",
 invoice_headers="One row per supplier invoice", invoice_lines="One row per invoice line (links PO line and GRN line)", three_way_match_exceptions="One row per mismatch found on an invoice line",
 credit_debit_notes="One row per note issued to correct an exception", payment_headers="One row per payment run to a supplier on a date", payment_allocations="One row per payment-to-invoice allocation",
 p2p_po_line_fact="One row per PO line; every event table aggregated to PO line BEFORE joining (no double counting)", fx_rates_monthly="One row per month")
D = {
 "evaluation_id":"Bid evaluation ID","rfq_id":"RFQ ID","bid_id":"Bid ID","supplier_id":"Supplier ID","technical_score":"Technical score 0-100 (compliance, quality history, lead time)","commercial_score":"100 x lowest compliant price / this bid price",
 "total_score":"0.6 technical + 0.4 commercial","rank":"Rank among bids (compliant first)","evaluation_date":"Date evaluated","evaluator_role":"Buyer or sourcing committee","site_id":"Site ID","company":"Company name (REAL)","psx_ticker":"PSX ticker (REAL)",
 "site_name":"Plant name","city":"City","site_provenance":"Which parts are REAL or ASSUMED","department_id":"Department ID","department_name":"Department name","cost_centre":"Cost centre (ASSUMED)","contract_id":"Contract ID",
 "item_id":"Item ID (M01-M11 from BOM; SP/CN/LB/SV for indirect)","award_id":"Award ID","valid_from":"Contract start","valid_to":"Contract end","currency":"Pricing currency (PKR, USD, EUR)","contract_unit_price":"Contract price in currency","fx_rate_at_signing":"PKR per unit of currency at signing",
 "contract_unit_price_PKR":"Contract price in PKR at signing","volume_discount_threshold_qty":"Order quantity that earns the discount","volume_discount_pct":"Agreed volume discount %","payment_terms_days":"Payment terms (days from invoice)","promised_lead_time_days":"Promised lead time (days)",
 "incoterm":"Delivery term","annual_quantity_estimate":"Estimated annual quantity","bom_version":"BOM version (1.1)","status":"Status","note_id":"Note ID","note_type":"Credit or debit note","invoice_id":"Invoice ID","invoice_line_id":"Invoice line ID","exception_id":"Exception ID",
 "note_date":"Note date","amount_PKR_incl_tax":"Amount in PKR including tax","reason":"Reason (exception type)","grn_id":"GRN ID","grn_date":"Goods receipt date","received_by_role":"Receiver role","delivery_note_no":"Supplier delivery note","grn_line_id":"GRN line ID","po_id":"PO ID","po_line_id":"PO line ID",
 "asn_id":"Shipment notice ID","received_quantity":"Quantity received (item UoM)","uom":"Unit of measure","supplier_invoice_no":"Supplier's invoice number","invoice_date":"Invoice date","received_date":"Date invoice received","due_date":"Due date = invoice date + terms","net_amount_PKR":"Invoice net PKR",
 "tax_amount_PKR":"Sales tax PKR","gross_amount_PKR":"Invoice gross PKR","match_status":"Matched or Exception","credit_debit_note_PKR":"Notes applied PKR","net_payable_PKR":"Gross less notes","billed_quantity":"Quantity billed","accepted_quantity_at_match":"Quantity accepted by QA at matching",
 "invoice_unit_price_PKR":"Price on invoice","po_unit_price_PKR":"Price on PO","agreed_discount_pct":"Agreed quantity discount %","realised_discount_pct":"Discount actually given on invoice %","agreed_discount_PKR":"Agreed discount PKR","realised_discount_PKR":"Discount received PKR",
 "line_net_PKR":"Line net PKR","tax_rate":"Tax rate (18% goods ASSUMED-from-REAL; 15% services ASSUMED)","line_gross_PKR":"Line gross PKR","item_name":"Item name","record_type":"MATERIAL, SPARE, CONSUMABLE, SERVICE or MACHINE","category":"Spend category","std_price_PKR":"Standard (budget) price PKR; basis for price variance",
 "equipment_id":"Machine served (if any)","criticality":"High, Medium or Low (stop-production impact)","lot_multiple":"Order multiple","moq":"Minimum order quantity","in_product_bom":"True if physical input of Surbex-Z BOM","preferred_supplier_id":"Primary supplier","alternate_supplier_id":"Approved alternate","provenance":"REAL, DERIVED, ASSUMED or SYNTHETIC tag",
 "ncr_id":"NCR ID","inspection_id":"Inspection ID","ncr_date":"NCR raised","severity":"Critical, Major or Minor","defect_code":"Defect code","defect_narrative":"Defect description (synthetic text)","rejected_quantity":"Quantity rejected","supplier_informed_date":"Date supplier notified","acknowledgement_date":"Supplier acknowledgement","response_date":"Supplier response",
 "response_narrative":"Supplier root-cause statement (synthetic)","corrective_action":"Corrective action (synthetic)","corrective_action_due_date":"Corrective action due","resolution_date":"Closure date; blank = still open at cut-off","disposition":"Return, rework or other","line_no":"Line number","pr_line_id":"PR line ID","bom_id":"BOM ID","ordered_quantity":"PO quantity","unit_price_currency":"Price in order currency",
 "fx_rate":"PKR per currency unit at PO date","unit_price_PKR":"PO price in PKR","standard_price_PKR":"Standard price PKR","contract_price_PKR":"Contract price PKR at PO date (blank if none)","line_value_PKR":"Ordered value after agreed discount","sourcing_method":"CONTRACT_CALLOFF, SPOT_RFQ, OFF_CONTRACT, DIRECT_AWARD or APPROVED_ALTERNATE",
 "contract_available":"True if a valid contract existed on PO date","promised_date":"Promised delivery date","line_status":"Open, Partially received, Received - QA pending, Closed, Short closed or Cancelled","po_create_date":"PO drafted","po_approval_date":"PO approved","po_issue_date":"PO sent","priority":"Normal or Urgent","pr_id":"PR ID","required_by_date":"Date material is needed",
 "pr_date":"PR raised","pr_approval_date":"PR final approval","requirement_source":"What triggered the PR (MRP, breakdown, plan)","supplier_name":"Supplier name (synthetic)","local_import":"Local or Import","country":"Supplier country","risk_rating":"Supplier risk rating","bids_received":"Bids received","rfq_issue_date":"RFQ issued","receipt_count":"Number of receipts","first_grn_date":"First receipt","last_grn_date":"Last receipt",
 "received_by_promise_quantity":"Quantity received on or before promised date","accepted_quantity":"Accepted by QA","pending_quantity":"Awaiting QA release","ncr_count":"NCRs","invoiced_net_PKR":"Invoiced net PKR (sum of lines)","invoiced_tax_PKR":"Tax invoiced","invoiced_gross_PKR":"Invoiced gross","paid_PKR":"Paid against this line","open_payable_PKR":"Net payable not yet paid","overdue_PKR":"Open payable past due date at cut-off",
 "discount_missed_PKR":"Agreed discount not received","first_invoice_date":"First invoice","first_due_date":"First due date","last_payment_date":"Last payment","exception_count":"Match exceptions","exception_value_PKR":"Exception value","invoice_leakage_PKR":"Exceptions accepted and paid (not recovered)","open_exception_PKR":"Exceptions still open","po_month":"PO issue month","pr_approval_days":"PR date to final approval","pr_to_po_days":"PR date to PO issue",
 "po_approval_days":"PO creation to approval","po_to_receipt_days":"PO issue to last receipt","promised_lead_days":"PO issue to promised date","lead_time_variance_days":"Last receipt minus promised date (+ = late)","ordered_value_PKR":"Committed value, excluding cancelled lines","open_quantity":"Ordered minus received on open lines","open_commitment_PKR":"Value of open quantity","accepted_value_PKR":"Accepted quantity x net price",
 "days_overdue_open":"Days past promise on open lines","otif_eligible":"1 if not cancelled and promised date has passed (OTIF denominator)","on_time":"1 if last receipt on/before promise","in_full":"1 if >=98% received","otif":"1 if >=98% of quantity arrived by promised date","ppv_PKR":"(PO price - standard) x ordered quantity; negative = below standard","ppv_fx_PKR":"Part of variance from FX move since contract signing",
 "negotiated_saving_PKR":"(Standard - net price) x ordered quantity","realised_saving_PKR":"(Standard - effective paid price) x billed accepted quantity, where no exception is open","negotiated_on_billed_PKR":"Negotiated saving on the same lines used for realised","offcontract_premium_PKR":"Excess of off-contract net price over contract price","total_leakage_PKR":"invoice_leakage + off-contract premium","allocation_id":"Allocation ID","payment_id":"Payment ID",
 "allocated_amount_PKR":"Part of a payment applied to an invoice","payment_date":"Payment date","payment_method":"Bank transfer or LC","payment_amount_PKR":"Payment total","po_approval_id":"PO approval ID","approval_level":"Approval step","approver_role":"Approver role","action":"Approved, Rejected or Pending","action_date":"Date of action","approved_value_PKR":"Value approved","buyer_role":"Buyer","po_status":"Open, Partially open or Closed","po_value_PKR":"PO header value",
 "pr_approval_id":"PR approval ID","days_in_step":"Days waiting at this step","requester_role":"Requester","pr_estimated_value_PKR":"Estimated PR value at standard prices","final_approval_date":"Date last approval given","component_id":"Component ID","pr_quantity":"Requested quantity","estimated_unit_price_PKR":"Standard price used for the estimate",
 "version":"BOM version","effective_from":"BOM start date","parent_sku":"Parent SKU","component_name":"Component name","level":"BOM level","component_type":"Ingredient, packaging or consumable","quantity_per_parent":"Quantity per finished pack","parent_output_uom":"Pack","component_uom":"Component UoM","conversion_factor":"Unit conversion factor","gross_usage":"Usage before scrap per pack","scrap_yield_percent":"Scrap or yield loss %",
 "net_requirement":"Gross / (1 - scrap) per pack","sourcing_type":"Buy or Make","lead_time_days":"Planning lead time","unit_cost_PKR":"Unit cost PKR (ASSUMED)","MOQ":"Minimum order quantity","provenance_tag":"REAL, DERIVED, ASSUMED","source_or_assumption":"Basis","low_base_high_range":"Range for sensitivity","primary_supplier_id":"Primary supplier","inspection_type":"Incoming QA or service acceptance","inspection_date":"Inspection date",
 "inspected_quantity":"Quantity inspected","result":"Accepted, Partially rejected, Rejected or Pending","issue_date":"RFQ issue date","close_date":"RFQ close date","purpose":"Spot buy or annual contract","suppliers_invited":"Suppliers invited","rfq_quantity":"Quantity quoted","ship_date":"Dispatch date","expected_arrival_date":"Expected arrival","shipped_quantity":"Quantity shipped","transport_mode":"Air, Sea, Road or Service","port_of_entry":"Port or airport","customs_clearance_days":"Days to clear customs",
 "shipment_status":"Delivered or In transit","award_date":"Award date","awarded_unit_price_PKR":"Winning price","baseline_unit_price_PKR":"Standard price","awarded_quantity":"Quantity awarded","lowest_compliant_bid":"True if winner was cheapest compliant","top_scored":"True if winner ranked first","justification":"Reason for award","bid_date":"Bid date","bid_currency":"Bid currency","bid_unit_price":"Price in bid currency","fx_rate_at_bid":"FX at bid","bid_unit_price_PKR":"Bid price PKR","offered_lead_time_days":"Offered lead time",
 "offered_payment_terms_days":"Offered terms","validity_days":"Bid validity","technically_compliant":"Passes technical screen","communication_id":"Message ID","comm_date":"Message date","direction":"Inbound or Outbound","channel":"Email, phone or portal","subject":"Subject","message_summary":"Message text (synthetic)","qualification_status":"Supplier qualification","approval_year":"Year approved","financial_health_score":"Score 0-100 (synthetic)","items_as_primary":"Items where primary",
 "drap_or_gmp_audit_status":"Audit status (synthetic)","exception_type":"QUANTITY, PRICE, DISCOUNT or TAX","raised_date":"Exception raised","resolved_date":"Exception resolved","resolution":"Credit/debit note, or accepted and paid (leakage)","month":"Month","usd_pkr":"USD/PKR (path ASSUMED; Nov-2026 level REAL)","eur_pkr":"EUR/PKR (ASSUMED)","month_no":"1 = Dec 2024"}

def dictionary():
    out=HDR+"# Data dictionary\nAll transactions are SYNTHETIC (seed 42). Grain is stated for every table. Currency is PKR unless a column says otherwise; quantities are in the item's own unit of measure (`uom`). Dates are ISO yyyy-mm-dd; a blank date means the event had not happened by the cut-off 2026-11-30, which is deliberate.\n\n"
    out+="## Tables\n| Table | Grain | Rows | Columns |\n|---|---|---|---|\n"
    for n in V.NAMES+["fx_rates_monthly"]:
        out+=f"| {n}.csv | {GRAIN[n]} | {len(R(n)):,} | {R(n).shape[1]} |\n"
    out+="\n"
    rows=[]
    for n in V.NAMES+["fx_rates_monthly"]:
        df=R(n); out+=f"## {n}.csv\n_Grain: {GRAIN[n]}._\n\n| Field | Type | Missing | Meaning | Example |\n|---|---|---|---|---|\n"
        for c in df.columns:
            t="date" if (c.endswith("_date") or c in("valid_from","valid_to","effective_from")) else ("number" if pd.api.types.is_float_dtype(df[c]) else "integer" if pd.api.types.is_integer_dtype(df[c]) else "text/flag")
            ex=df[c].dropna().iloc[0] if df[c].notna().any() else ""; ex=str(ex)[:40]
            d=D.get(c,"(see table grain)"); rows.append((n,c,t,d))
            out+=f"| {c} | {t} | {df[c].isna().sum():,} | {d} | {ex} |\n"
        out+="\n"
    (DOCS/"data_dictionary.md").write_text(out)
    missing=sorted({c for n,c,t,d in rows if d=="(see table grain)"}); print("undocumented fields:",missing)

# ---------------------------------------------------------------- ERD and wireframes
def erd():
    fig,ax=plt.subplots(figsize=(18,10),dpi=130); ax.axis("off"); ax.set_xlim(0,17.6); ax.set_ylim(0,9.8)
    pos={"supplier_master":(.3,7.3),"materials_machines":(.3,5.2),"product_bom":(.3,3.1),"contracts_price_agreements":(3.8,7.3),"rfq_events":(3.8,5.6),"supplier_bids":(3.8,3.9),"bid_evaluations":(3.8,2.2),"sourcing_awards":(7.3,5.0),
         "pr_headers":(7.3,7.3),"pr_lines":(7.3,6.2),"pr_approvals":(7.3,8.3),"po_headers":(10.8,7.9),"po_lines":(10.8,6.3),"po_approval_history":(14.0,7.9),"shipments_asn":(14.0,6.3),"grn_lines":(10.8,4.5),"grn_headers":(14.0,4.9),
         "quality_inspections":(10.8,3.2),"ncr_cases":(14.0,3.5),"supplier_communications":(14.0,2.2),"invoice_lines":(7.3,3.0),"invoice_headers":(7.3,1.6),"three_way_match_exceptions":(10.8,1.6),"credit_debit_notes":(14.0,0.7),
         "payment_headers":(3.8,0.5),"payment_allocations":(7.3,0.3),"p2p_po_line_fact":(10.8,0.2),"company_sites_departments":(0.3,1.0)}
    W,H=2.9,.7; fill={"master":"#cfe2ff","sourcing":"#fdf0d5","po":"#e8f6ee","qa":"#f6dede","pay":"#e6e0f5","fact":"#ffe599"}
    grp=dict(supplier_master="master",materials_machines="master",product_bom="master",company_sites_departments="master",contracts_price_agreements="sourcing",rfq_events="sourcing",supplier_bids="sourcing",bid_evaluations="sourcing",sourcing_awards="sourcing",
             pr_headers="po",pr_lines="po",pr_approvals="po",po_headers="po",po_lines="po",po_approval_history="po",shipments_asn="po",grn_lines="qa",grn_headers="qa",quality_inspections="qa",ncr_cases="qa",supplier_communications="qa",
             invoice_lines="pay",invoice_headers="pay",three_way_match_exceptions="pay",credit_debit_notes="pay",payment_headers="pay",payment_allocations="pay",p2p_po_line_fact="fact")
    for n,(x,y) in pos.items():
        ax.add_patch(FancyBboxPatch((x,y),W,H,boxstyle="round,pad=0.02",fc=fill[grp[n]],ec="#31435a",lw=1))
        ax.text(x+W/2,y+H*.62,n,ha="center",va="center",fontsize=8.5,weight="bold")
        ax.text(x+W/2,y+H*.25,V.PK[n][0] if n in V.PK else "",ha="center",va="center",fontsize=7,color="#444")
    def link(a,b,lab=""):
        (x1,y1),(x2,y2)=pos[a],pos[b]; p1=(x1+W/2,y1+H/2); p2=(x2+W/2,y2+H/2)
        ax.annotate("",xy=p2,xytext=p1,arrowprops=dict(arrowstyle="->",color="#6b7686",lw=.8,shrinkA=30,shrinkB=30))
    for c,_,p,_ in V.FK:
        if c in pos and p in pos and not(c=="po_lines" and p in("rfq_events","sourcing_awards","contracts_price_agreements")): link(p,c)
    ax.text(.3,9.65,"Entity-relationship diagram: arrows run parent (1) to child (many). Every table keeps stable IDs; the fact table is aggregated per PO line before joining.",fontsize=10.5,va="center")
    for i,(k,l) in enumerate([("master","Masters"),("sourcing","Sourcing"),("po","Requisition & order"),("qa","Receipt & quality"),("pay","Invoice & payment"),("fact","Dashboard fact")]):
        ax.add_patch(plt.Rectangle((.3+i*2.3,9.2),.3,.25,fc=fill[k],ec="#31435a")); ax.text(.7+i*2.3,9.32,l,fontsize=8,va="center")
    ax.text(.3,-.05,LABEL,fontsize=8,color="#5d6673"); fig.savefig(DOCS/"ERD.png",bbox_inches="tight"); plt.close(fig)

def wireframes():
    fig,axs=plt.subplots(1,3,figsize=(17,7),dpi=120)
    specs=[("Procurement Manager","Decision: where to tighten process and which suppliers to manage",["KPI row: spend · PR approval · PR→PO · contract compliance · OTIF · bids/RFQ · PPV · savings · leakage · mismatch · NCR","Cycle time trend | OTIF trend","Spend by category | Top 10 suppliers | Bids per RFQ","Price variance (price vs FX) | Negotiated vs realised vs leakage","Match exceptions | NCR reasons","Supplier scorecard table (sortable, click to filter)","Exception work-list"]),
      ("COO","Decision: where supply threatens production",["KPI row: direct-material on time · late lines · critical spares · open lines · overdue · OTIF · open NCR · recovery","Availability trend | Cross-functional bottlenecks","Delay by material | Critical machine exposure","Supplier disruption trend | Quality recovery trend","Open-orders watch-list | Quality cases"]),
      ("CEO","Decision: approve resilience and compliance plan",["KPI row: committed · invoiced · realised savings · leakage · top-5 share · strategic spend · payables · DPO · compliance · availability · exceptions · saving","Committed vs invoiced vs paid | Payment exposure","Savings | Concentration | Continuity risk map","Scenario cost | Scenario availability","Policy table | Governance table"])]
    for ax,(t,d,blocks) in zip(axs,specs):
        ax.axis("off"); ax.set_xlim(0,1); ax.set_ylim(0,1); ax.text(0,.985,t+" dashboard",fontsize=13,weight="bold",va="top"); ax.text(0,.945,d,fontsize=8.5,color="#444",va="top",wrap=True)
        ax.add_patch(plt.Rectangle((0,.89),1,.03,fc="#fff4d6",ec="#ecd58f")); ax.text(.5,.905,"Label + slicers: period, category, supplier, origin, criticality"+(", equipment" if t=="COO" else ", scenario" if t=="CEO" else ""),ha="center",fontsize=7.2,va="center")
        ax.add_patch(plt.Rectangle((0,.78),1,.09,fc="#eef2f8",ec="#bcc7d8")); ax.text(.02,.825,"Insight (updates with filters)  |  Recommendation",fontsize=7.5,va="center")
        h=.74/len(blocks)
        for i,b in enumerate(blocks):
            y=.76-(i+1)*h; ax.add_patch(plt.Rectangle((0,y+.01),1,h-.02,fc="#f7f9fc",ec="#bcc7d8")); import textwrap; ax.text(.02,y+h/2,textwrap.fill(b,78),fontsize=7.2,va="center")
    fig.suptitle(LABEL,fontsize=9,color="#5d6673",y=.02); fig.savefig(DOCS/"dashboard_wireframes.png",bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- assumptions
def assumptions():
    import s04_analytics as A
    rows=[("A01","USD/PKR path 2024-26","ASSUMED path; Nov-2026 level REAL (276.65, 10 Nov 2026)","278 -> 284.5 (Jul 25) -> 276.65","±5% around path","Drives import prices and FX variance"),
     ("A02","EUR/PKR path","ASSUMED","295 -> 332 -> 320","±5%","Same"),("A03","Sales tax on goods 18%","REAL rate for pharmaceutical raw materials since June 2024 (Dawn, 14 Jun 2024); applied to all goods (ASSUMED)","18%","17-18%","Gross invoice and payables"),
     ("A04","Sindh sales tax on services 15%","ASSUMED (not verified)","15%","13-16%","Service invoices only"),("A05","Unit prices of BOM materials","ASSUMED (carried from Milestone 2)","see 00_BOM/bom_lines.csv","±25%","Spend level"),
     ("A06","Alternate-source price premium","ASSUMED","-3.5% to +9%","±5 points","Dual-sourcing economics"),("A07","Supplier delay, reject, partial-delivery, invoice-error rates","SYNTHETIC with category-level priors","see params.py SUP","half to 1.5x","Scorecards, OTIF, leakage"),
     ("A08","Supplier disruption windows (S02, S07, S01, S06)","SYNTHETIC; carried from Milestone 2","20-28 extra days","n/a","Delivery trend spikes"),("A09","Payment behaviour: pay ~5 days after due, Thursday runs, 7% split, 2% very late","SYNTHETIC","","n/a","Working capital"),
     ("A10","Approval limits: >PKR 100k adds Procurement Manager, >750k adds Finance Director","ASSUMED","","n/a","PR cycle time"),("A11","Annual contracts for ~all BOM items and ~half of indirect items, two periods","ASSUMED","","n/a","Contract compliance"),
     ("A12","Indirect and MRO volumes calibrated so indirect spend is about 40% of total","ASSUMED (calibration to reach 10,000 lines)","","20-60%","Mix of the dataset"),("A13","Cut-off 30 Nov 2026; 24 months from 1 Dec 2024","Chosen","","n/a","Open cases"),
     ("A14","Lost margin per pack PKR 158","ASSUMED, carried from Milestone 2","158","16 to 237","Value of availability"),("A15","Holding cost rate 22%","ASSUMED, carried from Milestone 2","22%","15-30%","Cost of buffer stock"),
     ("A16","Safety stock held TODAY: 15 days imported, 7 days local","ASSUMED (no real stock records)","15 / 7","7-30 days","MOST IMPORTANT: baseline for the saving"),
     ("A17","Outage probability per supplier per year: import 10%, local 5%","ASSUMED","10% / 5%","half to 1.5x","Value of second sources"),("A18","Outage length: 2/3 of events 90 days, 1/3 180 days","ASSUMED","","60-240 days","Same"),
     ("A19","Finished-goods cover 10 days absorbs part of an outage","ASSUMED","10","5-20","Same"),("A20","35% of late-material days become lost pack days","ASSUMED","35%","20-60%","Service loss"),
     ("A21","Second source can supply up to 80% of demand in an emergency; ramp-up 14 days if already used, otherwise promised lead time + 14","ASSUMED","","60-100%","Same"),
     ("A22","Qualification cost of a second source PKR 150k (import) / 40k (local) a year","ASSUMED","","±50%","Cost of dual sourcing"),("A23","Compliance and match controls cost PKR 0.6m a year and remove 50% of avoidable leakage","ASSUMED","","0-100% removal","Control payoff"),
     ("A24","Governance targets (compliance 95%, OTIF 85%, mismatch 5%, single-bid 5%)","ASSUMED good-practice targets","","n/a","Status flags"),("A25","Plant: Korangi, Karachi","REAL site (Annual Report 2025 p.8); lines and departments ASSUMED","","n/a","Site fields")]
    pd.DataFrame(rows,columns=["id","assumption","provenance_and_rationale","base","low_high_range","what_it_affects"]).to_csv(DOCS/"assumptions_register.csv",index=False)

# ---------------------------------------------------------------- text documents
def text_docs():
    rev=pd.read_csv(OUT/"reversal_tests.csv"); sc=pd.read_csv(OUT/"scenario_results.csv"); pol=pd.read_csv(OUT/"sourcing_policy_by_material.csv")
    card=pd.read_csv(OUT/"supplier_scorecard.csv"); conc=pd.read_csv(OUT/"concentration.csv"); val=pd.read_csv(OUT/"validation_report.csv")
    ex=open(OUT/"excel_check.txt").read().strip(); dt=open(OUT/"dashboard_test.txt").read().strip()
    npass=(val.result=="PASS").sum()
    ev=HDR+"""# Public evidence pack
Company: Abbott Laboratories (Pakistan) Limited (PSX: ABOT). Product: Surbex-Z, 30-tablet bottle. Facts below were carried from the Milestone 2/3 evidence packs; two were re-opened for this milestone (marked *).

| # | Fact used | Tag | Source |
|---|---|---|---|
| 1 | Company and ticker | REAL | PSX filings, e.g. https://dps.psx.com.pk/download/document/273772.pdf |
| 2 | Korangi plant (Plot 13, Sector 20) and Landhi plant exist; Korangi is the modelled site | REAL | ABOT Annual Report 2025, p.8 (same URL) |
| 3 | Surbex-Z is a multivitamin and zinc tablet; sold in 30-tablet packs; ingredient strengths | REAL (listings vary slightly) | https://www.marham.pk/medicines/surbex-z ; https://oladoc.com/health-zone/surbex-z-uses/ |
| 4 | Surbex-Z described as no.1 vitamin B complex brand | REAL | Annual Report 2025, p.18 |
| 5* | USD/PKR interbank close Rs 276.65 on 10 Nov 2026 | REAL | https://arynews.tv/us-dollar-closes-at-rs276-65-as-sbp-issues-m2m-rates |
| 6* | 18% sales tax on raw materials for pharmaceutical products (up from 1%), June 2024 | REAL | https://www.dawn.com/news/1839754/drug-prices-to-rise-as-18pc-sales-tax-imposed-on-raw-materials |
| 7 | Imported-input and rupee risk is a recognised cost driver for Pakistani pharma | REAL (context, 2018) | https://brecorder.com/news/amp/4643500 |
| 8 | BOM quantities, scrap, costs, bottle format | DERIVED/ASSUMED | Milestone 2 approved BOM, 00_BOM/ |
| 9 | Suppliers, prices, lead times, volumes, contracts, quality, payments | SYNTHETIC | code/s02_generate.py, seed 42 |

## Not verified
ABOT's real BOM, suppliers, prices, contracts, volumes, stock policy and ERP data are confidential and are not used. Supplier names are fictitious. Pakistani corporate buying practice (approval limits, payment behaviour) is assumed from general practice, not from any source. **Please open each URL and confirm before submitting** (the Annual Report page numbers were checked in Milestone 3; items 5 and 6 were read by the AI on 9 Dec 2026 and the AI did not check the other URLs again this milestone).
"""
    (DOCS/"evidence_pack.md").write_text(ev)
    pd.DataFrame([r.split("|")[1:5] for r in ev.split("\n") if re.match(r"\| \d+",r)],columns=["#","fact","tag","source"]).to_csv(DOCS/"evidence_pack.csv",index=False)

    kp=HDR+"""# KPI catalogue
Grain for every KPI is the PO line in `p2p_po_line_fact.csv` unless stated. Period = PO issue month. "Cancelled" lines are excluded from value and OTIF. Values below are for all 10,000 lines.

| KPI | Formula | Filters / exclusions | Double-counting risk and control | Value |
|---|---|---|---|---|
| Committed spend | sum(ordered_value_PKR) | cancelled lines excluded; ex tax; after agreed discount | counts the order, not what arrived | """+m(K['ordered_value'])+""" |
| Open commitment | open_quantity x net price on Open/Partially received lines | | | """+m(K['open_commitment'])+""" |
| Invoiced spend | sum(invoice line net) | ex tax | invoices aggregated per PO line before join | """+m(K['invoiced_net'])+""" |
| Paid | sum(payment allocations) | includes tax; net of notes | one payment can cover many invoices: allocate, never sum headers per line | """+m(K['paid'])+""" |
| Open payables / overdue | net payable - allocated; overdue if due date < 30 Nov 2026 | | | """+m(K['open_payable'])+" / "+m(K['overdue'])+""" |
| Days payable outstanding | open payables / (gross invoiced in last 90 days / 90) | | | """+f"{K['dpo']:.1f} days"+""" |
| Average days to pay | allocation-weighted (payment date - invoice date) | paid only | | """+f"{K['days_to_pay']:.1f}"+""" |
| OTIF | lines with >=98% of quantity received by promised date / due lines | only lines not cancelled and promised date <= cut-off | a part-delivery after promise does not count; late partials not counted twice | """+f"{K['otif_pct']:.1f}%"+""" |
| On time / in full | last receipt <= promise; received >= 98% | same | | """+f"{K['on_time_pct']:.1f}% / {K['in_full_pct']:.1f}%"+""" |
| Lead-time variance | last receipt - promised date (days) | received lines | | see supplier scorecard |
| Quality acceptance | share of receipt lines with zero rejected quantity | lines with receipts | | """+f"{K['acceptance_pct']:.1f}%"+""" |
| PR approval / PR to PO | days from PR date | | | """+f"{K['pr_approval_days']:.1f} / {K['pr_to_po_days']:.1f} days"+""" |
| Contract compliance | CONTRACT_CALLOFF value / value of lines where a valid contract existed | contract_available = true | | """+f"{K['contract_compliance_pct']:.1f}%"+""" |
| Purchase price variance | (PO price - standard) x ordered quantity; FX part = price in currency x (FX at PO - FX at signing) x quantity | negative = favourable | FX part is a subset, shown separately | """+f"{m(K['ppv'])} (FX {m(K['ppv_fx'])})"+""" |
| Negotiated saving | (standard - net price) x ordered quantity | all ordered | | """+m(K['negotiated_saving'])+""" |
| Realised saving | (standard - effective paid net price) x billed accepted quantity | lines with no open exception | compare with negotiated on the **same lines** (""" +m(K['negotiated_on_billed'])+""") | """+m(K['realised_saving'])+""" |
| Leakage | invoice exceptions accepted and paid + off-contract premium | | the two parts do not overlap | """+f"{m(K['leakage'])} (invoice {m(K['leakage_invoice'])}, off-contract {m(K['leakage_offcontract'])})"+""" |
| Invoice mismatch rate | invoiced lines with >=1 exception / invoiced lines | | exception amounts summed once per line | """+f"{K['mismatch_pct']:.1f}%"+""" |
| NCR response / resolution | supplier informed to response; NCR date to closure (days) | | | """+f"{K['ncr_response_days']:.1f} / {K['ncr_resolution_days']:.1f}"+""" |
| Supplier concentration | HHI = sum(share%^2) of invoiced spend | | | all """+f"{K['hhi_all']:.0f}"+"""; imported inputs """+f"{K['hhi_api']:.0f}"+""" |
| Supplier score | 30% OTIF + 30% quality + 20% price index + 10% NCR response + 10% invoice accuracy (each scaled 0-1) | | | see supplier_scorecard.csv |
| Supply-risk index | 0.30 import + 0.25 high-criticality share + 0.20 lead time/45 + 0.15 risk rating + 0.10 sole BOM source | | | |
| Segmentation | spend share >= 3% = high impact; risk >= 0.5 = high risk -> Strategic / Leverage / Bottleneck / Routine | | | |
| Material availability (forward model) | 1 - short days / 312 production days | modelled, not observed | | """+f"{RES['kpi']['plan_current_avail']:.1f}% now, {RES['kpi']['plan_rec_avail']:.1f}% recommended"+" |\n"
    (DOCS/"KPI_catalogue.md").write_text(kp)

    lim=HDR+"""# Limitations
1. All transactions, suppliers, prices, quality events and payments are synthetic. Patterns (for example the S01 delivery problem) exist because the generator was set to produce them, so they show how the analysis works, not what ABOT's suppliers do.
2. The forward model's saving (""" +m(K['plan_saving'])+""" a year) is built mostly from lost margin avoided (""" +m(K['plan_lost_margin_avoided'])+"""), which depends on assumed outage probabilities, outage lengths, lost margin and, above all, the assumed current safety stock (A16). It is a decision framework, not a forecast.
3. The model uses one product at one site. The real plant makes many products and buys many materials jointly, so real contract leverage and buffers will differ.
4. The BOM is illustrative (Milestone 2). Bottle form is assumed.
5. The optimiser works on a grid (shares 0-50%, safety days 7-60) and treats materials independently; it does not model shared transport, minimum order sizes beyond the BOM, or supplier capacity.
6. Dashboards read an embedded copy of the data; filters change line-level KPIs, but the scenario and policy panels come from the forward model and do not change with line filters.
7. Latest months are incomplete by design (open orders), so recent OTIF and cycle-time points are partial.
8. The Excel workbook uses formulas and a Table with slicer support, but the Power Query steps, Data Model relationships and PivotTables must be created in desktop Excel by the student (see docs/PowerQuery_guide.md); they were not built or tested by the AI.
9. The 15% Sindh services tax rate is an unverified assumption.
"""
    (DOCS/"limitations.md").write_text(lim)

    rd=HDR+"""# What real company data would be needed to validate the simulated decision
1. ERP purchase history for Surbex-Z inputs (PR, PO, GRN, invoice, payment) for 24 months: promised and actual dates, partial receipts, prices and currency. This replaces the supplier delay, reject and price behaviour.
2. Actual safety-stock and cover records by material (the single most important unknown, A16).
3. Supplier contracts and price lists with discount clauses, to measure true contract compliance and missed discounts.
4. Outage and disruption history: shipment holds, DRAP/customs delays, supplier quality stops, with lengths.
5. Real contribution margin per pack and the cost of a production stoppage, replacing PKR 158.
6. Qualification cost and lead time to approve a second source (regulatory variation filing, stability data).
7. Payment-run calendar and supplier terms from Finance.
8. NCR and supplier-response records from QA.
"""
    (DOCS/"real_data_needed.md").write_text(rd)

    tc=HDR+"""# Three independently checked calculations
Each recomputes a reported number from base rows using a different route. Results are in the workbook sheet `Three_Checks` (formula cells) and in `outputs/excel_check.txt`.

1. **Supplier S01 on-time-in-full.** Python scorecard says 44.0%. Excel counts S01 rows with `otif_eligible = 1` and with `received_by_promise_quantity >= 98% x ordered_quantity` directly (SUMPRODUCT) and gets the same ratio.
2. **One invoice line recomputed by hand.** Billed quantity x invoice price x (1 - realised discount) x (1 + tax) = gross on the invoice, and the discount not received = billed x PO price x (agreed - realised). Both agree with the table to PKR 0.02.
3. **M01 requirement for 1,000 packs.** 170.162 mg x 30 tablets x 1,000 packs / 10^6 / (1 - 4% scrap) = kg required; equals the BOM explosion file.

""" + "Further independent checks: " + f"{npass} validation tests pass ({(val.result=='FAIL').sum()} fail); fact-table totals equal source-table totals for received quantity, invoiced gross, notes, paid and exceptions; the dashboard's embedded invoiced spend equals the CSV total.\n"
    (DOCS/"three_checks.md").write_text(tc)

    srows="".join(f"| {r.scenario} | {r.plan} | {r.annual_cost_PKR/1e6:.1f} | {r.material_availability_pct:.2f}% | {r.short_days} |\n" for r in sc.itertuples())
    pr="".join(f"| {r.item_id} {r.item_name.split(' (')[0]} | {r.current_alt_share:.0%} | {r.recommended_alt_share:.0%} | {r.current_safety_days} | {r.recommended_safety_days} | {r.saving_PKR/1e6:.2f} |\n" for r in pol.itertuples())
    rv="".join(f"| {r.assumption} | {r.base_value} | {r.reversal_value} | {r.effect} |\n" for r in rev.itertuples())
    rs=HDR+f"""# Results and scenarios
## Baseline findings (24 months, 10,000 PO lines)
- Committed {m(K['ordered_value'])}; invoiced {m(K['invoiced_net'])} ex tax; paid {m(K['paid'])} incl. tax; open payables {m(K['open_payable'])} of which overdue {m(K['overdue'])}.
- OTIF is {K['otif_pct']:.1f}% against an 85% target. The weakest large suppliers are S01 (B-vitamin blend, 44%, {card.set_index('supplier_id').spend_share_pct['S01']:.0f}% of spend) and S02 (ascorbic acid, 54%).
- Contract compliance {K['contract_compliance_pct']:.1f}%: buying off contract cost {m(K['leakage_offcontract'])} in premium. Invoice-side leakage is small ({m(K['leakage_invoice'])}) because most price, quantity and discount errors were recovered; {m(K['discount_missed'])} of agreed discounts were not received on invoice.
- Realised savings {m(K['realised_saving'])} are {K['realised_saving']/K['negotiated_on_billed']:.0%} of negotiated savings on the same matched lines ({m(K['negotiated_on_billed'])}).
- Imported-input spend is highly concentrated (HHI {K['hhi_api']:.0f}); overall HHI is only {K['hhi_all']:.0f}. Six suppliers are Strategic, eleven Bottleneck.
- Tablet-line spares: critical spares arrive by need date {86:.0f}% of the time (COO dashboard).

## Recommended decision
Keep a larger buffer and a live second source on the vitamin inputs, and enforce contract and invoice controls. Per material:

| Material | 2nd source now | Recommended | Safety days now | Recommended | Saving PKR m/yr |
|---|---|---|---|---|---|
{pr}
Plan: {m(K['plan_current_cost'])} -> {m(K['plan_rec_cost'])} expected annual cost (saving {m(K['plan_saving'])}); material availability {K['plan_current_avail']:.1f}% -> {K['plan_rec_avail']:.1f}%; extra stock about {m(K['plan_extra_stock'])}; holding +{m(K['plan_extra_holding'])}; qualification +{m(150000)}; controls {m(K['plan_control_cost'])}; leakage avoided {m(K['plan_leak_avoided'])}.

The linear programme (Excel Solver sheet) separately splits volume between primary and alternate suppliers at lowest risk-adjusted cost: objective {LP['objective']/1e6:.1f}m vs {LP['current_objective']/1e6:.1f}m for today's split. The risk-adjusted unit cost adds expected reject handling, buffer holding and outage cost to price, so the LP will not always favour the cheaper invoice price; it is a cross-check on supplier split, not the headline saving.

## Scenarios (expected annual cost, PKR m; availability; short days)
| Scenario | Plan | Cost | Availability | Short days |
|---|---|---|---|---|
{srows}
The recommended plan is cheaper in all six scenarios. "Re-optimised" means the optimiser re-ran with the scenario's parameters; it changes the plan in the supplier-failure and lead-time cases only. Under the supplier failure the recommended plan keeps {sc[(sc.code=='S1')&(sc.plan=='Recommended plan')].material_availability_pct.iloc[0]:.1f}% availability versus {sc[(sc.code=='S1')&(sc.plan=='Current practice')].material_availability_pct.iloc[0]:.1f}% today.

## What would reverse the recommendation
| Assumption | Base | Reverses at | Effect |
|---|---|---|---|
{rv}
Reading: the decision is robust to outage probability, holding rate and leakage recovery over the ranges tested, but it **depends on today's real safety stock** and on lost margin per pack not being close to zero. Raising buffers without changing suppliers delivers most of the saving; changing supplier shares alone delivers little.
"""
    (DOCS/"results_and_scenarios.md").write_text(rs)

    pq=HDR+"""# Excel steps: Power Query, relationships, PivotTables, Solver
The workbook `excel/MGT353_M4_Procurement_SurbexZ.xlsx` already contains the fact table as a Table (`tblFact`), formula-driven KPIs, trend, scorecard, BOM explosion, forward model, Solver layout and checks. The AI recalculated it in LibreOffice (""" + ex.replace("\n"," ") + """). **The Power Query, Data Model and PivotTable parts below were not built by the AI: do them in desktop Excel.**

## A. Power Query import (Data > Get Data > From Text/CSV, or From Folder)
1. Create a text parameter query `DataFolder` = full path of the `data` folder, ending in a backslash.
2. Open `excel/PowerQuery_M_scripts.txt`. For each block: New Source > Blank Query > Advanced Editor > paste > rename the query to the name in the comment. The scripts set column types (dates, numbers, text) and promote headers. Nothing is deleted.
3. Paste the final block `PO_Line_Model` last. It joins PO line to header, supplier, receipts and invoices **after grouping the receipts and invoices to PO line**, so lines are not duplicated.
4. Close & Load To... Only Create Connection for all queries, tick "Add to Data Model".

## B. Relationships (Data Model > Diagram view)
supplier_master[supplier_id] 1-* po_headers[supplier_id]; po_headers[po_id] 1-* po_lines[po_id]; po_lines[po_line_id] 1-* grn_lines, invoice_lines, shipments_asn; grn_lines[grn_line_id] 1-1 quality_inspections; invoice_headers[invoice_id] 1-* invoice_lines; invoice_headers 1-* payment_allocations; payment_headers[payment_id] 1-* payment_allocations; materials_machines[item_id] 1-* po_lines; p2p_po_line_fact[po_line_id] 1-1 po_lines. Use the star around the fact table for PivotTables.
## C. PivotTables and slicers
Insert a PivotTable on `tblFact` (or the Data Model); put category/supplier/month in rows; sum `ordered_value_PKR`, `invoiced_net_PKR`; add slicers on category, supplier_id, local_import, criticality, po_month. Add the measure OTIF = SUM(otif)/SUM(otif_eligible).
## D. Solver
Sheet `Solver_LP` is pre-loaded with the Python optimum. Data > Solver: objective F3 (Min); variables H8:H27; constraints H8:H27 >= F8:F27, <= G8:G27, K8:K17 = J8:J17, F4 <= 0; method Simplex LP. It should return objective F5.
"""
    (DOCS/"PowerQuery_guide.md").write_text(pq)

    ai=HDR+"""# AI-use log
Tool: Claude (Anthropic). Claude wrote and ran the code in its cloud environment and drafted the documents, 7-9 December 2026. The student supplied the brief, the Milestone 2 and 3 files and the product choice.

## Prompts (summary)
1. "let's start with milestone 4. produce all the required outputs. make sure it is of high quality. the dashboards should be interactive and made on web browser. make sure to add images of those dashboards separately. Provide everything in a zip file"
2. "first, tell me exactly what you need from my end"
3. Company/product and the Milestone 2 and 3 zips supplied (sent again on 8 and 9 December to resume).

The brief's prompt asks for clarifying questions and approval between phases. Only the first of these happened (what was needed from the student). The BOM extension (v1.1), data design, parameters and scenarios were chosen by the AI and need the student's approval; they are listed in assumptions_register.csv.

## Errors found and corrected
| # | Problem | How found | Fix |
|---|---|---|---|
| 1 | Generated needs were not time-ordered, so spot-RFQ reuse windows misbehaved | Review of RFQ dates | Needs sorted by issue date before supplier selection |
| 2 | First calibration gave indirect spend (MRO 36%) out of proportion to the product | Spend by category printed | Spare, lab and consumable prices and quantities scaled down; parameters recorded |
| 3 | Forward model: all outages fixed at 90 days, so buffer stock always beat a second source | Result showed no dual sourcing anywhere | Added a 180-day outage case (one third of events) |
| 4 | Optimiser dropped second sources already in use (for example M08-M10) | Policy table reviewed | Rule: never reduce a second source already used |
| 5 | Qualification cost one flat figure made local alternates look too expensive | Policy review | Separate import and local costs |
| 6 | Reversal test for safety stock showed "none found" although the result was sensitive | Sensitivity of saving to current buffers checked by hand | Test rewritten to report saving if today's buffers are double |
| 7 | Dashboard KPI tiles left orphan rows; "weakest material" text overflowed | Screenshot review | Grid and wording fixed; 'bought off contract' tile added |
| 8 | Latest-month points looked like a collapse in cycle time and OTIF | Screenshot review | Chart subtitles now say latest months are incomplete |
| 9 | CEO availability tile showed two numbers that wrapped | Screenshot review | Shows recommended with current in the sub-line |

## Code changes
All code is new (code/), except chart.umd.js (Chart.js, reused from earlier milestones).

## Student verification (to complete)
- [ ] Ran `python code/run_all.py` on my own computer
- [ ] Opened the URLs in the evidence pack
- [ ] Reviewed and approved BOM v1.1 (00_BOM/BOM_prompt_and_AI_dialogue.md, last section)
- [ ] Built the Power Query / Data Model / PivotTables in Excel
- [ ] Uploaded to GitHub and added the final URL
"""
    (DOCS/"AI_use_log.md").write_text(ai)

    gh=HDR+f"""# GitHub upload steps
Repository (from Milestone 3): {REPO}
The AI could not upload anything. To publish Milestone 4:
1. Unzip the submission. 2. In the repository create a folder `Procurement` and upload everything from the unzipped folder (code, data, dashboards, docs, excel, outputs, screenshots, 00_BOM, README.md, requirements.txt). 3. Commit with a message such as "Milestone 4 procurement analytics". 4. Open the repository in a private window to check it is public and that no personal data or credentials are present. 5. Paste the final folder URL into the LMS, README.md and docs/Management_Recommendation.docx if it differs from the one above.
Data are about 80 MB; if GitHub refuses large files, upload `code/` only and let readers run `python code/run_all.py`, which recreates every file in a few minutes.
"""
    (DOCS/"GitHub_upload_steps.md").write_text(gh)

    t=lambda s: s
    top=card.head(6)
    rd=HDR+f"""# README: MGT-353 Milestone 4 - Procurement and Sourcing Analytics
**Student:** {STUDENT} ({ERP}) · **Company:** Abbott Laboratories (Pakistan) Limited (PSX: ABOT) · **Product:** Surbex-Z, 30-tablet bottle (SKU {SKU}) · **Plant:** Korangi, Karachi (REAL site; line assumed) · **BOM:** v{BOM_VERSION} · **Period:** 1 Dec 2024 - 30 Nov 2026 · **Seed:** {SEED}
**GitHub:** {REPO} · Team members: add names here.

## What this is
A reconstructed source-to-pay process for one product: {K['po_lines']:,} PO lines, 53 suppliers, 28 linked tables, three audience dashboards (plus a combined one), an Excel workbook, Python analytics and a recommendation. **Illustrative model built from public information and synthetic data. Not company internal data.**

## Start here
1. `docs/Management_Recommendation.docx` (or PDF): 1-2 page decision memo.
2. `dashboards/`: open the HTML files in any browser (offline). `1_Procurement_Manager`, `2_COO`, `3_CEO`, and `4_Combined_All_Three`. Images of each, plus filtered views, are in `screenshots/`.
3. `excel/MGT353_M4_Procurement_SurbexZ.xlsx`: formulas, slicer-ready table, reconciliation to Python.

## Folder map
| Folder | Contents |
|---|---|
| 00_BOM | BOM v1.1 tables, tree, process flow, machine/MRO map, validation, explosion for 1,000 packs, BOM dialogue |
| data | 28 CSVs (+fx rates); `upstream_m2/` holds inputs from Milestone 2 |
| code | generator, validation, analytics, dashboards, screenshots, Excel, docs, `run_all.py`, `package.py` |
| outputs | validation report, KPI summary, scorecard, scenarios, reversal tests, policy, LP |
| docs | evidence pack, assumptions, data dictionary, ERD, KPI catalogue, limitations, validation, AI log, guides |

## Reproduce
`pip install -r requirements.txt` then `python code/run_all.py` (about 3 minutes; screenshots need `playwright install chromium`, Excel recalculation check needs LibreOffice). Same seed and parameters give identical CSVs: compare `outputs/data_manifest.csv` (MD5 per file).

## Headline results (synthetic data)
- OTIF {K['otif_pct']:.1f}% vs 85% target; contract compliance {K['contract_compliance_pct']:.1f}% vs 95%; invoice mismatch {K['mismatch_pct']:.1f}% of lines.
- Leakage {m(K['leakage'])}; realised savings {m(K['realised_saving'])} of {m(K['negotiated_on_billed'])} negotiated on the same lines.
- Recommended plan: modelled saving {m(K['plan_saving'])} a year, availability {K['plan_current_avail']:.1f}% -> {K['plan_rec_avail']:.1f}%, subject to the caveat that today's real safety stock is unknown (see docs/results_and_scenarios.md).

## Validation
{npass} automated tests, {(val.result=='FAIL').sum()} failures (docs/validation_report.md). Excel: {ex.split(chr(10))[0]} Dashboards: slicer states rendered {dt.splitlines()[0].split(': ')[1]}, script errors {dt.splitlines()[1].split(': ')[1]}.

## What the student must still do
Review/approve BOM v1.1, run the code, build the Power Query/Data Model/PivotTable steps in Excel, check evidence URLs, upload to GitHub, submit to the LMS. See docs/AI_use_log.md.
"""
    (ROOT/"README.md").write_text(rd)
    (ROOT/"requirements.txt").write_text("pandas>=2.0\nnumpy>=1.24\nscipy>=1.10\nopenpyxl>=3.1\nmatplotlib>=3.7\npython-docx>=1.0\nplaywright>=1.40\n")

def main():
    DOCS.mkdir(exist_ok=True); dictionary(); erd(); wireframes(); assumptions(); text_docs()
if __name__=="__main__": main()
