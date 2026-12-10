"""Synthetic source-to-pay generator (seed 42). Every transaction is SYNTHETIC.
Events dated after the cut-off are not recorded, which leaves realistic open cases."""
import numpy as np, pandas as pd
from params import *

rng = np.random.default_rng(SEED)
D = pd.Timedelta
def days(x): return pd.Timedelta(days=int(x))
def U(a,b): return float(rng.uniform(a,b))
def chance(p): return rng.random() < p
def pick(seq): return seq[int(rng.integers(len(seq)))]
def seen(d): return d if (d is not None and d <= CUTOFF) else pd.NaT

def fx_series(anchor):
    idx = pd.period_range("2024-09","2027-06",freq="M")
    s = pd.Series({pd.Period(k,"M"):v for k,v in anchor.items()}).reindex(idx).astype(float)
    return s.interpolate().ffill().bfill().round(2)
FX = {"PKR":None, "USD":fx_series(FX_USD), "EUR":fx_series(FX_EUR)}
def fx(cur, d): return 1.0 if cur=="PKR" else float(FX[cur][pd.Period(d,"M")])

def items_table():
    mm = pd.read_csv(UP/"material_master.csv")
    rows=[]
    for _,r in mm.iterrows():
        cat = {"Imported API/premix":"Imported API/premix","Local excipient/mineral":"Local excipient/mineral",
               "Packaging":"Packaging","MRO spare (intermittent)":"MRO spares"}[r.material_class]
        rows.append(dict(item_id=r.component_id, item_name=r.component_name, record_type="SPARE" if r.component_id=="M11" else "MATERIAL",
            category=cat, uom=r.uom, std_price_PKR=float(r.unit_cost_PKR), equipment_id="EQ03" if r.component_id=="M11" else "",
            criticality=r.criticality, typical_qty=1, freq=0, promised_lead_time_days=DIRECT[r.component_id][1],
            lot_multiple=r.lot_multiple, moq=r.MOQ, in_product_bom=r.component_id!="M11"))
    kinds={"MRO spares":"SPARE","Plant consumables":"CONSUMABLE","Lab consumables":"CONSUMABLE","Outsourced services":"SERVICE"}
    for cat,(lst,_,_) in INDIRECT.items():
        for i,n,u,p,eq,cr,q,f,lt in lst:
            rows.append(dict(item_id=i,item_name=n,record_type=kinds[cat],category=cat,uom=u,std_price_PKR=float(p),equipment_id=eq or "",
                criticality=cr,typical_qty=q,freq=f,promised_lead_time_days=lt,lot_multiple=1,moq=1,in_product_bom=False))
    return pd.DataFrame(rows)

