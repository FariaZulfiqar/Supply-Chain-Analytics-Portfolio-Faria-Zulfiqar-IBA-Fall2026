"""Network model: data loader, MILP / LP (PuLP + CBC), as-is dispatch rules and a single cost function used by every plan."""
import numpy as np, pandas as pd, pulp, math, itertools
from params import *

class Net:
    def __init__(self):
        self.nodes=pd.read_csv(DATA/"nodes.csv"); self.lanes=pd.read_csv(DATA/"lanes_and_distances.csv").set_index("lane_id")
        self.rates=pd.read_csv(DATA/"freight_rates.csv").set_index("lane_id"); self.dm=pd.read_csv(DATA/"demand_monthly.csv")
        self.supply=pd.read_csv(DATA/"supply.csv").set_index("plant_id"); self.dcc=pd.read_csv(DATA/"dc_costs.csv").set_index("dc_id")
        self.inv=pd.read_csv(DATA/"inventory_params.csv").set_index("location_id")
        self.P=list(self.supply.index); self.J=list(self.dcc.index); self.K=[z[0] for z in ZONES]
        plan=self.dm[self.dm.month>=PLAN_START[:7]]
        self.D=plan.groupby("zone_id").unconstrained_demand.sum().to_dict()
        self.monthly=plan.pivot_table(index="month",columns="zone_id",values="unconstrained_demand",aggfunc="sum")
        tot=self.monthly.sum(axis=1); self.peak=float(tot.max()/tot.mean()); self.peak_month=tot.idxmax()
        self.window={z[0]:z[7] for z in ZONES}; self.parent={z[0]:z[5] for z in ZONES}
        # zone daily variance: pool variance (Assignment 1) split by share, so pooling the parent zones reproduces sigma_pool
        mean={z:self.D[z]/365 for z in self.K}
        self.var={}
        for dc in EXISTING:
            zs=[z for z in self.K if self.parent[z]==dc]; tot_=sum(mean[z] for z in zs)
            for z in zs: self.var[z]=self.inv.sd_daily_demand[dc]**2*mean[z]/tot_
        self.LT={dc:(self.inv.lead_time_days_mean[dc],self.inv.lead_time_days_sd[dc]) for dc in EXISTING}
        self.LT["DC-MUL"]=self.LT["DC-LHE"]; self.LT["DC-SUK"]=self.LT["DC-KHI"]
    def lane(self,o,d): return f"L-{o}-{d}"
    def lt(self,j,k): return int(self.lanes.lead_time_days[self.lane(j,k)])
    def ok(self,j,k): return self.lt(j,k)<=self.window[k]

BASE=dict(demand=1.0,fuel=1.0,freight=1.0,fixed=1.0,handling=1.0,hold=1.0,var_mult=1.0,circ=1.0,discount=False,dc_fixed={},scale=1.0)

def fixed_month(net,j,m): return net.dcc.fixed_cost_pkr_month[j]*m["fixed"]*m["dc_fixed"].get(j,1.0)

def p_on_time(net,j,k):
    """Expected on-time probability of a DC->zone drop under the generator's ASSUMED delay model (see formulation.md)."""
    l=net.lane(j,k); km_=net.lanes.road_km[l]; lt=net.lt(j,k); w=net.window[k]; p=min(0.04+km_/2500,0.6); q=p*0.25
    tot=0.0
    for base,pb in ((max(1,lt-1),0.65),(max(1,lt),0.35)):
        for late,pl in ((0,(1-p)*(1-q)),(1,p*(1-q)+(1-p)*q),(2,p*q)):
            tot+=pb*pl*(base+late<=w)
    return tot
def mults(**kw): return {**BASE,**kw}

def rate(net,lane,m):
    r=net.rates.loc[lane]; fuel=1+FUEL_SHARE*(m["fuel"]-1)
    fixed=r.pkr_per_unit; per_km=r.pkr_per_unit_km*net.lanes.road_km[lane]*m["circ"]
    return (fixed+per_km)*fuel*m["freight"]

def inventory(net,assign,j,m,scaleD):
    """Safety stock + cycle stock at DC j for its assigned zones {zone: share served}. Same formulae as Assignment 1."""
    if not assign: return dict(d=0,sd=0,SS=0,Q=0,cost=0)
    d=sum(scaleD[k]*s for k,s in assign.items())/365
    sd=math.sqrt(sum(net.var[k]*s for k,s in assign.items()))*m["demand"]*m["var_mult"]
    L,sL=net.LT[j]
    ss=Z98*math.sqrt(L*sd**2+d**2*sL**2)
    H=FG_COST*H_RATE*m["hold"]
    q=math.ceil(min(math.sqrt(2*d*365*18000/H),12*d)/100)*100 if d>0 else 0
    return dict(d=d,sd=sd,SS=ss,Q=q,cost=(q/2+ss)*H)

