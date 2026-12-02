"""Generates all linked CSVs (baseline = 'as-is' synthetic history), improved-policy backtest, scenarios, sensitivity. Seed 42."""
import pandas as pd, numpy as np, json, os, collections
import engine as e, policy as p
from params import *
O="../data/"; os.makedirs(O,exist_ok=True)
rnd=lambda a:np.round(a,3)
E_=e.make_env(); B=e.baseline_policy(); R,orders,excs=e.simulate(E_,B)
st=p.stats_from(R,orders,E_); I,info=p.improved_policy(st,B)
R2,orders2,excs2=e.simulate(E_,I)
dates=pd.to_datetime(e.DATES)
NODES=e.NODES; N=e.N; NF=e.NF
def nodeinfo(n): return NODES[n]["sku"],NODES[n]["loc"]
# stockout spells -> exceptions
def stock_exc(R_,ex_):
    out=list(ex_)
    for n in range(N):
        so=R_["so"][n]; d=0
        while d<DAYS:
            if so[d]==1:
                s=d
                while d<DAYS and so[d]==1: d+=1
                out.append((s,n,"stockout",float(R_["lost"][n,s:d].sum()) if n<NF else float(R_["blocked"][s:d].sum()),f"Stockout spell {d-s} day(s)"))
            else: d+=1
    return out
# root cause attribution for FG stockout days
names={m[0]:m[1].split(" (")[0] for m in MATS}
def root_cause(R_,E__):
    rows=[]
    for n in range(NF):
        for d in np.where(R_["so"][n]==1)[0]:
            w=R_["cause"][max(0,d-14):d+1]; w=[c for c in w if c]
            if w: cat="Material shortage: "+names[collections.Counter(w).most_common(1)[0][0]]
            elif (E__["cap"][max(0,d-7):d+1]==0)[:-0 or None].sum()>1+ (DOW[max(0,d-7):d+1]==6).sum(): cat="Line downtime / capacity"
            elif E__["promo"][n,max(0,d-14):d+1].max()>1.0: cat="Promotion demand spike"
            else: cat="Policy: ROP below lead-time demand"
            rows.append((d,n,cat))
    return pd.DataFrame(rows,columns=["d","node","root_cause"])
DOW=e.DOW
def tbl_demand(R_,E__):
    rows=[]
    for n in range(N):
        sku,loc=nodeinfo(n); fg=n<NF
        df=pd.DataFrame(dict(date=dates,sku=sku,location=loc,bom_version=BOM_VERSION,uom=NODES[n]["uom"],
          gross_demand=rnd(R_["gross"][n]),fulfilled_demand=rnd(R_["ful"][n] if fg else R_["iss"][n]),lost_sales=rnd(R_["lost"][n]),
          returns=rnd(R_["ret"][n]),promotion_uplift=(E__["promo"][n] if fg else 1.0),seasonality_index=rnd(E__["seas"]),stockout_flag=R_["so"][n].astype(int),
          unfilled_requirement=rnd(R_["bo"][n] if not fg else 0*R_["bo"][n])))
        rows.append(df)
    return pd.concat(rows,ignore_index=True)
def tbl_inv(R_):
    rows=[]
    for n in range(N):
        sku,loc=nodeinfo(n)
        rows.append(pd.DataFrame(dict(date=dates,sku=sku,location=loc,opening_stock=rnd(R_["open"][n]),receipts=rnd(R_["rcpt"][n]),issues=rnd(R_["iss"][n]),
          adjustments=rnd(R_["adj"][n]),closing_stock=rnd(R_["close"][n]),inventory_position=rnd(R_["ip"][n]),allocated_stock=rnd(R_["alloc"][n]),
          on_order=rnd(R_["onord"][n]),backorders=rnd(R_["bo"][n]),aged_gt_90d=rnd(R_["aged"][n]),closing_value_PKR=rnd(R_["close"][n]*NODES[n]["cost"]))))
    return pd.concat(rows,ignore_index=True)
