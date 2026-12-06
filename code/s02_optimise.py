import sys
"""Steps 3-8: as-is baseline, transportation LP, location-allocation MILP, scenarios, sensitivity, reversal tests."""
import json, itertools, numpy as np, pandas as pd, pulp
from model import *

PLANS=["As-is","LP: re-allocate (same 4 DCs)","Recommended: Stage 1","MILP optimum"]
NEW_DC_SETUP=1_500_000; EXIT_COST=600_000          # ASSUMED one-off costs

def rnd(df,n=4): return df.round(n)

def main():
    OUT.mkdir(exist_ok=True); net=Net(); m0=mults()
    # ---- plans
    milp=solve(net); assert milp["status"]=="Optimal"
    exact=best_design(net)
    opt_set=list(exact[2])
    enum_soft=enumerate_footprints(net,soft=True)
    enum_hard=enumerate_footprints(net,soft=False)
    # Stage-1 (low-regret) rule: close exactly one existing DC with NO warehouse listed in AR 2025 (Peshawar); keep real sites
    stage_set=["DC-KHI","DC-LHE","DC-ISB"]
    lp=solve(net,open_set=EXISTING,single=False,lp_only=True,return_prob=True)
    sols={PLANS[0]:as_is(net),PLANS[1]:lp,PLANS[2]:solve(net,open_set=stage_set),PLANS[3]:exact[1]}
    summ=[];flows=[];dcs=[]
    for name,s in sols.items():
        a,f,d=evaluate(net,s,name=name); summ.append(a); flows+=f; dcs+=d
    summ=pd.DataFrame(summ)
    base_cost=summ.network_cost_pkr[0]
    summ["annual_saving_vs_asis_pkr"]=base_cost-summ.network_cost_pkr
    summ["saving_pct_network_cost"]=summ.annual_saving_vs_asis_pkr/base_cost
    one=[]
    for r in summ.itertuples():
        s=set(r.open_dcs.split(" | ")); one.append(len(s-set(EXISTING))*NEW_DC_SETUP+len(set(EXISTING)-s)*EXIT_COST)
    summ["one_off_cost_pkr"]=one
    summ["payback_years"]=[o/s if s>1 else np.nan for o,s in zip(one,summ.annual_saving_vs_asis_pkr)]
    rnd(summ).to_csv(OUT/"plan_summary.csv",index=False)
    rnd(pd.DataFrame(flows)).to_csv(OUT/"plan_flows.csv",index=False)
    rnd(pd.DataFrame(dcs)).to_csv(OUT/"dc_utilisation.csv",index=False)
    pu=[]
    for name,s in sols.items():
        for p in net.P:
            q=sum(v for (pp,_),v in s["x"].items() if pp==p)
            pu.append(dict(plan=name,plant_id=p,packs=round(q),annual_capacity=net.supply.production_capacity_packs_month[p]*12,
                avg_utilisation=q/(net.supply.production_capacity_packs_month[p]*12),peak_utilisation=q*net.peak/(net.supply.production_capacity_packs_month[p]*12)))
    rnd(pd.DataFrame(pu)).to_csv(OUT/"plant_utilisation.csv",index=False)
    pr=lp["prob"]
    rnd(pd.DataFrame([dict(constraint=n_,shadow_price_pkr=c.pi,slack=c.slack) for n_,c in pr.constraints.items()]),6).to_csv(OUT/"lp_duals.csv",index=False)
    enum_soft["feasible_within_windows"]=enum_soft.open_dcs.isin(enum_hard[enum_hard.status=="Optimal"].open_dcs)
    rnd(enum_soft.sort_values("economic_cost_pkr")).to_csv(OUT/"footprint_enumeration.csv",index=False)
    d=pd.read_csv(DATA/"dc_costs.csv")
    d["optimised_decision"]=["open" if x in opt_set else "not stocked" for x in d.dc_id]
    d["recommended_stage1_decision"]=["open" if x in stage_set else "not stocked" for x in d.dc_id]
    d.to_csv(DATA/"dc_costs.csv",index=False)

    # ---- monthly profile of each plan (design fixed, flows re-solved with that month's demand)
    mon=[]
    for month,row in net.monthly.iterrows():
        D={k:float(row[k]) for k in net.K}
        for name,s in sols.items():
            if name==PLANS[0]: sm=as_is(net,period="month",demand=D)
            else: sm=solve(net,open_set=s["open"],period="month",demand=D,single=False)
            a,_,dd=evaluate(net,sm,name=name)
            mon.append(dict(month=month,plan=name,**{k:a[k] for k in ["demand_packs","served_packs","network_cost_pkr","primary_freight_pkr","secondary_freight_pkr","handling_pkr","dc_fixed_pkr","holding_pkr","service_within_window"]},
                **{f"util_{x['dc_id']}":x["avg_utilisation"] for x in dd}))
    rnd(pd.DataFrame(mon)).to_csv(OUT/"plan_monthly.csv",index=False)

    # ---- scenarios
    designs={"As-is rules":None,"Recommended: Stage 1":stage_set,"MILP optimum (base)":opt_set}
    rows=[]; dcloss=[]
    def rec(sid,sname,design,response,ev,extra_cost=0,openl=None):
        rows.append(dict(scenario_id=sid,scenario=sname,design=design,response=response,network_cost_pkr=ev["network_cost_pkr"]+extra_cost,
            total_landed_pkr=ev["total_landed_pkr"]+extra_cost,lost_margin_pkr=ev["lost_margin_pkr"],
            economic_cost_pkr=ev["economic_cost_pkr"]+extra_cost,fill_rate=ev["fill_rate"],service_within_window=ev["service_within_window"],
            expected_on_time=ev["expected_on_time"],unmet_packs=ev["unmet_packs"],network_cost_per_pack=(ev["network_cost_pkr"]+extra_cost)/max(ev["served_packs"],1),open_dcs=openl or ev["open_dcs"]))
    def run(design,m):
        if design is None: return evaluate(net,as_is(net,m),m)[0]
        s=solve(net,open_set=design,m=m)
        split=False
        if s["status"]!="Optimal": s=solve(net,open_set=design,m=m,allow_unmet=True,soft_service=True); split=True
        e=evaluate(net,s,m)[0]; e["split"]=split
        return e
    sc=pd.read_csv(DATA/"scenarios.csv")
    for r in sc.itertuples():
        if r.scenario_id in("S0","S1","S2","S5"):
            m=mults(fuel=r.fuel_price_multiplier,demand=r.demand_multiplier,discount=bool(r.volume_discount))
            for nm,ds in designs.items():
                e=run(ds,m); rec(r.scenario_id,r.scenario_name,nm,"Rules" if ds is None else ("Capacity breach: zone split-sourced" if e["split"] else "Flows re-optimised"),e)
            bd=best_design(net,m)
            if bd is None: bd=best_design(net,m,allow_unmet=True,soft_service=True)
            rec(r.scenario_id,r.scenario_name,"Full redesign for scenario","Footprint and flows re-optimised",bd[0])
    # S3 plant outage: 11 normal months + the peak month without Korangi
    peakD={k:float(net.monthly.loc[net.peak_month,k]) for k in net.K}
    for nm,ds in designs.items():
        annual=run(ds,m0)
        s_norm=as_is(net,period="month",demand=peakD) if ds is None else solve(net,open_set=ds,period="month",demand=peakD,single=False)
        norm=evaluate(net,s_norm)[0]
        ss={x["dc_id"]:x["safety_stock_packs"] for x in evaluate(net,s_norm)[2] if x["is_open"]}
        for resp,lan_cap,prebuild,prem in (("No response",SUPPLY["PLT-LAN"]["cap_month"],0,0),("Response: Landhi 2nd shift + pre-built stock",2*SUPPLY["PLT-LAN"]["cap_month"],12000,8.0)):
            caps={"PLT-KOR":0,"PLT-LAN":lan_cap}; tot=sum(ss.values()); buf={j:v+prebuild*v/tot for j,v in ss.items()}
            if ds is None: s=as_is(net,plant_cap=caps,period="month",demand=peakD,buffer=buf)
            else: s=solve(net,open_set=ds,plant_cap=caps,period="month",demand=peakD,allow_unmet=True,soft_service=True,buffer=buf,min_commit=False,var_add={"PLT-LAN":prem})
            ev=evaluate(net,s)[0]
            made=sum(v for (p,_),v in s["x"].items() if p=="PLT-LAN")
            extra=made*prem+prebuild*FG_COST*H_RATE*2/12
            comb=dict(annual)
            for k in ["network_cost_pkr","total_landed_pkr","lost_margin_pkr","economic_cost_pkr","unmet_packs","served_packs"]: comb[k]=annual[k]-norm[k]+ev[k]
            comb["fill_rate"]=1-comb["unmet_packs"]/annual["demand_packs"]
            rec("S3",sc.scenario_name[3],nm,resp,comb,extra)
            rows[-1]["outage_month_fill_rate"]=ev["fill_rate"]
    # S4 one DC unavailable: every single-DC loss, headline = worst case for each design
    for nm,ds in designs.items():
        opened=ds or EXISTING
        for lost in opened:
            rem=[j for j in opened if j!=lost]
            # without response: as-is rules for today's network, flows re-optimised for a new design
            ev=evaluate(net,as_is(net,unavailable=lost))[0] if ds is None else evaluate(net,solve(net,open_set=rem,allow_unmet=True,soft_service=True))[0]
            # response, identical for every design: re-optimise and activate the best single unused site as standby
            cands=[(evaluate(net,solve(net,open_set=rem+[a],allow_unmet=True,soft_service=True))[0],a) for a in net.J if a not in opened]
            imp,add=min(cands,key=lambda t:t[0]["economic_cost_pkr"]+(1-t[0]["service_within_window"])*1e6)
            for resp,e in (("Design only" if ds is not None else "Rules (revert to Karachi)",ev),("Response: re-optimise"+(f" + standby {add}" if add else ""),imp)):
                dcloss.append(dict(design=nm,lost_dc=lost,response=resp,economic_cost_pkr=e["economic_cost_pkr"],network_cost_pkr=e["network_cost_pkr"],
                    fill_rate=e["fill_rate"],service_within_window=e["service_within_window"],unmet_packs=e["unmet_packs"]))
        sub=[x for x in dcloss if x["design"]==nm]
        after=[x for x in sub if x["response"].startswith("Response")]      # worst loss = highest cost AFTER the response
        worst=max(after,key=lambda x:(x["economic_cost_pkr"],-x["service_within_window"]))["lost_dc"]
        for x in [x for x in sub if x["lost_dc"]==worst]:
            responded=x["response"].startswith("Response")
            if ds is None and not responded: e=evaluate(net,as_is(net,unavailable=worst))[0]
            else:
                extra_dc=[x["response"].split("standby ")[1]] if "+ standby " in x["response"] else []
                e=evaluate(net,solve(net,open_set=[j for j in (ds or EXISTING) if j!=worst]+extra_dc,allow_unmet=True,soft_service=True))[0]
            rec("S4",f"One DC unavailable (worst case, full year)",nm,f"{worst.replace('DC-','')} lost; "+x["response"],e)
    rnd(pd.DataFrame(rows)).to_csv(OUT/"scenario_results.csv",index=False)
    rnd(pd.DataFrame(dcloss)).to_csv(OUT/"dc_loss_matrix.csv",index=False)

    # ---- sensitivity (savings versus as-is under the same assumption value)
    params=[("DC fixed cost (all sites)","fixed",0.7,1.3,None),("Lahore DC fixed cost","DC-LHE",0.7,1.3,None),("Multan DC fixed cost","DC-MUL",0.7,1.3,None),
        ("Peshawar DC fixed cost","DC-PEW",0.7,1.3,None),("Freight rate","freight",0.7,1.4,None),("Demand volume","demand",0.6,1.2,None),
        ("Handling cost","handling",0.7,1.3,None),("Holding rate 16%-28%","hold",16/22,28/22,None),("Road circuity 1.10-1.40","circ",1.1/1.2,1.4/1.2,None),
        ("Demand variability","var_mult",0.7,1.3,None),("Fuel price","fuel",0.85,1.15,None)]
    def mk(key,v): return mults(dc_fixed={key:v}) if key.startswith("DC-") else mults(**{key:v})
    sens=[]
    for label,key,lo,hi,_ in params:
        for design,ds in (("Recommended: Stage 1",stage_set),("MILP optimum (base)",opt_set)):
            vals={t:run(None,mk(key,v))["economic_cost_pkr"]-run(ds,mk(key,v))["economic_cost_pkr"] for t,v in (("low",lo),("high",hi))}
            base=run(None,m0)["economic_cost_pkr"]-run(ds,m0)["economic_cost_pkr"]
            sens.append(dict(parameter=label,design=design,low_multiplier=lo,high_multiplier=hi,saving_low_pkr=vals["low"],saving_base_pkr=base,saving_high_pkr=vals["high"],swing_pkr=abs(vals["high"]-vals["low"])))
    sens=pd.DataFrame(sens); sens["rank"]=sens.groupby("design").swing_pkr.rank(ascending=False,method="first").astype(int)
    rnd(sens.sort_values(["design","rank"])).to_csv(OUT/"sensitivity.csv",index=False)
    # ---- reversal: first multiplier (moving away from 1.0) at which the optimal footprint changes
    rev=[]; label_of=lambda s:" | ".join(s)
    scans=[(l,k,[.9,.8,.7,.6,.5,.4,.25],[1.1,1.2,1.3,1.5,1.75,2,3]) for l,k,*_ in params if k not in("demand",)]
    scans.append(("Demand volume (capacity fixed)","demand",[.9,.8,.7,.6,.5,.4,.25],[1.1,1.2]))
    scans.append(("Business scale (demand and capacity together)","scale",[.75,.5,.25],[1.5,2,3,4,5,7,10]))
    reuse="--reuse-reversal" in sys.argv      # quick re-run: keep the previous reversal scan (the slowest step)
    for label,key,down,up in ([] if reuse else scans):
        print('reversal',label,flush=True)
        for direction,seq in (("decrease",down),("increase",up)):
            found=None
            for v in seq:
                r=best_design(net,mk(key,v))
                if r is None: found=(v,"infeasible"); break
                if list(r[2])!=opt_set: found=(v,label_of(r[2])); break
            rev.append(dict(parameter=label,direction=direction,first_multiplier_that_changes_footprint=found[0] if found else None,
                new_footprint=found[1] if found else "no change in tested range",tested_to=seq[-1]))
    if not reuse: pd.DataFrame(rev).to_csv(OUT/"reversal_tests.csv",index=False)
    # break-even of the Stage-2 move (Lahore -> Multan)
    be=[]
    for v in np.round(np.arange(0.5,1.51,0.05),2):
        mm=mults(dc_fixed={"DC-MUL":float(v)})
        be.append(dict(multan_fixed_multiplier=v,multan_fixed_pkr_month=DC_COST["DC-MUL"][0]*v,saving_stage1_pkr=run(None,mm)["network_cost_pkr"]-run(stage_set,mm)["network_cost_pkr"],
            saving_milp_set_pkr=run(None,mm)["network_cost_pkr"]-run(opt_set,mm)["network_cost_pkr"]))
    rnd(pd.DataFrame(be)).to_csv(OUT/"breakeven_multan_fixed.csv",index=False)

    # ---- honest infeasibility tests
    inf=[]
    s=solve(net,open_set=EXISTING,single=False,lp_only=True)
    def test(name,**kw):
        r=solve(net,**kw); inf.append(dict(test=name,solver_status=r["status"],open_dcs=" | ".join(r.get("open",[]))))
    test("Base MILP (published windows)")
    old=dict(net.window)
    net.window={k:min(v,2) for k,v in old.items()}; test("All zones within 2 days, all 6 DCs allowed"); test("All zones within 2 days, existing 4 DCs only",open_set=EXISTING)
    net.window={k:1 for k in old}; test("All zones next-day (1 day)")
    net.window=old; test("Demand x2 with current capacities",m=mults(demand=2.0)); test("Only Karachi DC",open_set=["DC-KHI"])
    pd.DataFrame(inf).to_csv(OUT/"infeasibility_tests.csv",index=False)

    meta=dict(opt_set=opt_set,stage_set=stage_set,milp_set=milp["open"],milp_matches_enumeration=sorted(milp["open"])==sorted(opt_set),peak_factor=net.peak,peak_month=net.peak_month,
        new_dc_setup=NEW_DC_SETUP,exit_cost=EXIT_COST,plans=PLANS)
    json.dump(meta,open(OUT/"meta.json","w"),indent=1)
    print(summ.set_index("plan").T.to_string()); print(meta)

if __name__=="__main__": main()
