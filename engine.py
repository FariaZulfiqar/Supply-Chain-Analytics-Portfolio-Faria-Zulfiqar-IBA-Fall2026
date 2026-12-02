"""Discrete-event daily simulation of Surbex-Z inventory system (synthetic). Seed 42, common random numbers across policies/scenarios."""
import numpy as np, math
from collections import deque
from params import *
NF=len(DCS); NM=len(MATS); N=NF+NM
NODES=[dict(node=i,sku=FG,loc=d[0],name=f"{FG} @ {d[1]}",kind="FG",mean=d[3],cost=FG_COST,uom="pack",crit="High",shelf=730,S=18000.0,MOQ=1,lot=100) for i,d in enumerate(DCS)]
NODES+=[dict(node=NF+j,sku=m[0],loc={"PLANT-RM":"PLANT-RM","PLANT-PM":"PLANT-PM","PLANT-MRO":"PLANT-MRO"}[m[17]],name=m[1],kind="MRO" if m[0]=="M11" else "RM",
        mean=None,cost=m[6],uom=m[3],crit=m[14],shelf=m[15],S=m[16],MOQ=m[12],lot=m[13],sup=m[7],LT=m[9],ratio=m[10],cv=m[11],cls=m[2]) for j,m in enumerate(MATS)]
NETPP=np.array([per_pack(m)/(1-m[5]) for m in MATS])   # net requirement per pack (material uom)
TOT_MU=sum(d[3] for d in DCS)
for j,m in enumerate(MATS): NODES[NF+j]["mean"]=TOT_MU*NETPP[j] if m[0]!="M11" else TOT_MU*TAB_PER_PACK/PUNCH_LIFE
DATES=np.datetime64(START)+np.arange(DAYS)
DOW=((DATES.astype("datetime64[D]").astype(int)+3)%7)   # 0=Mon
RAMADAN=[(D("2024-03-11"),D("2024-04-09")),(D("2025-03-01"),D("2025-03-30")),(D("2026-02-18"),D("2026-03-19"))]

def make_env(scen=None, seed=SEED):
    sc=dict(lt_mult=1.0,vol_mult=1.0,extra=False); sc.update(scen or {})
    r=np.random.default_rng(seed); E={}
    doy=(DATES.astype("datetime64[D]")-DATES.astype("datetime64[Y]").astype("datetime64[D]")).astype(int)
    seas=1+0.12*np.cos(2*np.pi*(doy-15)/365)
    ram=np.ones(DAYS)
    for a,b in RAMADAN: ram[max(a,0):b+1]=1.10
    dowf=np.array([1.1,1.0,1.0,1.0,1.0,0.9,0.35]); dowf=dowf/dowf.mean()
    E["seas"]=seas*ram; E["dowf"]=dowf[DOW]
    mu=np.zeros((NF,DAYS)); d0=np.zeros((NF,DAYS)); promo=np.zeros((NF,DAYS)); ret=np.zeros((NF,DAYS))
    for l in range(NF):
        pr=np.ones(DAYS)
        for yr in range(3):
            for _ in range(4):
                s=int(r.integers(yr*365,min(yr*365+350,DAYS-14))); u=r.uniform(1.2,1.4); pr[s:s+14]=u
        promo[l]=pr
        m=DCS[l][3]*E["seas"]*E["dowf"]*pr; mu[l]=m
        d0[l]=r.negative_binomial(10,10/(10+m)); ret[l]=r.poisson(0.006*m)
    E["mu"]=mu; E["promo"]=promo; E["ret"]=ret
    E["d"]=np.maximum(0,np.round(mu+sc["vol_mult"]*(d0-mu))).astype(int)
    E["tr"]=np.array([[DCS[l][4]+r.choice([0,0,0,1,2]) for _ in range(DAYS+30)] for l in range(NF)])
    E["qa"]=3+r.choice([0,0,0,1,2],size=DAYS+30)
    LT=np.zeros((NM,DAYS)); AL=np.zeros((NM,DAYS),int); PART=np.zeros((NM,DAYS),bool); PF=np.zeros((NM,DAYS)); PX=np.zeros((NM,DAYS),int); EL=np.zeros((NM,DAYS),int)
    dis=DISRUPT+(EXTRA_DISRUPT if sc["extra"] else [])
    for j,m in enumerate(MATS):
        imp=m[2].startswith("Imported") or m[0]=="M11"
        mean=m[9]*m[10]; sg=math.sqrt(math.log(1+m[11]**2)); mu_=math.log(mean)-sg*sg/2
        base=np.exp(r.normal(mu_,sg,DAYS)); extra=np.zeros(DAYS)
        for s,a,b,x in dis:
            if s==m[7]: extra[a:b+1]+=x*r.uniform(0.8,1.2,b-a+1)
        LT[j]=np.maximum(2,np.round((base+extra)*sc["lt_mult"]))
        AL[j]=r.choice([1,2,3,4] if imp else [1,1,2],size=DAYS)
        PART[j]=r.random(DAYS)<(0.25 if imp else 0.12); PF[j]=r.uniform(0.55,0.8,DAYS); PX[j]=r.integers(5,15,DAYS)
        EL[j]=r.integers(21,31,DAYS) if m[0]=="M11" else (r.integers(6,10,DAYS) if imp else r.integers(2,4,DAYS))
    E.update(LT=LT,AL=AL,PART=PART,PF=PF,PX=PX,EL=EL)
    E["adjp"]=r.random((N,DAYS)); E["adjm"]=r.uniform(0.002,0.015,(N,DAYS)); E["adjs"]=r.random((N,DAYS)); E["dmg"]=r.random((N,DAYS))
    E["cap"]=np.where((DOW==6)|(r.random(DAYS)<0.03),0,CAP)
    E["life"]=np.maximum(2e6,r.normal(PUNCH_LIFE,PUNCH_LIFE*PUNCH_CV,80))
    E["sc"]=sc; return E

