"""Builds the 00_BOM tables for the ILLUSTRATIVE Surbex-Z BOM v1.0 and validation checks."""
import pandas as pd, numpy as np, os
from params import *
O="../00_BOM/"; os.makedirs(O,exist_ok=True)
EFF="2023-12-01"
# ---- product master
pm=pd.DataFrame([
 [FG,"Surbex-Z 30-tablet bottle (finished pack)","FG","pack","1 pack = 1 bottle + carton",PRICE_TRADE,"REAL pack size 30s / ASSUMED bottle format"],
 ["SBZ-TAB-FC","Film-coated tablet (intermediate)","SFG","tablet","30 per pack",None,"ASSUMED"],
 ["SBZ-CORE","Uncoated tablet core (compressed blend)","SFG","tablet","1 per FC tablet",None,"ASSUMED"]],
 columns=["sku","description","type","uom","pack_conversion","trade_price_PKR","provenance_tag"])
pm.to_csv(O+"product_master.csv",index=False)
pd.DataFrame([["BOM-SBZ30-1.0","1.0",FG,EFF,"1,000 finished packs (30 tablets each)","Approved v1.0 (student review) - ILLUSTRATIVE, not company BOM"]],
 columns=["bom_id","version","parent_sku","effective_from","output_basis","status"]).to_csv(O+"bom_header.csv",index=False)
# ---- bom lines (multilevel). qty per parent
rows=[]
def line(parent,cid,cname,level,ctype,q,puom,cuom,conv,mult,scrap,src,lt,cost,moq,crit,prov,note,rng):
    gross=q*conv*mult; net=gross/(1-scrap)
    rows.append(dict(bom_id="BOM-SBZ30-1.0",version="1.0",effective_from=EFF,parent_sku=parent,component_id=cid,component_name=cname,level=level,
      component_type=ctype,quantity_per_parent=q,parent_output_uom=puom,component_uom=cuom,conversion_factor=conv,gross_usage=gross,
      scrap_yield_percent=round(scrap*100,2),net_requirement=net,sourcing_type=src,lead_time_days=lt,unit_cost_PKR=cost,MOQ=moq,criticality=crit,
      provenance_tag=prov,source_or_assumption=note,low_base_high_range=rng))
line(FG,"SBZ-TAB-FC","Film-coated tablet",1,"Subassembly",30,"pack","tablet",1,1,0,"Make","","",None,"High","DERIVED","30 tablets per pack (REAL)","")
line(FG,"M08","HDPE bottle 30-tablet",1,"Packaging",1,"pack","each",1,1,0.015,"Buy",10,14.0,20000,"High","ASSUMED","Pack format assumed","0.5-1.5% scrap -> 1-2.5%")
line(FG,"M09","Cap with induction seal",1,"Packaging",1,"pack","each",1,1,0.015,"Buy",10,6.5,20000,"High","ASSUMED","","")
line(FG,"M10","Printed carton + leaflet",1,"Packaging",1,"pack","each",1,1,0.01,"Buy",12,11.0,10000,"High","ASSUMED","","")
line("SBZ-TAB-FC","SBZ-CORE","Uncoated core",2,"Subassembly",1,"tablet","tablet",1,30,0,"Make","","",None,"High","DERIVED","","")
line("SBZ-TAB-FC","M07","Film-coating premix",2,"Direct material",30.0,"tablet","kg",1e-6,30,0.08,"Buy",35,3900,50,"Medium","ASSUMED","30 mg/tablet; 8% spray loss","5-12%")
for m in MATS[:7]:
    if m[0]=="M07": continue
    prov="REAL (strength) / ASSUMED (supply form)" if m[0] in("M01","M02","M03","M04") else "ASSUMED"
    note={"M01":"Sum of public strengths: niacinamide 100, Ca-pantothenate 20, B1 15, B2 15, B6 20 mg, B12 12 mcg, folic 0.15 mg",
          "M02":"500 mg Vit C per tablet (REAL label strength)","M03":"30 IU Vit E; 50% powder assumed => 60 mg",
          "M04":"100 mg zinc sulfate per tablet = 22.5 mg Zn (REAL)","M05":"Filler 150 mg ASSUMED","M06":"8 mg ASSUMED"}[m[0]]
    line("SBZ-CORE",m[0],m[1],3,"Direct material",m[4],"tablet","kg",1e-6,30,m[5],"Buy",m[9],m[6],m[12],m[14],prov,note,"")
bl=pd.DataFrame(rows); bl.to_csv(O+"bom_lines.csv",index=False)
# ---- material master
mm=pd.DataFrame([dict(component_id=m[0],component_name=m[1],material_class=m[2],uom=m[3],unit_cost_PKR=m[6],supplier_id=m[7],origin=m[8],
  promised_lead_time_days=m[9],MOQ=m[12],lot_multiple=m[13],criticality=m[14],shelf_life_days=m[15],order_cost_PKR=m[16],storage_location=m[17],
  gross_usage_per_pack=per_pack(m),net_requirement_per_pack=per_pack(m)/(1-m[5]),provenance_tag="ASSUMED (price, MOQ, LT)") for m in MATS])
