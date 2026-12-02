"""Calibration of improved (s,Q) policy from TRAINING window only (days < TRAIN_END): no look-ahead."""
import numpy as np, math
from scipy.stats import norm, poisson
from engine import *
SL_BY_CRIT={"High":0.98,"Medium":0.95,"Low":0.90}
def stats_from(R,orders,E,tr=TRAIN_END):
    st=[]
    for n in range(N):
        g=R["gross"][n,:tr]; d=g.mean(); sd=g.std(ddof=1)
        lts=[ (o["last"]-o["pr_date"]) if o["order_type"]=="STO" else (o["last"]-o["approval_date"]) for o in orders if o["node"]==n and o["order_type"]!="EMERG" and o["last"] is not None and o["last"]<tr]
        # FG lead time = order->receipt (calendar days); RM lead time = PO date->receipt; approval lag added separately
        al=[o["approval_date"]-o["pr_date"] for o in orders if o["node"]==n and o["order_type"]=="PO" and o["pr_date"]<tr]
        L=np.mean(lts)+(np.mean(al) if al else 0) if lts else NODES[n].get("LT",8)*1.1
        sL=np.std(lts,ddof=1) if len(lts)>2 else NODES[n].get("LT",8)*0.2
        st.append(dict(node=n,dbar=d,sd=sd,L=L,sL=sL,n_lt=len(lts)))
    return st
def improved_policy(st,base,sl=None,lt_mult=1.0,vol_mult=1.0,h_mult=1.0,switch=TRAIN_END):
    s=base["s0"].copy(); Q=base["Q0"].copy(); info=[]
    for n in range(N):
        a=st[n]; nd=NODES[n]; z_sl=sl if sl else SL_BY_CRIT[nd["crit"]]; z=norm.ppf(z_sl)
        d=a["dbar"]; sd=a["sd"]*vol_mult; L=a["L"]*(lt_mult if nd["kind"]!="FG" else 1.0); sL=a["sL"]*(lt_mult if nd["kind"]!="FG" else 1.0)
        D=d*365; H=H_RATE*h_mult*nd["cost"]; S=nd["S"]
        if nd["kind"]=="MRO":
            lam=d*(L+sL); rop=poisson.ppf(z_sl,lam); ss=rop-d*L; q=1; method="Poisson quantile (normal invalid: intermittent)"
        else:
            sdl=math.sqrt(L*sd**2+d**2*sL**2); ss=z*sdl; rop=d*L+ss
            eoq=math.sqrt(2*D*S/H); q=eoq; method="Normal DLT + EOQ"
            if nd["kind"]=="FG": q=min(q,12*d)
            q=min(q,0.5*nd["shelf"]*d)
            q=max(nd["MOQ"],math.ceil(q/nd["lot"])*nd["lot"])
        s[n]=math.ceil(rop) if nd["uom"]!="kg" else math.ceil(rop*100)/100; Q[n]=q
        info.append(dict(node=n,z_target=z_sl,z=z,sigma_DLT=(sdl if nd["kind"]!="MRO" else math.sqrt(lam)),SS=ss,ROP=rop,EOQ=(eoq if nd["kind"]!="MRO" else 1),Q=q,method=method,D=D,H=H,S=S))
    return dict(s0=base["s0"],Q0=base["Q0"],s1=s,Q1=Q,switch=switch),info
