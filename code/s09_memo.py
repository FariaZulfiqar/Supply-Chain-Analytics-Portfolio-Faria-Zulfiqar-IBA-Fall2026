"""1-2 page management recommendation (docx + pdf)."""
import json, subprocess, pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from params import *

K=json.load(open(OUT/"results.json"))["kpi"]; rev=pd.read_csv(OUT/"reversal_tests.csv").set_index("assumption")
sc=pd.read_csv(OUT/"scenario_results.csv"); pol=pd.read_csv(OUT/"sourcing_policy_by_material.csv")
m=lambda v: f"PKR {v/1e6:.1f}m"
g=lambda code,plan,col: sc[(sc.code==code)&(sc.plan==plan)][col].iloc[0]
doc=Document(); s=doc.sections[0]; s.page_width=Cm(21); s.page_height=Cm(29.7)
for a in("left_margin","right_margin"): setattr(s,a,Cm(1.9))
s.top_margin=Cm(1.5); s.bottom_margin=Cm(1.4)
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(9.5); st.paragraph_format.space_after=Pt(3); st.paragraph_format.space_before=Pt(0)
st.element.rPr.rFonts.set(qn("w:eastAsia"),"Calibri")
def H(t):
    p=doc.add_paragraph(); r=p.add_run(t); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=RGBColor(0x10,0x23,0x3f); p.paragraph_format.space_before=Pt(6); p.paragraph_format.keep_with_next=True
def P(t,bold_lead=None,style=None):
    p=doc.add_paragraph(style=style)
    if bold_lead: p.add_run(bold_lead).bold=True
    p.add_run(t); return p
def shade(cell,hexc):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement("w:shd"); sh.set(qn("w:val"),"clear"); sh.set(qn("w:fill"),hexc); tcPr.append(sh)
def table(rows,widths,head=True):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.style="Table Grid"
    for i,r in enumerate(rows):
        for j,v in enumerate(r):
            c=t.cell(i,j); c.width=Cm(widths[j]); c.text=""; run=c.paragraphs[0].add_run(str(v)); run.font.size=Pt(8.5); c.paragraphs[0].paragraph_format.space_after=Pt(0)
            if i==0 and head: run.bold=True; shade(c,"DCE6F5")
    return t