def main():
    items = items_table(); IT = items.set_index("item_id").to_dict("index")
    prod = pd.read_csv(UP/"plant_production_daily.csv", parse_dates=["date"])
    pm = prod[(prod.date>=START)&(prod.date<=CUTOFF)].groupby(prod.date.dt.to_period("M"))["production_packs_baseline"].sum()
    avg_pm = float(pm.tail(12).mean())
    bom = pd.read_csv(DATA/"product_bom.csv"); NET = dict(zip(bom.component_id, bom.net_requirement))

    # ---------- supplier-item catalogue ----------
    catalogue = {}          # item -> [primary, alternate, ...]
    primary = dict(zip(pd.read_csv(UP/"material_master.csv").component_id, pd.read_csv(UP/"material_master.csv").supplier_id))
    for m,v in DIRECT.items(): catalogue[m] = [primary[m], v[2]]
    for cat,(lst,_,sups) in INDIRECT.items():
        for k,r in enumerate(lst):
            a = sups[k % len(sups)]; b = sups[(k+3) % len(sups)]; c = sups[(k+5) % len(sups)]
            catalogue[r[0]] = list(dict.fromkeys([a,b,c]))
    # target prices in PKR terms at signing; import contracts are quoted in foreign currency (landed equivalent)
    contracted = [m for m in DIRECT if m!="M11"]
    for cat,(lst,_,_) in INDIRECT.items():
        share = {"MRO spares":.40,"Plant consumables":.69,"Lab consumables":.5,"Outsourced services":.78}[cat]
        contracted += [r[0] for k,r in enumerate(lst) if ((k*0.618)%1) < share]
    periods = [(1, START, pd.Timestamp("2025-11-30")), (2, pd.Timestamp("2025-12-01"), CUTOFF)]

    rfqs, bids, evals, awards, contracts = [], [], [], [], []
    def run_rfq(item, d, method, qty, bidders, incumbent=None, purpose="Spot buy", force=None):
        rid = f"RFQ-{len(rfqs)+1:05d}"; close = d + days(rng.integers(5,13) if purpose=="Spot buy" else rng.integers(18,30))
        it = IT[item]; rows=[]
        for s in bidders:
            sv = SUP[s]; cur = sv[3]
            disc = U(.02,.075) if purpose!="Spot buy" else U(-.05,.07)
            price_pkr = it["std_price_PKR"]*sv[12]*(1-disc)
            tech = min(98, max(48, 92 - 380*sv[7] - 25*max(0,sv[5]-.9) + rng.normal(0,4) + (4 if s==incumbent else 0)))
            rows.append(dict(bid_id=f"BID-{len(bids)+len(rows)+1:06d}", rfq_id=rid, supplier_id=s, item_id=item,
                bid_date=close-days(rng.integers(0,4)), bid_currency=cur, bid_unit_price=round(price_pkr/fx(cur,d),4),
                fx_rate_at_bid=fx(cur,d), bid_unit_price_PKR=round(price_pkr,2), offered_lead_time_days=int(round(it["promised_lead_time_days"]*U(.9,1.15))),
                offered_payment_terms_days=sv[4], validity_days=int(pick([30,45,60,90])), technically_compliant=bool(tech>=60), _tech=round(float(tech),1)))
        comp = [r for r in rows if r["technically_compliant"]] or rows
        low = min(r["bid_unit_price_PKR"] for r in comp)
        for r in rows:
            r["_com"] = round(100*low/r["bid_unit_price_PKR"],1); r["_tot"] = round(.6*r["_tech"]+.4*r["_com"],2)
        order = sorted(rows, key=lambda r:(-r["technically_compliant"], -r["_tot"]))
        win = next((r for r in rows if r["supplier_id"]==force), order[0])
        for rank,r in enumerate(order,1):
            evals.append(dict(evaluation_id=f"EVL-{len(evals)+1:06d}", rfq_id=rid, bid_id=r["bid_id"], supplier_id=r["supplier_id"],
                technical_score=r.pop("_tech"), commercial_score=r.pop("_com"), total_score=r.pop("_tot"), rank=rank,
                evaluation_date=close+days(rng.integers(1,6)), evaluator_role="Sourcing committee" if purpose!="Spot buy" else "Buyer"))
        bids.extend(rows)
        ad = close+days(rng.integers(3,9))
        why = ("Single response / single source" if len(rows)==1 else
               "Highest combined technical and commercial score" if win is order[0] else
               "Validated incumbent retained: source change needs re-qualification")
        aw = f"AWD-{len(awards)+1:05d}"
        awards.append(dict(award_id=aw, rfq_id=rid, bid_id=win["bid_id"], supplier_id=win["supplier_id"], item_id=item, award_date=ad,
            awarded_unit_price_PKR=win["bid_unit_price_PKR"], baseline_unit_price_PKR=it["std_price_PKR"], awarded_quantity=qty,
            negotiated_saving_PKR=round((it["std_price_PKR"]-win["bid_unit_price_PKR"])*qty,0),
            lowest_compliant_bid=bool(win["bid_unit_price_PKR"]<=low+1e-9), top_scored=bool(win is order[0]), justification=why))
        rfqs.append(dict(rfq_id=rid, item_id=item, category=it["category"], issue_date=d, close_date=close, sourcing_method=method,
            purpose=purpose, suppliers_invited=len(bidders)+int(rng.integers(0,3)) if len(bidders)>1 else 1, bids_received=len(rows), rfq_quantity=qty,
            uom=it["uom"], bom_id=BOM_ID, bom_version=BOM_VERSION, status="Awarded", award_id=aw))
        return rid, aw, win

    # annual estimated quantities
    annual = {m: (avg_pm*12*NET[m]) for m in NET}; annual["M11"]=3
    nlines_ind = 8700
    tot_f = {c: sum(r[7] for r in l) for c,(l,_,_) in INDIRECT.items()}
    for cat,(lst,sh,_) in INDIRECT.items():
        for r in lst: annual[r[0]] = nlines_ind*sh/2*r[7]/tot_f[cat]*r[6]

    CON = {}   # (item, period) -> contract row
    for item in contracted:
        it = IT[item]; inc = catalogue[item][0]
        winners = {}
        for p,a,b in periods:
            cands = catalogue[item]
            rid,aw,win = run_rfq(item, a-days(rng.integers(55,75)), "Contract tender" , round(annual[item]), cands,
                                 incumbent=inc, purpose="Annual contract", force=inc)
            sv = SUP[inc]; cur=sv[3]; sign = a-days(10)
            thr = (it["typical_qty"] if item not in DIRECT else max(it["lot_multiple"], round(annual[item]/12/max(DIRECT[item][0],1)/it["lot_multiple"])*it["lot_multiple"]))
            c = dict(contract_id=f"CTR-{len(contracts)+1:04d}", supplier_id=inc, item_id=item, award_id=aw, valid_from=a, valid_to=b,
                currency=cur, contract_unit_price=round(win["bid_unit_price_PKR"]/fx(cur,sign),4), fx_rate_at_signing=fx(cur,sign),
                contract_unit_price_PKR=win["bid_unit_price_PKR"], volume_discount_threshold_qty=float(thr),
                volume_discount_pct=float(pick([1.5,2.0,2.5,3.0])), payment_terms_days=sv[4], promised_lead_time_days=it["promised_lead_time_days"],
                incoterm="CIF Karachi" if cur!="PKR" else "Delivered Korangi", annual_quantity_estimate=round(annual[item]),
                bom_version=BOM_VERSION, status="Expired" if b<CUTOFF else "Active")
            contracts.append(c); CON[(item,p)] = c

    # ---------- demand for purchases (needs) ----------
    needs = []   # item, qty, need_date, issue_date, priority, source
    mean_prod = avg_pm
    for item,(nrel,lt,alt,alt_share) in DIRECT.items():
        first, last = START+days(lt+7), CUTOFF+days(lt+7)
        if item=="M11":
            for k in range(7):
                nd = first + days(k*104 + rng.integers(-12,12))
                needs.append((item,1,min(nd,last),"Normal","Tool-life forecast"))
            continue
        carry=0.0
        for m in pd.period_range(first.to_period("M"), last.to_period("M"), freq="M"):
            lo,hi = max(first,m.start_time), min(last,m.end_time.normalize())
            if hi<lo: continue
            frac = ((hi-lo).days+1)/m.days_in_month
            need = float(pm.get(m, mean_prod))*NET[item]*1.015*frac
            n = max(1,int(round(nrel*frac))) if nrel>=1 else 1
            for k in range(n):
                carry += need/n
                lot = IT[item]["lot_multiple"]
                q = np.floor(carry/lot + .5)*lot
                if q<=0: continue
                carry -= q
                nd = lo+days(int((k+.5)*((hi-lo).days+1)/n))
                needs.append((item,float(q),nd,"Normal","MRP from BOM"))
    n_direct = len(needs)
    n_ind = N_PO_LINES - n_direct
    months = pd.period_range(START.to_period("M"), CUTOFF.to_period("M"), freq="M")
    counts = {c:int(round(n_ind*sh)) for c,(l,sh,_) in INDIRECT.items()}
    counts["Plant consumables"] += n_ind-sum(counts.values())
    season = np.array([1.0 + (.18 if m.month in (12,1) else .10 if m.month in (2,3) else -.08 if m.month in (6,7) else 0) for m in months])
    for cat,(lst,_,_) in INDIRECT.items():
        w = np.array([r[7] for r in lst],float); w/=w.sum()
        for _ in range(counts[cat]):
            r = lst[rng.choice(len(lst),p=w)]
            m = months[rng.choice(len(months),p=season/season.sum())]
            issue = m.start_time + days(rng.integers(0,m.days_in_month))
            q = max(1, int(round(r[6]*rng.lognormal(0,.35)))) if r[6]>1 else 1
            urgent = chance(.14 if cat=="MRO spares" else .04)
            lt = max(2,int(round(r[8]*(.6 if urgent else 1))))
            src = "Breakdown request" if (urgent and cat=="MRO spares") else {"MRO spares":"Maintenance plan","Plant consumables":"Min-max replenishment",
                   "Lab consumables":"QA lab request","Outsourced services":"Service schedule"}[cat]
            needs.append((r[0], float(q), issue+days(lt+int(rng.integers(0,5))), "Urgent" if urgent else "Normal", src))

    # ---------- supplier choice, price, dates ----------
    spot_cache = {}
    lines=[]
    def issue_of(n):
        item,qty,need,prio,src = n
        lt = IT[item]["promised_lead_time_days"] if prio=="Normal" else max(2,int(round(IT[item]["promised_lead_time_days"]*.6)))
        d = need-days(lt+(7 if item in DIRECT else 2))
        if item not in DIRECT and prio=="Normal":          # buyers batch routine orders on Mondays and Thursdays
            d = d-days(min((d.weekday()-0)%7, (d.weekday()-3)%7))
        return min(max(d, START), CUTOFF)
    needs.sort(key=lambda n:(issue_of(n), n[0]))
    for item,qty,need,prio,src in needs:
        it = IT[item]; direct = item in DIRECT
        lt = it["promised_lead_time_days"] if prio=="Normal" else max(2,int(round(it["promised_lead_time_days"]*.6)))
        issue = issue_of((item,qty,need,prio,src))
        p = 1 if issue<=periods[0][2] else 2
        con = CON.get((item,p)); cont_flag = con is not None
        cands = catalogue[item]
        rfq_id = award_id = contract_id = ""
        disc_agreed = 0.0
        if direct and item!="M11" and chance(DIRECT[item][3]):
            sup = DIRECT[item][2]; method = "APPROVED_ALTERNATE"
        elif con is not None:
            off = 0.004 if direct else {"MRO spares":.17,"Plant consumables":.09,"Lab consumables":.11,"Outsourced services":.05}[it["category"]]
            if prio=="Urgent": off = min(.6, off*2.6)
            if chance(off):
                sup = pick(cands[1:] or cands); method = "OFF_CONTRACT"
            else:
                sup = con["supplier_id"]; method = "CONTRACT_CALLOFF"
        elif prio=="Urgent" or (it["criticality"]=="High" and chance(.22)) or len(cands)==1 or item=="M11" and chance(.5):
            sup = cands[0]; method = "DIRECT_AWARD"
        else:
            method = "SPOT_RFQ"
            key = item
            c = spot_cache.get(key)
            if c is None or (issue-c[3]).days>90:
                k = int(rng.choice([1,2,3],p=[.12,.33,.55])); bidders = list(rng.choice(cands, size=min(k,len(cands)), replace=False))
                rid,aw,win = run_rfq(item, issue-days(rng.integers(14,24)), "Limited RFQ", round(qty*max(2,annual[item]/it["typical_qty"]/10 if it["typical_qty"] else 2)), [str(b) for b in bidders])
                c = (rid,aw,win,issue); spot_cache[key]=c
            rfq_id,award_id = c[0],c[1]; sup = c[2]["supplier_id"]
        sv = SUP[sup]; cur = sv[3]; rate = fx(cur,issue)
        if method=="CONTRACT_CALLOFF":
            contract_id = con["contract_id"]; unit_cur = con["contract_unit_price"]; terms = con["payment_terms_days"]
            if qty>=con["volume_discount_threshold_qty"]: disc_agreed = con["volume_discount_pct"]
        elif method=="SPOT_RFQ":
            win = spot_cache[item][2]; unit_cur = win["bid_unit_price"]; terms = sv[4]
            if chance(.25): disc_agreed = 1.0
        else:
            prem = {"APPROVED_ALTERNATE":U(-.01,.02),"OFF_CONTRACT":U(.06,.16),"DIRECT_AWARD":U(.03,.13)}[method]
            if prio=="Urgent": prem += U(.03,.08)
            drift = 1+.004*((issue-START).days/30)
            ref = it["std_price_PKR"]*sv[12]*(1+prem)*(drift if cur=="PKR" else 1)
            unit_cur = ref/fx(cur, START); terms = sv[4]
        unit_cur = round(float(unit_cur),4)
        price = round(unit_cur*rate,2)
        lines.append(dict(item_id=item, qty=float(qty), need=need, issue=issue, priority=prio, req_source=src, supplier_id=sup, method=method,
            contract_id=contract_id, rfq_id=rfq_id, award_id=award_id, contract_available=cont_flag, currency=cur, unit_price_cur=unit_cur,
            fx=rate, unit_price_PKR=price, disc_agreed=float(disc_agreed), terms=int(terms), lt=int(lt),
            contract_price_PKR=round(con["contract_unit_price"]*fx(con["currency"],issue),2) if con is not None else np.nan))
    assert len(lines)==N_PO_LINES, len(lines)
    lines.sort(key=lambda l:(l["issue"], l["supplier_id"], l["item_id"]))

    # ---------- PO headers, approvals, PRs ----------
    po_h, po_l, po_app, pr_h, pr_l, pr_app = [], [], [], [], [], []
    def approval_levels(v):
        return ["Department Head"] + (["Procurement Manager"] if v>100_000 else []) + (["Finance Director"] if v>750_000 else [])
    DEPT = {"Imported API/premix":"DEP-SCP","Local excipient/mineral":"DEP-SCP","Packaging":"DEP-SCP","MRO spares":"DEP-ENG",
            "Plant consumables":"DEP-PRD","Lab consumables":"DEP-QA","Outsourced services":"DEP-ENG"}
    groups={}
    for l in lines:
        groups.setdefault((l["issue"], l["supplier_id"], DEPT[IT[l["item_id"]]["category"]], l["priority"]), []).append(l)
    for (issue,sup,dept,prio), grp in groups.items():
        po_id = f"PO-{len(po_h)+1:06d}"; pr_id = f"PR-{len(pr_h)+1:06d}"
        value = sum(l["qty"]*l["unit_price_PKR"] for l in grp)
        slow = 1.0 + (.5 if issue.month in (6,12) else 0)
        fast = .45 if prio=="Urgent" else 1.0
        po_wait = int(round(rng.gamma(1.4,.8)*fast))
        po_appr = issue - days(0 if chance(.75) else 1); po_create = po_appr - days(po_wait)
        sourcing = {"SPOT_RFQ":rng.integers(3,9),"DIRECT_AWARD":rng.integers(1,4),"OFF_CONTRACT":rng.integers(1,3)}.get(grp[0]["method"],0)
        pr_final = po_create - days(int(round(sourcing*fast)) + int(rng.integers(0,2)))
        lv = approval_levels(value)
        waits = [int(round(rng.gamma({"Department Head":1.3,"Procurement Manager":1.5,"Finance Director":2.4}[x], 1.1)*slow*fast)) for x in lv]
        pr_date = pr_final - days(sum(waits))
        pr_h.append(dict(pr_id=pr_id, site_id=SITE_ID, department_id=dept, pr_date=pr_date, priority=prio, requester_role={"DEP-SCP":"Supply planner","DEP-ENG":"Maintenance engineer","DEP-PRD":"Production supervisor","DEP-QA":"QA analyst"}[dept],
            requirement_source=grp[0]["req_source"], pr_estimated_value_PKR=0.0, status="Converted to PO", final_approval_date=pr_final))
        t = pr_date
        for k,(who,w) in enumerate(zip(lv,waits),1):
            t = t+days(w)
            pr_app.append(dict(pr_approval_id=f"PRA-{len(pr_app)+1:06d}", pr_id=pr_id, approval_level=k, approver_role=who, action="Approved", action_date=t, days_in_step=w))
        est=0.0
        po_h.append(dict(po_id=po_id, supplier_id=sup, site_id=SITE_ID, department_id=dept, po_create_date=po_create, po_approval_date=po_appr, po_issue_date=issue,
            currency=grp[0]["currency"], fx_rate=grp[0]["fx"], payment_terms_days=grp[0]["terms"], incoterm="CIF Karachi" if grp[0]["currency"]!="PKR" else "Delivered Korangi",
            buyer_role="Buyer "+pick("ABCD"), priority=prio, po_status="", po_value_PKR=round(value,2)))
        po_app.append(dict(po_approval_id=f"POA-{len(po_app)+1:06d}", po_id=po_id, approval_level=1, approver_role="Procurement Manager", action="Approved", action_date=po_appr, approved_value_PKR=round(value,2)))
        if value>1_000_000:
            po_app.append(dict(po_approval_id=f"POA-{len(po_app)+1:06d}", po_id=po_id, approval_level=2, approver_role="Plant Director", action="Approved", action_date=po_appr, approved_value_PKR=round(value,2)))
        for n,l in enumerate(grp,1):
            it=IT[l["item_id"]]
            prl = f"PRL-{len(pr_l)+1:06d}"; pol = f"POL-{len(po_l)+1:06d}"
            req_by = max(l["need"], pr_date+days(2))
            promised = issue+days(l["lt"])
            pr_l.append(dict(pr_line_id=prl, pr_id=pr_id, line_no=n, item_id=l["item_id"], component_id=l["item_id"], bom_id=BOM_ID, bom_version=BOM_VERSION,
                equipment_id=it["equipment_id"], pr_quantity=l["qty"], uom=it["uom"], required_by_date=req_by, estimated_unit_price_PKR=it["std_price_PKR"], line_status="Converted"))
            est += l["qty"]*it["std_price_PKR"]
            po_l.append(dict(po_line_id=pol, po_id=po_id, line_no=n, pr_line_id=prl, item_id=l["item_id"], bom_id=BOM_ID, bom_version=BOM_VERSION,
                ordered_quantity=l["qty"], uom=it["uom"], unit_price_currency=l["unit_price_cur"], currency=l["currency"], fx_rate=l["fx"], unit_price_PKR=l["unit_price_PKR"],
                standard_price_PKR=it["std_price_PKR"], contract_price_PKR=l["contract_price_PKR"], agreed_discount_pct=l["disc_agreed"],
                line_value_PKR=round(l["qty"]*l["unit_price_PKR"]*(1-l["disc_agreed"]/100),2), sourcing_method=l["method"], contract_id=l["contract_id"],
                rfq_id=l["rfq_id"], award_id=l["award_id"], contract_available=l["contract_available"], promised_date=promised, line_status=""))
        pr_h[-1]["pr_estimated_value_PKR"]=round(est,2)

    # open / rejected / cancelled requisitions (never became a PO)
    for k in range(260):
        cat = pick(list(INDIRECT)); lst = INDIRECT[cat][0]
        state = rng.choice(["Pending approval","Approved - awaiting PO","Rejected","Cancelled"],p=[.30,.27,.28,.15])
        d = CUTOFF-days(rng.integers(0,18)) if state in ("Pending approval","Approved - awaiting PO") else START+days(rng.integers(0,700))
        pr_id=f"PR-{len(pr_h)+1:06d}"; r=pick(lst); q=max(1,int(round(r[6]*rng.lognormal(0,.3))))
        fin = d+days(rng.integers(1,6))
        pr_h.append(dict(pr_id=pr_id, site_id=SITE_ID, department_id=DEPT[cat], pr_date=d, priority="Urgent" if chance(.1) else "Normal", requester_role="Requester",
            requirement_source="Manual request", pr_estimated_value_PKR=round(q*r[3],2), status=str(state),
            final_approval_date=pd.NaT if state in ("Pending approval",) or fin>CUTOFF else fin))
        if state=="Approved - awaiting PO" and fin>CUTOFF: pr_h[-1]["status"]="Pending approval"
        action = {"Rejected":"Rejected","Pending approval":"Pending"}.get(pr_h[-1]["status"],"Approved")
        pr_app.append(dict(pr_approval_id=f"PRA-{len(pr_app)+1:06d}", pr_id=pr_id, approval_level=1, approver_role="Department Head", action=action,
            action_date=pd.NaT if action=="Pending" else min(fin,CUTOFF), days_in_step=np.nan if action=="Pending" else (min(fin,CUTOFF)-d).days))
        pr_l.append(dict(pr_line_id=f"PRL-{len(pr_l)+1:06d}", pr_id=pr_id, line_no=1, item_id=r[0], component_id=r[0], bom_id=BOM_ID, bom_version=BOM_VERSION,
            equipment_id=r[4] or "", pr_quantity=float(q), uom=r[2], required_by_date=d+days(r[8]+6), estimated_unit_price_PKR=float(r[3]),
            line_status=pr_h[-1]["status"]))

    # ---------- receipts, quality, NCR ----------
    H = {p["po_id"]:p for p in po_h}
    asn, grn_raw, comms = [], [], []
    dis = [(s,pd.Timestamp(a),pd.Timestamp(b),x) for s,a,b,x in DISRUPT]
    for l in po_l:
        h=H[l["po_id"]]; s=h["supplier_id"]; sv=SUP[s]; issue=h["po_issue_date"]; lt=(l["promised_date"]-issue).days
        cancelled = chance(.006)
        l["_cancel"]=cancelled
        if cancelled: continue
        extra = sum(x for sup,a,b,x in dis if sup==s and a<=l["promised_date"]<=b+days(20))
        extra *= U(.6,1.2)
        ratio = sv[5]*(1.04 if h["priority"]=="Urgent" else 1)*(1.05 if l["promised_date"].month in (1,8) else 1)
        arrive = issue+days(max(1, int(round(lt*ratio*rng.lognormal(-sv[6]**2/2, sv[6])+extra))))
        q=l["ordered_quantity"]; parts=[(arrive,q)]
        discrete = l["uom"] not in ("kg","litre")
        if chance(sv[8]) and q>=2 and l["item_id"][:2]!="SV":
            f=U(.5,.85); q1 = max(1,round(q*f)) if discrete else round(q*f,1)
            if q-q1>0:
                parts=[(arrive,q1)]
                if not chance(.05):
                    parts.append((arrive+days(rng.integers(3,16)), round(q-q1,3)))
                else: l["_short"]=True
        for d,qq in parts:
            imp = l["currency"]!="PKR"
            mode = "Service" if l["item_id"].startswith("SV") else (("Air" if lt<30 else "Sea") if imp else "Road")
            transit = {"Air":int(rng.integers(4,9)),"Sea":int(rng.integers(18,30)),"Road":int(rng.integers(1,3)),"Service":0}[mode]
            ship = max(issue, d-days(transit))
            if ship<=CUTOFF and mode!="Service":
                asn.append(dict(asn_id=f"ASN-{len(asn)+1:06d}", po_id=l["po_id"], po_line_id=l["po_line_id"], supplier_id=s, ship_date=ship, expected_arrival_date=d if d<=CUTOFF else max(d, CUTOFF+days(1)),
                    shipped_quantity=qq, uom=l["uom"], transport_mode=mode, port_of_entry="Port Qasim" if mode=="Sea" else ("Karachi airport" if mode=="Air" else ""),
                    customs_clearance_days=int(rng.integers(2,8)) if imp else 0, shipment_status="Delivered" if d<=CUTOFF else "In transit"))
            if d<=CUTOFF:
                grn_raw.append(dict(po_line_id=l["po_line_id"], po_id=l["po_id"], supplier_id=s, grn_date=d, received_quantity=qq, uom=l["uom"],
                    asn_id=asn[-1]["asn_id"] if mode!="Service" else "", item_id=l["item_id"]))
        if (arrive-l["promised_date"]).days>4 and l["promised_date"]+days(2)<=CUTOFF and chance(.55):
            comms.append(dict(supplier_id=s, po_line_id=l["po_line_id"], ncr_id="", comm_date=l["promised_date"]+days(rng.integers(1,4)), direction="Outbound",
                channel=pick(["Email","Phone","Supplier portal"]), subject="Delivery follow-up", message_summary="Promised date passed; revised dispatch date requested."))
    grn_raw.sort(key=lambda r:(r["grn_date"], r["supplier_id"]))
    grn_h, grn_l, insp, ncr = [], [], [], []
    hk={}
    DEFECT = {"Imported API/premix":[("ASSAY","Assay result outside specification limit on incoming test."),("MOIST","Loss on drying above limit; drum liner compromised."),("COA","Certificate of analysis does not match batch label.")],
     "Local excipient/mineral":[("PSD","Particle size distribution outside agreed range."),("CONTAM","Foreign particles observed during sampling."),("PACK","Torn bags and wet outer packaging on arrival.")],
     "Packaging":[("DIM","Neck finish dimension out of tolerance; capping failures likely."),("PRINT","Print registration and shade variation against approved artwork."),("SEAL","Induction liner fails seal-integrity test.")],
     "MRO spares":[("DIM","Part dimensions do not match drawing; will not fit assembly."),("FUNC","Component failed bench test on receipt."),("WRONG","Wrong part number supplied.")],
     "Plant consumables":[("DAMAGE","Cartons crushed in transit; contents unusable."),("SPEC","Grade supplied differs from specification.")],
     "Lab consumables":[("EXPIRY","Remaining shelf life below agreed minimum."),("DAMAGE","Bottle seal broken on arrival.")],
     "Outsourced services":[("REPORT","Service report incomplete; calibration or test evidence missing."),("REWORK","Fault recurred within one week; job needs to be redone.")]}
    RESP = {"ASSAY":("Retest of retained sample confirms deviation in one blending batch.","Add in-process assay check before release; replace batch."),
        "MOIST":("Liner supplier changed without notice.","Revert to approved liner and add desiccant; replace affected drums."),
        "COA":("Documentation clerk attached the previous batch certificate.","Electronic COA linked to batch number."),
        "PSD":("Mill screen worn beyond limit.","Replace screen and add sieve test per lot."),"CONTAM":("Bag-filling area housekeeping lapse.","Line clearance checklist and covered filling."),
        "PACK":("Loads were not shrink-wrapped.","Shrink-wrap and closed-body truck."),"DIM":("Mould or tool wear caused drift.","Tool refurbishment and first-article inspection."),
        "PRINT":("Ink viscosity not controlled during run.","Approved shade card at line; hourly checks."),"SEAL":("Liner lot from new sub-supplier.","Revert sub-supplier and test each lot."),
        "FUNC":("Component damaged during bench assembly.","Pre-dispatch functional test."),"WRONG":("Picking error at warehouse.","Barcode verification at dispatch."),
        "DAMAGE":("Poor stacking in transit.","Stronger outer cartons and stacking limit."),"SPEC":("Substitute grade shipped without approval.","No substitution without written approval."),
        "EXPIRY":("Old stock allocated first.","Minimum 70% shelf life rule at dispatch."),"REPORT":("Technician did not upload evidence.","Job cannot close without attachments."),
        "REWORK":("Root cause not isolated on first visit.","Senior technician sign-off and repeat check.")}
    L = {l["po_line_id"]:l for l in po_l}
    for r in grn_raw:
        key=(r["grn_date"],r["supplier_id"])
        if key not in hk:
            gid=f"GRN-{len(grn_h)+1:06d}"; hk[key]=gid
            grn_h.append(dict(grn_id=gid, supplier_id=r["supplier_id"], site_id=SITE_ID, grn_date=r["grn_date"], received_by_role="Stores officer", delivery_note_no=f"DN-{len(grn_h)+1:06d}"))
        glid=f"GRL-{len(grn_l)+1:06d}"; l=L[r["po_line_id"]]; cat=IT[r["item_id"]]["category"]; s=r["supplier_id"]
        grn_l.append(dict(grn_line_id=glid, grn_id=hk[key], po_id=r["po_id"], po_line_id=r["po_line_id"], asn_id=r["asn_id"], item_id=r["item_id"], received_quantity=r["received_quantity"], uom=r["uom"]))
        qa_lead = int(rng.integers(2,7)) if cat in ("Imported API/premix","Local excipient/mineral","Packaging") else int(rng.integers(0,3))
        idate = r["grn_date"]+days(qa_lead)
        q=r["received_quantity"]; discrete = r["uom"] not in ("kg","litre")
        if idate>CUTOFF:
            insp.append(dict(inspection_id=f"QI-{len(insp)+1:06d}", grn_line_id=glid, po_line_id=r["po_line_id"], inspection_type="Service acceptance" if cat=="Outsourced services" else "Incoming QA",
                inspection_date=pd.NaT, inspected_quantity=0.0, accepted_quantity=0.0, rejected_quantity=0.0, pending_quantity=q, result="Pending", defect_code=""))
            continue
        rej=0.0; code=""
        if chance(sv_r(s)):
            frac = 1.0 if (chance(.25) or q<2 and discrete) else U(.04,.30)
            rej = float(max(1,round(q*frac))) if discrete else round(q*frac,2)
            rej=min(rej,q); code,narr = DEFECT[cat][int(rng.integers(len(DEFECT[cat])))]
        res = "Accepted" if rej==0 else ("Rejected" if rej>=q else "Partially rejected")
        insp.append(dict(inspection_id=f"QI-{len(insp)+1:06d}", grn_line_id=glid, po_line_id=r["po_line_id"], inspection_type="Service acceptance" if cat=="Outsourced services" else "Incoming QA",
            inspection_date=idate, inspected_quantity=q, accepted_quantity=round(q-rej,3), rejected_quantity=rej, pending_quantity=0.0, result=res, defect_code=code))
        if rej>0:
            nid=f"NCR-{len(ncr)+1:05d}"
            informed = idate+days(rng.integers(0,3)); ack = informed+days(rng.integers(0,4)); resp = informed+days(max(1,int(round(rng.gamma(3,SUP[s][11]/3)))))
            ack=min(ack,resp); resolved = resp+days(rng.integers(5,40 if SUP[s][3]!="PKR" else 22))
            rt, ca = RESP[code]
            status = "Closed" if resolved<=CUTOFF else ("Corrective action open" if resp<=CUTOFF else ("Awaiting supplier response" if informed<=CUTOFF else "Raised"))
            ncr.append(dict(ncr_id=nid, inspection_id=insp[-1]["inspection_id"], po_line_id=r["po_line_id"], supplier_id=s, item_id=r["item_id"],
                ncr_date=idate, severity="Critical" if (IT[r["item_id"]]["criticality"]=="High" and res=="Rejected") else ("Major" if IT[r["item_id"]]["criticality"]=="High" else "Minor"),
                defect_code=code, defect_narrative=narr, rejected_quantity=rej, supplier_informed_date=seen(informed), acknowledgement_date=seen(ack), response_date=seen(resp),
                response_narrative=rt if resp<=CUTOFF else "", corrective_action=ca if resp<=CUTOFF else "", corrective_action_due_date=seen(resp) + days(21) if resp<=CUTOFF else pd.NaT,
                resolution_date=seen(resolved), disposition="Return to supplier" if cat!="Outsourced services" else "Rework at supplier cost", status=status))
            for d,dr,subj,msg in [(informed,"Outbound","NCR notification",narr),(ack,"Inbound","Acknowledgement","Supplier acknowledged the non-conformance."),
                                  (resp,"Inbound","Supplier response",rt+" Action: "+ca)]:
                if d<=CUTOFF: comms.append(dict(supplier_id=s, po_line_id=r["po_line_id"], ncr_id=nid, comm_date=d, direction=dr, channel="Email", subject=subj, message_summary=msg))
    comms.sort(key=lambda c:c["comm_date"])
    comms=[dict(communication_id=f"COM-{i:06d}", **c) for i,c in enumerate(comms,1)]

    # ---------- invoices, matching, notes, payments ----------
    GL = {g["grn_line_id"]:g for g in grn_l}; GH={g["grn_id"]:g for g in grn_h}
    inv_raw=[]
    for q in insp:
        g=GL[q["grn_line_id"]]; l=L[g["po_line_id"]]; h=H[l["po_id"]]
        gdate=GH[g["grn_id"]]["grn_date"]; idate=gdate+days(rng.integers(1,9))
        if idate>CUTOFF: continue
        inv_raw.append((idate, h["supplier_id"], l["po_id"], q, g, l, h))
    inv_raw.sort(key=lambda t:(t[0],t[1],t[2]))
    inv_h, inv_l, exc, notes = [], [], [], []
    ik={}
    for idate,s,po,q,g,l,h in inv_raw:
        key=(idate,s,po)
        if key not in ik:
            iid=f"INV-{len(inv_h)+1:06d}"
            ik[key]=len(inv_h)
            inv_h.append(dict(invoice_id=iid, supplier_invoice_no=f"{s}-{len(inv_h)+1:06d}", supplier_id=s, po_id=po, invoice_date=idate,
                received_date=seen(idate+days(rng.integers(0,3))) if idate+days(2)<=CUTOFF else idate, payment_terms_days=h["payment_terms_days"], due_date=idate+days(h["payment_terms_days"]),
                currency="PKR", net_amount_PKR=0.0, tax_amount_PKR=0.0, gross_amount_PKR=0.0, match_status="Matched"))
        ih=inv_h[ik[key]]; sv=SUP[s]
        ilid=f"INL-{len(inv_l)+1:06d}"
        qty_recv=q["inspected_quantity"] or q["pending_quantity"]
        acc=q["accepted_quantity"]; rej=q["rejected_quantity"]
        billed = qty_recv if (rej==0 or chance(.8)) else acc
        price = l["unit_price_PKR"]; price_err = chance(sv[10])
        inv_price = round(price*(1+U(.015,.08)),2) if price_err else price
        agreed=l["agreed_discount_pct"]; realised=agreed
        if agreed>0 and chance(sv[9]): realised = 0.0 if chance(.65) else round(agreed/2,2)
        tax_rate = SST_SERVICES if l["item_id"].startswith("SV") else GST_GOODS
        tax_err = chance(.004); tr = tax_rate+(.01 if tax_err else 0)
        net=round(billed*inv_price*(1-realised/100),2); tax=round(net*tr,2)
        inv_l.append(dict(invoice_line_id=ilid, invoice_id=ih["invoice_id"], po_line_id=l["po_line_id"], grn_line_id=g["grn_line_id"], item_id=l["item_id"],
            billed_quantity=billed, accepted_quantity_at_match=acc, invoice_unit_price_PKR=inv_price, po_unit_price_PKR=price, agreed_discount_pct=agreed, realised_discount_pct=realised,
            agreed_discount_PKR=round(billed*price*agreed/100,2), realised_discount_PKR=round(billed*inv_price*realised/100,2),
            line_net_PKR=net, tax_rate=tr, tax_amount_PKR=tax, line_gross_PKR=round(net+tax,2)))
        ih["net_amount_PKR"]+=net; ih["tax_amount_PKR"]+=tax; ih["gross_amount_PKR"]+=round(net+tax,2)
        found=[]
        if q["result"]!="Pending" and billed>acc+1e-9: found.append(("QUANTITY - billed above accepted", (billed-acc)*inv_price*(1-realised/100)*(1+tr), .985))
        if price_err: found.append(("PRICE - invoice above PO", (inv_price-price)*billed*(1-realised/100)*(1+tr), .74))
        if realised<agreed: found.append(("DISCOUNT - agreed discount missing", billed*price*(agreed-realised)/100*(1+tr), .68))
        if tax_err: found.append(("TAX - wrong rate", net*.01, .95))
        for typ,amt,p_rec in found:
            raised=idate+days(rng.integers(1,4))
            if raised>CUTOFF: continue
            res=raised+days(max(2,int(round(rng.gamma(2.2,6))))); recovered = chance(p_rec)
            eid=f"EXC-{len(exc)+1:05d}"
            done = res<=CUTOFF
            exc.append(dict(exception_id=eid, invoice_id=ih["invoice_id"], invoice_line_id=ilid, po_line_id=l["po_line_id"], supplier_id=s, exception_type=typ,
                amount_PKR_incl_tax=round(amt,2), raised_date=raised, resolved_date=res if done else pd.NaT,
                resolution=("Credit/debit note" if recovered else "Accepted and paid (leakage)") if done else "", status="Resolved" if done else "Open"))
            ih["match_status"]="Exception"
            if done and recovered:
                kind = "Debit note" if typ.startswith("QUANTITY") else "Credit note"
                notes.append(dict(note_id=f"NOTE-{len(notes)+1:05d}", note_type=kind, invoice_id=ih["invoice_id"], invoice_line_id=ilid, exception_id=eid, supplier_id=s,
                    note_date=res, amount_PKR_incl_tax=round(amt,2), reason=typ))
    for ih in inv_h:
        for k in ("net_amount_PKR","tax_amount_PKR","gross_amount_PKR"): ih[k]=round(ih[k],2)
    ex_by={}; nt_by={}
    for e in exc: ex_by.setdefault(e["invoice_id"],[]).append(e)
    for n in notes: nt_by[n["invoice_id"]]=nt_by.get(n["invoice_id"],0)+n["amount_PKR_incl_tax"]
    pay_events=[]
    for ih in inv_h:
        iid=ih["invoice_id"]; ex=ex_by.get(iid,[])
        payable=round(ih["gross_amount_PKR"]-nt_by.get(iid,0),2)
        ih["credit_debit_note_PKR"]=round(nt_by.get(iid,0),2); ih["net_payable_PKR"]=payable
        if any(e["status"]=="Open" for e in ex) or payable<=0.5: continue
        lag = rng.normal(5,9)
        if ih["invoice_date"].month in (5,6): lag += 7
        if chance(.02): lag += U(40,150)
        pay = ih["due_date"]+days(round(lag))
        if ex: pay=max(pay, max(e["resolved_date"] for e in ex)+days(3))
        pay = max(pay, ih["invoice_date"]+days(5))
        pay = pay+days((3-pay.weekday())%7)     # Thursday payment run
        parts=[(pay,payable)]
        if chance(.07):
            a=round(payable*U(.4,.8),2); parts=[(pay,a),(pay+days(7*int(rng.integers(2,7))), round(payable-a,2))]
        for d,a in parts:
            if d<=CUTOFF: pay_events.append((d, ih["supplier_id"], iid, a))
    pay_events.sort()
    pay_h, pay_a = [], []
    pk={}
    for d,s,iid,a in pay_events:
        if (d,s) not in pk:
            pk[(d,s)]=len(pay_h)
            pay_h.append(dict(payment_id=f"PAY-{len(pay_h)+1:06d}", supplier_id=s, payment_date=d, payment_method="LC / bank remittance" if SUP[s][3]!="PKR" else "Bank transfer", payment_amount_PKR=0.0))
        ph=pay_h[pk[(d,s)]]; ph["payment_amount_PKR"]=round(ph["payment_amount_PKR"]+a,2)
        pay_a.append(dict(allocation_id=f"ALC-{len(pay_a)+1:06d}", payment_id=ph["payment_id"], invoice_id=iid, allocated_amount_PKR=a))

    # ---------- statuses ----------
    rec={}; pend={}
    for g in grn_l: rec[g["po_line_id"]]=rec.get(g["po_line_id"],0)+g["received_quantity"]
    for q in insp: pend[q["po_line_id"]]=pend.get(q["po_line_id"],0)+q["pending_quantity"]
    st={}
    for l in po_l:
        i=l["po_line_id"]; r=rec.get(i,0)
        if l.pop("_cancel",False): s="Cancelled"
        elif r<=0: s="Open"
        elif r<l["ordered_quantity"]-1e-6: s="Short closed" if l.get("_short") and (CUTOFF-l["promised_date"]).days>45 else "Partially received"
        elif pend.get(i,0)>0: s="Received - QA pending"
        else: s="Closed"
        l.pop("_short",None); l["line_status"]=s; st.setdefault(l["po_id"],[]).append(s)
    for h in po_h:
        v=set(st[h["po_id"]])
        h["po_status"] = "Closed" if v<= {"Closed","Short closed","Cancelled"} else ("Open" if v=={"Open"} else "Partially open")

    sup_rows=[]
    risk_country={"Pakistan":1}
    for s,v in SUP.items():
        imp = v[3]!="PKR"
        nm = len([m for m,c in catalogue.items() if c[0]==s])
        sup_rows.append(dict(supplier_id=s, supplier_name=v[0]+" (synthetic)", category=v[1], country=v[2], local_import="Import" if imp else "Local", currency=v[3],
            payment_terms_days=v[4], incoterm="CIF Karachi" if imp else "Delivered Korangi", qualification_status="Approved", approval_year=int(rng.integers(2016,2025)),
            risk_rating="High" if (v[7]>.04 or (imp and v[5]>.98)) else ("Medium" if imp or v[7]>.025 else "Low"),
            financial_health_score=int(rng.integers(55,92)), items_as_primary=nm, drap_or_gmp_audit_status="Audited (synthetic)" if v[1] not in ("MRO spares","Plant consumables") else "Not required",
            provenance="SYNTHETIC (seed 42)"))
    sites=[("PLT-KOR","DEP-SCP","Supply chain planning","CC-110"),("PLT-KOR","DEP-ENG","Engineering and maintenance","CC-120"),
           ("PLT-KOR","DEP-PRD","Tablet production and packing","CC-130"),("PLT-KOR","DEP-QA","Quality assurance and lab","CC-140")]
    sites=[dict(site_id=a, company="Abbott Laboratories (Pakistan) Limited", psx_ticker="ABOT", site_name="Korangi plant", city="Karachi", site_provenance="REAL site; line and departments ASSUMED",
                department_id=b, department_name=c, cost_centre=d) for a,b,c,d in sites]
    mm = items.drop(columns=["typical_qty","freq"]).assign(bom_version=BOM_VERSION,
        preferred_supplier_id=[catalogue[i][0] for i in items.item_id], alternate_supplier_id=[catalogue[i][1] if len(catalogue[i])>1 else "" for i in items.item_id],
        provenance=np.where(items.in_product_bom,"Quantities from approved BOM; price ASSUMED","ASSUMED"))
    eq = pd.read_csv(BOMDIR/"equipment_master.csv")
    mach = pd.DataFrame(dict(item_id=eq.equipment_id, item_name=eq.equipment, record_type="MACHINE", category=eq.equipment_type, equipment_id=eq.equipment_id,
        criticality="High", in_product_bom=False, bom_version=BOM_VERSION, provenance="ASSUMED equipment"))
    mm = pd.concat([mm,mach], ignore_index=True)

    tables = dict(company_sites_departments=sites, materials_machines=mm, supplier_master=sup_rows, contracts_price_agreements=contracts,
        pr_headers=pr_h, pr_lines=pr_l, pr_approvals=pr_app, rfq_events=rfqs, supplier_bids=bids, bid_evaluations=evals, sourcing_awards=awards,
        po_headers=po_h, po_lines=po_l, po_approval_history=po_app, shipments_asn=asn, grn_headers=grn_h, grn_lines=grn_l, quality_inspections=insp,
        ncr_cases=ncr, supplier_communications=comms, invoice_headers=inv_h, invoice_lines=inv_l, three_way_match_exceptions=exc, credit_debit_notes=notes,
        payment_headers=pay_h, payment_allocations=pay_a)
    for name,rows in tables.items():
        df = rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows)
        for c in df.columns:
            if c.endswith("_date") or c in ("valid_from","valid_to"):
                df[c]=pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d")
        df.to_csv(DATA/f"{name}.csv", index=False)
        tables[name]=df
    fxm = pd.DataFrame({"month":[str(p) for p in months],"usd_pkr":[FX["USD"][p] for p in months],"eur_pkr":[FX["EUR"][p] for p in months]})
    fxm.to_csv(DATA/"fx_rates_monthly.csv", index=False)
    build_fact()
    print({k:len(v) for k,v in tables.items()}, "direct lines", n_direct)