def baseline_policy():
    s=np.zeros(N); Q=np.zeros(N)
    for l in range(NF): mu=DCS[l][3]; s[l]=round(mu*9); Q[l]=round(mu*8,-2)
    for j,m in enumerate(MATS):
        n=NF+j; mu=NODES[n]["mean"]
        if m[0]=="M11": s[n]=1; Q[n]=1; continue
        s[n]=math.ceil(mu*(m[9]*1.25+7)); q=max(m[12],mu*30); Q[n]=math.ceil(q/m[13])*m[13]
    return dict(s0=s,Q0=Q,s1=s.copy(),Q1=Q.copy(),switch=10**9)

def simulate(E,pol):
    A=lambda: np.zeros((N,DAYS))
    R=dict(open=A(),rcpt=A(),iss=A(),adj=A(),close=A(),ip=A(),alloc=A(),onord=A(),bo=A(),gross=A(),ful=A(),lost=A(),so=A(),aged=A(),ret=A(),blocked=np.zeros(DAYS),cause=np.array([""]*DAYS,dtype=object),prod=np.zeros(DAYS))
    orders=[]; excs=[]; arr={}
    oh=np.zeros(N); lots=[deque() for _ in range(N)]; onord=np.zeros(N); bo=np.zeros(N); reqbo=np.zeros(NM)
    for n in range(N):
        oh[n]=pol["s0"][n]+0.5*pol["Q0"][n]; lots[n].append([-45,oh[n]])
    queue=[]; wear=0.0; wear_due=False; li=0; life=E["life"][0]; oid=0; emerg_out=np.zeros(NM,bool); so_run=np.zeros(N,bool)
    def take(n,q):
        L=lots[n]; rem=q
        while rem>1e-9 and L:
            if L[0][1]<=rem+1e-9: rem-=L[0][1]; L.popleft()
            else: L[0][1]-=rem; rem=0
    def rnd(n,x): return float(round(x)) if NODES[n]["uom"]!="kg" else round(float(x),2)
    def new_po(j,d,qty,kind):
        nonlocal oid
        n=NF+j; m=MATS[j]; oid+=1
        al=int(E["AL"][j,d]) if kind=="PO" else 0; podate=d+al
        lt=int(E["EL"][j,d]) if kind=="EMERG" else int(E["LT"][j,d])
        act=podate+lt; promised=podate+m[9]
        o=dict(order_id=f"{'PO' if kind=='PO' else 'EM'}-{oid:05d}",order_type=kind,node=n,pr_date=d,approval_date=podate,qty=qty,expected=promised,promised_lt=m[9],recv=0.0,first=None,last=None,partial=False,price_prem=EMERG_PREMIUM if kind=="EMERG" else 0.0,supplier=m[7],S=NODES[n]["S"])
        orders.append(o); onord[n]+=qty
        if kind=="PO" and E["PART"][j,d] and qty>=2*m[13]:
            q1=max(m[13],math.floor(qty*E["PF"][j,d]/m[13])*m[13]); q1=min(q1,qty-m[13]); o["partial"]=True
            arr.setdefault(act,[]).append((n,q1,o)); arr.setdefault(act+int(E["PX"][j,d]),[]).append((n,qty-q1,o))
        else: arr.setdefault(act,[]).append((n,qty,o))
    for d in range(DAYS):
        s=pol["s1"] if d>=pol["switch"] else pol["s0"]; Q=pol["Q1"] if d>=pol["switch"] else pol["Q0"]
        R["open"][:,d]=oh
        for (n,q,o) in arr.pop(d,[]):
            oh[n]+=q; lots[n].append([d,q]); R["rcpt"][n,d]+=q; onord[n]-=q; o["recv"]+=q
            if o["first"] is None: o["first"]=(d,q)
            if o["recv"]>=o["qty"]-1e-6: o["last"]=d
        for l in range(NF):
            rt=int(round(0.7*E["ret"][l,d])); oh[l]+=rt; lots[l].append([d,rt]); R["rcpt"][l,d]+=rt; R["ret"][l,d]=E["ret"][l,d]
            g=E["d"][l,d]; av=oh[l]; fb=min(bo[l],av); av-=fb; bo[l]-=fb; f=min(av,g); un=g-f
            nb=round((1-LOST_FRAC)*un); lost=un-nb; bo[l]+=nb; ex=int(bo[l]*0.12); bo[l]-=ex; lost+=ex
            R["gross"][l,d]=g; R["ful"][l,d]=f; R["lost"][l,d]=lost; R["so"][l,d]=1 if un>0 else 0; R["iss"][l,d]=fb+f; oh[l]-=fb+f; take(l,fb+f)
        # production
        rel=np.zeros(NM)
        for o in queue:
            if o["approve"]==d: rel+=o["qty"]*NETPP
        R["gross"][NF:NF+NM-1,d]=rel[:-1]; reqbo+=rel; reqbo[-1]=0
        blocked_by=None; tot_blocked=0
        if E["cap"][d]>0:
            if wear_due:
                if oh[N-1]>=1: oh[N-1]-=1; take(N-1,1); R["iss"][N-1,d]+=1; wear=0.0; wear_due=False; li+=1; life=E["life"][li%80]
                else: blocked_by="M11"
            if blocked_by is None:
                capleft=E["cap"][d]
                for o in queue:
                    if o["left"]<=0 or o["approve"]>d: continue
                    want=min(o["left"],capleft)
                    if want<=0: break
                    feas=np.floor(np.minimum(oh[NF:NF+NM-1]/NETPP[:-1],1e12)); mx=feas.min(); b=min(want,mx)
                    if b<want: blocked_by=MATS[int(feas.argmin())][0]; tot_blocked+=want-b
                    if b>0:
                        used=b*NETPP[:-1]; oh[NF:NF+NM-1]-=used; R["iss"][NF:NF+NM-1,d]+=used; reqbo[:-1]-=used
                        for j in range(NM-1): take(NF+j,used[j])
                        o["left"]-=b; capleft-=b; R["prod"][d]+=b; wear+=b*TAB_PER_PACK
                        qd=d+int(E["qa"][d]); ad=qd+int(E["tr"][o["l"],qd]); arr.setdefault(ad,[]).append((o["l"],b,o["rec"]))
                    if b<want: break
                if wear>=life and not wear_due: wear_due=True; R["gross"][N-1,d]+=1
            queue=[o for o in queue if o["left"]>0]
        else:
            if wear_due: pass
        reqbo=np.maximum(reqbo,0)
        R["blocked"][d]=tot_blocked if blocked_by!="M11" else sum(o["left"] for o in queue if o["approve"]<=d)
        R["cause"][d]=blocked_by or ""
        # emergency
        if blocked_by is not None:
            j=NM-1 if blocked_by=="M11" else int(blocked_by[1:])-1; n=NF+j
            soon=any((k in arr) and any(x[0]==n for x in arr[k]) for k in range(d,d+4))
            if not emerg_out[j] and not soon:
                mu=NODES[n]["mean"]; q=1 if j==NM-1 else math.ceil(max(7*mu,MATS[j][13])/MATS[j][13])*MATS[j][13]
                new_po(j,d,q,"EMERG"); emerg_out[j]=True
                excs.append((d,n,"emergency_purchase",q,f"Production blocked by {blocked_by}"))
        for j in range(NM):
            if emerg_out[j] and onord[NF+j]<=0: emerg_out[j]=False
        # stockout flags materials
        for j in range(NM-1):
            R["so"][NF+j,d]=1 if blocked_by==MATS[j][0] else 0
        R["so"][N-1,d]=1 if blocked_by=="M11" else 0
        R["lost"][NF:,d]=0
        for j in range(NM): R["lost"][NF+j,d]=0
        # adjustments / expiry / obsolescence
        for n in range(N):
            a=0.0
            if NODES[n]["kind"]!="MRO":
                if E["adjp"][n,d]<0.012:
                    a=-E["adjm"][n,d]*oh[n] if E["adjs"][n,d]<0.75 else 0.5*E["adjm"][n,d]*oh[n]
                    a=rnd(n,a)
                    if a<0 and abs(a)>0.008*max(oh[n],1): excs.append((d,n,"cycle_count_variance",a,"Cycle-count adjustment"))
                elif E["dmg"][n,d]<0.0015:
                    a=-rnd(n,E["adjm"][n,d]*2*oh[n]); excs.append((d,n,"damage",a,"Handling/storage damage"))
            exp=0.0; L=lots[n]; sh=NODES[n]["shelf"]
            while L and d-L[0][0]>sh: exp+=L[0][1]; L.popleft()
            if exp>0: a-=exp; excs.append((d,n,"expiry",-exp,"Lot exceeded shelf life"))
            if n==NF+9 and d==OBSOLETE_DAY:
                keep=15*NODES[n]["mean"]; ob=max(0,oh[n]+a-keep)
                if ob>0: ob=rnd(n,ob); take(n,ob); a-=ob; excs.append((d,n,"obsolescence",-ob,"Carton artwork/label change; old stock obsolete"))
            if a<0 and exp==0 and abs(a)>0: take(n,min(-a,oh[n]))
            elif a>0: lots[n].append([d,a])
            oh[n]=max(0,oh[n]+a); R["adj"][n,d]=a
        # ordering
        for l in range(NF):
            ipv=oh[l]+onord[l]-bo[l]
            if ipv<=s[l]:
                oid+=1; qd=Q[l]; o=dict(order_id=f"ST-{oid:05d}",order_type="STO",node=l,pr_date=d,approval_date=d+1,qty=qd,expected=d+8,promised_lt=8,recv=0.0,first=None,last=None,partial=False,price_prem=0.0,supplier="PLANT",S=18000.0)
                orders.append(o); onord[l]+=qd; queue.append(dict(approve=d+1,qty=qd,left=qd,l=l,rec=o))
        for j in range(NM):
            n=NF+j; ipv=oh[n]+onord[n]-reqbo[j]
            if ipv<=s[n]:
                q=Q[n]
                while ipv+q<=s[n]: q+=Q[n]
                m=MATS[j]; q=max(m[12],math.ceil(q/m[13])*m[13]); new_po(j,d,q,"PO")
        for n in range(N):
            R["close"][n,d]=oh[n]; R["onord"][n,d]=onord[n]; R["bo"][n,d]=bo[n] if n<NF else reqbo[n-NF] if n<N-1 else 0
            R["ip"][n,d]=oh[n]+onord[n]-R["bo"][n,d]
            R["alloc"][n,d]=min(oh[n],R["bo"][n,d])
            R["aged"][n,d]=sum(q for a0,q in lots[n] if d-a0>90)
    return R,orders,excs