def solve(net,open_set=None,allowed=None,m=None,single=True,soft_service=False,allow_unmet=False,period="year",
          plant_cap=None,buffer=None,min_commit=True,demand=None,lp_only=False,return_prob=False,var_add=None):
    """open_set: DCs forced open (None = MILP chooses from `allowed`). period 'year' or 'month'."""
    m=m or mults(); allowed=list(allowed or net.J)
    if open_set is not None: allowed=list(open_set)
    months=12 if period=="year" else 1
    D=demand or {k:net.D[k]*m["demand"]*m["scale"] for k in net.K}
    peak=net.peak if period=="year" else 1.0
    if allow_unmet: single=False
    caps=plant_cap or {p:net.supply.production_capacity_packs_month[p]*m["scale"] for p in net.P}
    J=allowed; K=net.K; P=net.P
    pr=pulp.LpProblem("network",pulp.LpMinimize)
    x=pulp.LpVariable.dicts("x",(P,J),0)
    cat="Continuous" if (lp_only or not single) else "Binary"
    y=pulp.LpVariable.dicts("y",(J,K),0,1,cat=cat)
    o={j:(1 if open_set is not None else pulp.LpVariable(f"open_{j}",cat="Binary")) for j in J}
    u=pulp.LpVariable.dicts("u",K,0) if allow_unmet else {k:0 for k in K}
    b={j:(pulp.LpVariable(f"buf_{j}",0,buffer.get(j,0)) if buffer else 0) for j in J}
    disc={}
    if m["discount"]:
        for p in P:
            for j in J:
                w=pulp.LpVariable(f"w_{p}_{j}",cat="Binary"); v=pulp.LpVariable(f"v_{p}_{j}",0)
                T=DISCOUNT_THRESHOLD*months/12; M=sum(D.values())*1.01
                pr+=v<=x[p][j]; pr+=v<=M*w; pr+=x[p][j]>=T*w; disc[p,j]=v
    obj=[]
    for p in P:
        for j in J:
            r=rate(net,net.lane(p,j),m); var=net.supply.variable_cost_pkr_per_pack[p]-FG_COST+(var_add or {}).get(p,0)   # objective excludes the constant production base
            obj.append((var+r)*x[p][j])
            if (p,j) in disc: obj.append(-DISCOUNT_RATE*r*disc[p,j])
    for j in J:
        hand=net.dcc.handling_cost_pkr_per_pack[j]*m["handling"]
        for k in K:
            c=(hand+rate(net,net.lane(j,k),m))*D[k]
            if soft_service and not net.ok(j,k): c+=50*D[k]
            obj.append(c*y[j][k])
            if not soft_service and not net.ok(j,k): pr+=y[j][k]==0
            if open_set is None: pr+=y[j][k]<=o[j]
        if open_set is None:
            # linearised inventory term per open DC (exact non-linear value is re-computed after solving)
            typical={k:1 for k in K if net.parent[k]==(j if j in EXISTING else ("DC-LHE" if j=="DC-MUL" else "DC-KHI"))}
            hfix=inventory(net,typical,j,m,D)["cost"]*(0.6 if j not in EXISTING else 1.0)
            obj.append((fixed_month(net,j,m)*months+hfix*months/12)*o[j])
        out=pulp.lpSum(D[k]*y[j][k] for k in K)
        pr+=pulp.lpSum(x[p][j] for p in P)+b[j]==out, f"balance_{j}"
        cap=net.dcc.throughput_capacity_packs_month[j]*months*m["scale"]
        pr+=peak*out<=cap*(o[j] if open_set is None else 1), f"dccap_{j}"
    for k in K:
        pr+=pulp.lpSum(y[j][k] for j in J)+(u[k]*(1.0/D[k]) if allow_unmet else 0)==1, f"demand_{k}"
        if allow_unmet: obj.append(LOST_MARGIN*u[k])
    for p in P:
        out=pulp.lpSum(x[p][j] for j in J)
        pr+=(peak*out<=caps[p]*months), f"plantcap_{p}"
        mn=net.supply.minimum_commitment_packs_month[p]*months
        if min_commit and caps[p]>0: pr+=out>=min(mn,caps[p]*months/peak), f"min_{p}"
    pr+=pulp.lpSum(obj)
    st=pr.solve(pulp.PULP_CBC_CMD(msg=0,gapRel=2e-4,timeLimit=3,threads=1))
    status=pulp.LpStatus[pr.status]
    if status!="Optimal": return dict(status=status)
    val=lambda v: v if isinstance(v,(int,float)) else (v.value() or 0)
    sol=dict(status=status,objective=pulp.value(pr.objective),
        x={(p,j):val(x[p][j]) for p in P for j in J},
        y={(j,k):val(y[j][k]) for j in J for k in K},
        unmet={k:val(u[k]) for k in K},buffer={j:val(b[j]) for j in J},D=D,months=months,
        open=[j for j in J if val(o[j])>0.5 and (open_set is not None or any(val(y[j][k])>1e-6 for k in K))])
    if return_prob: sol["prob"]=pr
    return sol