dem=tbl_demand(R,E_); inv=tbl_inv(R)
dem.to_csv(O+"demand_daily.csv",index=False); inv.to_csv(O+"inventory_daily.csv",index=False)
dem2=tbl_demand(R2,E_); inv2=tbl_inv(R2)
inv2.assign(policy="Improved").to_csv(O+"backtest_improved_inventory_daily.csv",index=False)
# orders
def tbl_orders(orders_,name):
    rows=[]
    for o in orders_:
        n=o["node"]; sku,loc=nodeinfo(n); fg=n<NF; recv=o["recv"]; last=o["last"]; fd=o["first"]
        po=o["approval_date"]; lt=(last-(o["pr_date"] if fg else po)) if last is not None else None
        rows.append(dict(order_id=o["order_id"],order_type=o["order_type"],sku=sku,location=loc,bom_version=BOM_VERSION,supplier_id=o["supplier"],
          pr_date=dates[o["pr_date"]].date(),approval_date=(dates[0]+pd.Timedelta(days=int(o["approval_date"]))).date(),
          ordered_qty=o["qty"],uom=NODES[n]["uom"],expected_date=(dates[0]+pd.Timedelta(days=int(o["expected"]))).date(),
          first_receipt_date=(dates[0]+pd.Timedelta(days=int(fd[0]))).date() if fd else None,first_receipt_qty=fd[1] if fd else None,
          actual_receipt_date=(dates[0]+pd.Timedelta(days=int(last))).date() if last is not None else None,received_qty=rnd(recv),
          lead_time_days_actual=lt,promised_lead_time_days=o["promised_lt"],partial_delivery=int(o["partial"] or (fd is not None and fd[1]<o["qty"]-1e-6 and last is not None)),
          status="Received" if last is not None else ("Partially received" if recv>0 else "Open"),unit_cost_PKR=NODES[n]["cost"],order_cost_PKR=o["S"],expedite_premium=o["price_prem"],policy=name))
    return pd.DataFrame(rows)
ro=tbl_orders(orders,"Baseline"); ro.drop(columns=["policy"]).to_csv(O+"replenishment_orders.csv",index=False)
tbl_orders(orders2,"Improved").to_csv(O+"backtest_improved_orders.csv",index=False)
# costs and policy
cp=[]
for n in range(N):
    nd=NODES[n]; sku,loc=nodeinfo(n)
    cp.append(dict(sku=sku,location=loc,node=n,description=nd["name"],uom=nd["uom"],unit_value_PKR=nd["cost"],order_cost_PKR=nd["S"],annual_holding_rate=H_RATE,
      holding_cost_per_unit_year_PKR=round(H_RATE*nd["cost"],2),storage_cost_per_unit_year_PKR=round(0.02*nd["cost"],2),
      shortage_cost_per_unit_PKR=MARGIN if n<NF else BLOCK_COST*(1/e.NETPP[n-NF] if n-NF<e.NM-1 else 1/0.0 if False else 0),MOQ=nd["MOQ"],lot_size=nd["lot"],
      current_ROP=B["s0"][n],current_order_qty=B["Q0"][n],current_review_policy="Continuous (s,Q), checked daily",criticality=nd["crit"],shelf_life_days=nd["shelf"],
      recommended_ROP=I["s1"][n],recommended_Q=I["Q1"][n],service_target=info[n]["z_target"],provenance="ASSUMED (current policy = planner rule of thumb); recommended = DERIVED"))
cp=pd.DataFrame(cp); cp.loc[cp.sku=="M11","shortage_cost_per_unit_PKR"]=BLOCK_COST*12000
cp.to_csv(O+"costs_and_policy.csv",index=False)
# suppliers
sl=[]
for j,m in enumerate(MATS):
    oo=ro[(ro.sku==m[0])&(ro.order_type=="PO")&(ro.status=="Received")]
    lt=(pd.to_datetime(oo.actual_receipt_date)-pd.to_datetime(oo.approval_date)).dt.days
    ot=(pd.to_datetime(oo.actual_receipt_date)<=pd.to_datetime(oo.expected_date)).mean()
    sl.append(dict(supplier_id=m[7],supplier_name=SUPPLIERS[m[7]],material=m[0],origin=m[8],promised_lead_time_days=m[9],historical_lead_time_mean_days=round(lt.mean(),1),
      historical_lead_time_sd_days=round(lt.std(ddof=1),1),min_days=lt.min(),max_days=lt.max(),on_time_in_full_rate=round(ot*(1-oo.partial_delivery.mean()),3),on_time_rate=round(ot,3),
      partial_delivery_rate=round(oo.partial_delivery.mean(),3),n_pos=len(oo),lead_time_cv=round(lt.std(ddof=1)/lt.mean(),3),provenance="SYNTHETIC (seed 42)"))