t=doc.add_paragraph(); r=t.add_run("Management recommendation: Surbex-Z procurement and sourcing"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=RGBColor(0x10,0x23,0x3f)
P(f"To: CEO, COO and Procurement Manager, Abbott Laboratories (Pakistan) Limited (course scenario)   From: {STUDENT} ({ERP})   Date: 9 December 2026   Course: MGT-353 Milestone 4")
p=P(LABEL); p.runs[0].italic=True; p.runs[0].font.color.rgb=RGBColor(0x8a,0x5a,0x00)
H("Decision")
P(f"Approve a supply-resilience and compliance plan for the Surbex-Z 30-tablet bottle: raise safety stock on the ten BOM materials (30 days for most, 60 days for magnesium stearate and film-coating premix), activate or enlarge second sources for vitamin E (50%) and ascorbic acid (50%) and keep a 10% second source for the B-vitamin blend, and fund two controls: block off-contract buying where a contract exists, and hold invoices that miss the agreed discount or exceed the PO price.", None)
H("Evidence from 10,000 synthetic PO lines (Dec 2024 - Nov 2026)")
table([["Finding","Result","Target"],
 ["On-time-in-full delivery",f"{K['otif_pct']:.1f}%  (B-vitamin supplier S01 44%, ascorbic acid supplier S02 54%)","85%"],
 ["Contract compliance (value)",f"{K['contract_compliance_pct']:.1f}%; off-contract premium {m(K['leakage_offcontract'])}","95%"],
 ["Invoice lines with a match exception",f"{K['mismatch_pct']:.1f}%; agreed discounts not received {m(K['discount_missed'])}","5%"],
 ["Realised vs negotiated savings",f"{m(K['realised_saving'])} of {m(K['negotiated_on_billed'])} on the same lines ({K['realised_saving']/K['negotiated_on_billed']:.0%})","-"],
 ["Spend concentration",f"Imported inputs HHI {K['hhi_api']:.0f} (top supplier 46%); all purchases HHI {K['hhi_all']:.0f}","< 2,500 per category"],
 ["Payment exposure",f"Payables {m(K['open_payable'])}, overdue {m(K['overdue'])}; days payable {K['dpo']:.0f}; {K['paid_within_week_of_due_pct']:.0f}% of value paid within a week of due date","-"]],[5.2,9.6,2.4])
H("Options compared (modelled planning year, PKR)")
table([["","Current practice","Recommended plan"],
 ["Expected annual cost incl. lost margin",m(K['plan_current_cost']),f"{m(K['plan_rec_cost'])}  (saving {m(K['plan_saving'])})"],
 ["Material availability",f"{K['plan_current_avail']:.1f}%",f"{K['plan_rec_avail']:.1f}%"],
 ["Extra cash in safety stock","-",f"about {m(K['plan_extra_stock'])} (holding {m(K['plan_extra_holding'])} a year)"],
 ["Cost to run the plan","-",f"Controls {m(K['plan_control_cost'])}; second-source qualification PKR 0.15m"]],[5.6,4.4,7.2])
P(f"Most of the saving (PKR 5.1m of 5.9m in our tests) comes from the higher buffers; changing supplier shares alone gives PKR 1.5m. The saving is mainly lost margin avoided ({m(K['plan_lost_margin_avoided'])}), not lower prices: unit prices barely change (purchases PKR {-K['plan_extra_purchase']/1e6:.2f}m lower), and avoided leakage adds {m(K['plan_leak_avoided'])} less controls cost.")
H("Five scenarios: the plan holds up")
rows=[["Scenario","Cost: current → recommended (PKR m)","Availability: current → recommended"]]
for code,nm in [("S1","Supplier S01 fails for 180 days"),("S2","Exchange rate +15%"),("S3","Material cost +12%"),("S4","Defect rate doubles"),("S5","Promised lead time +25%")]:
    rows.append([nm,f"{g(code,'Current practice','annual_cost_PKR')/1e6:.1f} → {g(code,'Recommended plan','annual_cost_PKR')/1e6:.1f}",f"{g(code,'Current practice','material_availability_pct'):.1f}% → {g(code,'Recommended plan','material_availability_pct'):.1f}%"])
table(rows,[6.2,5.8,5.2])
P("Re-running the optimiser inside each scenario changes the plan only for the supplier failure and the longer lead time, and by under PKR 0.6m.")
H("What would reverse the recommendation")
P(f"Today's real safety stock. We assumed 15 days (imports) and 7 days (local) because we have no stock records. If buffers are already about double, the saving falls to {rev.loc['Safety stock actually held today (assumed 15 days imports, 7 local)','reversal_value'].split('is ')[-1]}. Verify this first.", "1. ")
P(f"Lost margin per pack. The plan stops saving money if the margin at risk is below about {float(rev.loc['Lost margin per pack (multiple of PKR 158)','reversal_value'])*158:.0f} PKR a pack (assumed 158).","2. ")
P(f"Second-source price. The optimiser drops the B-vitamin second source if its premium exceeds about {rev.loc['Price premium of the M01 alternate source','reversal_value']} (assumed 8.5%), or if annual outage probability is below {rev.loc['Outage probability at which M01 dual sourcing is dropped','reversal_value'].split(' a')[0]} (assumed 10%).","3. ")
P("Not reversing within tested ranges: holding rate up to 110%, leakage recovery rate, and outage probability.","4. ")
H("Actions, owners and gates")
table([["Action","Owner","Gate / when"],
 ["Pull real stock cover and outage history for M01-M10; rerun the model","Supply planning","Before any approval; by 31 Jan 2027"],
 ["Raise buffers on M06 and M07 (60 days) and vitamin inputs (30 days)","Supply planning, Finance","After the check above; stage over two quarters"],
 ["Start qualification of second sources for vitamin E and ascorbic acid (regulatory variation)","QA, Regulatory, Procurement","Gate: DRAP approval timeline known"],
 ["Block off-contract POs where a contract exists; auto-hold invoices that miss the discount","Procurement Manager, Finance","Track compliance monthly; target 95%"],
 ["Monthly recovery plan for S01 and S02 (OTIF below 60%)","Procurement Manager","Review at 3 months; escalate if OTIF < 70%"]],[9.2,4.2,3.8])
H("Real data needed before committing")
P("ERP PO, receipt, invoice and payment history for the ten materials; actual safety stock and cover; supply-outage history; true margin per pack and stoppage cost; second-source qualification cost and time; contract discount clauses. All suppliers, prices and events here are synthetic.")
P(f"Model, data, dashboards and code: {REPO}   (Milestone 4 folder to be added by the student)")
doc.save(DOCS/"Management_Recommendation.docx")
subprocess.run(["soffice","--headless","--convert-to","pdf","--outdir",str(DOCS),str(DOCS/"Management_Recommendation.docx")],check=True,capture_output=True,timeout=300)
print(subprocess.run(["pdfinfo",str(DOCS/"Management_Recommendation.pdf")],capture_output=True,text=True).stdout.split("Pages:")[1].split()[0],"pages")