def evaluate(net,sol,m=None,name="plan"):
    """One cost function for every plan (baseline or optimised), so comparisons are like-for-like."""
    m=m or mults(); D=sol["D"]; months=sol["months"]; share=months/12
    flows=[]; prod=fp=fs=hand=disc=0.0
    for (p,j),q in sol["x"].items():
        if q<1e-6: continue
        r=rate(net,net.lane(p,j),m); d=0.0
        if m["discount"] and q>=DISCOUNT_THRESHOLD*share-1e-6: d=DISCOUNT_RATE*r*q
        prod+=q*net.supply.variable_cost_pkr_per_pack[p]; fp+=q*r-d; disc+=d
        flows.append(dict(plan=name,echelon="primary",origin_id=p,destination_id=j,packs=q,freight_pkr=q*r-d,road_km=net.lanes.road_km[net.lane(p,j)],lead_time_days=int(net.lanes.lead_time_days[net.lane(p,j)]),within_window=1))
    inwin=0; served=0; wkm=0; wlt=0; ont=0; assign={}
    for (j,k),s in sol["y"].items():
        if s<1e-6: continue
        q=D[k]*s; l=net.lane(j,k); r=rate(net,l,m); fs+=q*r; hand+=q*net.dcc.handling_cost_pkr_per_pack[j]*m["handling"]
        served+=q; inwin+=q*net.ok(j,k); wkm+=q*net.lanes.road_km[l]; wlt+=q*net.lt(j,k); ont+=q*p_on_time(net,j,k)
        assign.setdefault(j,{})[k]=s
        flows.append(dict(plan=name,echelon="secondary",origin_id=j,destination_id=k,packs=q,freight_pkr=q*r,road_km=net.lanes.road_km[l],lead_time_days=net.lt(j,k),within_window=int(net.ok(j,k))))
    prod+=sum(sol["buffer"].values())*FG_COST
    fixed=sum(fixed_month(net,j,m) for j in sol["open"])*months
    hold=0; ss=0; dcs=[]
    for j in net.J:
        inv=inventory(net,assign.get(j,{}),j,m,D) if months==12 else inventory(net,assign.get(j,{}),j,m,{k:D[k]*12 for k in D})
        h=inv["cost"]*share; hold+=h; ss+=inv["SS"]
        thr=sum(D[k]*s for k,s in assign.get(j,{}).items()); cap=net.dcc.throughput_capacity_packs_month[j]*months*m["scale"]
        dcs.append(dict(plan=name,dc_id=j,is_open=int(j in sol["open"]),throughput_packs=thr,capacity_packs=cap,avg_utilisation=thr/cap,
            peak_utilisation=thr/cap*(net.peak if months==12 else 1),safety_stock_packs=inv["SS"],order_qty_packs=inv["Q"],holding_pkr=h,
            fixed_pkr=fixed_month(net,j,m)*months*(j in sol["open"]),zones=", ".join(sorted(assign.get(j,{})))))
    total_d=sum(D.values()); unmet=total_d-served
    network=fp+fs+hand+fixed+hold
    ch=sum(f["packs"]*CHARGE_KG/1000*f["road_km"] for f in flows)
    unmet=0.0 if unmet<0.5 else unmet
    summ=dict(plan=name,demand_packs=total_d,served_packs=served,unmet_packs=unmet,production_pkr=prod,primary_freight_pkr=fp,secondary_freight_pkr=fs,
        handling_pkr=hand,dc_fixed_pkr=fixed,holding_pkr=hold,volume_discount_pkr=disc,network_cost_pkr=network,total_landed_pkr=prod+network,
        lost_margin_pkr=unmet*LOST_MARGIN,economic_cost_pkr=prod+network+unmet*(LOST_MARGIN+FG_COST),
        network_cost_per_pack=network/served if served else 0,landed_cost_per_pack=(prod+network)/served if served else 0,
        service_within_window=inwin/total_d,expected_on_time=ont/served if served else 0,fill_rate=served/total_d,avg_dc_zone_km=wkm/served if served else 0,avg_dc_zone_lead_days=wlt/served if served else 0,
        freight_per_tonne_km=(fp+fs)/ch if ch else 0,n_dcs=len(sol["open"]),open_dcs=" | ".join(sol["open"]),safety_stock_packs=ss,
        max_plant_utilisation=max(sum(q for (p,_),q in sol["x"].items() if p==pp)/(net.supply.production_capacity_packs_month[pp]*months*m["scale"]) for pp in net.P))
    return summ,flows,dcs

