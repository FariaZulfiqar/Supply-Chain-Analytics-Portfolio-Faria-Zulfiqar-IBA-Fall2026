"""Screenshots of every dashboard (default view plus one filtered view) and a console-error check."""
from playwright.sync_api import sync_playwright
from params import ROOT
D=ROOT/"dashboards"; S=ROOT/"screenshots"
SHOTS=[("1_Distribution_Manager",[("default",{}),("filtered_Peshawar_DC",{"dc":"DC-PEW"})]),
       ("2_COO",[("default_outage_scenario",{}),("filtered_MILP_DC_unavailable",{"plan":"MILP optimum","scen":"S4"})]),
       ("3_CEO",[("default",{}),("filtered_MILP_optimum",{"plan":"MILP optimum"})])]
def main():
    S.mkdir(exist_ok=True); errors=[]
    with sync_playwright() as p:
        b=p.chromium.launch()
        for name,views in SHOTS:
            for view,sel in views:
                pg=b.new_page(viewport={"width":1440,"height":900},device_scale_factor=2)
                pg.on("console",lambda m:errors.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e:errors.append(str(e)))
                pg.goto((D/f"{name}.html").as_uri()); pg.wait_for_timeout(500)
                for k,v in sel.items(): pg.select_option(f"#{k}",v)
                pg.add_style_tag(content=".filters{position:static}.scroll{max-height:none!important;overflow:visible!important}#late{max-height:420px!important;overflow:hidden!important}"); pg.wait_for_timeout(1200)
                pg.screenshot(path=str(S/f"{name}__{view}.png"),full_page=True); pg.close()
        b.close()
    from PIL import Image
    pages=[Image.open(S/f"{n}__{v[0][0]}.png").convert("RGB") for n,v in SHOTS]
    pages=[im.resize((im.width//2,im.height//2)) for im in pages]
    pages[0].save(D/"Dashboard_export.pdf",save_all=True,append_images=pages[1:],resolution=110)
    print("console errors:",errors or "none")
    if errors: raise SystemExit(1)
if __name__=="__main__": main()
