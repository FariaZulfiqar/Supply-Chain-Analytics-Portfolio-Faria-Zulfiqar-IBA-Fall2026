"""Validation, reconciliation, hand-checked instance, fact tables. Writes outputs/validation_report.csv (every row is an executed test)."""
import hashlib, json, math, shutil, tempfile, itertools, numpy as np, pandas as pd, pulp
from pathlib import Path
from model import *
import params, s01_generate

res=[]
def check(group,name,ok,detail=""): res.append(dict(group=group,test=name,result="PASS" if ok else "FAIL",detail=str(detail)))

def facts():
    s=pd.read_csv(DATA/"shipments.csv",parse_dates=["dispatch_date","promised_date","delivered_date"]); s["month"]=s.dispatch_date.dt.strftime("%Y-%m")
    s["delivered"]=(s.status=="Delivered").astype(int)
    f=s.groupby(["month","echelon","lane_id","origin_id","destination_id","road_km"],as_index=False).agg(shipments=("shipment_id","count"),ordered_packs=("ordered_qty","sum"),
        shipped_packs=("shipped_qty","sum"),damaged_packs=("damaged_qty","sum"),freight_pkr=("freight_pkr","sum"),tonne_km=("chargeable_tonne_km","sum"),
        delivered_shipments=("delivered","sum"),on_time=("on_time","sum"),in_full=("in_full","sum"),otif=("otif","sum"))
    f["vehicle_capacity_packs"]=np.where(f.echelon=="primary",f.shipments*PRIMARY_TRUCK_PACKS,np.nan)
    f.round(4).to_csv(OUT/"fact_lane_month.csv",index=False)
    return s,f

def hand_instance():
    D={"Z1":100,"Z2":200,"Z3":150}; inb={"A":2,"B":5}; hand=1; out={"A":{"Z1":3,"Z2":6,"Z3":9},"B":{"Z1":8,"Z2":4,"Z3":2}}; fix={"A":500,"B":450}
    rows=[]
    for s in (("A",),("B",),("A","B")):
        var=0; txt=[]
        for z,q in D.items():
            c,j=min((inb[j]+hand+out[j][z],j) for j in s); var+=q*c; txt.append(f"{z}: {q} x {c} via {j}")
        rows.append(dict(open_dcs="+".join(s),workings="; ".join(txt),variable_cost=var,fixed_cost=sum(fix[j] for j in s),total=var+sum(fix[j] for j in s)))
    p=pulp.LpProblem("hand",pulp.LpMinimize); o=pulp.LpVariable.dicts("o",fix,cat="Binary"); y=pulp.LpVariable.dicts("y",(list(fix),list(D)),cat="Binary")
    p+=pulp.lpSum((inb[j]+hand+out[j][z])*D[z]*y[j][z] for j in fix for z in D)+pulp.lpSum(fix[j]*o[j] for j in fix)
    for z in D:
        p+=pulp.lpSum(y[j][z] for j in fix)==1
        for j in fix: p+=y[j][z]<=o[j]
    p.solve(pulp.PULP_CBC_CMD(msg=0))
    t=pd.DataFrame(rows); t.to_csv(OUT/"hand_check_instance.csv",index=False)
    check("Optimiser","Hand-enumerated 2-DC / 3-zone instance equals solver optimum",abs(pulp.value(p.objective)-t.total.min())<1e-6,f"hand={t.total.min()} solver={pulp.value(p.objective)}")

