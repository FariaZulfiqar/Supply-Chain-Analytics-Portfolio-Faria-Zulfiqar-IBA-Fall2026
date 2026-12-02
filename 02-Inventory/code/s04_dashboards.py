"""Builds three self-contained interactive HTML dashboards (Chart.js inlined). Data = aggregated weekly fact (synthetic)."""
import pandas as pd, numpy as np, json, collections
import engine as e, policy as p
from params import *
O="../data/"; W=156; dates=pd.to_datetime(e.DATES)
E_=e.make_env(); B=e.baseline_policy(); R,o,x=e.simulate(E_,B); st=p.stats_from(R,o,E_); I,_=p.improved_policy(st,B); R2,o2,x2=e.simulate(E_,I)
cost=np.array([nd["cost"] for nd in e.NODES]); N=e.N; NF=e.NF
pa=pd.read_csv(O+"policy_analysis.csv"); sup=pd.read_csv(O+"suppliers_and_lead_times.csv"); sc=pd.read_csv(O+"scenario_results.csv"); sens=pd.read_csv(O+"sensitivity_grid.csv"); be=pd.read_csv(O+"breakeven.csv")
rcb=pd.read_csv(O+"stockout_root_cause_both.csv"); ro=pd.read_csv(O+"replenishment_orders.csv")
def wk(a): return a[:W*7].reshape(W,7)
def pack(R_,ex_,pol):
    d={}
    ful=lambda n:R_["ful"][n] if n<NF else R_["iss"][n]
    d["g"]=[wk(R_["gross"][n]).sum(1).round(1).tolist() for n in range(N)]; d["f"]=[wk(ful(n)).sum(1).round(1).tolist() for n in range(N)]
    d["l"]=[wk(R_["lost"][n]).sum(1).round(0).tolist() for n in range(N)]; d["s"]=[wk(R_["so"][n]).sum(1).astype(int).tolist() for n in range(N)]
    d["v"]=[wk(R_["close"][n]*cost[n]).mean(1).round(0).tolist() for n in range(N)]; d["c"]=[wk(R_["close"][n])[:,-1].round(1).tolist() for n in range(N)]
    d["p"]=[wk(R_["ip"][n])[:,-1].round(1).tolist() for n in range(N)]; d["a"]=[wk(R_["aged"][n]*cost[n]).mean(1).round(0).tolist() for n in range(N)]
    d["prod"]=wk(R_["prod"]).sum(1).round(0).tolist(); d["blk"]=wk(R_["blocked"]).sum(1).round(0).tolist()
    d["cause"]={m[0]:wk(np.array([1 if c==m[0] else 0 for c in R_["cause"]])).sum(1).astype(int).tolist() for m in MATS}
    ty=collections.defaultdict(lambda:np.zeros(W)); val=collections.defaultdict(lambda:np.zeros(W))
    for dd,n,t,q,_ in ex_:
        w=dd//7
        if w<W: ty[t][w]+=1; val[t][w]+=abs(q)*cost[n]
    d["ex"]={t:ty[t].astype(int).tolist() for t in["emergency_purchase","expiry","damage","cycle_count_variance","obsolescence"]}
    d["exv"]={t:val[t].round(0).tolist() for t in["emergency_purchase","expiry","damage","cycle_count_variance","obsolescence"]}
    return d
D=dict(base=pack(R,x,"b"),imp=pack(R2,x2,"i"))
D["weeks"]=[str((dates[0]+pd.Timedelta(days=7*w)).date()) for w in range(W)]
D["nodes"]=[dict(id=f'{r.sku} | {r.location}',sku=r.sku,loc=r.location,name=r.description,kind=r.kind,uom=r.uom,cost=r.unit_cost,ABC=r.ABC,XYZ=r.XYZ,grp="FG" if r.kind=="FG" else "RM",
   rop_cur=r.ROP_current,rop_rec=r.ROP_recommended,q_cur=r.Q_current,q_rec=r.Q_recommended,ss=round(r.safety_stock,1),eoq=round(r.EOQ,1),dbar=round(r.avg_daily_demand,3),action=r.action,L=round(r.lead_time_mean_days,1)) for r in pa.itertuples()]