mm.to_csv(O+"material_master.csv",index=False)
pd.DataFrame([[1,"Dispensing & weighing","Dispensing booth","M01-M07","Weigh to batch sheet; QC release of materials",1],
 [2,"Sifting & blending","Blender / sifter","M01-M06","Dry blend; moisture-sensitive vitamins",1],
 [3,"Compression","Tablet press (punch & die M11)","blend","Direct compression/roller compaction ASSUMED",1],
 [4,"Film coating","Coating pan","M07","Aqueous film coat",1],
 [5,"Counting & bottling","Counter/filler","M08,M09","30 tablets per bottle",1],
 [6,"Induction sealing & capping","Induction sealer","M09","",1],
 [7,"Labelling & cartoning","Cartoner/labeller","M10","",1],
 [8,"QA batch release","QA lab","","~3 calendar-day hold ASSUMED",3]],
 columns=["seq","operation","equipment","materials_consumed","note","duration_days_assumed"]).to_csv(O+"routing_process.csv",index=False)
em=pd.DataFrame([["EQ01","Dispensing booth"],["EQ02","Blender/sifter"],["EQ03","Rotary tablet press"],["EQ04","Film-coating pan"],["EQ05","Counter/filler line"],["EQ06","Induction sealer"],["EQ07","Cartoner/labeller"]],columns=["equipment_id","equipment"])
em["capacity_note"]="Line capacity 3,600 packs/working day ASSUMED (EQ05 bottleneck)"; em["site"]="Korangi, Karachi (REAL site; line ASSUMED)"
em.to_csv(O+"equipment_master.csv",index=False)
pd.DataFrame([["EQ03","M11","Punch & die set","MRO spare; issued when cumulative tablets pressed exceed ~7.0M (+/-12%)","Not a finished-product ingredient"],
 ["EQ04","MRO-X1","Spray nozzle kit","MRO - listed, not modelled in inventory","not modelled"],
 ["EQ06","MRO-X2","Induction sealer coil","MRO - listed, not modelled in inventory","not modelled"]],
 columns=["equipment_id","spare_id","spare_name","consumption_rule","note"]).to_csv(O+"equipment_material_links.csv",index=False)
pd.DataFrame([[k,v,[m[2] for m in MATS if m[7]==k][0],",".join(m[0] for m in MATS if m[7]==k),[m[8] for m in MATS if m[7]==k][0]] for k,v in SUPPLIERS.items()],
 columns=["supplier_id","supplier_name_synthetic","category","materials","origin"]).to_csv(O+"supplier_category_map.csv",index=False)
# ---- explosion for 1,000 packs + checks
ex=bl[bl.component_type.isin(["Direct material","Packaging"])].copy()
ex["gross_per_1000"]=ex.gross_usage*1000; ex["net_per_1000"]=ex.net_requirement*1000; ex["cost_per_1000_PKR"]=ex.net_per_1000*ex.unit_cost_PKR
ex[["component_id","component_name","component_uom","gross_per_1000","scrap_yield_percent","net_per_1000","unit_cost_PKR","cost_per_1000_PKR"]].to_csv(O+"requirements_explosion_1000_units.csv",index=False)
mo=pd.DataFrame({"month":range(1,13)}); 
ex2=ex.set_index("component_id").net_requirement
pd.DataFrame([[m, *(round(ex2[c]*1850*30.4*(1.0),1) for c in ex2.index)] for m in [1]],columns=["demo_month"]+list(ex2.index)).to_csv(O+"monthly_requirements_example.csv",index=False)
chk=[]
chk.append(("No negative quantities",bool((bl.quantity_per_parent>0).all() and (bl.net_requirement>0).all())))
ids=set(bl.component_id)|{FG}; par=set(bl.parent_sku)
chk.append(("All parents exist as components or FG",par<=ids))
chk.append(("No circular BOM (levels strictly increase)",all(bl[bl.component_id==p].level.max()<bl[bl.parent_sku==p].level.min() for p in par if p!=FG)))
chk.append(("Net >= gross for every line",bool((bl.net_requirement>=bl.gross_usage-1e-12).all())))
chk.append(("Tablet mass check: sum of core mg/tablet",round(sum(m[4] for m in MATS[:6]),1)))
chk.append(("Cost roll-up materials PKR/pack",round((ex.net_requirement*ex.unit_cost_PKR).sum(),2)))
chk.append(("Standard cost used (materials + conversion)",FG_COST))
chk.append(("1,000-pack explosion rows",len(ex)))
pd.DataFrame(chk,columns=["check","result"]).to_csv(O+"bom_validation.csv",index=False); print(pd.DataFrame(chk))
