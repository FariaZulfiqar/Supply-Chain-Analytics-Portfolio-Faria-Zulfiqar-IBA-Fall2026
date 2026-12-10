"""KPIs, scorecards, segmentation, sourcing LP, risk model, scenarios and reversal tests."""
import json, itertools, numpy as np, pandas as pd
from scipy.optimize import linprog
from scipy.stats import norm
from params import *

R = lambda n: pd.read_csv(DATA/f"{n}.csv", low_memory=False)
DIRECT_IDS = [f"M{i:02d}" for i in range(1,11)]

# ---------------- ASSUMED risk-model parameters (low / base / high in docs/assumptions_register.csv) -------------
OUT_P_IMPORT, OUT_P_LOCAL = 0.10, 0.05
OUTAGES = [(90, 2/3), (180, 1/3)]   # (length in days, share of outage events): short disruption vs long regulatory or quality stop
FG_COVER = 10           # finished-goods days that absorb part of a material outage
DELAY_LOSS = 0.35       # share of late-material days that turn into lost packs
ALT_CAP = 0.80          # alternate can cover up to this share of demand in an emergency
RAMP_ACTIVE = 14        # days for an alternate that already supplies; otherwise its promised lead time + 14
QUAL_COST = {True:150_000, False:40_000}  # PKR/year to keep a second source qualified: imported vs local
REJECT_HANDLING = 0.15  # cost of handling a rejected lot as a share of its value
CYCLES = 12
CURRENT_SS = {"import":15, "local":7}
CONTROL_COST = 600_000  # PKR/year for contract-compliance and three-way-match controls
LEVER = 0.50            # share of avoidable leakage the controls are assumed to remove
SS_GRID = [7,10,15,20,30,45,60]; SHARE_GRID = [0,.1,.2,.3,.4,.5]

def material_inputs():
    f = R("p2p_po_line_fact"); qi = R("quality_inspections").merge(R("grn_lines")[["grn_line_id","po_line_id","item_id"]], on=["grn_line_id","po_line_id"])
    qi = qi.merge(R("po_lines")[["po_line_id","po_id"]]).merge(R("po_headers")[["po_id","supplier_id"]])
    bom = R("product_bom"); net = dict(zip(bom.component_id, bom.net_requirement))
    req = pd.read_csv(BOMDIR/"monthly_material_requirements.csv"); packs = float(req.production_packs.tail(12).sum())
    fxm = R("fx_rates_monthly").iloc[-1]; rate = {"PKR":1,"USD":fxm.usd_pkr,"EUR":fxm.eur_pkr}
    con = R("contracts_price_agreements"); con = con[con.valid_to==CUTOFF.strftime("%Y-%m-%d")]
    mats={}
    for m in DIRECT_IDS:
        prim = R("materials_machines").set_index("item_id").preferred_supplier_id[m]; alt = DIRECT[m][2]
        c = con[(con.item_id==m)].iloc[0]
        std = float(f[f.item_id==m].standard_price_PKR.iloc[0])
        base_price = c.contract_unit_price*rate[c.currency]
        sup={}
        for role,s in (("primary",prim),("alternate",alt)):
            fs = f[(f.supplier_id==s)&(f.otif_eligible==1)&f.last_grn_date.notna()]   # supplier-level behaviour, all items
            late = fs.lead_time_variance_days
            q = qi[qi.supplier_id==s]; insp=q.inspected_quantity.sum()
            lines_rej = (q.rejected_quantity>0).mean() if len(q) else SUP[s][7]
            n=len(q); prior=SUP[s][7]
            d = (lines_rej*n + prior*30)/(n+30)                      # shrink small samples toward the category prior
            dm = (late.mean()*len(late))/(len(late)+10) if len(late) else 0.0
            ds = float(late.std()) if len(late)>5 else 0.2*DIRECT[m][1]
            price = base_price if role=="primary" else base_price*SUP[s][12]
            sup[role]=dict(supplier=s, price=float(price), imp=SUP[s][3]!="PKR", mean_late=float(dm), sd_late=float(max(ds,1.0)), reject=float(d),
                           lead=DIRECT[m][1], observed_lines=int(len(late)))
        used = f[(f.item_id==m)&(f.po_month>="2025-12")]
        share = float(used.loc[used.supplier_id==alt,"ordered_quantity"].sum()/used.ordered_quantity.sum())
        mats[m]=dict(item=m, name=R("materials_machines").set_index("item_id").item_name[m], D=packs*net[m], net=net[m], std=std, current_share=round(share,3),
                     current_ss=CURRENT_SS["import" if sup["primary"]["imp"] else "local"], **sup)
    return mats, packs