wi=lambda s:int((pd.Timestamp(s)-dates[0]).days//7)
D["periods"]={"Test window (Dec-2024 to Nov-2026, 24m)":[53,156],"All history (36m)":[0,156],"FY2025":[wi("2025-01-01"),wi("2026-01-01")],"2026 YTD (to Nov)":[wi("2026-01-01"),156]}
rc=rcb.copy(); rc["w"]=rc.d//7; cats=sorted(rc.root_cause.unique()); D["rcats"]=cats
D["rc"]=[[1 if r.policy=="Improved" else 0,int(r.w),int(r.node),cats.index(r.root_cause)] for r in rc.itertuples() if r.w<W]
D["sup"]=sup[["supplier_id","material","origin","promised_lead_time_days","historical_lead_time_mean_days","historical_lead_time_sd_days","on_time_rate","partial_delivery_rate"]].round(3).to_dict("records")
D["mats"]={m[0]:m[1].split(" (")[0] for m in MATS}
D["sc"]=sc.round(3).to_dict("records"); D["sens"]=sens.round(3).to_dict("records"); D["be"]=be.round(3).to_dict("records")
op=ro[ro.status!="Received"].copy(); op["overdue_days"]=(pd.Timestamp("2026-11-30")-pd.to_datetime(op.expected_date)).dt.days
D["open"]=op[["order_id","order_type","sku","location","ordered_qty","received_qty","expected_date","overdue_days","status"]].to_dict("records")
D["fgcost"]=FG_COST; D["margin"]=MARGIN; D["label"]=LABEL; D["cap_week"]=CAP*6
js=open("chart.umd.js").read()
CSS="""
:root{--bg:#f4f6f9;--card:#fff;--ink:#14213d;--mut:#5b6678;--line:#e1e6ee;--b:#c0392b;--i:#0b7a75;--acc:#1f4e9c;--amb:#e08a00}
*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--ink);font-size:14px}
.ban{background:#14213d;color:#fff;padding:7px 18px;font-size:12px;letter-spacing:.2px}.ban b{color:#ffd166}
header{padding:14px 18px 6px}h1{margin:0;font-size:21px}h1 span{font-weight:400;color:var(--mut);font-size:14px;margin-left:8px}
.ctl{display:flex;flex-wrap:wrap;gap:10px 16px;padding:8px 18px 12px;align-items:end}.ctl label{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.5px;display:flex;flex-direction:column;gap:3px}
select{padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:#fff;font-size:13px;min-width:130px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;padding:0 18px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}.k .t{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.4px}.k .v{font-size:23px;font-weight:700;margin:2px 0}.k .s{font-size:11.5px;color:var(--mut)}
.good{color:#0b7a4b}.bad{color:var(--b)}.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:12px;padding:12px 18px}
.c{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px;min-width:0}.c h3{margin:0 0 2px;font-size:14px}.c .u{font-size:11px;color:var(--mut);margin-bottom:6px}
.s4{grid-column:span 4}.s5{grid-column:span 5}.s6{grid-column:span 6}.s7{grid-column:span 7}.s8{grid-column:span 8}.s12{grid-column:span 12}
@media(max-width:1000px){.s4,.s5,.s6,.s7,.s8{grid-column:span 12}}
.cv{position:relative;height:250px}table{border-collapse:collapse;width:100%;font-size:12.5px}th{text-align:left;color:var(--mut);font-weight:600;border-bottom:2px solid var(--line);padding:5px 6px;font-size:11px;text-transform:uppercase}td{border-bottom:1px solid var(--line);padding:5px 6px}
.pill{padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600}.red{background:#fde3e0;color:#a32316}.amb{background:#fff0cc;color:#8a5a00}.grn{background:#dcf3e8;color:#0b6b43}
.ins{background:#eef4ff;border-left:4px solid var(--acc)}.rec{background:#e8f6f4;border-left:4px solid var(--i)}.ins p,.rec p{margin:4px 0;line-height:1.45}
footer{padding:8px 18px 18px;font-size:11.5px;color:var(--mut)}.r{text-align:right}
"""
COMMON=r"""
const $=id=>document.getElementById(id);const CH={};
const fm=(x,d=1)=>(x/1e6).toFixed(d)+'M',pc=(x,d=1)=>(100*x).toFixed(d)+'%',nf=(x,d=0)=>Number(x).toLocaleString('en-US',{maximumFractionDigits:d});
function opts(sel,arr,fmt){$(sel).innerHTML=arr.map((a,i)=>`<option value="${i}">${fmt?fmt(a):a}</option>`).join('')}
function mk(id,cfg){if(CH[id])CH[id].destroy();CH[id]=new Chart($(id),cfg)}
const PER=Object.entries(D.periods);function per(){const v=PER[$('per').value][1];return v}
function nodesSel(f){return D.nodes.map((n,i)=>i).filter(i=>f(D.nodes[i]))}
function S(pol,m,ns,a,b){let t=0;for(const n of ns){const x=D[pol][m][n];for(let w=a;w<b;w++)t+=x[w]}return t}
function M(pol,m,ns,a,b){let t=0;for(const n of ns){const x=D[pol][m][n];let s=0;for(let w=a;w<b;w++)s+=x[w];t+=s/(b-a)}return t}
function ser(pol,m,ns,a,b){const o=[];for(let w=a;w<b;w++){let t=0;for(const n of ns)t+=D[pol][m][n][w];o.push(t)}return o}
function fill(pol,ns,a,b){const f=ns.filter(i=>D.nodes[i].grp=='FG');const g=S(pol,'g',f,a,b);return g?S(pol,'f',f,a,b)/g:NaN}
function turns(pol,ns,a,b){const fg=ns.filter(i=>D.nodes[i].grp=='FG'),rm=ns.filter(i=>D.nodes[i].grp!='FG');const yrs=(b-a)/52;let flow=0;
 if(fg.length&&rm.length)flow=S(pol,'f',fg,a,b)*D.fgcost/yrs;else flow=ns.reduce((t,n)=>t+S(pol,'f',[n],a,b)*D.nodes[n].cost,0)/yrs;
 const inv=M(pol,'v',ns,a,b);return inv?flow/inv:NaN}
const COL={base:'#c0392b',imp:'#0b7a75',acc:'#1f4e9c',amb:'#e08a00',gr:'#8b95a5'};
Chart.defaults.font.family='Segoe UI,Arial';Chart.defaults.font.size=11;Chart.defaults.maintainAspectRatio=false;
const wlab=D.weeks;function K(id,t,v,s,cls){$(id).innerHTML=`<div class="t">${t}</div><div class="v ${cls||''}">${v}</div><div class="s">${s||''}</div>`}
"""
def page(title,sub,controls,kpis,grid,script):
    kp="".join(f'<div class="k" id="{k}"></div>' for k in kpis)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} - Surbex-Z (ABOT) Inventory Dashboard</title><style>{CSS}</style></head><body>
