import pandas as pd
from docx import Document
from docx.shared import Pt,Inches,RGBColor
from params import *
O="../data/"; sc=pd.read_csv(O+"scenario_results.csv"); be=pd.read_csv(O+"breakeven.csv")
g=lambda s,p:sc[(sc.scenario==s)&(sc.policy==p)].iloc[0]
b,i=g("Base case","Baseline"),g("Base case","Improved"); lb,li=g("Lead time +30%","Baseline"),g("Lead time +30%","Improved"); db,di=g("Supplier disruption (S01+S02, +30d, Jan-Mar 2026)","Baseline"),g("Supplier disruption (S01+S02, +30d, Jan-Mar 2026)","Improved")
d=Document(); 
for s in d.sections: s.left_margin=s.right_margin=Inches(0.9); s.top_margin=s.bottom_margin=Inches(0.8)
st=d.styles["Normal"]; st.font.name="Arial"; st.font.size=Pt(10.5)
def P(t,b_=False,it=False,sz=None,col=None):
    p=d.add_paragraph(); r=p.add_run(t); r.bold=b_; r.italic=it
    if sz: r.font.size=Pt(sz)
    if col: r.font.color.rgb=RGBColor(*col)
    p.paragraph_format.space_after=Pt(4); return p
P("Management recommendation: Surbex-Z replenishment policy",True,sz=15)
P("Abbott Laboratories (Pakistan) Limited (PSX: ABOT) | Supply Chain Analytics MGT-353, Portfolio Milestone 2",sz=9.5)
P(LABEL,it=True,sz=9,col=(192,57,43)); P("GitHub: https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026",sz=9.5)
P("Decision requested",True,sz=12)
P(f"Approve a calibrated (s,Q) replenishment policy for Surbex-Z 30s finished goods at four DCs and for its 11 plant inputs (BOM v1.0). In the 24-month synthetic backtest (policy tuned on the first 12 months only), the finished-goods fill rate rises from {b.fill_rate:.1%} to {i.fill_rate:.1%} and total relevant cost falls from PKR {b.total_cost/1e6:.1f}M to PKR {i.total_cost/1e6:.1f}M, while average inventory rises from PKR {b.avg_inv_value/1e6:.1f}M to PKR {i.avg_inv_value/1e6:.1f}M (+PKR {(i.avg_inv_value-b.avg_inv_value)/1e6:.1f}M working capital).")
P("Diagnosis",True,sz=12)
P("Current reorder points are rule-of-thumb levels that ignore how late and variable suppliers really are. Imported vitamin inputs (B-complex blend, ascorbic acid, vitamin E, coating) take 12-15% longer than promised with 15-22% variability, so the plant line is blocked on missing inputs far more often than demand planning at the DCs would suggest. Most finished-goods stockout days trace to those input shortages, and the line runs at about 60% of assumed capacity, so capacity is not the constraint.")
P("Recommended actions",True,sz=12)
for t in ["Re-set ROP = d\u0304L + Z\u221a(L\u03c3d\u00b2 + d\u0304\u00b2\u03c3L\u00b2) and Q = EOQ (within MOQ, lot, shelf-life and 12-day campaign caps) at four DCs and for M01, M02, M03, M07 first (service 98% High / 95% Medium / 90% Low criticality).",
 "Keep two punch-and-die sets (M11) on hand; intermittent demand needs a Poisson-based minimum, not a normal safety stock.",
 "Open supplier talks on split shipments, expedite clauses and an alternate source for ascorbic acid; track actual versus promised lead time monthly and recalibrate quarterly."]:
    p=d.add_paragraph(t,style="List Bullet"); p.paragraph_format.space_after=Pt(2)
P("Evidence (24-month test window, synthetic data)",True,sz=12)
t=d.add_table(rows=1,cols=5); t.style="Light Grid Accent 1"
for k,h in enumerate(["Scenario","Fill rate base / improved","Cost base PKR M","Cost improved PKR M","Extra inventory PKR M"]): t.rows[0].cells[k].text=h
for nm in ["Base case","Lead time +30%","Demand volatility +25%","Service target 90%","Service target 95%","Service target 98%","Holding cost +20%","Supplier disruption (S01+S02, +30d, Jan-Mar 2026)"]:
    x,y=g(nm,"Baseline"),g(nm,"Improved"); r=t.add_row().cells
    for k,v in enumerate([nm.replace(" (S01+S02, +30d, Jan-Mar 2026)",""),f"{x.fill_rate:.1%} / {y.fill_rate:.1%}",f"{x.total_cost/1e6:.1f}",f"{y.total_cost/1e6:.1f}",f"{(y.avg_inv_value-x.avg_inv_value)/1e6:.1f}"]): r[k].text=v
for row in t.rows:
    for c in row.cells:
        for p in c.paragraphs:
            for r_ in p.runs: r_.font.size=Pt(8.5)
P("")
P("What could reverse the recommendation",True,sz=12)
P(f"(1) Shortage exposure: excluding shortage cost the two policies cost about the same (break-even multiplier {be.breakeven[0]:.4f}x), so the PKR {(b.shortage-i.shortage)/1e6:.1f}M saving depends on lost margin (assumed PKR {MARGIN:.0f}/pack) and delayed output being real. (2) Cash: if the extra PKR {(i.avg_inv_value-b.avg_inv_value)/1e6:.1f}M cannot be funded, implement phase 1 only (imported inputs and DCs). (3) Lead time: a 30% stretch cuts the improved policy's fill rate to {li.fill_rate:.1%} (baseline {lb.fill_rate:.1%}); supplier reliability matters more than holding cost. Holding cost would have to exceed about {be.breakeven[1]:.0f}x the assumed 22% before the baseline wins.")
P("Limitations and validation",True,sz=12)
P("All transactions are synthetic; the BOM is illustrative and strengths come from public product listings. Results are for one random seed. To validate with real data ABOT would need: 24 months of SKU-by-DC shipments, PO/GRN history with promised and actual dates and partial receipts, true unit costs and margins, current min/max settings, QA release times and tooling wear logs.")
P("Three independently checked calculations (Excel sheet Three_Checks) - ROP for M02, safety stock at DC-KHI and EOQ for M01 - match Python within 0.5%.",it=True,sz=9.5)
d.save("../docs/management_recommendation.docx")