def cost_table(R,orders,excs,E,lo,hi):
    """Cost/KPI summary over days [lo,hi). Returns dict."""
    h=H_RATE; k={}
    cost=np.array([nd["cost"] for nd in NODES])
    avg_val=(R["close"][:,lo:hi]*cost[:,None]).mean(axis=1)
    hold=avg_val*h*(hi-lo)/365
    ordc=sum(o["S"] for o in orders if lo<=o["pr_date"]<hi); prem=0.0
    for o in orders:
        if lo<=o["pr_date"]<hi and o["price_prem"]>0: prem+=o["qty"]*cost[o["node"]]*o["price_prem"]
    short=R["lost"][:NF,lo:hi].sum()*MARGIN+R["blocked"][lo:hi].sum()*BLOCK_COST
    wo=sum(abs(x[3])*cost[x[1]] for x in excs if lo<=x[0]<hi and x[2] in("expiry","obsolescence"))
    g=R["gross"][:NF,lo:hi].sum(); f=R["ful"][:NF,lo:hi].sum()
    k.update(fill_rate=f/g,fg_stockout_days=int(R["so"][:NF,lo:hi].sum()),rm_block_days=int((R["cause"][lo:hi]!="").sum()),blocked_bottles=float(R["blocked"][lo:hi].sum()),
      lost_units=float(R["lost"][:NF,lo:hi].sum()),avg_inv_value=float(avg_val.sum()),avg_fg_value=float(avg_val[:NF].sum()),holding=float(hold.sum()),ordering=float(ordc),emerg_prem=float(prem),
      shortage=float(short),writeoff=float(wo),n_orders=len([o for o in orders if lo<=o["pr_date"]<hi]),n_emerg=len([o for o in orders if lo<=o["pr_date"]<hi and o["order_type"]=="EMERG"]))
    k["total_cost"]=k["holding"]+k["ordering"]+k["emerg_prem"]+k["shortage"]+k["writeoff"]
    cogs=f*FG_COST; k["turns"]=cogs/(k["avg_inv_value"]*(hi-lo)/365/ (hi-lo)*365) if False else (cogs/((hi-lo)/365))/k["avg_inv_value"]
    k["dio"]=365/k["turns"]; return k