<div class="ban"><b>{LABEL}</b></div>
<header><h1>{title}<span>{sub}</span></h1></header><div class="ctl">{controls}</div><div class="kpis">{kp}</div><div class="grid">{grid}</div>
<footer>{LABEL} Product: Surbex-Z 30-tablet pack (illustrative BOM v1.0), Abbott Laboratories (Pakistan) Limited, PSX: ABOT. Grain: week x SKU-location (aggregated from daily synthetic records, seed 42). Units: PKR, packs, kg, each as labelled.</footer>
<script>{js}</script><script>const D={json.dumps(D,separators=(",",":"))};{COMMON}{script}</script></body></html>"""
def card(w,t,u,body): return f'<div class="c {w}"><h3>{t}</h3><div class="u">{u}</div>{body}</div>'
cv=lambda i:f'<div class="cv"><canvas id="{i}"></canvas></div>'
sel=lambda i,l:f'<label>{l}<select id="{i}" onchange="upd()"></select></label>'
# ================= INVENTORY MANAGER
im_script=r"""
opts('per',PER,x=>x[0]);opts('pol',['Baseline (as-is policy)','Improved (backtest policy)']);opts('grp',['All items','Finished goods (4 DCs)','Plant materials (11)']);
opts('abc',['All ABC','A','B','C']);opts('xyz',['All XYZ','X','Y','Z']);
$('nd').innerHTML=D.nodes.map((n,i)=>`<option value="${i}">${n.id} - ${n.name.slice(0,34)}</option>`).join('');$('nd').value=4;
function upd(){const [a,b]=per(),pol=$('pol').value==0?'base':'imp',oth=pol=='base'?'imp':'base';const g=$('grp').value,A=['','A','B','C'][$('abc').value],X=['','X','Y','Z'][$('xyz').value];
 const ns=nodesSel(n=>(g==0||(g==1&&n.grp=='FG')||(g==2&&n.grp!='FG'))&&(!A||n.ABC==A)&&(!X||n.XYZ==X));if(!ns.length){return}
 const fr=fill(pol,ns,a,b),fo=fill(oth,ns,a,b),so=S(pol,'s',ns,a,b),so2=S(oth,'s',ns,a,b),tn=turns(pol,ns,a,b),inv=M(pol,'v',ns,a,b),ag=M(pol,'a',ns,a,b);
 const last=b-1,below=ns.filter(n=>D[pol].p[n][last]<=D.nodes[n].rop_cur).length,belowR=ns.filter(n=>D[pol].p[n][last]<D.nodes[n].rop_rec).length;
 K('k1','FG fill rate',isNaN(fr)?'n/a':pc(fr),`% of gross demand shipped first time | other policy ${isNaN(fo)?'n/a':pc(fo)}`,fr>=.97?'good':'bad');
 K('k2','Stockout days',nf(so),`SKU-location days with unmet demand / blocked | other policy ${nf(so2)}`,so<so2?'good':'');
 K('k3','Items below current ROP',below+' / '+ns.length,'inventory position <= current ROP at period end','bad');
 K('k4','Items below recommended ROP',belowR+' / '+ns.length,'inventory position < recommended ROP at period end');
 K('k5','Avg inventory value','PKR '+fm(inv),'mean weekly closing value, filtered items');
 K('k6','Inventory turns (x/yr)',isNaN(tn)?'n/a':tn.toFixed(1),'annualised consumption value / avg inventory');
 K('k7','Aged >90d stock','PKR '+fm(ag,2),'avg value of lots older than 90 days');
 const n=+$('nd').value,N=D.nodes[n],lab=wlab.slice(a,b);
 mk('c1',{type:'line',data:{labels:lab,datasets:[{label:'On-hand (week end)',data:D[pol].c[n].slice(a,b),borderColor:COL.acc,pointRadius:0,borderWidth:1.6},{label:'Inventory position',data:D[pol].p[n].slice(a,b),borderColor:COL.imp,borderDash:[5,3],pointRadius:0,borderWidth:1.4},
  {label:'Current ROP',data:lab.map(_=>N.rop_cur),borderColor:COL.base,pointRadius:0,borderWidth:1.2},{label:'Recommended ROP',data:lab.map(_=>N.rop_rec),borderColor:COL.amb,pointRadius:0,borderWidth:1.2}]},options:{plugins:{legend:{position:'bottom'}},scales:{x:{ticks:{maxTicksLimit:10}},y:{title:{display:true,text:N.uom,}}}}});
 $('c1t').textContent=`${N.id}: ${N.name} (ABC ${N.ABC} / XYZ ${N.XYZ}) - SS ${nf(N.ss,1)} ${N.uom}, EOQ ${nf(N.eoq,1)}, recommended Q ${nf(N.q_rec,1)}`;
 mk('c2',{type:'bar',data:{labels:ns.map(i=>D.nodes[i].id.replace('SBZ30 | ','FG ')),datasets:[{label:'Baseline',data:ns.map(i=>S('base','s',[i],a,b)),backgroundColor:COL.base},{label:'Improved',data:ns.map(i=>S('imp','s',[i],a,b)),backgroundColor:COL.imp}]},options:{plugins:{legend:{position:'bottom'}},scales:{x:{ticks:{font:{size:9}}}}}});
 const sp=D.sup.filter(s=>s.material!='');mk('c3',{type:'bar',data:{labels:sp.map(s=>s.material),datasets:[{label:'Promised LT (days)',data:sp.map(s=>s.promised_lead_time_days),backgroundColor:COL.gr},{label:'Actual mean LT (days)',data:sp.map(s=>s.historical_lead_time_mean_days),backgroundColor:COL.base},{label:'LT std dev (days)',data:sp.map(s=>s.historical_lead_time_sd_days),backgroundColor:COL.amb}]},options:{plugins:{legend:{position:'bottom'}}}});
 let h='<tr><th>SKU | location</th><th>Item</th><th class="r">On hand</th><th class="r">Inv. position</th><th class="r">Current ROP</th><th class="r">Recomm. ROP</th><th class="r">Days of supply</th><th>ABC/XYZ</th><th>Status</th></tr>';
 for(const i of ns){const q=D.nodes[i],ip=D[pol].p[i][last],oh=D[pol].c[i][last];const st=ip<=q.rop_cur?'<span class="pill red">REORDER NOW</span>':ip<q.rop_rec?'<span class="pill amb">Below rec. ROP</span>':'<span class="pill grn">OK</span>';
  h+=`<tr><td>${q.id}</td><td>${q.name.slice(0,30)}</td><td class="r">${nf(oh,1)}</td><td class="r">${nf(ip,1)}</td><td class="r">${nf(q.rop_cur,1)}</td><td class="r">${nf(q.rop_rec,1)}</td><td class="r">${q.dbar>0.05?nf(oh/q.dbar,0):'n/a'}</td><td>${q.ABC}/${q.XYZ}</td><td>${st}</td></tr>`}
 $('tb').innerHTML=h;
 let m={};for(const i of ns){const q=D.nodes[i];m[q.ABC+q.XYZ]=(m[q.ABC+q.XYZ]||0)+1}
 let t='<tr><th></th><th>X</th><th>Y</th><th>Z</th></tr>';for(const A of['A','B','C']){t+=`<tr><td><b>${A}</b></td>`+['X','Y','Z'].map(X=>`<td>${m[A+X]||'-'}</td>`).join('')+'</tr>'}$('mx').innerHTML=t;
 const dd=S('base','s',ns,a,b)-S('imp','s',ns,a,b);
 $('ins').innerHTML=`<p><b>Insight.</b> For the selected ${ns.length} items, the as-is reorder points sit below demand-during-lead-time plus safety stock: ${below} item(s) are already at/below their current ROP at period end, and the improved (s,Q) policy removes <b>${nf(dd)}</b> stockout days over the period (${nf(S('base','s',ns,a,b))} -> ${nf(S('imp','s',ns,a,b))}).</p><p style="color:#5b6678;font-size:12px">Lead times are 12-25% longer and far more variable than promised (chart), so a static rule of thumb under-protects imported vitamin inputs. M11 (punch & die set) is intermittent: a Poisson quantile, not a normal safety stock, sets its ROP.</p>`}
