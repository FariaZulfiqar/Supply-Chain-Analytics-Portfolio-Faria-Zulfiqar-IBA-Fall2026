from playwright.sync_api import sync_playwright
import os
D="../dashboards/"; S="../screenshots/"
files={"1_Inventory_Manager_Dashboard":"1_Inventory_Manager_Dashboard.png","2_COO_Dashboard":"2_COO_Dashboard.png","3_CEO_Dashboard":"3_CEO_Dashboard.png"}
with sync_playwright() as p:
    b=p.chromium.launch(); 
    for f,png in files.items():
        pg=b.new_page(viewport={"width":1600,"height":1000}); errs=[]
        pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto("file://"+os.path.abspath(D+f+".html")); pg.wait_for_timeout(1200)
        pg.screenshot(path=S+png,full_page=True); print(f,"errors:",errs)
        pg.close()
    b.close()
# alternative interactive states (proves slicers work)
with sync_playwright() as p:
    b=p.chromium.launch()
    def shot(f,actions,out):
        pg=b.new_page(viewport={"width":1600,"height":1000}); pg.goto("file://"+os.path.abspath(D+f+".html")); pg.wait_for_timeout(600)
        for sid,val in actions: pg.select_option("#"+sid,str(val)); pg.wait_for_timeout(250)
        pg.wait_for_timeout(500); pg.screenshot(path=S+out,full_page=True); pg.close()
    shot("1_Inventory_Manager_Dashboard",[("pol",1),("grp",1),("nd",1)],"1b_Inventory_Manager_improved_FG_view.png")
    shot("2_COO_Dashboard",[("pol",1),("loc",2)],"2b_COO_improved_Lahore_view.png")
    shot("3_CEO_Dashboard",[("scn",1)],"3b_CEO_leadtime_plus30_scenario.png")
    b.close()
