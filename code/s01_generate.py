"""Step 1: linked synthetic network data (seed 42). Demand reconciles exactly to the Assignment-1 daily demand file."""
import numpy as np, pandas as pd, math
from params import *

def km(a,b):
    la1,lo1,la2,lo2=map(math.radians,(a[0],a[1],b[0],b[1]))
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return max(round(2*6371*math.asin(math.sqrt(h))*CIRCUITY,0),15.0)
def lead_days(d): return PROCESS_DAYS+max(1,math.ceil(d/KM_PER_DAY))

def main():
    rng=np.random.default_rng(SEED)
    pos={r[0]:(r[5],r[6]) for r in PLANTS+IMPORTS+DCS}; pos.update({z[0]:(z[3],z[4]) for z in ZONES})
    # ---------- demand_monthly: Assignment-1 pool demand x zone share, integer split reconciles exactly
    d=pd.read_csv(UP/"demand_daily.csv",parse_dates=["date"]); d=d[d["location"].str.startswith("DC-")]
    d["month"]=d.date.dt.strftime("%Y-%m"); d["promo"]=(d.promotion_uplift>1).astype(int)
    pool=d.groupby(["month","location"],as_index=False).agg(g=("gross_demand","sum"),f=("fulfilled_demand","sum"),promo=("promo","max"))
    ramadan={"2024-03","2025-03","2026-02","2026-03"}; winter={11,12,1,2}
    rows=[]
    for r in pool.itertuples():
        zs=[z for z in ZONES if z[5]==r.location]
        w=np.array([z[6] for z in zs])*rng.lognormal(0,0.06,len(zs)); w/=w.sum()
        def split(total):
            raw=w*total; q=np.floor(raw).astype(int); q[np.argsort(-(raw-q))[:int(total)-q.sum()]]+=1; return q
        g=split(round(r.g)); ratio=r.f/r.g
        for z,gz in zip(zs,g):
            rows.append(dict(month=r.month,sku=SKU,bom_version=BOM_VERSION,zone_id=z[0],uom="pack",unconstrained_demand=int(gz),
                fulfilled_demand=int(round(gz*ratio)),seasonality_index=None,promotion_flag=int(r.promo),ramadan_flag=int(r.month in ramadan),
                winter_flag=int(int(r.month[5:]) in winter),source_pool=r.location,provenance="SYNTHETIC (split of Assignment-1 daily demand, seed 42)"))
    dm=pd.DataFrame(rows)
    # seasonal index per zone and 12-month model year (Dec-Nov), averages exactly 1.0
    dm["model_year"]=[f"FY{int(m[:4])+(m[5:]=='12')}" for m in dm.month]
    per_day=dm.unconstrained_demand/pd.PeriodIndex(dm.month,freq="M").days_in_month
    dm["seasonality_index"]=(per_day/per_day.groupby([dm.zone_id,dm.model_year]).transform("mean")).round(6)
    dm.sort_values(["month","zone_id"]).to_csv(DATA/"demand_monthly.csv",index=False)

    # ---------- nodes
    nodes=[]
    for r in PLANTS+IMPORTS+DCS:
        cap = SUPPLY[r[0]]["cap_month"] if r[2]=="plant" else (DC_COST[r[0]][2] if r[2]=="dc" else None)
        nodes.append(dict(node_id=r[0],name=r[1],node_type=r[2],city=r[3],region=r[4],latitude=r[5],longitude=r[6],capacity_packs_month=cap,status=r[7],provenance=r[8],note=r[9]))
    for z in ZONES:
        nodes.append(dict(node_id=z[0],name=z[1]+" demand zone",node_type="demand_zone",city=z[1],region=z[2],latitude=z[3],longitude=z[4],capacity_packs_month=None,status="active",provenance="ASSUMED zone definition / approximate coordinates",note=f"{z[8]} synthetic distributors"))
    pd.DataFrame(nodes).to_csv(DATA/"nodes.csv",index=False)
    pd.DataFrame([dict(plant_id=p,sku=SKU,bom_version=BOM_VERSION,uom="pack",production_capacity_packs_month=v["cap_month"],dispatch_capacity_packs_month=v["cap_month"],
        variable_cost_pkr_per_pack=v["var_cost"],minimum_commitment_packs_month=v["min_month"],provenance="ASSUMED (Korangi 3,600/day and PKR 130 carried from Assignment 1)") for p,v in SUPPLY.items()]).to_csv(DATA/"supply.csv",index=False)

    # ---------- lanes + freight
    lanes=[]
    def add(o,t,echelon,mode,feasible,restrict):
        dist=km(pos[o],pos[t]); lt=lead_days(dist) if mode=="road" else lead_days(dist)+2
        lanes.append(dict(lane_id=f"L-{o}-{t}"+("-RAIL" if mode=="rail" else ""),origin_id=o,destination_id=t,echelon=echelon,mode=mode,road_km=dist,
            feasible=feasible,lead_time_days=lt,service_restriction=restrict,provenance="DERIVED: haversine x circuity 1.20"))
    for p in PLANTS:
        for c in DCS: add(p[0],c[0],"primary","road",1,"Temperature-controlled vehicle; store below 30C")
    for c in DCS:
        for z in ZONES:
            dist=km(pos[c[0]],pos[z[0]]); ok=lead_days(dist)<=z[7]
            add(c[0],z[0],"secondary","road",1,"Within service window" if ok else f"Exceeds {z[7]}-day service window")
    for t in ["DC-LHE","DC-ISB","DC-MUL"]: add("PLT-KOR",t,"primary","rail",0,"Excluded: no assured temperature-controlled rail service (ASSUMED)")
    lanes=pd.DataFrame(lanes); lanes.to_csv(DATA/"lanes_and_distances.csv",index=False)
    fr=[]
    for l in lanes.itertuples():
        pri=l.echelon=="primary"; tkm=(PRIMARY_TKM if pri else SECONDARY_TKM)*(0.75 if l.mode=="rail" else 1)
        fixed=PRIMARY_TERMINAL if pri else SECONDARY_DROP; per_unit_km=tkm*CHARGE_KG/1000
        fr.append(dict(lane_id=l.lane_id,currency="PKR",pkr_per_unit=fixed,pkr_per_unit_km=round(per_unit_km,6),pkr_per_unit_total=round(fixed+per_unit_km*l.road_km,4),
            pkr_per_tonne_km=tkm,base_fuel_index=1.0,fuel_share_of_rate=FUEL_SHARE,truck_capacity_packs=PRIMARY_TRUCK_PACKS if pri else SECONDARY_VAN_PACKS,
            minimum_charge_pkr=PRIMARY_MIN if pri else SECONDARY_MIN,volume_discount_rate=DISCOUNT_RATE if pri else 0.0,
            discount_threshold_packs_year=DISCOUNT_THRESHOLD if pri else None,provenance="ASSUMED rate card"))
    pd.DataFrame(fr).to_csv(DATA/"freight_rates.csv",index=False)
    rate={r["lane_id"]:r["pkr_per_unit_total"] for r in fr}; L=lanes.set_index("lane_id")

    # ---------- shipments (as-is dispatch rules)
    months=pd.period_range(SHIP_START,END,freq="M")
    fuel=np.clip(0.86+np.linspace(0,0.14,len(months))+np.cumsum(rng.normal(0,0.012,len(months))),0.80,1.08); fuel[-1]=1.0
    fidx={str(m):round(float(f),4) for m,f in zip(months,fuel)}
    pd.DataFrame(dict(month=list(fidx),fuel_index=list(fidx.values()),provenance="SYNTHETIC (random walk, seed 42; last month = 1.00)")).to_csv(DATA/"fuel_index_monthly.csv",index=False)
    end=pd.Timestamp(END); ship=[]; sdm=dm[dm.month>=SHIP_START[:7]]
    z_info={z[0]:z for z in ZONES}; weekly={}
    for r in sdm.itertuples():
        z=z_info[r.zone_id]; dc=z[5]; nd=z[8]; m=pd.Period(r.month,freq="M")
        days=[x for x in pd.date_range(m.start_time,m.end_time.normalize()) if x.dayofweek<6]
        n=max(nd*13,1)                                  # about three order lines per distributor per week
        w=rng.gamma(4,1,n); raw=w/w.sum()*r.fulfilled_demand; q=np.floor(raw).astype(int); q[np.argsort(-(raw-q))[:r.fulfilled_demand-q.sum()]]+=1
        dist_ids=rng.integers(1,nd+1,n); dd=sorted(rng.choice(len(days),n,replace=True))
        short_p=1-r.fulfilled_demand/r.unconstrained_demand
        lane=f"L-{dc}-{r.zone_id}"; km_=L.road_km[lane]; lt=int(L.lead_time_days[lane])
        for qi,di,did in zip(q,dd,dist_ids):
            if qi<=0: continue
            disp=days[di]; prom=disp+pd.Timedelta(days=z[7])
            p_late=min(0.04+km_/2500+(0.05 if disp.month in (7,8) else 0),0.6)
            late=int(rng.random()<p_late)+int(rng.random()<p_late*0.25)
            deliv=disp+pd.Timedelta(days=max(1,lt-1+int(rng.random()<0.35))+late)
            short=int(rng.random()<min(short_p*1.8,0.9))
            ordered=int(qi+(max(1,round(qi*short_p/max(min(short_p*1.8,0.9),1e-9))) if short and short_p>0 else 0))
            damaged=int(rng.binomial(int(qi),0.0008+km_/2_500_000))
            fi=fidx[r.month]; fm=1+FUEL_SHARE*(fi-1)
            base=qi*rate[lane]; fuel_adj=base*(fm-1); top=max(0.0,SECONDARY_MIN-(base+fuel_adj))
            ship.append(dict(echelon="secondary",lane_id=lane,origin_id=dc,destination_id=r.zone_id,distributor_id=f"{r.zone_id}-D{did:02d}",
                dispatch_date=disp,promised_date=prom,delivered_date=deliv,ordered_qty=ordered,shipped_qty=int(qi),damaged_qty=damaged,
                road_km=km_,fuel_index=fi,freight_base=base,freight_fuel_adj=fuel_adj,freight_min_topup=top))
            wk=disp-pd.Timedelta(days=int(disp.dayofweek)); weekly[(wk,dc)]=weekly.get((wk,dc),0)+int(qi)
    # primary replenishment: as-is rule = weekly lot-for-lot from Korangi; excess above one vehicle is a second trip
    for (wk,dc),q in sorted(weekly.items()):
        lane=f"L-PLT-KOR-{dc}"; km_=L.road_km[lane]; disp=max(wk-pd.Timedelta(days=int(L.lead_time_days[lane])+1),pd.Timestamp(SHIP_START))
        left=q
        while left>0:
            qi=min(left,PRIMARY_TRUCK_PACKS); left-=qi; fi=fidx[disp.strftime("%Y-%m")]; fm=1+FUEL_SHARE*(fi-1)
            plant="PLT-KOR"; ln=lane
            if rng.random()<0.05: plant="PLT-LAN"; ln=f"L-PLT-LAN-{dc}"
            base=qi*rate[ln]; fuel_adj=base*(fm-1); top=max(0.0,PRIMARY_MIN-(base+fuel_adj))
            prom=disp+pd.Timedelta(days=int(L.lead_time_days[ln]))
            late=int(rng.random()<0.05+km_/6000)+int(rng.random()<0.04)
            ship.append(dict(echelon="primary",lane_id=ln,origin_id=plant,destination_id=dc,distributor_id="",dispatch_date=disp,promised_date=prom,
                delivered_date=prom+pd.Timedelta(days=late),ordered_qty=int(qi),shipped_qty=int(qi),damaged_qty=int(rng.binomial(int(qi),0.0004)),road_km=km_,fuel_index=fi,
                freight_base=base,freight_fuel_adj=fuel_adj,freight_min_topup=top))
    s=pd.DataFrame(ship).sort_values(["dispatch_date","lane_id","distributor_id"]).reset_index(drop=True)
    s.insert(0,"shipment_id",[f"SH-{i:06d}" for i in range(1,len(s)+1)])
    s.insert(1,"order_id",[(f"SO-{i:06d}" if e=="secondary" else f"STO-{i:06d}") for i,e in enumerate(s.echelon,1)])
    s.insert(2,"sku",SKU); s.insert(3,"bom_version",BOM_VERSION); s.insert(4,"uom","pack")
    openm=s.delivered_date>end                 # deliberately open cases: in transit at the cut-off
    s["status"]=np.where(openm,"In transit","Delivered")
    s.loc[openm,"delivered_date"]=pd.NaT
    ot=(s.delivered_date<=s.promised_date); inf=(s.shipped_qty-s.damaged_qty)>=s.ordered_qty
    inf_tol=(s.shipped_qty>=s.ordered_qty)&(s.damaged_qty<=np.maximum(1,0.01*s.ordered_qty))
    s["on_time"]=np.where(openm,np.nan,ot.astype(float)); s["in_full"]=np.where(openm,np.nan,inf_tol.astype(float))
    s["otif"]=s.on_time*s.in_full
    for c in ["freight_base","freight_fuel_adj","freight_min_topup"]: s[c]=s[c].round(2)
    s["freight_pkr"]=(s.freight_base+s.freight_fuel_adj+s.freight_min_topup).round(2)
    s["chargeable_tonne_km"]=(s.shipped_qty*CHARGE_KG/1000*s.road_km).round(4)
    s["provenance"]="SYNTHETIC (seed 42)"
    s.to_csv(DATA/"shipments.csv",index=False,date_format="%Y-%m-%d")

    # ---------- inventory params (Assignment 1), contracts / constraints, scenarios
    cp=pd.read_csv(UP/"costs_and_policy.csv"); pa=pd.read_csv(UP/"policy_analysis.csv")
    inv=[]
    for dc in EXISTING:
        a=pa[(pa.sku==SKU)&(pa.location==dc)].iloc[0]
        inv.append(dict(sku=SKU,location_id=dc,service_level_target=a.service_target,z_value=Z98,avg_daily_demand=round(a.avg_daily_demand,2),sd_daily_demand=round(a.sd_daily_demand,2),
            lead_time_days_mean=round(a.lead_time_mean_days,2),lead_time_days_sd=round(a.lead_time_sd_days,2),safety_stock_packs=round(a.safety_stock,1),reorder_point_packs=a.ROP_recommended,
            order_qty_packs=a.Q_recommended,unit_value_pkr=a.unit_cost,annual_holding_rate=H_RATE,provenance="DERIVED in Assignment 1 (policy_analysis.csv)"))
    for dc in ["DC-MUL","DC-SUK"]:
        inv.append(dict(sku=SKU,location_id=dc,service_level_target=0.98,z_value=Z98,avg_daily_demand=None,sd_daily_demand=None,lead_time_days_mean=None,lead_time_days_sd=None,
            safety_stock_packs=None,reorder_point_packs=None,order_qty_packs=None,unit_value_pkr=FG_COST,annual_holding_rate=H_RATE,provenance="Candidate: computed in optimiser from pooled zone demand"))
    pd.DataFrame(inv).to_csv(DATA/"inventory_params.csv",index=False)
    dcc=[dict(dc_id=k,fixed_cost_pkr_month=v[0],handling_cost_pkr_per_pack=v[1],throughput_capacity_packs_month=v[2],storage_capacity_packs=v[3],
        holding_cost_pkr_per_pack_year=round(FG_COST*H_RATE,2),current_status="open" if k in EXISTING else "candidate",optimised_decision="",provenance="ASSUMED (holding cost from Assignment 1)") for k,v in DC_COST.items()]
    pd.DataFrame(dcc).to_csv(DATA/"dc_costs.csv",index=False)
    cons=[]
    def c(i,t,e,op,v,u,why): cons.append(dict(constraint_id=i,constraint_type=t,entity_id=e,operator=op,value=v,unit=u,rationale=why,provenance="ASSUMED"))
    i=1
    for z in ZONES: c(f"C{i:03d}","service_window",z[0],"<=",z[7],"days","Distributor delivery promise"); i+=1
    for p,v in SUPPLY.items():
        c(f"C{i:03d}","plant_capacity",p,"<=",v["cap_month"],"packs/month","Line capacity"); i+=1
        c(f"C{i:03d}","contract_minimum",p,">=",v["min_month"],"packs/month","Labour / line commitment"); i+=1
    for k,v in DC_COST.items():
        c(f"C{i:03d}","dc_throughput",k,"<=",v[2],"packs/month","Docks, staff, space"); i+=1
    c(f"C{i:03d}","fleet_capacity","primary","<=",PRIMARY_TRUCK_PACKS,"packs/trip","Reefer pickup"); i+=1
    c(f"C{i:03d}","fleet_capacity","secondary","<=",SECONDARY_VAN_PACKS,"packs/drop","Delivery van"); i+=1
    c(f"C{i:03d}","sourcing","all zones","=",1,"DC per zone","Single sourcing of each zone"); i+=1
    c(f"C{i:03d}","sourcing","rail lanes","=",0,"flow","Rail excluded (temperature control)"); i+=1
    c(f"C{i:03d}","sourcing","IMP-PQ","=",0,"FG flow","Import point carries raw materials only")
    pd.DataFrame(cons).to_csv(DATA/"constraints.csv",index=False)
    pd.DataFrame([
        ("S0","Base case",1.00,1.00,"",0,"",0,"Planning-year demand, base rate card"),
        ("S1","Fuel +15%",1.15,1.00,"",0,"",0,"Diesel +15%; freight rises by fuel share x 15%"),
        ("S2","Demand +20%",1.00,1.20,"",0,"",0,"All zones, all months"),
        ("S3","Plant outage (Korangi, 1 peak month)",1.00,1.00,"PLT-KOR",1,"",0,"11 normal months + 1 month without Korangi"),
        ("S4","DC unavailable (Lahore, full year)",1.00,1.00,"",0,"DC-LHE",0,"Largest northern hub unavailable"),
        ("S5","Volume freight discount",1.00,1.00,"",0,"",1,"12% off a primary lane above 200,000 packs/year")],
        columns=["scenario_id","scenario_name","fuel_price_multiplier","demand_multiplier","outage_plant","outage_months","unavailable_dc","volume_discount","description"]
        ).assign(provenance="ASSUMED scenario input").to_csv(DATA/"scenarios.csv",index=False)
    print("shipments",len(s),"demand rows",len(dm),"pack gross kg",round(PACK_GROSS_KG,4),"open",int(openm.sum()),"otif",round(s.otif.mean(),3))
    print(s.groupby("echelon").shipped_qty.agg(["count","sum","mean"]))
    print(dm[dm.month>=PLAN_START[:7]].groupby("zone_id").unconstrained_demand.sum(), dm[dm.month>=PLAN_START[:7]].groupby("month").unconstrained_demand.sum())
if __name__=="__main__": main()