pd.DataFrame(sl).to_csv(O+"suppliers_and_lead_times.csv",index=False)
# exceptions
ex=stock_exc(R,excs)
exdf=pd.DataFrame([dict(date=dates[d].date(),sku=nodeinfo(n)[0],location=nodeinfo(n)[1],exception_type=t,quantity=round(q,2),value_PKR=round(abs(q)*NODES[n]["cost"],0) if t!="stockout" or n>=NF else round(q*MARGIN,0),note=note) for d,n,t,q,note in ex]).sort_values(["date","sku"])
exdf.to_csv(O+"exceptions.csv",index=False)
rc=root_cause(R,E_); rc["date"]=[dates[d].date() for d in rc.d]; rc["location"]=[NODES[n]["loc"] for n in rc.node]; rc.to_csv(O+"stockout_root_cause.csv",index=False)
rc2=root_cause(R2,E_)
# sites
pd.DataFrame([["PLANT-RM","Korangi, Karachi (REAL plant site; layout ASSUMED)","Plant raw-material warehouse","Sindh","RM-BIN-01","Controlled 15-25C",120000,"kg-equivalent"],
 ["PLANT-PM","Korangi, Karachi","Plant packaging warehouse","Sindh","PM-BIN-01","Ambient dry",400000,"packaging units (bottles)"],
 ["PLANT-MRO","Korangi, Karachi","Plant MRO store","Sindh","MRO-BIN-01","Ambient",20,"sets"]]+
 [[d[0],d[1],"Distribution centre (finished goods)",d[2],f"{d[0]}-BIN-01","Ambient <30C",60000,"packs"] for d in DCS],
 columns=["location_id","site","type","region","bin","storage_type","capacity","capacity_uom"]).to_csv(O+"sites_and_locations.csv",index=False)
bl=pd.read_csv("../00_BOM/bom_lines.csv"); mm=pd.read_csv("../00_BOM/material_master.csv")
pb=mm[["component_id","component_name","material_class","uom","net_requirement_per_pack","criticality","supplier_id","storage_location"]].copy()
pb.insert(0,"product_family","Surbex-Z 30s (SBZ30)"); pb["fg_sku"]=FG; pb["pack_conversion"]="1 pack = 30 tablets"; pb["bom_version"]=BOM_VERSION
pb.rename(columns={"net_requirement_per_pack":"usage_rate_per_pack"}).to_csv(O+"product_and_bom.csv",index=False)
# ---------- analytics per node (training stats for policy; full-baseline stats for KPIs)
lo,hi=TRAIN_END,DAYS; cost=np.array([nd["cost"] for nd in NODES])
pa=[]
for n in range(N):
    nd=NODES[n]; sku,loc=nodeinfo(n); a=st[n]; i=info[n]; wk=R["gross"][n,:].reshape(-1)[:1092].reshape(156,7).sum(1)
    cv=wk.std(ddof=1)/wk.mean() if wk.mean()>0 else 9
    ful=R["ful"][n,lo:hi].sum(); gr=R["gross"][n,lo:hi].sum()
    avg_inv=R["close"][n,lo:hi].mean(); cons=(R["ful"][n,lo:hi] if n<NF else R["iss"][n,lo:hi]).sum()/((hi-lo)/365)
    pa.append(dict(sku=sku,location=loc,node=n,description=nd["name"],kind=nd["kind"],uom=nd["uom"],unit_cost=nd["cost"],
      avg_daily_demand=a["dbar"],sd_daily_demand=a["sd"],lead_time_mean_days=a["L"],lead_time_sd_days=a["sL"],n_lead_time_obs=a["n_lt"],service_target=i["z_target"],Z=i["z"],
      sigma_DLT=i["sigma_DLT"],demand_during_LT=a["dbar"]*a["L"],safety_stock=i["SS"],ROP_calc=i["ROP"],ROP_current=B["s0"][n],ROP_recommended=I["s1"][n],
      annual_demand=i["D"],order_cost=i["S"],holding_cost_unit_year=i["H"],EOQ=i["EOQ"],Q_current=B["Q0"][n],Q_recommended=I["Q1"][n],method=i["method"],
      ROP_gap=I["s1"][n]-B["s0"][n],annual_value_PKR=cons*nd["cost"],weekly_CV=cv,fill_rate_test=ful/gr if n<NF else np.nan,
      stockout_days_test=int(R["so"][n,lo:hi].sum()),avg_inventory_value=avg_inv*nd["cost"],turns=cons*nd["cost"]/max(avg_inv*nd["cost"],1),days_of_supply=avg_inv/max(cons/365,1e-9),
      aged_gt90_share=R["aged"][n,lo:hi].mean()/max(R["close"][n,lo:hi].mean(),1e-9)))