BASE_SC = dict(name="Baseline assumptions", fx=1.0, mat=1.0, defect=1.0, lt=1.0, fail=None, outp=1.0, margin=1.0, hold=1.0, alt_prem=None)

def evaluate(m, share, ss, packs, sc):
    """Expected annual cost (PKR) and short days for one material under a sourcing share and safety-stock policy."""
    P, A = m["primary"], m["alternate"]
    def price(s, role):
        p = s["price"]
        if role=="alternate" and sc["alt_prem"] is not None: p = P["price"]*(1+sc["alt_prem"])
        return p*(sc["fx"] if s["imp"] else 1)*sc["mat"]
    shares = {"primary":1-share, "alternate":share}; S={"primary":P,"alternate":A}
    purchase = sum(m["D"]*shares[r]*price(S[r],r) for r in S)
    avg_price = purchase/m["D"]
    holding = HOLDING*sc["hold"]*avg_price*m["D"]/365*ss
    quality = sum(m["D"]*shares[r]*S[r]["reject"]*sc["defect"]*price(S[r],r)*REJECT_HANDLING for r in S)
    qual = QUAL_COST[A["imp"]] if share>0 else 0
    delay_days = reject_days = outage_days = 0.0
    for r,s in S.items():
        if shares[r]==0: continue
        mu = s["mean_late"] + (0.30*(sc["lt"]-1)*s["lead"]); sd = s["sd_late"]*sc["lt"]
        k = (ss-mu)/sd
        loss = sd*(norm.pdf(k)-k*(1-norm.cdf(k)))
        delay_days += CYCLES*shares[r]*loss
        reject_days += CYCLES*shares[r]*min(1,s["reject"]*sc["defect"])*max(0, 0.5*s["lead"]*sc["lt"]-ss)*0.25
        other = "alternate" if r=="primary" else "primary"
        active = shares[other]>0
        ramp = (RAMP_ACTIVE if active else S[other]["lead"]*sc["lt"]+14)
        def gap(length):      # days of demand left uncovered if this supplier stops for `length` days
            cover = ALT_CAP*shares[r]*max(0, length-ramp)
            return max(0.0, shares[r]*length - cover - ss - FG_COVER)
        if sc["fail"] and sc["fail"]==s["supplier"]:
            outage_days += gap(180)
        else:
            prob = (OUT_P_IMPORT if s["imp"] else OUT_P_LOCAL)*sc["outp"]
            outage_days += min(1,prob)*sum(w*gap(L) for L,w in OUTAGES)
    short_days = DELAY_LOSS*(delay_days+reject_days) + outage_days
    packs_lost = packs/365*short_days
    lost = packs_lost*LOST_MARGIN_PACK*sc["margin"]
    return dict(purchase=purchase, holding=holding, quality=quality, qualification=qual, lost_margin=lost,
                total=purchase+holding+quality+qual+lost, short_days=short_days, packs_lost=packs_lost, ss_value=avg_price*m["D"]/365*ss)