upd();
"""
im=page("Inventory Manager Dashboard","SKU / location stock position, ROP, EOQ, reliability",
 sel('per','Period')+sel('pol','Policy view')+sel('grp','Item group')+sel('abc','ABC class')+sel('xyz','XYZ class')+sel('nd','Detail item (chart 1)'),
 ["k1","k2","k3","k4","k5","k6","k7"],
 card("s8","Stock position vs reorder points",'<span id="c1t"></span> | weekly, units as shown',cv("c1"))+card("s4","ABC / XYZ matrix","count of filtered items (ABC by annual value; XYZ by weekly CV: X<0.5, Y<1, Z>=1)",'<table id="mx"></table>')+
 card("s6","Stockout days by item: baseline vs improved","days with unmet FG demand or production blocked, selected period",cv("c2"))+card("s6","Supplier lead-time reliability (materials)","calendar days, PO date to receipt, full history (synthetic)",cv("c3"))+
 card("s12","Reorder alerts and policy gaps (as of last week of period)","status uses the selected policy's inventory position vs current and recommended ROP",'<div style="overflow:auto"><table id="tb"></table></div>')+
 card("s6 ins","Managerial insight","",'<div id="ins"></div>')+card("s6 rec","Recommendation","",'<p><b>Adopt the calibrated (s,Q) policy</b> (ROP = d&#772;L + Z&radic;(L&sigma;d&sup2; + d&#772;&sup2;&sigma;L&sup2;), Q = EOQ within MOQ/lot/shelf-life caps) for the four DCs and imported vitamin inputs M01, M02, M03, M07 first; keep M11 on a Poisson-based minimum of 2 sets. Review ROP quarterly using trailing actual lead times.</p>'),im_script)
open("../dashboards/1_Inventory_Manager_Dashboard.html","w").write(im)
# ================= COO
coo_script=r"""
opts('per',PER,x=>x[0]);opts('pol',['Baseline (as-is policy)','Improved (backtest policy)']);const locs=['All locations',...new Set(D.nodes.map(n=>n.loc))];opts('loc',locs);
function upd(){const [a,b]=per(),pol=$('pol').value==0?'base':'imp',oth=pol=='base'?'imp':'base',L=locs[$('loc').value];const ns=nodesSel(n=>L=='All locations'||n.loc==L);const fgn=ns.filter(i=>D.nodes[i].grp=='FG');
 const fr=fill(pol,ns,a,b),fo=fill(oth,ns,a,b);const days=(b-a)*7;const intr=D[pol].cause?Object.values(D[pol].cause).reduce((t,arr)=>{for(let w=a;w<b;w++)t+=arr[w];return t},0):0;
 const intro=Object.values(D[oth].cause).reduce((t,arr)=>{for(let w=a;w<b;w++)t+=arr[w];return t},0);const blk=D[pol].blk.slice(a,b).reduce((s,x)=>s+x,0);
 const em=D[pol].ex.emergency_purchase.slice(a,b).reduce((s,x)=>s+x,0),em2=D[oth].ex.emergency_purchase.slice(a,b).reduce((s,x)=>s+x,0);
 const cyc=fgn.length?1-S(pol,'s',fgn,a,b)/(fgn.length*days):NaN;const util=D[pol].prod.slice(a,b).reduce((s,x)=>s+x,0)/((b-a)*D.cap_week);
 K('k1','Service level (fill rate)',isNaN(fr)?'n/a (plant)':pc(fr),`other policy ${isNaN(fo)?'n/a':pc(fo)}`,fr>=.97?'good':'bad');
 K('k2','In-stock days (cycle service)',isNaN(cyc)?'n/a':pc(cyc),'1 - stockout days / SKU-location days');
 K('k3','Production interruption days',nf(intr),`days line blocked by missing input | other ${nf(intro)}`,intr<=intro?'good':'bad');
 K('k4','Packs of output delayed',nf(blk),'cumulative packs blocked by materials/MRO');
 K('k5','Emergency purchases',nf(em),`expedited POs | other policy ${nf(em2)}`);
 K('k6','Line utilisation',pc(util),'packs produced / (6 days x 3,600 packs) (capacity ASSUMED)');
 K('k7','Inventory value (selected sites)','PKR '+fm(M(pol,'v',ns,a,b)),'average weekly closing value');
 const lab=wlab.slice(a,b),fgall=nodesSel(n=>n.grp=='FG'),fgs=ns.filter(i=>D.nodes[i].grp=='FG');const ff=fgs.length?fgs:fgall;
 const fr_s=(p)=>lab.map((_,j)=>{const w=a+j;let g=0,f=0;for(const n of ff){g+=D[p].g[n][w];f+=D[p].f[n][w]}return g?100*f/g:null});
 mk('c1',{type:'line',data:{labels:lab,datasets:[{label:'Baseline',data:fr_s('base'),borderColor:COL.base,pointRadius:0,borderWidth:1.5},{label:'Improved',data:fr_s('imp'),borderColor:COL.imp,pointRadius:0,borderWidth:1.5}]},options:{plugins:{legend:{position:'bottom'}},scales:{y:{min:0,max:100,title:{display:true,text:'weekly fill rate (%)'}},x:{ticks:{maxTicksLimit:10}}}}});
 const ids=Object.keys(D.mats);mk('c2',{type:'bar',data:{labels:ids.map(i=>i),datasets:[{label:'Baseline',data:ids.map(m=>D.base.cause[m].slice(a,b).reduce((s,x)=>s+x,0)),backgroundColor:COL.base},{label:'Improved',data:ids.map(m=>D.imp.cause[m].slice(a,b).reduce((s,x)=>s+x,0)),backgroundColor:COL.imp}]},options:{plugins:{legend:{position:'bottom'},tooltip:{callbacks:{title:t=>t[0].label+' '+D.mats[t[0].label]}}},scales:{y:{title:{display:true,text:'production-blocked days'}}}}});
 const cnt=D.rcats.map(_=>0);const pi=pol=='base'?0:1;for(const r of D.rc){if(r[0]==pi&&r[1]>=a&&r[1]<b&&ns.includes(r[2]))cnt[r[3]]++}
 mk('c3',{type:'doughnut',data:{labels:D.rcats,datasets:[{data:cnt,backgroundColor:['#c0392b','#e08a00','#1f4e9c','#0b7a75','#8b95a5','#7b5ea7','#2d9cdb','#d17b9b','#6c8f3d','#a0522d']}]},options:{plugins:{legend:{position:'right',labels:{boxWidth:10,font:{size:10}}}}}});
 const lc=[...new Set(D.nodes.map(n=>n.loc))];mk('c4',{type:'bar',data:{labels:lc,datasets:[{label:'Baseline',data:lc.map(l=>M('base','v',nodesSel(n=>n.loc==l),a,b)/1e6),backgroundColor:COL.base},{label:'Improved',data:lc.map(l=>M('imp','v',nodesSel(n=>n.loc==l),a,b)/1e6),backgroundColor:COL.imp}]},options:{plugins:{legend:{position:'bottom'}},scales:{y:{title:{display:true,text:'PKR million (avg)'}}}}});
 mk('c5',{type:'line',data:{labels:lab,datasets:[{label:'Packs produced per week',data:D[pol].prod.slice(a,b),borderColor:COL.acc,pointRadius:0,borderWidth:1.4},{label:'Packs blocked (material/MRO)',data:D[pol].blk.slice(a,b),borderColor:COL.base,pointRadius:0,borderWidth:1.4},{label:'Nominal weekly capacity (ASSUMED)',data:lab.map(_=>D.cap_week),borderColor:COL.gr,borderDash:[4,3],pointRadius:0}]},options:{plugins:{legend:{position:'bottom'}},scales:{x:{ticks:{maxTicksLimit:10}}}}});
 const sp=D.sup;mk('c6',{type:'bar',data:{labels:sp.map(s=>s.material),datasets:[{label:'Lead-time overrun (actual-promised, days)',data:sp.map(s=>+(s.historical_lead_time_mean_days-s.promised_lead_time_days).toFixed(1)),backgroundColor:COL.amb},{label:'Partial-delivery rate (%)',data:sp.map(s=>100*s.partial_delivery_rate),backgroundColor:COL.acc}]},options:{plugins:{legend:{position:'bottom'}}}});
 const T={emergency_purchase:'Emergency purchase',expiry:'Expiry write-off',damage:'Damage',cycle_count_variance:'Cycle-count variance',obsolescence:'Obsolescence (label change)'};
 let h='<tr><th>Exception type</th><th class="r">Baseline #</th><th class="r">Improved #</th><th class="r">Baseline PKR</th><th>Escalation</th></tr>';for(const k in T){const c1=D.base.ex[k].slice(a,b).reduce((s,x)=>s+x,0),c2=D.imp.ex[k].slice(a,b).reduce((s,x)=>s+x,0),v=D.base.exv[k].slice(a,b).reduce((s,x)=>s+x,0);
  h+=`<tr><td>${T[k]}</td><td class="r">${c1}</td><td class="r">${c2}</td><td class="r">${nf(v)}</td><td>${k=='emergency_purchase'&&c1>0?'<span class="pill red">COO review</span>':v>1e6?'<span class="pill amb">Finance review</span>':'<span class="pill grn">Monitor</span>'}</td></tr>`}
 $('ex').innerHTML=h;
 let o='<tr><th>Open order</th><th>Type</th><th>Item</th><th class="r">Ordered</th><th class="r">Received</th><th>Expected</th><th class="r">Days past expected</th></tr>';for(const r of D.open.sort((x,y)=>y.overdue_days-x.overdue_days).slice(0,8))o+=`<tr><td>${r.order_id}</td><td>${r.order_type}</td><td>${r.sku} ${r.location}</td><td class="r">${nf(r.ordered_qty)}</td><td class="r">${nf(r.received_qty)}</td><td>${r.expected_date}</td><td class="r">${r.overdue_days>0?'<span class="pill red">'+r.overdue_days+'</span>':r.overdue_days}</td></tr>`;$('op').innerHTML=o;
 const tot=cnt.reduce((s,x)=>s+x,0),mat=D.rcats.reduce((s,c,i)=>s+(c.startsWith('Material')?cnt[i]:0),0);
 $('ins').innerHTML=`<p><b>Insight.</b> Under the ${pol=='base'?'as-is':'improved'} policy, ${tot?pc(mat/tot,0):'n/a'} of finished-goods stockout days trace back to a plant input shortage - mainly the imported vitamin blend and ascorbic acid, whose real lead times are 12-25% above promise - not to weak demand planning at the DCs.</p><p style="color:#5b6678;font-size:12px">Line utilisation is ${pc(util)} of nominal capacity, so capacity is not the binding constraint; replenishment of imported inputs is.</p>`}
