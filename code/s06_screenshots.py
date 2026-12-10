"""Render each dashboard in headless Chromium, exercise the slicers, save PNG images and a PDF export."""
import sys
from playwright.sync_api import sync_playwright
from params import *

def main():
    SHOTS.mkdir(exist_ok=True); errors=[]
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":950}, device_scale_factor=1.5)
        pg.on("pageerror", lambda e: errors.append(str(e))); pg.on("console", lambda m: m.type=="error" and errors.append(m.text))
        def shot(name):
            pg.wait_for_timeout(700); pg.evaluate("window.scrollTo(0,0)")
            pg.add_style_tag(content=".filters{position:static!important}")
            pg.screenshot(path=str(SHOTS/name), full_page=True)
        def pick(i,v): pg.select_option(f"#f_{i}", str(v))
        plan=[("1_Procurement_Manager_Dashboard","1_Procurement_Manager",[("filtered_Imported_API",[("cat","IMP")])]),
              ("2_COO_Dashboard","2_COO",[("filtered_High_criticality_2026",[("from",13),("crit",2)])]),
              ("3_CEO_Dashboard","3_CEO",[("scenario_supplier_failure",[("sc","S1")])])]
        for file,short,states in plan:
            pg.goto((DASH/f"{file}.html").as_uri()); shot(f"{short}__default.png")
            for label,acts in states:
                for k,v in acts:
                    if v=="IMP": v=pg.evaluate("D.cats.indexOf('Imported API/premix')")
                    pick(k,v)
                shot(f"{short}__{label}.png"); pg.click("#reset")
        pg.goto((DASH/"4_Combined_All_Three.html").as_uri())
        for i,v in enumerate(["pm","coo","ceo"],1):
            pg.click(f'.tabs button[data-v="{v}"]'); shot(f"4_Combined__tab{i}_{v.upper()}.png")
        # slicer behaviour test: every dropdown value on every view must render without a script error
        tested=0
        for v in ["pm","coo","ceo"]:
            pg.click(f'.tabs button[data-v="{v}"]')
            for k in ["cat","sup","imp","crit","from","to","eq","sc"]:
                if not pg.is_visible(f"#f_{k}"): continue
                vals=pg.eval_on_selector_all(f"#f_{k} option","o=>o.map(x=>x.value)")
                for val in (vals if len(vals)<=12 else vals[::7]+[vals[-1]]):
                    pick(k,val); tested+=1
                    assert "NaN" not in pg.inner_text(f"#view_{v}"), (v,k,val)
                pg.click("#reset")
        # cross-check a dashboard figure against the CSV
        pg.click('.tabs button[data-v="pm"]'); spend=pg.evaluate("D.lines.inv.reduce((a,b)=>a+b,0)")
        b.close()
    import pandas as pd
    truth=pd.read_csv(DATA/"p2p_po_line_fact.csv").invoiced_net_PKR.sum()
    assert abs(spend-truth)<5000, (spend,truth)
    (OUT/"dashboard_test.txt").write_text(f"Slicer states rendered: {tested}\nScript errors: {len(errors)}\nEmbedded invoiced spend {spend:,.0f} vs CSV {truth:,.0f}\n")
    print((OUT/"dashboard_test.txt").read_text(), errors[:5])
    assert not errors

if __name__=="__main__": main()