def optimise(m, packs, sc=BASE_SC):
    best=None
    floor = round(m["current_share"],1)      # governance rule: never give up a second source that is already in use
    grid = [x for x in SHARE_GRID if x>=floor-1e-9]
    for sh,ss in itertools.product(grid, SS_GRID):
        e=evaluate(m,sh,ss,packs,sc)
        if e["short_days"]<=3.65 and (best is None or e["total"]<best[0]["total"]): best=(e,sh,ss)     # >=99% availability
    if best is None:
        best=min(((evaluate(m,sh,ss,packs,sc),sh,ss) for sh,ss in itertools.product(grid,SS_GRID)), key=lambda t:t[0]["short_days"])
    return best

def leakage_annual():
    f=R("p2p_po_line_fact"); y=f[f.po_month>="2025-12"]
    return float(y.total_leakage_PKR.sum()), float(y.loc[~y.in_product_bom,"ordered_value_PKR"].sum())

def portfolio(mats, packs, policy, sc, improved_flag, leak, indirect_spend, lever=LEVER):
    tot=dict(purchase=0,holding=0,quality=0,qualification=0,lost_margin=0,total=0,short_days=0,packs_lost=0,ss_value=0)
    for k,m in mats.items():
        sh,ss = policy[k]; e=evaluate(m,sh,ss,packs,sc)
        for key in tot: tot[key]+=e[key]
    ind = indirect_spend*(sc["fx"]**0.25 if sc["fx"]!=1 else 1)    # ~25% of indirect is imported (ASSUMED elasticity)
    tot["indirect_spend"]=ind
    tot["leakage"]=leak*(1-lever) if improved_flag else leak
    tot["controls"]=CONTROL_COST if improved_flag else 0
    # leakage is already inside purchase prices paid; only the avoided part is credited to the improved plan
    tot["avoided_leakage"]=leak*lever if improved_flag else 0
    tot["total"]=tot["total"]+ind+tot["controls"]-tot["avoided_leakage"]
    tot["availability_pct"]=100*max(0,1-tot["short_days"]/312)
    return tot

