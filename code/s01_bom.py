"""BOM v1.1 pack: product lines identical to approved v1.0; adds spares, consumables, services and alternates."""
import shutil, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from params import *

def main():
    BOMDIR.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
    bl = pd.read_csv(UP/"bom_lines.csv", dtype={"version":str})
    bl["bom_id"], bl["version"], bl["effective_from"] = BOM_ID, BOM_VERSION, "2024-12-01"
    alts = {m:v[2] for m,v in DIRECT.items()}
    bl["primary_supplier_id"] = bl.component_id.map({f"M{i:02d}":s for i,s in zip(range(1,11),
        ["S01","S02","S03","S04","S05","S05","S06","S07","S07","S08"])})
    bl["alternate_supplier_id"] = bl.component_id.map(alts)
    bl.to_csv(BOMDIR/"bom_lines.csv", index=False)
    pd.DataFrame([dict(bom_id=BOM_ID, version=BOM_VERSION, parent_sku=SKU, effective_from="2024-12-01",
        output_basis="1,000 finished packs (30 tablets each)", supersedes="BOM-SBZ30-1.0",
        change="Product BOM lines and quantities unchanged. Added MRO spares, consumables, services, support equipment and alternate sources.",
        status="v1.0 approved by student (Milestone 2). v1.1 extension AWAITS student confirmation. ILLUSTRATIVE, not company BOM.")]
        ).to_csv(BOMDIR/"bom_header.csv", index=False)
    for f in ["product_master.csv","routing_process.csv","process_flow.png"]:
        shutil.copy(UP/f, BOMDIR/f)
    eq = pd.read_csv(UP/"equipment_master.csv")
    eq["equipment_type"] = "Production"
    eq = pd.concat([eq, pd.DataFrame([dict(equipment_id=i, equipment=n, capacity_note="Support system ASSUMED",
        site="Korangi, Karachi (REAL site; equipment ASSUMED)", equipment_type=t) for i,n,t in EXTRA_EQUIP])])
    eq.to_csv(BOMDIR/"equipment_master.csv", index=False)
    links = [dict(equipment_id="EQ03", item_id="M11", item_name="Tablet press punch & die set", link_type="MRO spare", criticality="High")]
    for grp,kind in [(SPARES,"MRO spare"),(LAB,"Lab consumable"),(SERV,"Service")]:
        links += [dict(equipment_id=r[4], item_id=r[0], item_name=r[1], link_type=kind, criticality=r[5]) for r in grp if r[4]]
    pd.DataFrame(links).to_csv(BOMDIR/"equipment_material_links.csv", index=False)

    mm = pd.read_csv(UP/"material_master.csv")
    mm.to_csv(BOMDIR/"material_master.csv", index=False)
    cat = [dict(supplier_id=i, supplier_name_synthetic=v[0]+" (synthetic)", category=v[1], country=v[2], currency=v[3]) for i,v in SUP.items()]
    pd.DataFrame(cat).to_csv(BOMDIR/"supplier_category_map.csv", index=False)

    # product_bom.csv (data) = approved lines
    bl.to_csv(DATA/"product_bom.csv", index=False)
    # explosion for 1,000 packs
    buy = bl[bl.sourcing_type=="Buy"]
    ex = pd.DataFrame(dict(component_id=buy.component_id, component_name=buy.component_name, uom=buy.component_uom,
        gross_per_1000=(buy.gross_usage*1000).round(3), scrap_percent=buy.scrap_yield_percent,
        net_per_1000=(buy.net_requirement*1000).round(3), unit_cost_PKR=buy.unit_cost_PKR))
    ex["cost_per_1000_PKR"] = (buy.net_requirement*1000*buy.unit_cost_PKR).round(0)
    ex.to_csv(BOMDIR/"requirements_explosion_1000_units.csv", index=False)
    # monthly requirements from Milestone 2 production history
    p = pd.read_csv(UP/"plant_production_daily.csv", parse_dates=["date"])
    m = p[(p.date>=START)&(p.date<=CUTOFF)].groupby(p.date.dt.strftime("%Y-%m"))["production_packs_baseline"].sum()
    req = pd.DataFrame({"month":m.index, "production_packs":m.values.astype(int)})
    for _,r in buy.iterrows():
        req[r.component_id] = (m.values*r.net_requirement).round(1)
    req.to_csv(BOMDIR/"monthly_material_requirements.csv", index=False)

    checks = [("No negative quantities", bool((bl.gross_usage>=0).all() and (bl.net_requirement>=0).all())),
        ("Product lines identical to approved v1.0 (component, gross, scrap, net)", bool(np.allclose(
            pd.read_csv(UP/"bom_lines.csv")[["gross_usage","scrap_yield_percent","net_requirement"]], bl[["gross_usage","scrap_yield_percent","net_requirement"]]))),
        ("Every parent is the FG or a component", bool(bl.parent_sku.isin([SKU]+list(bl.component_id)).all())),
        ("No circular BOM (component never equals parent)", bool((bl.component_id!=bl.parent_sku).all())),
        ("Net requirement >= gross usage", bool((bl.net_requirement>=bl.gross_usage-1e-12).all())),
        ("Net = gross/(1-scrap)", bool(np.allclose(buy.net_requirement, buy.gross_usage/(1-buy.scrap_yield_percent/100)))),
        ("Equipment links point to known equipment", bool(pd.DataFrame(links).equipment_id.isin(eq.equipment_id).all())),
        ("Material cost roll-up PKR per pack", round(float((buy.net_requirement*buy.unit_cost_PKR).sum()),2))]
    pd.DataFrame(checks, columns=["check","result"]).to_csv(BOMDIR/"bom_validation.csv", index=False)

    mrows = "\n".join(f"| {l['equipment_id']} | {eq.set_index('equipment_id').equipment[l['equipment_id']]} | {l['item_id']} {l['item_name']} | {l['link_type']} | {l['criticality']} |" for l in links)
    (BOMDIR/"machine_MRO_map.md").write_text(f"> **{LABEL}**\n\n# Machine / MRO map (BOM v1.1)\nMachines and services are never BOM ingredients; they link only through this map.\n\n| Equipment | Name | Item | Type | Criticality |\n|---|---|---|---|---|\n{mrows}\n")
    orig = (UP/"BOM_prompt_and_AI_dialogue.md").read_text()
    (BOMDIR/"BOM_prompt_and_AI_dialogue.md").write_text(orig + """

---
## Milestone 4: change from v1.0 to v1.1 (AI: Claude, December 2026)
- The brief allows the Milestone 2 BOM to be reused. All product BOM lines, quantities, scrap rates and costs are unchanged.
- Added for procurement only: 35 MRO spares, 16 plant consumables, 12 lab consumables, 9 services, 4 support systems (EQ08-EQ11), alternate suppliers for each direct material.
- Milestone 2/3 results are unaffected because no product quantity changed.
- **Approval status of the v1.1 extension: NOT YET CONFIRMED by the student.** To confirm, replace this line with your name, date and any corrections.
""")
    fig,ax = plt.subplots(figsize=(12,6.2), dpi=160); ax.axis("off"); ax.set_xlim(0,12); ax.set_ylim(0,6.4)
    def box(x,y,w,t,c): 
        ax.add_patch(plt.Rectangle((x,y),w,.62,fc=c,ec="#31435a",lw=1)); ax.text(x+w/2,y+.31,t,ha="center",va="center",fontsize=8)
    def ln(a,b): ax.plot([a[0],b[0]],[a[1],b[1]],color="#8a8f98",lw=.9,zorder=0)
    box(4.6,5.4,2.8,"SBZ30  Surbex-Z 30-tablet pack\n(level 0)","#cfe2ff")
    for x,t,c in [(.2,"M08 HDPE bottle  x1","#e8f6ee"),(2.55,"M09 Cap + seal  x1","#e8f6ee"),(4.9,"M10 Carton + leaflet  x1","#e8f6ee"),(8.4,"Film-coated tablet  x30","#fdf0d5")]:
        box(x,3.9,2.2,t,c); ln((6,5.4),(x+1.1,4.52))
    for x,t,c in [(6.6,"M07 Coating premix\n30 mg","#e8f6ee"),(9.4,"Uncoated core  x1","#fdf0d5")]:
        box(x,2.4,2.2,t,c); ln((9.5,3.9),(x+1.1,3.02))
    for i,t in enumerate(["M01 B-vitamin blend\n170.2 mg","M02 Ascorbic acid\n500 mg","M03 Vitamin E 50%\n60 mg","M04 Zinc sulfate\n100 mg","M05 MCC\n150 mg","M06 Mg stearate\n8 mg"]):
        x=.2+i*1.97; box(x,.7,1.85,t,"#e8f6ee"); ln((10.5,2.4),(x+.92,1.32))
    ax.text(.2,.2,LABEL+"  BOM v1.1 (quantities identical to v1.0).",fontsize=7.5,color="#5d6673")
    fig.savefig(BOMDIR/"BOM_tree.png",bbox_inches="tight"); plt.close(fig)
    print("BOM ok:", checks)

if __name__=="__main__": main()