def sv_r(s): return SUP[s][7]

# ---------- fact table: one row per PO line, each event aggregated BEFORE joining ----------
def build_fact():
    R = lambda n: pd.read_csv(DATA/f"{n}.csv")
    pol, poh, prl, prh = R("po_lines"), R("po_headers"), R("pr_lines"), R("pr_headers")
    sm, mm = R("supplier_master"), R("materials_machines")
    grl, grh, qi, inl, inh = R("grn_lines"), R("grn_headers"), R("quality_inspections"), R("invoice_lines"), R("invoice_headers")
    exc, nts, pa, ph, ncr, rfq = R("three_way_match_exceptions"), R("credit_debit_notes"), R("payment_allocations"), R("payment_headers"), R("ncr_cases"), R("rfq_events")
    f = pol.merge(poh[["po_id","supplier_id","department_id","po_create_date","po_approval_date","po_issue_date","priority","payment_terms_days"]], on="po_id", validate="m:1")
    f = f.merge(prl[["pr_line_id","pr_id","required_by_date","equipment_id"]], on="pr_line_id", validate="1:1")
    f = f.merge(prh[["pr_id","pr_date","final_approval_date","requirement_source"]].rename(columns={"final_approval_date":"pr_approval_date"}), on="pr_id", validate="m:1")
    f = f.merge(sm[["supplier_id","supplier_name","local_import","country","risk_rating"]], on="supplier_id", validate="m:1")
    f = f.merge(mm[["item_id","item_name","record_type","category","criticality","in_product_bom"]], on="item_id", validate="m:1")
    f = f.merge(rfq[["rfq_id","bids_received","issue_date"]].rename(columns={"issue_date":"rfq_issue_date"}), on="rfq_id", how="left", validate="m:1")
    g = grl.merge(grh[["grn_id","grn_date"]], on="grn_id").merge(f[["po_line_id","promised_date"]], on="po_line_id")
    g["ontime_q"] = np.where(g.grn_date<=g.promised_date, g.received_quantity, 0)
    g = g.groupby("po_line_id").agg(received_quantity=("received_quantity","sum"), receipt_count=("grn_line_id","count"), first_grn_date=("grn_date","min"),
                                    last_grn_date=("grn_date","max"), received_by_promise_quantity=("ontime_q","sum"))
    q = qi.groupby("po_line_id")[["accepted_quantity","rejected_quantity","pending_quantity"]].sum()
    n = ncr.groupby("po_line_id").agg(ncr_count=("ncr_id","count"))
    inl = inl.merge(inh[["invoice_id","invoice_date","due_date","gross_amount_PKR"]], on="invoice_id")
    notes_line = nts.groupby("invoice_line_id").amount_PKR_incl_tax.sum()
    inl["note_PKR"] = inl.invoice_line_id.map(notes_line).fillna(0)
    inl["payable"] = inl.line_gross_PKR-inl.note_PKR
    paid = pa.merge(ph[["payment_id","payment_date"]], on="payment_id").groupby("invoice_id").agg(paid=("allocated_amount_PKR","sum"), last_payment_date=("payment_date","max"))
    inv_pay = inl.groupby("invoice_id").payable.sum()
    inl["share"] = np.where(inl.invoice_id.map(inv_pay)!=0, inl.payable/inl.invoice_id.map(inv_pay), 0)
    inl["paid_PKR"] = (inl.invoice_id.map(paid.paid).fillna(0)*inl.share)
    inl["open_PKR"] = inl.payable-inl.paid_PKR
    inl.loc[inl.open_PKR.abs()<1,"open_PKR"]=0
    cut = CUTOFF.strftime("%Y-%m-%d")
    inl["overdue_PKR"] = np.where(inl.due_date<cut, inl.open_PKR, 0)
    inl["pay_date"] = inl.invoice_id.map(paid.last_payment_date)
    disc_gap = (inl.agreed_discount_PKR - inl.billed_quantity*inl.po_unit_price_PKR*inl.realised_discount_pct/100).clip(lower=0)
    inl["disc_gap"]=disc_gap
    i = inl.groupby("po_line_id").agg(billed_quantity=("billed_quantity","sum"), invoiced_net_PKR=("line_net_PKR","sum"), invoiced_tax_PKR=("tax_amount_PKR","sum"),
        invoiced_gross_PKR=("line_gross_PKR","sum"), credit_debit_note_PKR=("note_PKR","sum"), net_payable_PKR=("payable","sum"), paid_PKR=("paid_PKR","sum"),
        open_payable_PKR=("open_PKR","sum"), overdue_PKR=("overdue_PKR","sum"), agreed_discount_PKR=("agreed_discount_PKR","sum"),
        discount_missed_PKR=("disc_gap","sum"), first_invoice_date=("invoice_date","min"), first_due_date=("due_date","min"), last_payment_date=("pay_date","max"))
    ex = exc.copy()
    ex["leak"] = np.where(ex.resolution=="Accepted and paid (leakage)", ex.amount_PKR_incl_tax, 0)
    ex["openx"] = np.where(ex.status=="Open", ex.amount_PKR_incl_tax, 0)
    e = ex.groupby("po_line_id").agg(exception_count=("exception_id","count"), exception_value_PKR=("amount_PKR_incl_tax","sum"),
        invoice_leakage_PKR=("leak","sum"), open_exception_PKR=("openx","sum"))
    for t in (g,q,n,i,e): f = f.merge(t, left_on="po_line_id", right_index=True, how="left", validate="1:1")
    zero = ["received_quantity","receipt_count","received_by_promise_quantity","accepted_quantity","rejected_quantity","pending_quantity","ncr_count","billed_quantity",
        "invoiced_net_PKR","invoiced_tax_PKR","invoiced_gross_PKR","credit_debit_note_PKR","net_payable_PKR","paid_PKR","open_payable_PKR","overdue_PKR","agreed_discount_PKR",
        "discount_missed_PKR","exception_count","exception_value_PKR","invoice_leakage_PKR","open_exception_PKR"]
    f[zero]=f[zero].fillna(0)
    dd = lambda a,b: (pd.to_datetime(f[b])-pd.to_datetime(f[a])).dt.days
    f["po_month"]=f.po_issue_date.str[:7]
    f["pr_approval_days"]=dd("pr_date","pr_approval_date"); f["pr_to_po_days"]=dd("pr_date","po_issue_date")
    f["po_approval_days"]=dd("po_create_date","po_approval_date"); f["po_to_receipt_days"]=dd("po_issue_date","last_grn_date")
    f["promised_lead_days"]=dd("po_issue_date","promised_date"); f["lead_time_variance_days"]=dd("promised_date","last_grn_date")
    live = f.line_status!="Cancelled"
    f["ordered_value_PKR"]=np.where(live, f.line_value_PKR, 0).round(2)
    openq = np.where(f.line_status.isin(["Open","Partially received"]), (f.ordered_quantity-f.received_quantity).clip(lower=0), 0)
    f["open_quantity"]=openq.round(3)
    f["open_commitment_PKR"]=(openq*f.unit_price_PKR*(1-f.agreed_discount_pct/100)).round(2)
    f["accepted_value_PKR"]=(f.accepted_quantity*f.unit_price_PKR*(1-f.agreed_discount_pct/100)).round(2)
    f["days_overdue_open"]=np.where(live & (f.open_quantity>0), (CUTOFF-pd.to_datetime(f.promised_date)).dt.days.clip(lower=0), 0)
    # OTIF eligibility: not cancelled and promised date has passed
    f["otif_eligible"]=(live & (f.promised_date<=cut)).astype(int)
    f["on_time"]=((f.otif_eligible==1)&f.last_grn_date.notna()&(f.last_grn_date<=f.promised_date)).astype(int)
    f["in_full"]=((f.otif_eligible==1)&(f.received_quantity>=f.ordered_quantity*.98)).astype(int)
    f["otif"]=((f.otif_eligible==1)&(f.received_by_promise_quantity>=f.ordered_quantity*.98)).astype(int)
    # price variance and savings (ordered basis; per unit net of agreed discount)
    net_unit = f.unit_price_PKR*(1-f.agreed_discount_pct/100)
    f["ppv_PKR"]=np.where(live,(f.unit_price_PKR-f.standard_price_PKR)*f.ordered_quantity,0).round(2)
    signing = R("contracts_price_agreements").set_index("contract_id").fx_rate_at_signing
    base_fx = f.contract_id.map(signing).fillna(f.fx_rate)
    f["ppv_fx_PKR"]=np.where(live & (f.currency!="PKR"), f.unit_price_currency*(f.fx_rate-base_fx)*f.ordered_quantity, 0).round(2)
    f["negotiated_saving_PKR"]=np.where(live,(f.standard_price_PKR-net_unit)*f.ordered_quantity,0).round(2)
    billed_ok = np.minimum(f.billed_quantity, np.where(f.pending_quantity>0, f.billed_quantity, f.accepted_quantity))
    eff_net = np.where(f.billed_quantity>0, (f.net_payable_PKR/(1+np.where(f.invoiced_net_PKR>0,f.invoiced_tax_PKR/f.invoiced_net_PKR.replace(0,np.nan),0)))/pd.Series(billed_ok).replace(0,np.nan), np.nan)
    f["realised_saving_PKR"]=np.where((billed_ok>0)&(f.open_exception_PKR==0), (f.standard_price_PKR-eff_net)*billed_ok, 0)
    f["realised_saving_PKR"]=f.realised_saving_PKR.fillna(0).round(2)
    f["negotiated_on_billed_PKR"]=np.where((billed_ok>0)&(f.open_exception_PKR==0),(f.standard_price_PKR-net_unit)*billed_ok,0).round(2)
    f["offcontract_premium_PKR"]=np.where(live&(f.sourcing_method=="OFF_CONTRACT"), ((net_unit-f.contract_price_PKR)*f.ordered_quantity).clip(lower=0),0).round(2)
    f["total_leakage_PKR"]=(f.invoice_leakage_PKR+f.offcontract_premium_PKR).round(2)
    for c in ["invoiced_net_PKR","invoiced_gross_PKR","net_payable_PKR","paid_PKR","open_payable_PKR","overdue_PKR"]: f[c]=f[c].round(2)
    f.to_csv(DATA/"p2p_po_line_fact.csv", index=False)

if __name__=="__main__": main()