def as_is(net,m=None,unavailable=None,plant_cap=None,period="year",demand=None,buffer=None):
    """Explicit dispatch rules of the current-style network (documented in docs/formulation.md):
      R1 four existing DCs are open;  R2 each zone is served by its fixed regional DC (Assignment-1 pools);
      R3 if that DC is unavailable the zone moves to Karachi DC (Lahore DC if Karachi itself is lost);  R4 all DCs are replenished from Korangi, Landhi takes
      overflow plus its contract minimum;  R5 demand above a DC or plant peak capacity is pro-rata unmet."""
    m=m or mults(); months=12 if period=="year" else 1; peak=net.peak if period=="year" else 1.0
    D=demand or {k:net.D[k]*m["demand"]*m["scale"] for k in net.K}
    opened=[j for j in EXISTING if j!=unavailable]
    fallback="DC-LHE" if unavailable=="DC-KHI" else "DC-KHI"
    assign={k:(net.parent[k] if net.parent[k]!=unavailable else fallback) for k in net.K}
    load={j:sum(D[k] for k in net.K if assign[k]==j) for j in opened}
    served={j:min(load[j],net.dcc.throughput_capacity_packs_month[j]*months*m["scale"]/peak) for j in opened}
    buf={j:min(served[j],(buffer or {}).get(j,0)) for j in opened}
    need={j:served[j]-buf[j] for j in opened}
    caps=plant_cap or {p:net.supply.production_capacity_packs_month[p]*m["scale"] for p in net.P}
    total=sum(need.values()); kor_max=caps["PLT-KOR"]*months/peak; lan_max=caps["PLT-LAN"]*months/peak
    lan=min(lan_max,max(net.supply.minimum_commitment_packs_month["PLT-LAN"]*months,total-kor_max))
    kor=min(kor_max,max(total-lan,0)); made=min(kor+lan,total)
    cut=made/total if total else 1
    need={j:need[j]*cut for j in opened}
    y={(assign[k],k):(buf[assign[k]]+need[assign[k]])/load[assign[k]] for k in net.K}
    x={}; tn=sum(need.values())
    for j in opened:
        x["PLT-KOR",j]=kor*need[j]/tn; x["PLT-LAN",j]=(made-kor)*need[j]/tn
    return dict(status="Rules",x=x,y=y,open=opened,D=D,months=months,unmet={},buffer=buf)

def enumerate_footprints(net,m=None,soft=True,allow_unmet=False):
    """Every non-empty DC subset: flows optimised, then costed with the exact (non-linear) safety stock."""
    out=[]
    for r in range(1,len(net.J)+1):
        for s in itertools.combinations(net.J,r):
            sol=solve(net,open_set=s,m=m,soft_service=soft,allow_unmet=allow_unmet)
            if sol["status"]!="Optimal": out.append(dict(open_dcs=" | ".join(s),n_dcs=r,status=sol["status"])); continue
            e,_,_=evaluate(net,sol,m)
            out.append(dict(open_dcs=" | ".join(s),n_dcs=r,status="Optimal",network_cost_pkr=e["network_cost_pkr"],economic_cost_pkr=e["economic_cost_pkr"],
                total_landed_pkr=e["total_landed_pkr"],service_within_window=e["service_within_window"]))
    return pd.DataFrame(out)

def best_design(net,m=None,**kw):
    """Exact optimum: MILP candidate checked against all 63 footprints (service windows hard)."""
    best=None
    for r in range(1,len(net.J)+1):
        for s in itertools.combinations(net.J,r):
            if not all(any(net.ok(j,k) for j in s) for k in net.K): continue
            sol=solve(net,open_set=s,m=m,**kw)
            if sol["status"]!="Optimal": continue
            e,_,_=evaluate(net,sol,m)
            if best is None or e["economic_cost_pkr"]<best[0]["economic_cost_pkr"]: best=(e,sol,s)
    return best