def main():
    OUT.mkdir(exist_ok=True)
    f=R("p2p_po_line_fact"); mats,packs=material_inputs()
    leak, ind = leakage_annual()
    cur = {k:(m["current_share"], m["current_ss"]) for k,m in mats.items()}
    opt = {k:optimise(m,packs)[1:] for k,m in mats.items()}
    rows=[]
    for k,m in mats.items():
        a=evaluate(m,*cur[k],packs,BASE_SC); b=evaluate(m,*opt[k],packs,BASE_SC)
        rows.append(dict(item_id=k, item_name=m["name"], annual_requirement=round(m["D"]), primary=m["primary"]["supplier"], alternate=m["alternate"]["supplier"],
            current_alt_share=cur[k][0], recommended_alt_share=opt[k][0], current_safety_days=cur[k][1], recommended_safety_days=opt[k][1],
            current_cost_PKR=round(a["total"]), recommended_cost_PKR=round(b["total"]), saving_PKR=round(a["total"]-b["total"]),
            current_short_days=round(a["short_days"],2), recommended_short_days=round(b["short_days"],2), extra_stock_PKR=round(b["ss_value"]-a["ss_value"])))
    pol=pd.DataFrame(rows); pol.to_csv(OUT/"sourcing_policy_by_material.csv",index=False)
    inputs=[dict(item_id=k, role=r, **m[r]) for k,m in mats.items() for r in ("primary","alternate")]
    pd.DataFrame(inputs).to_csv(OUT/"risk_model_inputs.csv",index=False)

    fail_sup = mats["M01"]["primary"]["supplier"]
    SCEN=[("S0","Baseline assumptions",{}),("S1",f"Supplier failure: {fail_sup} (B-vitamin blend) out 180 days",{"fail":fail_sup}),("S2","Exchange rate +15%",{"fx":1.15}),
          ("S3","Material cost +12%",{"mat":1.12}),("S4","Defect rate doubles",{"defect":2.0}),("S5","Promised lead time +25%",{"lt":1.25})]
    sc_rows=[]
    for code,name,chg in SCEN:
        sc={**BASE_SC,**chg,"name":name}
        reopt={k:optimise(m,packs,sc)[1:] for k,m in mats.items()}
        for plan,policy,flag in [("Current practice",cur,False),("Recommended plan",opt,True),("Re-optimised for scenario",reopt,True)]:
            t=portfolio(mats,packs,policy,sc,flag,leak,ind)
            sc_rows.append(dict(code=code, scenario=name, plan=plan, annual_cost_PKR=round(t["total"]), purchase_PKR=round(t["purchase"]), holding_PKR=round(t["holding"]),
                lost_margin_PKR=round(t["lost_margin"]), material_availability_pct=round(t["availability_pct"],2), short_days=round(t["short_days"],1),
                packs_lost=round(t["packs_lost"]), safety_stock_value_PKR=round(t["ss_value"]), changed_materials=sum(1 for k in mats if policy[k]!=opt[k]) if plan.startswith("Re") else ""))
    scen=pd.DataFrame(sc_rows); scen.to_csv(OUT/"scenario_results.csv",index=False)

    # reversal tests
    def saving(sc_chg={}, lever=LEVER, policy=opt):
        sc={**BASE_SC,**sc_chg}
        return portfolio(mats,packs,cur,sc,False,leak,ind)["total"]-portfolio(mats,packs,policy,sc,True,leak,ind,lever)["total"]
    def flip(values, fn):
        prev=None
        for v in values:
            s=fn(v)
            if s<=0: return v
        return None
    def m01_dual(chg):
        return optimise(mats["M01"],packs,{**BASE_SC,**chg})[1]
    base_prem = mats["M01"]["alternate"]["price"]/mats["M01"]["primary"]["price"]-1
    rev=[]
    def add(assumption, base, threshold, effect): rev.append(dict(assumption=assumption, base_value=base, reversal_value=threshold, effect=effect))
    v=flip(np.round(np.arange(1,0.001,-0.02),2), lambda x:saving({"margin":x}))
    add("Lost margin per pack (multiple of PKR 158)","1.00", "none down to 0.02" if v is None else f"{v:.2f}","Recommended plan stops saving money" if v is not None else "Plan still saves with almost no margin at risk")
    v=flip(np.round(np.arange(1,-0.001,-0.05),2), lambda x:saving({"outp":x}))
    add("Supplier outage probability (multiple of base)","1.00", "none in 0-1" if v is None else f"{v:.2f}","Recommended plan stops saving" if v is not None else "Plan still saves with no outages at all")
    v=flip(np.round(np.arange(1,5.01,.1),2), lambda x:saving({"hold":x}))
    add("Holding rate (22% a year)","22%", "above 110%" if v is None else f"{22*v:.0f}%","Extra safety stock no longer pays")
    v=next((p for p in np.round(np.arange(0.0,1.51,.01),2) if m01_dual({"alt_prem":float(p)})==0), None)
    add("Price premium of the M01 alternate source", f"{base_prem:.1%}", "above 150%" if v is None else f"{v:.0%}", "Optimiser drops the second source for the B-vitamin blend")
    v=next((x for x in np.round(np.arange(1,-0.001,-0.05),2) if m01_dual({"outp":float(x)})==0), None)
    add("Outage probability at which M01 dual sourcing is dropped", f"{OUT_P_IMPORT:.0%} a year", "never" if v is None else f"{OUT_P_IMPORT*v:.1%} a year", "Optimiser returns to single sourcing")
    stock_only = {k:(cur[k][0],opt[k][1]) for k in mats}
    add("Saving if safety stock is raised but sourcing shares are NOT changed","-", f"PKR {saving(policy=stock_only)/1e6:.1f}m", "Compare with full plan saving PKR %.1fm" % (saving()/1e6))
    share_only = {k:(opt[k][0],cur[k][1]) for k in mats}
    add("Saving if shares change but safety stock does NOT","-", f"PKR {saving(policy=share_only)/1e6:.1f}m", "Shows which lever carries the result")
    def saving_ss(mult):
        pol_now={k:(cur[k][0], cur[k][1]*mult) for k in mats}
        return portfolio(mats,packs,pol_now,BASE_SC,False,leak,ind)["total"]-portfolio(mats,packs,opt,BASE_SC,True,leak,ind)["total"]
    add("Safety stock actually held today (assumed 15 days imports, 7 local)","15 / 7 days", f"at 30 / 14 days the saving is PKR {saving_ss(2)/1e6:.1f}m",
        "MOST IMPORTANT: the headline saving of PKR %.1fm rests on today's buffers being thin; verify with stock records" % (saving()/1e6))
    v=flip(np.round(np.arange(1,-0.001,-0.05),2), lambda x:saving(lever=x))
    add("Share of leakage removed by controls", f"{LEVER:.0%}", "none in 0-100%" if v is None else f"{v:.0%}", "Plan stops saving" if v is not None else "Result does not depend on leakage recovery")
    pd.DataFrame(rev).to_csv(OUT/"reversal_tests.csv",index=False)

    # sourcing allocation LP (also laid out for Excel Solver)
    keys=[(k,r) for k in mats for r in ("primary","alternate")]
    cost=[]
    for k,r in keys:
        s=mats[k][r]
        cost.append(s["price"]*(1 + s["reject"]*REJECT_HANDLING + HOLDING*max(0,s["mean_late"]+1.28*s["sd_late"])/365 + (OUT_P_IMPORT if s["imp"] else OUT_P_LOCAL)*0.10))
    n=len(keys); Aeq=np.zeros((len(mats),n)); beq=[]
    for i,k in enumerate(mats):
        for j,(kk,r) in enumerate(keys):
            if kk==k: Aeq[i,j]=1
        beq.append(mats[k]["D"])
    value=np.array([mats[k][r]["price"] for k,r in keys]); total_val=sum(mats[k]["D"]*mats[k]["primary"]["price"] for k in mats)
    rej=np.array([mats[k][r]["reject"] for k,r in keys]); cur_rej=sum(value[j]*rej[j]*mats[k]["D"]*(cur[k][0] if r=="alternate" else 1-cur[k][0]) for j,(k,r) in enumerate(keys))
    cur_val=sum(value[j]*mats[k]["D"]*(cur[k][0] if r=="alternate" else 1-cur[k][0]) for j,(k,r) in enumerate(keys))
    rej_target = 0.85*cur_rej/cur_val
    Aub=[value*(rej-rej_target)]; bub=[0.0]
    bounds=[]
    for k,r in keys:
        D=mats[k]["D"]; high = k in ("M01","M02","M03","M07")
        bounds.append((0.10*D if high and r=="alternate" else 0, (0.90*D if r=="primary" else 0.50*D)))
    sol=linprog(cost, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
    assert sol.status==0, sol.message
    lp=pd.DataFrame([dict(item_id=k, role=r, supplier_id=mats[k][r]["supplier"], risk_adjusted_unit_cost_PKR=cost[j], invoice_unit_price_PKR=value[j], reject_rate=rej[j],
        demand=mats[k]["D"], min_qty=bounds[j][0], max_qty=bounds[j][1], optimal_qty=sol.x[j], optimal_share=sol.x[j]/mats[k]["D"],
        current_share=(cur[k][0] if r=="alternate" else 1-cur[k][0])) for j,(k,r) in enumerate(keys)])
    lp.to_csv(OUT/"sourcing_lp.csv",index=False)
    lp_info=dict(objective=float(sol.fun), current_objective=float((lp.risk_adjusted_unit_cost_PKR*lp.demand*lp.current_share).sum()), reject_target=float(rej_target),
                 reject_shadow_price=float(sol.ineqlin.marginals[0]))

    # ---------------- supplier scorecard and segmentation ----------------
    sm=R("supplier_master"); ncr=R("ncr_cases"); exc=R("three_way_match_exceptions"); il=R("invoice_lines").merge(R("invoice_headers")[["invoice_id","supplier_id"]])
    ncr["resp_days"]=(pd.to_datetime(ncr.response_date)-pd.to_datetime(ncr.supplier_informed_date)).dt.days
    y=f; total_spend=y.invoiced_net_PKR.sum(); sc=[]
    mm=R("materials_machines")
    for s,g in y.groupby("supplier_id"):
        el=g[g.otif_eligible==1]; acc=g.accepted_quantity.sum(); rej=g.rejected_quantity.sum()
        otif=el.otif.mean(); lines_ok=1-(g.rejected_quantity>0).mean()
        price_index=(g.invoiced_net_PKR.sum()/ (g.standard_price_PKR*g.billed_quantity).sum())
        resp=ncr[ncr.supplier_id==s].resp_days.mean()
        inv_acc=1-exc[exc.supplier_id==s].invoice_line_id.nunique()/max(1,(il.supplier_id==s).sum())
        pts=dict(otif=otif, quality=np.clip((lines_ok-.90)/.10,0,1), price=np.clip(1-(price_index-.95)/.15,0,1),
                 resp=1.0 if np.isnan(resp) else np.clip(1-(resp-3)/12,0,1), invoice=np.clip((inv_acc-.75)/.25,0,1))
        score=100*(.30*pts["otif"]+.30*pts["quality"]+.20*pts["price"]+.10*pts["resp"]+.10*pts["invoice"])
        info=sm.set_index("supplier_id").loc[s]
        spend=g.invoiced_net_PKR.sum(); crit=(g.loc[g.criticality=="High","invoiced_net_PKR"].sum()/spend) if spend else 0
        sole=mm[(mm.preferred_supplier_id==s)&(mm.in_product_bom==True)]
        risk=(0.30*(info.local_import=="Import") + 0.25*crit + 0.20*min(1,g.promised_lead_days.mean()/45) + 0.15*{"High":1,"Medium":.5,"Low":0}[info.risk_rating]
              + 0.10*(len(sole)>0))
        impact=spend/total_spend
        seg=("Strategic" if impact>=.03 and risk>=.5 else "Leverage" if impact>=.03 else "Bottleneck" if risk>=.5 else "Routine")
        action={"Strategic":"Joint plan, dual source, safety stock, quarterly review","Leverage":"Compete annually, bundle volume, enforce discounts",
                "Bottleneck":"Secure supply: stock buffer and qualify alternate","Routine":"Catalogue/blanket PO, cut transaction cost"}[seg]
        sc.append(dict(supplier_id=s, supplier_name=info.supplier_name, category=info.category, local_import=info.local_import, po_lines=len(g),
            invoiced_net_PKR=round(spend), spend_share_pct=round(100*impact,2), otif_pct=round(100*otif,1), on_time_pct=round(100*el.on_time.mean(),1),
            lines_without_rejection_pct=round(100*lines_ok,2), qty_acceptance_pct=round(100*acc/(acc+rej),2) if acc+rej else np.nan,
            lead_time_variance_days=round(float(el.lead_time_variance_days.mean()),1), price_index_vs_standard=round(price_index,3),
            ncr_count=int(g.ncr_count.sum()), ncr_response_days=round(float(resp),1) if not np.isnan(resp) else "", invoice_accuracy_pct=round(100*inv_acc,1),
            score=round(score,1), supply_risk_index=round(float(risk),2), segment=seg, action=action))
    card=pd.DataFrame(sc).sort_values("invoiced_net_PKR",ascending=False); card.to_csv(OUT/"supplier_scorecard.csv",index=False)

    # concentration
    conc=[]
    for cat,g in [("All purchases",f)]+list(f.groupby("category")):
        s=g.groupby("supplier_id").invoiced_net_PKR.sum().sort_values(ascending=False); sh=s/s.sum()
        conc.append(dict(category=cat, spend_PKR=round(s.sum()), suppliers=len(s), HHI=round(float((sh*100).pow(2).sum())), top1_share_pct=round(100*sh.iloc[0],1), top3_share_pct=round(100*sh.head(3).sum(),1), largest_supplier=s.index[0]))
    pd.DataFrame(conc).to_csv(OUT/"concentration.csv",index=False)

    # cycle times
    cyc=f.groupby(["category","priority"])[["pr_approval_days","pr_to_po_days","po_approval_days","po_to_receipt_days","promised_lead_days","lead_time_variance_days"]].mean().round(2).reset_index()
    cyc.to_csv(OUT/"cycle_times.csv",index=False)
    rfq=R("rfq_events"); aw=R("sourcing_awards").merge(rfq[["rfq_id","purpose","issue_date","bids_received","category"]])
    aw["rfq_cycle_days"]=(pd.to_datetime(aw.award_date)-pd.to_datetime(aw.issue_date)).dt.days
    srcg=aw.groupby("purpose").agg(rfqs=("rfq_id","count"), avg_bids=("bids_received","mean"), single_bid_pct=("bids_received",lambda s:100*(s==1).mean()),
        cycle_days=("rfq_cycle_days","mean"), lowest_bid_award_pct=("lowest_compliant_bid",lambda s:100*s.mean()), top_score_award_pct=("top_scored",lambda s:100*s.mean())).round(1).reset_index()
    srcg.to_csv(OUT/"sourcing_competitiveness.csv",index=False)

    # working capital
    ih=R("invoice_headers"); pa=R("payment_allocations"); ph=R("payment_headers")
    paid=pa.groupby("invoice_id").allocated_amount_PKR.sum()
    ih["open"]=(ih.net_payable_PKR-ih.invoice_id.map(paid).fillna(0)).round(2); ih.loc[ih["open"].abs()<1,"open"]=0
    cut=CUTOFF.strftime("%Y-%m-%d"); ih["dpd"]=(CUTOFF-pd.to_datetime(ih.due_date)).dt.days
    buckets={"Not yet due":ih.dpd<=0,"1-30 days":(ih.dpd>0)&(ih.dpd<=30),"31-60 days":(ih.dpd>30)&(ih.dpd<=60),"Over 60 days":ih.dpd>60}
    ageing=pd.DataFrame([dict(bucket=k, open_PKR=round(ih.loc[v,"open"].sum())) for k,v in buckets.items()]); ageing.to_csv(OUT/"payables_ageing.csv",index=False)
    p=pa.merge(ph[["payment_id","payment_date"]]).merge(ih[["invoice_id","invoice_date","due_date"]])
    p["dtp"]=(pd.to_datetime(p.payment_date)-pd.to_datetime(p.invoice_date)).dt.days
    dtp=float((p.dtp*p.allocated_amount_PKR).sum()/p.allocated_amount_PKR.sum())
    ontime=float((p.loc[p.payment_date<=(pd.to_datetime(p.due_date)+pd.Timedelta(days=7)).dt.strftime("%Y-%m-%d"),"allocated_amount_PKR"].sum())/p.allocated_amount_PKR.sum())
    last90=ih[ih.invoice_date>(CUTOFF-pd.Timedelta(days=90)).strftime("%Y-%m-%d")].gross_amount_PKR.sum()
    dpo=float(ih["open"].sum()/(last90/90))

    el=f[f.otif_eligible==1]; live=f[f.line_status!="Cancelled"]
    contractable=live[live.contract_available==True]
    K=dict(po_lines=len(f), ordered_value=float(f.ordered_value_PKR.sum()), open_commitment=float(f.open_commitment_PKR.sum()),
        accepted_value=float(f.accepted_value_PKR.sum()), invoiced_net=float(f.invoiced_net_PKR.sum()), invoiced_gross=float(f.invoiced_gross_PKR.sum()),
        notes=float(f.credit_debit_note_PKR.sum()), paid=float(f.paid_PKR.sum()), open_payable=float(f.open_payable_PKR.sum()), overdue=float(f.overdue_PKR.sum()),
        negotiated_saving=float(f.negotiated_saving_PKR.sum()), negotiated_on_billed=float(f.negotiated_on_billed_PKR.sum()), realised_saving=float(f.realised_saving_PKR.sum()),
        leakage=float(f.total_leakage_PKR.sum()), leakage_invoice=float(f.invoice_leakage_PKR.sum()), leakage_offcontract=float(f.offcontract_premium_PKR.sum()),
        discount_missed=float(f.discount_missed_PKR.sum()), ppv=float(f.ppv_PKR.sum()), ppv_fx=float(f.ppv_fx_PKR.sum()),
        otif_pct=100*float(el.otif.mean()), on_time_pct=100*float(el.on_time.mean()), in_full_pct=100*float(el.in_full.mean()),
        acceptance_pct=100*float((f.rejected_quantity==0)[f.received_quantity>0].mean()),
        contract_compliance_pct=100*float(contractable.loc[contractable.sourcing_method=="CONTRACT_CALLOFF","ordered_value_PKR"].sum()/contractable.ordered_value_PKR.sum()),
        pr_approval_days=float(f.pr_approval_days.mean()), pr_to_po_days=float(f.pr_to_po_days.mean()), po_to_receipt_days=float(f.po_to_receipt_days.mean()),
        mismatch_pct=100*float((f.exception_count>0)[f.billed_quantity>0].mean()), open_exceptions=int((exc.status=="Open").sum()), open_exception_value=float(f.open_exception_PKR.sum()),
        ncr=len(ncr), ncr_open=int((ncr.status!="Closed").sum()), ncr_response_days=float(ncr.resp_days.mean()),
        ncr_resolution_days=float((pd.to_datetime(ncr.resolution_date)-pd.to_datetime(ncr.ncr_date)).dt.days.mean()),
        days_to_pay=dtp, paid_within_week_of_due_pct=100*ontime, dpo=dpo,
        hhi_all=conc[0]["HHI"], hhi_api=[c for c in conc if c["category"]=="Imported API/premix"][0]["HHI"],
        annual_leakage=leak, packs_year=packs)
    cur_t=portfolio(mats,packs,cur,BASE_SC,False,leak,ind); rec_t=portfolio(mats,packs,opt,BASE_SC,True,leak,ind)
    K.update(plan_current_cost=cur_t["total"], plan_rec_cost=rec_t["total"], plan_saving=cur_t["total"]-rec_t["total"],
             plan_current_avail=cur_t["availability_pct"], plan_rec_avail=rec_t["availability_pct"], plan_extra_stock=rec_t["ss_value"]-cur_t["ss_value"],
             plan_extra_purchase=rec_t["purchase"]-cur_t["purchase"], plan_extra_holding=rec_t["holding"]-cur_t["holding"], plan_extra_qual=rec_t["qualification"]-cur_t["qualification"],
             plan_lost_margin_avoided=cur_t["lost_margin"]-rec_t["lost_margin"], plan_leak_avoided=rec_t["avoided_leakage"], plan_control_cost=CONTROL_COST,
             plan_quality_saved=cur_t["quality"]-rec_t["quality"])
    json.dump(dict(kpi=K, lp=lp_info), open(OUT/"results.json","w"), indent=1)
    pd.DataFrame([dict(kpi=k, value=v) for k,v in K.items()]).to_csv(OUT/"kpi_summary.csv",index=False)
    for k,v in K.items(): print(f"{k:28s} {v:,.2f}")
    print(pol[["item_id","current_alt_share","recommended_alt_share","current_safety_days","recommended_safety_days","saving_PKR","current_short_days","recommended_short_days"]].to_string())
    print(scen[["code","plan","annual_cost_PKR","material_availability_pct","changed_materials"]].to_string())
    print(pd.DataFrame(rev).to_string()); print(lp_info); print(lp[["item_id","role","optimal_share","current_share"]].T.to_string() if False else "")
    print(card.head(12)[["supplier_id","spend_share_pct","otif_pct","score","supply_risk_index","segment"]].to_string())

if __name__=="__main__": main()