upd();
"""
coo=page("COO Dashboard","Service, production interruptions, root causes, replenishment bottlenecks",sel('per','Period')+sel('pol','Policy view')+sel('loc','Site / location'),
 ["k1","k2","k3","k4","k5","k6","k7"],
 card("s8","Weekly service level (fill rate), baseline vs improved","% of FG gross demand fulfilled first time; selected sites",cv("c1"))+card("s4","Stockout root causes","FG stockout days by attributed cause (selected policy)",cv("c3"))+
 card("s6","Production interruptions by blocking input","days when an input or MRO spare blocked the line (see material IDs in BOM)",cv("c2"))+card("s6","Inventory by site","average value, PKR million",cv("c4"))+
 card("s6","Production vs capacity","packs per week",cv("c5"))+card("s6","Replenishment bottleneck: supplier lead-time overrun and partial deliveries","calendar days / %",cv("c6"))+
 card("s6","Exception escalation","counts and value in selected period",'<table id="ex"></table>')+card("s6","Open orders at 30-Nov-2026 (baseline)","preserved open cases, negative = not yet due at cut-off",'<table id="op"></table>')+
 card("s6 ins","Managerial insight","",'<div id="ins"></div>')+card("s6 rec","Recommendation","",'<p><b>Fix inbound replenishment, not the line.</b> (1) Re-set ROPs for M01, M02, M03, M07 to cover actual 50-65 day lead times; (2) agree split-shipment and expedite clauses with the two import vitamin suppliers; (3) qualify an alternate for M02 (ascorbic acid); (4) hold a 2-set minimum of M11 so a tooling wear event never idles the press.</p>'),coo_script)
open("../dashboards/2_COO_Dashboard.html","w").write(coo)
# ================= CEO
ceo_script=r"""
opts('per',PER,x=>x[0]);const scn=[...new Set(D.sc.map(s=>s.scenario))];opts('scn',scn);
function upd(){const [a,b]=per(),S0=scn[$('scn').value];const bs=D.sc.find(s=>s.scenario==S0&&s.policy=='Baseline'),im=D.sc.find(s=>s.scenario==S0&&s.policy=='Improved');
 K('k1','Avg inventory (working capital)',`PKR ${fm(im.avg_inv_value)}`,`baseline PKR ${fm(bs.avg_inv_value)} | +PKR ${fm(im.avg_inv_value-bs.avg_inv_value)} cash tied up`,'bad');
 K('k2','FG fill rate',pc(im.fill_rate),`baseline ${pc(bs.fill_rate)}`,'good');
 K('k3','Total relevant cost (24m)',`PKR ${fm(im.total_cost)}`,`baseline PKR ${fm(bs.total_cost)} | saving PKR ${fm(bs.total_cost-im.total_cost)}`,'good');
 K('k4','Avoided stockout exposure (24m)',`PKR ${fm(bs.shortage-im.shortage)}`,'lost margin + delayed-output cost avoided','good');
 K('k5','Inventory turns',im.turns.toFixed(1)+'x',`baseline ${bs.turns.toFixed(1)}x`);
 K('k6','Days inventory (DIO)',im.dio.toFixed(0)+' d',`baseline ${bs.dio.toFixed(0)} d`);
 K('k7','Cost saved per PKR of extra stock',((bs.total_cost-im.total_cost)/Math.max(im.avg_inv_value-bs.avg_inv_value,1)).toFixed(1)+' x','24-month relevant-cost saving / extra average inventory');
 const all=nodesSel(n=>true),lab=wlab.slice(a,b);
 mk('c1',{type:'line',data:{labels:lab,datasets:[{label:'Baseline',data:ser('base','v',all,a,b).map(x=>x/1e6),borderColor:COL.base,pointRadius:0,borderWidth:1.5},{label:'Improved',data:ser('imp','v',all,a,b).map(x=>x/1e6),borderColor:COL.imp,pointRadius:0,borderWidth:1.5}]},options:{plugins:{legend:{position:'bottom'}},scales:{y:{title:{display:true,text:'PKR million, all 15 SKU-locations'}},x:{ticks:{maxTicksLimit:10}}}}});
 const parts=[['holding','Holding'],['ordering','Ordering'],['shortage','Shortage / lost margin'],['emerg_prem','Expedite premium'],['writeoff','Expiry/obsolescence']],cc=['#1f4e9c','#8b95a5','#c0392b','#e08a00','#7b5ea7'];
 mk('c2',{type:'bar',data:{labels:['Baseline','Improved'],datasets:parts.map((p,i)=>({label:p[1],data:[bs[p[0]]/1e6,im[p[0]]/1e6],backgroundColor:cc[i]}))},options:{plugins:{legend:{position:'bottom'}},scales:{x:{stacked:true},y:{stacked:true,title:{display:true,text:'PKR million over 24 months'}}}}});
 const pts=p=>D.sc.filter(s=>s.policy==p).map(s=>({x:s.avg_inv_value/1e6,y:100*s.fill_rate,l:s.scenario}));
 mk('c3',{type:'scatter',data:{datasets:[{label:'Baseline',data:pts('Baseline'),backgroundColor:COL.base,pointRadius:6},{label:'Improved',data:pts('Improved'),backgroundColor:COL.imp,pointRadius:6}]},options:{plugins:{legend:{position:'bottom'},tooltip:{callbacks:{label:c=>c.raw.l+': PKR '+c.raw.x.toFixed(1)+'M, fill '+c.raw.y.toFixed(1)+'%'}}},scales:{x:{title:{display:true,text:'average inventory, PKR million (cash)'}},y:{title:{display:true,text:'FG fill rate (%)'},min:70,max:101}}}});
 let h='<tr><th>Scenario</th><th class="r">Base fill</th><th class="r">Impr. fill</th><th class="r">Base cost PKR M</th><th class="r">Impr. cost PKR M</th><th class="r">Cost change</th><th class="r">Extra inventory PKR M</th></tr>';
 for(const s of scn){const x=D.sc.find(t=>t.scenario==s&&t.policy=='Baseline'),y=D.sc.find(t=>t.scenario==s&&t.policy=='Improved');h+=`<tr style="${s==S0?'background:#eef4ff':''}"><td>${s}</td><td class="r">${pc(x.fill_rate)}</td><td class="r">${pc(y.fill_rate)}</td><td class="r">${(x.total_cost/1e6).toFixed(1)}</td><td class="r">${(y.total_cost/1e6).toFixed(1)}</td><td class="r ${y.total_cost<x.total_cost?'good':'bad'}">${(100*(y.total_cost/x.total_cost-1)).toFixed(0)}%</td><td class="r">${((y.avg_inv_value-x.avg_inv_value)/1e6).toFixed(1)}</td></tr>`}$('st').innerHTML=h;
 const g=D.sens.filter(s=>s.grid=='service_x_leadtime'),lts=[...new Set(g.map(s=>s.lt_mult))],svs=[...new Set(g.map(s=>s.service))];const mx=Math.max(...g.map(s=>s.total_cost));
 let q='<tr><th>Service target \\ lead-time x</th>'+lts.map(l=>`<th class="r">${l}x</th>`).join('')+'</tr>';for(const sv of svs){q+=`<tr><td>${pc(sv,0)}</td>`+lts.map(l=>{const r=g.find(s=>s.service==sv&&s.lt_mult==l);const a=r.total_cost/mx;return `<td class="r" style="background:rgba(192,57,43,${(0.08+0.5*a).toFixed(2)})">${(r.total_cost/1e6).toFixed(1)}<br><small>${pc(r.fill_rate)}</small></td>`}).join('')+'</tr>'}$('hm').innerHTML=q;
 const b1=D.be[0].breakeven,b2=D.be[1].breakeven;
 const B0=D.sc.find(s=>s.scenario=='Base case'&&s.policy=='Baseline'),I0=D.sc.find(s=>s.scenario=='Base case'&&s.policy=='Improved'),L3=D.sc.find(s=>s.scenario=='Lead time +30%'&&s.policy=='Improved');
 $('ci').innerHTML=`<p><b>Insight.</b> In the base case the improved policy lifts FG fill rate from ${pc(B0.fill_rate)} to ${pc(I0.fill_rate)} and cuts relevant cost by ${pc(1-I0.total_cost/B0.total_cost,0)}, but average inventory rises from PKR ${fm(B0.avg_inv_value)} to PKR ${fm(I0.avg_inv_value)} - a service-versus-cash trade-off to fund deliberately. It beats the baseline in every stress scenario; a +30% lead-time shock still cuts the improved policy's fill rate to ${pc(L3.fill_rate)}.</p>`;
 $('be').innerHTML=`<p><b>What would reverse the recommendation?</b></p><p>1) <b>The case rests on shortage exposure being real.</b> Excluding shortage, the improved policy costs about the same as the baseline (ordering and expedite savings offset higher holding and write-offs; break-even shortage multiplier ${b1.toFixed(4)}x). So if true shortage cost (lost margin + delayed output) were far below the assumed PKR ${D.margin.toFixed(0)} per lost pack, the saving would shrink proportionally.</p><p>2) Holding rate: the improved policy stays cheaper until the rate reaches ~${b2.toFixed(1)}x the 22% assumed rate.</p><p>3) <b>The real binding limit is cash:</b> the policy needs about PKR ${fm(D.sc.find(s=>s.scenario=='Base case'&&s.policy=='Improved').avg_inv_value-D.sc.find(s=>s.scenario=='Base case'&&s.policy=='Baseline').avg_inv_value)} more working capital. If management cannot fund this, adopt it only for the high-criticality imported inputs and DCs (phase 1).</p>`}