def main():
    net=Net(); s,f=facts()
    nodes=pd.read_csv(DATA/"nodes.csv"); lanes=pd.read_csv(DATA/"lanes_and_distances.csv"); fr=pd.read_csv(DATA/"freight_rates.csv"); dm=pd.read_csv(DATA/"demand_monthly.csv")
    # structure
    check("Volume","At least 15,000 shipment transactions",len(s)>=15000,len(s))
    check("Volume","At least 24 months of zone demand",dm.month.nunique()>=24,dm.month.nunique())
    check("Volume","8-15 demand zones and 3-6 candidate DC sites",8<=dm.zone_id.nunique()<=15 and 3<=len(net.J)<=6,f"{dm.zone_id.nunique()} zones, {len(net.J)} DC sites")
    for name,df,key in [("nodes",nodes,["node_id"]),("lanes",lanes,["lane_id"]),("freight_rates",fr,["lane_id"]),("shipments",s,["shipment_id"]),("demand_monthly",dm,["month","zone_id","sku"])]:
        check("Keys",f"{name}: primary key unique",not df.duplicated(key).any(),key)
    ids=set(nodes.node_id)
    check("Keys","lanes.origin/destination exist in nodes",set(lanes.origin_id)|set(lanes.destination_id)<=ids)
    check("Keys","shipments.lane_id exists in lanes",set(s.lane_id)<=set(lanes.lane_id))
    check("Keys","every lane has exactly one rate",set(lanes.lane_id)==set(fr.lane_id))
    check("Keys","demand zones exist in nodes",set(dm.zone_id)<=ids)
    check("Keys","no shipment uses an infeasible (rail) lane",s.merge(lanes[["lane_id","feasible"]],on="lane_id").feasible.eq(1).all())
    check("Keys","shipment lane endpoints match lane master",(s.lane_id=="L-"+s.origin_id+"-"+s.destination_id).all())
    # values
    check("Values","no negative quantities, freight or distance",(s[["ordered_qty","shipped_qty","damaged_qty","freight_pkr","road_km"]]>=0).all().all() and (dm[["unconstrained_demand","fulfilled_demand"]]>=0).all().all())
    check("Values","shipped <= ordered and damaged <= shipped",(s.shipped_qty<=s.ordered_qty).all() and (s.damaged_qty<=s.shipped_qty).all())
    check("Values","fulfilled <= unconstrained demand",(dm.fulfilled_demand<=dm.unconstrained_demand).all())
    check("Values","single SKU, UOM = pack, BOM version 1.0",set(s.uom)=={"pack"} and set(s.sku)=={SKU} and set(s.bom_version.astype(str))=={"1.0"})
    bom=pd.read_csv(UP/"bom_header.csv"); check("Values","BOM version equals Assignment-1 approved BOM header",str(bom.version[0])=="1.0",bom.bom_id[0])
    d=s.dropna(subset=["delivered_date"])
    check("Dates","dispatch <= promised and dispatch < delivered",(s.dispatch_date<=s.promised_date).all() and (d.delivered_date>d.dispatch_date).all())
    check("Dates","all dispatches inside the 24-month window",s.dispatch_date.min()>=pd.Timestamp(SHIP_START) and s.dispatch_date.max()<=pd.Timestamp(END))
    check("Missing","delivery date blank only for deliberately open (In transit) rows",(s.delivered_date.isna()==(s.status=="In transit")).all(),f"{int(s.delivered_date.isna().sum())} open rows preserved")
    must=["shipment_id","order_id","lane_id","dispatch_date","promised_date","shipped_qty","freight_pkr"]
    check("Missing","no blanks in mandatory shipment fields",not s[must].isna().any().any())
    # reconciliation
    a1=pd.read_csv(UP/"demand_daily.csv"); a1=a1[a1["location"].str.startswith("DC-")]; a1["month"]=a1.date.str[:7]
    x=a1.groupby(["month","location"]).gross_demand.sum().round(); y=dm.groupby(["month","source_pool"]).unconstrained_demand.sum()
    check("Reconciliation","zone demand adds back to Assignment-1 daily demand (every pool-month)",float((x.values-y.values).__abs__().max())<=1,f"max abs diff {np.abs(x.values-y.values).max()}")
    si=dm.groupby(["zone_id","model_year"]).seasonality_index.mean()
    check("Reconciliation","seasonality index averages 1.0 in every zone-year",np.allclose(si,1,atol=1e-5),f"range {si.min():.6f}-{si.max():.6f}")
    sec=s[s.echelon=="secondary"].groupby(["month","destination_id"]).shipped_qty.sum()
    ful=dm[dm.month>=SHIP_START[:7]].set_index(["month","zone_id"]).fulfilled_demand
    check("Reconciliation","secondary shipments = fulfilled demand (every zone-month)",np.array_equal(sec.sort_index().values,ful.sort_index().values),int(sec.sum()))
    p=s[s.echelon=="primary"].groupby("destination_id").shipped_qty.sum(); q=s[s.echelon=="secondary"].groupby("origin_id").shipped_qty.sum()
    check("Reconciliation","primary into each DC = secondary out of it (24 months)",np.array_equal(p.sort_index().values,q.sort_index().values))
    check("Reconciliation","fact table totals = shipment totals (no join inflation)",int(f.shipments.sum())==len(s) and int(f.shipped_packs.sum())==int(s.shipped_qty.sum()) and abs(f.freight_pkr.sum()-s.freight_pkr.sum())<0.5)
    j=s.merge(lanes,on=["lane_id","origin_id","destination_id","road_km"],how="left",validate="m:1").merge(fr,on="lane_id",how="left",validate="m:1")
    check("Reconciliation","shipments x lanes x rates join keeps row count and quantity",len(j)==len(s) and j.shipped_qty.sum()==s.shipped_qty.sum())
    check("Reconciliation","freight = base + fuel adjustment + minimum top-up on every row",np.allclose(s.freight_pkr,s.freight_base+s.freight_fuel_adj+s.freight_min_topup,atol=0.02))
    # freight bridge: model secondary freight -> shipment ledger (planning year)
    flows=pd.read_csv(OUT/"plan_flows.csv"); summ=pd.read_csv(OUT/"plan_summary.csv").set_index("plan")
    model_sec=summ.secondary_freight_pkr["As-is"]; sp=s[(s.echelon=="secondary")&(s.month>=PLAN_START[:7])]
    pl=dm[dm.month>=PLAN_START[:7]].copy(); pl["lane_id"]="L-"+pl.source_pool+"-"+pl.zone_id
    pl=pl.merge(fr[["lane_id","pkr_per_unit_total"]],on="lane_id"); unful=((pl.unconstrained_demand-pl.fulfilled_demand)*pl.pkr_per_unit_total).sum()
    bridge=[("Model secondary freight, as-is (unconstrained demand, base fuel)",model_sec),("less: demand not shipped under Assignment-1 current policy",-unful),
            ("plus: monthly fuel-index adjustment",sp.freight_fuel_adj.sum()),("plus: minimum-charge top-ups",sp.freight_min_topup.sum())]
    total=sum(v for _,v in bridge); bridge+=[("Bridge result",total),("Shipment ledger secondary freight, planning year",sp.freight_pkr.sum()),("Unexplained difference",sp.freight_pkr.sum()-total)]
    pd.DataFrame(bridge,columns=["step","pkr"]).round(2).to_csv(OUT/"freight_bridge.csv",index=False)
    check("Reconciliation","freight bridge model -> shipment ledger closes",abs(sp.freight_pkr.sum()-total)<50,f"unexplained PKR {sp.freight_pkr.sum()-total:.2f}")
    pp=s[(s.echelon=="primary")&(s.month>=PLAN_START[:7])]
    rt=fr.set_index("lane_id").pkr_per_unit_total
    mp=summ.primary_freight_pkr["As-is"]; ship_base=pp.freight_base.sum()
    pb=[("Model primary freight, as-is (planning-year demand, base rate)",mp),("volume, plant mix and week-timing difference (ledger base - model)",ship_base-mp),
        ("plus: monthly fuel-index adjustment",pp.freight_fuel_adj.sum()),("plus: minimum-charge top-ups",pp.freight_min_topup.sum()),("Shipment ledger primary freight, planning year",pp.freight_pkr.sum())]
    pd.DataFrame(pb,columns=["step","pkr"]).round(2).to_csv(OUT/"freight_bridge_primary.csv",index=False)
    check("Reconciliation","ledger base freight = shipped quantity x lane rate",np.allclose(s.freight_base,s.shipped_qty*s.lane_id.map(rt),atol=0.01))
    # memo: minimum-charge exposure of each plan, same planning-year drops, plan-specific lane rate
    memo=[]
    for plan in summ.index:
        m=flows[(flows.plan==plan)&(flows.echelon=="secondary")].sort_values("packs").drop_duplicates("destination_id",keep="last").set_index("destination_id").origin_id
        lane="L-"+sp.destination_id.map(m)+"-"+sp.destination_id
        top=np.maximum(0,SECONDARY_MIN-sp.shipped_qty*lane.map(rt)).sum()
        memo.append(dict(plan=plan,min_charge_topup_pkr=round(top),saving_vs_asis_incl_topup_pkr=0))
    memo=pd.DataFrame(memo)
    memo["saving_vs_asis_incl_topup_pkr"]=(summ.annual_saving_vs_asis_pkr.values+memo.min_charge_topup_pkr[0]-memo.min_charge_topup_pkr).round()
    # consolidation option: one drop per distributor per week instead of about three
    w=sp.assign(week=sp.dispatch_date.dt.to_period("W")).groupby(["lane_id","distributor_id","week"],as_index=False).shipped_qty.sum()
    weekly=float(np.maximum(0,SECONDARY_MIN-w.shipped_qty*w.lane_id.map(rt)).sum())
    memo["weekly_consolidation_topup_pkr_asis"]=[round(weekly) if i==0 else np.nan for i in range(len(memo))]
    memo.to_csv(OUT/"min_charge_memo.csv",index=False)
    # plans
    for plan in summ.index:
        fl=flows[flows.plan==plan]; pin=fl[fl.echelon=="primary"].groupby("destination_id").packs.sum(); pout=fl[fl.echelon=="secondary"].groupby("origin_id").packs.sum()
        zin=fl[fl.echelon=="secondary"].groupby("destination_id").packs.sum()
        check("Flow balance",f"{plan}: DC inflow = outflow",np.allclose(pin.sort_index(),pout.sort_index(),atol=1))
        check("Flow balance",f"{plan}: every zone receives its demand",all(abs(zin.get(k,0)-net.D[k])<1 for k in net.K))
        u=pd.read_csv(OUT/"dc_utilisation.csv"); u=u[u.plan==plan]
        check("Constraints",f"{plan}: DC peak-month throughput within capacity",(u.peak_utilisation<=1+1e-6).all(),f"max {u.peak_utilisation.max():.1%}")
        pu=pd.read_csv(OUT/"plant_utilisation.csv"); pu=pu[pu.plan==plan]
        check("Constraints",f"{plan}: plant peak within capacity and annual minimum met",(pu.peak_utilisation<=1+1e-6).all() and all(r.packs>=SUPPLY[r.plant_id]["min_month"]*12-1 for r in pu.itertuples()))
        check("Constraints",f"{plan}: all volume inside service window",summ.service_within_window[plan]>0.99999)
        r=summ.loc[plan]
        check("Cost",f"{plan}: components add to total landed cost",abs(r.production_pkr+r.primary_freight_pkr+r.secondary_freight_pkr+r.handling_pkr+r.dc_fixed_pkr+r.holding_pkr-r.total_landed_pkr)<1)
        check("Cost",f"{plan}: flow-level freight = summary freight",abs(fl.freight_pkr.sum()-r.primary_freight_pkr-r.secondary_freight_pkr)<1)
    c=summ.network_cost_pkr
    check("Optimiser","LP cost <= as-is cost on the same footprint",c["LP: re-allocate (same 4 DCs)"]<=c["As-is"]+1)
    check("Optimiser","MILP optimum <= every other plan",c["MILP optimum"]<=c.min()+1)
    meta=json.load(open(OUT/"meta.json"))
    check("Optimiser","MILP footprint equals exhaustive search of all DC subsets (exact safety stock)",meta["milp_matches_enumeration"],meta["milp_set"])
    # inventory linkage to Assignment 1
    for dc in EXISTING:
        ss=inventory(net,{k:1 for k in net.K if net.parent[k]==dc},dc,mults(),net.D)["SS"]; a=net.inv.safety_stock_packs[dc]
        check("Assignment-1 link",f"{dc}: network safety stock within 3% of Assignment-1 value",abs(ss/a-1)<0.03,f"M3 {ss:,.0f} vs A1 {a:,.0f} packs")
    hand_instance()
    # reproducibility: regenerate into a temp folder and compare hashes
    md=lambda p:hashlib.md5(Path(p).read_bytes()).hexdigest()
    tmp=Path(tempfile.mkdtemp()); old=s01_generate.DATA; s01_generate.DATA=tmp
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()): s01_generate.main()
    s01_generate.DATA=old
    for fn in ["shipments.csv","demand_monthly.csv","lanes_and_distances.csv","freight_rates.csv"]:
        check("Reproducibility",f"{fn}: same seed gives identical file",md(tmp/fn)==md(DATA/fn),md(DATA/fn))
    shutil.rmtree(tmp)
    r=pd.DataFrame(res); r.to_csv(OUT/"validation_report.csv",index=False)
    print(r.result.value_counts().to_dict()); print(r[r.result=="FAIL"].to_string()); print(pd.read_csv(OUT/"freight_bridge_primary.csv").to_string()); print(pd.read_csv(OUT/"min_charge_memo.csv").to_string()); print(f.groupby("echelon")[["shipments","freight_pkr"]].sum())
    t=s[s.status=="Delivered"]; print("on_time",t.on_time.mean(),"infull",t.in_full.mean(),"otif",t.otif.mean(),"fleet",(f.shipped_packs[f.echelon=="primary"].sum()/f.vehicle_capacity_packs.sum()))
if __name__=="__main__": main()