pa=pd.DataFrame(pa).sort_values("annual_value_PKR",ascending=False)
cum=pa.annual_value_PKR.cumsum()/pa.annual_value_PKR.sum(); pa["ABC"]=np.where(cum.shift(fill_value=0)<0.8,"A",np.where(cum.shift(fill_value=0)<0.95,"B","C"))
pa["XYZ"]=np.where(pa.weekly_CV<0.5,"X",np.where(pa.weekly_CV<1.0,"Y","Z"))
pa["action"]=np.where(pa.ROP_recommended>pa.ROP_current*1.05,"RAISE ROP",np.where(pa.ROP_recommended<pa.ROP_current*0.95,"LOWER ROP","KEEP"))
pa=pa.sort_values("node"); pa.round(4).to_csv(O+"policy_analysis.csv",index=False)
# ---------- fact tables (weekly, both policies)
def weekly(R_,pol):
    rows=[]; W=156
    for n in range(N):
        sku,loc=nodeinfo(n); fg=n<NF
        sl=lambda a:a[:W*7].reshape(W,7)
        g=sl(R_["gross"][n]).sum(1); f=sl(R_["ful"][n] if fg else R_["iss"][n]).sum(1); ls=sl(R_["lost"][n]).sum(1); so=sl(R_["so"][n]).sum(1)
        val=sl(R_["close"][n]*cost[n]).mean(1); cl=sl(R_["close"][n])[:,-1]; rc_=sl(R_["rcpt"][n]).sum(1); ag=sl(R_["aged"][n])[:,-1]; ip=sl(R_["ip"][n])[:,-1]
        for w in range(W): rows.append((pol,w,n,sku,loc,g[w],f[w],ls[w],so[w],val[w],cl[w],rc_[w],ag[w],ip[w]))
    return pd.DataFrame(rows,columns=["policy","week","node","sku","location","gross_demand","fulfilled","lost_sales","stockout_days","avg_inventory_value_PKR","closing_qty","receipts","aged_gt90_qty","inventory_position"])
fw=pd.concat([weekly(R,"Baseline"),weekly(R2,"Improved")]); fw["week_start"]=[dates[0].date()+pd.Timedelta(days=7*w) for w in fw.week]
fw.round(2).to_csv(O+"fact_weekly_both_policies.csv",index=False)
fd=dem.merge(inv.drop(columns=["closing_value_PKR"]),on=["date","sku","location"],how="left",validate="1:1").merge(cp[["sku","location","current_ROP","recommended_ROP","unit_value_PKR"]],on=["sku","location"],how="left",validate="m:1")
fd["closing_value_PKR"]=fd.closing_stock*fd.unit_value_PKR; fd["below_current_ROP"]=(fd.inventory_position<=fd.current_ROP).astype(int)
fd.to_csv(O+"fact_daily_dashboard.csv",index=False)
# plant-level daily
pd.DataFrame(dict(date=dates,production_packs_baseline=R["prod"],blocked_packs_baseline=R["blocked"],block_cause_baseline=R["cause"],production_packs_improved=R2["prod"],blocked_packs_improved=R2["blocked"],block_cause_improved=R2["cause"])).to_csv(O+"plant_production_daily.csv",index=False)
# ---------- scenarios
def evalrun(E__,pol,h_mult=1.0):
    R_,o_,x_=e.simulate(E__,pol); k=e.cost_table(R_,o_,x_,E__,lo,hi)
    k["holding"]*=h_mult; k["total_cost"]=k["holding"]+k["ordering"]+k["emerg_prem"]+k["shortage"]+k["writeoff"]
    k["turns"]=(k["fill_rate"]*0+ (R_["ful"][:NF,lo:hi].sum()*FG_COST/((hi-lo)/365)))/k["avg_inv_value"]; k["dio"]=365/k["turns"]
    k["rm_value"]=k["avg_inv_value"]-k["avg_fg_value"]; k["cycle_service_fg"]=1-R_["so"][:NF,lo:hi].sum()/(NF*(hi-lo)); return k