upd();
"""
ceo=page("CEO Dashboard","Inventory value, working capital, service-versus-cash trade-off, scenarios",sel('per','Trend period')+sel('scn','Scenario (KPIs and cost chart)'),["k1","k2","k3","k4","k5","k6","k7"],
 card("s7","Inventory value trend","weekly average closing value, PKR million",cv("c1"))+card("s5","Cost trade-off: baseline vs improved","relevant cost over 24-month test window (Dec-2024 to Nov-2026), selected scenario",cv("c2"))+
 card("s6","Service versus cash","each dot = scenario x policy; up and left is better",cv("c3"))+card("s6","Scenario comparison (24-month window)","re-planned improved policy vs unchanged baseline under each stress",'<div style="overflow:auto"><table id="st"></table></div>')+
 card("s6","Sensitivity: service target x lead-time stretch","improved policy total cost PKR M (fill rate beneath); darker = costlier",'<table id="hm"></table>')+card("s6 ins","Managerial insight","",'<div id="ci"></div><div id="be" style="margin-top:8px"></div>')+
 card("s12 rec","Recommendation","",'<p><b>Approve the improved replenishment policy in two phases:</b> phase 1 (imported vitamin inputs M01/M02/M03/M07 + four DCs, where lead times and stockouts concentrate); phase 2 (packaging and excipients with MOQ/lot tuning). Pair it with a supplier-reliability programme, because a 30% lead-time stretch costs more than the entire extra holding cost. Validate with real ABOT ERP data (lead-time history, true shortage margin, MOQs) before committing capital.</p>'),ceo_script)
open("../dashboards/3_CEO_Dashboard.html","w").write(ceo); print("ok",len(im)//1000,len(coo)//1000,len(ceo)//1000,"KB")
