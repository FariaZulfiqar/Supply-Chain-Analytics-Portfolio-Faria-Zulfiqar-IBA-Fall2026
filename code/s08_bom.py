"""BOM v1.0 linkage: pack-to-weight conversions and material-dependent checks for the distribution plan."""
import numpy as np, pandas as pd
from model import *
def main():
    net=Net(); b=pd.read_csv(UP/"bom_lines.csv")
    peak=float(net.monthly.sum(axis=1).max()); annual=sum(net.D.values())
    conv=[("Tablets per pack",TABLETS,"tablets","BOM v1.0"),("Core + coating mass per tablet",CORE_MG+COAT_MG,"mg","DERIVED from BOM v1.0"),("Gross shipped mass per pack",PACK_GROSS_KG,"kg","DERIVED (tablets) + ASSUMED (packaging mass)"),
          ("Chargeable mass per pack",CHARGE_KG,"kg","max(gross, volumetric 0.5 L x 250 kg/m3)"),("Packs per shipper carton",PACKS_PER_SHIPPER,"packs","ASSUMED"),("Packs per tonne (gross)",1000/PACK_GROSS_KG,"packs","DERIVED"),
          ("Planning-year gross tonnage",annual*PACK_GROSS_KG/1000,"tonnes","DERIVED"),("Planning-year chargeable tonnage",annual*CHARGE_KG/1000,"tonnes","DERIVED"),("Peak month shipper cartons",peak/PACKS_PER_SHIPPER,"cartons","DERIVED")]
    pd.DataFrame(conv,columns=["measure","value","unit","basis"]).round(4).to_csv(OUT/"bom_conversions.csv",index=False)
    rows=[]
    for r in b[b.component_id.astype(str).str.startswith("M")].itertuples():
        q=float(r.net_requirement)   # BOM v1.0 net_requirement is already per finished pack (incl. scrap)
        assert abs(r.gross_usage/(1-r.scrap_yield_percent/100)-q)<1e-6
        rows.append(dict(component_id=r.component_id,component=r.component_name,uom=r.component_uom,net_requirement_per_pack=q,lead_time_days=r.lead_time_days,
            peak_month_requirement=q*peak,demand_plus20_peak_requirement=q*peak*1.2,outage_prebuild_12000_packs=q*12000,landhi_second_shift_month=q*2*SUPPLY["PLT-LAN"]["cap_month"]))
    pd.DataFrame(rows).round(6).to_csv(OUT/"bom_material_requirements.csv",index=False)
    print(pd.read_csv(OUT/"bom_conversions.csv").to_string()); print(pd.read_csv(OUT/"bom_material_requirements.csv")[["component_id","uom","net_requirement_per_pack","peak_month_requirement","outage_prebuild_12000_packs","lead_time_days"]].to_string())
if __name__=="__main__": main()