SC=[("Base case",{},dict()),("Lead time +30%",dict(lt_mult=1.3),dict(lt_mult=1.3)),("Demand volatility +25%",dict(vol_mult=1.25),dict(vol_mult=1.25)),
    ("Service target 90%",{},dict(sl=0.90)),("Service target 95%",{},dict(sl=0.95)),("Service target 98%",{},dict(sl=0.98)),("Holding cost +20%",{},dict(h_mult=1.2)),
    ("Supplier disruption (S01+S02, +30d, Jan-Mar 2026)",dict(extra=True),dict())]
res=[]
for nm,env_kw,pol_kw in SC:
    Ex=e.make_env(env_kw); hm=pol_kw.get("h_mult",1.0)
    kb=evalrun(Ex,B,hm); Ip,_=p.improved_policy(st,B,**pol_kw); ki=evalrun(Ex,Ip,hm)
    for lab,k in(("Baseline",kb),("Improved",ki)): res.append(dict(scenario=nm,policy=lab,**{a:float(b) for a,b in k.items()}))
sc=pd.DataFrame(res); sc.round(4).to_csv(O+"scenario_results.csv",index=False)
# sensitivity grids (improved, test window)
sens=[]
for slv in(0.90,0.95,0.98,0.99):
    for ltm in(1.0,1.15,1.3,1.5):
        Ex=e.make_env(dict(lt_mult=ltm)); Ip,_=p.improved_policy(st,B,sl=slv,lt_mult=ltm); k=evalrun(Ex,Ip); sens.append(dict(grid="service_x_leadtime",service=slv,lt_mult=ltm,**{a:float(b) for a,b in k.items()}))
for vm in(1.0,1.25,1.5):
    for hm in(1.0,1.2,1.5):
        Ex=e.make_env(dict(vol_mult=vm)); Ip,_=p.improved_policy(st,B,vol_mult=vm,h_mult=hm); k=evalrun(Ex,Ip,hm); kb=evalrun(Ex,B,hm); sens.append(dict(grid="volatility_x_holding",service=0,lt_mult=1.0,vol_mult=vm,h_mult=hm,**{a:float(b) for a,b in k.items()},baseline_total_cost=kb["total_cost"]))
pd.DataFrame(sens).round(4).to_csv(O+"sensitivity_grid.csv",index=False)
# breakeven: shortage-cost multiplier and holding-rate multiplier at which improved = baseline
b=sc[(sc.scenario=="Base case")&(sc.policy=="Baseline")].iloc[0]; im=sc[(sc.scenario=="Base case")&(sc.policy=="Improved")].iloc[0]
fb=(im.holding+im.ordering+im.emerg_prem+im.writeoff-b.holding-b.ordering-b.emerg_prem-b.writeoff)/(b.shortage-im.shortage)
hb=(b.shortage+b.ordering+b.emerg_prem+b.writeoff-im.shortage-im.ordering-im.emerg_prem-im.writeoff)/(im.holding-b.holding)
pd.DataFrame([dict(driver="Shortage cost multiplier (x base margin/penalty)",breakeven=fb,base=1.0,reading="Improved policy is cheaper while the true shortage cost stays above this multiple of the assumed value"),
 dict(driver="Holding-cost multiplier (x 22% annual rate)",breakeven=hb,base=1.0,reading="Improved policy is cheaper while the holding rate stays below this multiple of 22%")]).to_csv(O+"breakeven.csv",index=False)
# exceptions of improved, root causes
rc.assign(policy="Baseline").pipe(lambda a:pd.concat([a,rc2.assign(policy="Improved")])).drop(columns=["date","location"],errors="ignore").to_csv(O+"stockout_root_cause_both.csv",index=False)
json.dump(dict(stats=st),open("/tmp/st.json","w"),default=float)
print(sc[["scenario","policy","fill_rate","total_cost","avg_inv_value","turns","shortage","holding"]].round(3).to_string()); print(pd.read_csv(O+"breakeven.csv"))
print(dem.shape,inv.shape,ro.shape,len(exdf),exdf.exception_type.value_counts().to_dict())
