"""Builds three self-contained, offline, interactive HTML dashboards (data and Chart.js embedded)."""
import json, math, numpy as np, pandas as pd
from params import *
CODE=ROOT/"code"; DASH=ROOT/"dashboards"

def rec(df): return json.loads(df.to_json(orient="records"))
def load(n): return pd.read_csv(OUT/f"{n}.csv")

CSS="""
:root{color-scheme:light;--ink:#172033;--muted:#5b6579;--line:#e4e8f0;--bg:#eef1f7;--card:#fff;--accent:#14213d;--hi:#2a78d6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:13.5px/1.5 Inter,system-ui,-apple-system,Segoe UI,Arial,sans-serif}
header{background:linear-gradient(120deg,#101a33 0%,#1d3461 60%,#24558f 100%);color:#fff;padding:20px 28px 22px;display:flex;justify-content:space-between;gap:18px;align-items:center;flex-wrap:wrap}
h1{font-size:23px;margin:0;letter-spacing:-.2px}header p{margin:4px 0 0;opacity:.82;font-size:13px}
.label{background:#fff4d6;border-bottom:1px solid #ecd58a;color:#6b4e00;font-weight:600;text-align:center;padding:6px 12px;font-size:12.5px}
main{padding:16px 24px 24px;max-width:1440px;margin:0 auto}
.filters{display:flex;gap:14px;flex-wrap:wrap;background:#fffffff2;border:1px solid var(--line);border-radius:14px;padding:12px 16px;align-items:flex-end;position:sticky;top:8px;z-index:5;box-shadow:0 6px 20px #14213d14}
.filters label{display:flex;flex-direction:column;font-size:11px;font-weight:600;color:var(--muted);gap:4px;text-transform:uppercase;letter-spacing:.4px}
.filters select,.filters button{font:inherit;padding:7px 10px;border:1px solid #cfd5e1;border-radius:8px;background:#fff;min-width:140px;color:var(--ink)}
.filters select:focus,.filters select:hover{border-color:var(--hi)}.filters button{cursor:pointer;min-width:0;background:var(--accent);color:#fff;border-color:var(--accent)}
.hint{margin:10px 2px 0;font-size:12px;color:var(--muted)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin:12px 0}
.tile{background:var(--card);border-radius:14px;padding:13px 16px;box-shadow:0 2px 10px #14213d12;border-top:4px solid var(--hi);transition:transform .15s}.tile:hover{transform:translateY(-2px)}
.lab{font-size:11px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.4px}.val{font-size:25px;font-weight:700;margin:3px 0;letter-spacing:-.4px}.sub{font-size:11.5px;color:var(--muted);min-height:16px}.sub.good{color:#006300}.sub.bad{color:#b3261e}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}.card{background:var(--card);border-radius:14px;padding:16px 18px;min-width:0;box-shadow:0 2px 10px #14213d12}
.c4{grid-column:span 4}.c5{grid-column:span 5}.c6{grid-column:span 6}.c7{grid-column:span 7}.c8{grid-column:span 8}.c12{grid-column:span 12}
h2{font-size:14.5px;margin:0 0 3px}.unit{font-size:11.5px;color:var(--muted);margin:0 0 10px}.box{position:relative;height:260px}.box.tall{height:340px}
table{width:100%;border-collapse:collapse;font-size:12px}th{text-align:left;color:var(--muted);font-weight:600;border-bottom:2px solid var(--line);padding:6px;cursor:pointer;user-select:none;position:sticky;top:0;background:#fff}th.r{text-align:right}th:hover{color:var(--hi)}th::after{content:" ↕";opacity:.35}
td{padding:6px;border-bottom:1px solid var(--line)}tbody tr:hover{background:#f2f6fd}.r{text-align:right;font-variant-numeric:tabular-nums}
.scroll{max-height:300px;overflow:auto}
.insight,.action{order:-1}.card.insight{background:#eef5fe;border-left:5px solid #2a78d6}.card.action{background:#ecf8f2;border-left:5px solid #1baf7a}.insight p,.action p,.action ul,.insight ul{margin:4px 0}.action ul,.insight ul{padding-left:18px}
.flag{white-space:nowrap;font-weight:600}.flag.bad{color:#b3261e}.flag.warn{color:#8a5a00}.flag.ok{color:#006300}
svg{width:100%;height:auto;display:block}.dcn{cursor:pointer}.maplegend{font-size:11.5px;color:var(--muted)}.empty{color:var(--muted)}
.sliders{display:flex;gap:20px;flex-wrap:wrap}.sliders label{font-size:12px;color:var(--muted);display:flex;flex-direction:column;min-width:170px}.sliders b{color:var(--ink)}input[type=range]{accent-color:var(--hi)}
footer{font-size:11.5px;color:var(--muted);padding:12px 22px 22px;text-align:center}
@media(max-width:1000px){.c4,.c5,.c6,.c7,.c8{grid-column:span 12}main{padding:12px 16px}.filters{position:static}header{padding:16px}}
"""
VIEWS=[]
def page(fname,title,sub,body,data,js): VIEWS.append(dict(file=fname,title=title,sub=sub,body=body,data=data,js=js))
def write_pages():
    """Three separate, unconnected dashboard files, each holding only its own view and data."""
    lib=(CODE/'chart.umd.js').read_text(); common=(CODE/'dash_common.js').read_text()
    for v in VIEWS:
        data=json.dumps(v["data"],separators=(',',':')).replace('</','<\\/')
        html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{v["title"]} | Surbex-Z network</title><style>{CSS}</style></head><body>
<header><div><h1>{v["title"]}</h1><p>{v["sub"]}</p></div></header><div class="label">{LABEL}</div>
<main>{v["body"]}</main><footer>{LABEL}<br>Abbott Laboratories (Pakistan) Limited · PSX: ABOT · Surbex-Z, 30-tablet pack · BOM v1.0 · Faria Zulfiqar (28774) · MGT-353 Milestone 3 · <a href="{GITHUB}">GitHub</a></footer>
<script>{lib}</script><script>{common}
(function(D){{{v["js"]}}})({data});
</script></body></html>"""
        (DASH/v["file"]).write_text(html)

def card(cls,title,unit,inner): return f'<section class="card {cls}"><h2>{title}</h2><p class="unit">{unit}</p>{inner}</section>'
def cv(i,tall=False): return f'<div class="box{" tall" if tall else ""}"><canvas id="{i}"></canvas></div>'

def main():
    DASH.mkdir(exist_ok=True)
    s=pd.read_csv(DATA/"shipments.csv"); s["month"]=s.dispatch_date.str[:7]
    s["dc"]=np.where(s.echelon=="primary",s.destination_id,s.origin_id); s["zone"]=np.where(s.echelon=="secondary",s.destination_id,"")
    s["dl"]=(s.status=="Delivered").astype(int); s["transit"]=1-s.dl; s["short"]=s.ordered_qty-s.shipped_qty
    s["over"]=(s.shipped_qty>np.where(s.echelon=="primary",PRIMARY_TRUCK_PACKS,SECONDARY_VAN_PACKS)).astype(int)
    g=s.groupby(["month","echelon","lane_id","dc","zone","road_km"],as_index=False).agg(n=("shipment_id","count"),q=("shipped_qty","sum"),oq=("ordered_qty","sum"),f=("freight_pkr","sum"),
        top=("freight_min_topup","sum"),tk=("chargeable_tonne_km","sum"),dl=("dl","sum"),ot=("on_time","sum"),inf=("in_full","sum"),otif=("otif","sum"),dam=("damaged_qty","sum"),tr=("transit","sum"),over=("over","sum")).round(2)
    late=s[(s.month>="2026-06")&(((s.on_time==0))|(s.status=="In transit"))].copy()
    late["days_late"]=(pd.to_datetime(late.delivered_date)-pd.to_datetime(late.promised_date)).dt.days
    late=late.sort_values("dispatch_date",ascending=False)[["shipment_id","month","echelon","dc","zone","dispatch_date","promised_date","delivered_date","shipped_qty","days_late","status"]]
    mgr=dict(rows=rec(g),late=rec(late),cap=PRIMARY_TRUCK_PACKS)
    body=f"""<div class="filters"><label>From month<select id="m1"></select></label><label>To month<select id="m2"></select></label><label>Distribution centre<select id="dc"></select></label>
<label>Demand zone<select id="zone"></select></label><label>Leg<select id="ech"></select></label><button id="reset">Reset filters</button></div>
<p class="hint">Click a bar in the lane, fleet or zone chart to filter the page; click it again to clear. Click a table heading to sort.</p>
<div class="tiles" id="tiles"></div><div class="grid">
{card("c6","Delivery performance trend","% of delivered shipments · target OTIF 95% · dips = stockouts in the Assignment 1 current-policy data",cv("otif"))}
{card("c6","Freight cost per tonne-km trend","PKR per chargeable tonne-km · includes fuel adjustment and minimum charges",cv("tkm"))}
{card("c7","Freight cost by lane (12 most expensive)","PKR in selected period · split into rate-card cost and minimum-charge top-up",cv("lane",True))}
{card("c5","Primary fleet utilisation by DC","packs per trip ÷ 8,000-pack vehicle · target 70%",cv("fleet",True))}
{card("c7","Shipments by demand zone","count of shipments in the selection, split into on-time-in-full and failed (in-transit shown separately)",cv("zones"))}
{card("c5","Service and capacity breaches by DC","count of shipments / trips in the selection · vehicle capacity 8,000 packs (plant → DC), 3,000 (DC → distributor)",'<div id="breach"></div>')}
{card("c12","Lane exceptions","Lanes with OTIF below 75% or minimum-charge top-ups above 25% of freight",'<div class="scroll" id="exc"></div>')}
{card("c12","Late and in-transit shipments (from June 2026)","newest first, up to 60 rows",'<div class="scroll" id="late"></div>')}
<section class="card c6 insight"><h2>Insight (updates with filters)</h2><div id="insight"></div></section>
<section class="card c6 action"><h2>Recommendation</h2><div id="action"></div></section></div>"""
    js="""
const months=[...new Set(D.rows.map(r=>r.month))].sort();
function init(){select('m1',months,'2025-12');select('m2',months,months.at(-1));
 select('dc',[['','All DCs'],...[...new Set(D.rows.map(r=>r.dc))].sort().map(x=>[x,short(x)])],'');
 select('zone',[['','All zones'],...[...new Set(D.rows.map(r=>r.zone).filter(Boolean))].sort().map(x=>[x,short(x)])],'');
 select('ech',[['secondary','DC → distributor'],['primary','Plant → DC'],['','Both legs']],'secondary');}
function render(){
 const f={a:$('m1').value,b:$('m2').value,dc:$('dc').value,z:$('zone').value,e:$('ech').value};
 const ok=r=>r.month>=f.a&&r.month<=f.b&&(!f.dc||r.dc===f.dc)&&(!f.z||r.zone===f.z);
 const R=D.rows.filter(r=>ok(r)&&(!f.e||r.echelon===f.e)), prim=D.rows.filter(r=>ok(r)&&r.echelon==='primary'&&!f.z);
 const t=k=>sum(R,r=>r[k]),dl=t('dl'),otif=t('otif')/dl,fl=sum(prim,r=>r.q)/(sum(prim,r=>r.n)*D.cap);
 tiles('tiles',[['Shipments',n0(t('n')),n0(t('tr'))+' still in transit'],['Packs shipped',n0(t('q')),pct(t('q')/t('oq'))+' of ordered'],['Freight spend',pkr(t('f')),'PKR '+(t('f')/t('q')).toFixed(2)+' per pack'],
  ['Cost per tonne-km','PKR '+(t('f')/t('tk')).toFixed(0),'chargeable weight'],['On-time',pct(t('ot')/dl),'delivered ≤ promised'],['In-full',pct(t('inf')/dl),'short or damaged fail'],
  ['OTIF',pct(otif),(otif>=.95?'✓ at target':'▲ '+((.95-otif)*100).toFixed(1)+' pts below 95%'),otif>=.95?'good':'bad'],['Fleet utilisation',isFinite(fl)?pct(fl):'–','plant → DC trips',fl<.7?'bad':'good']]);
 const ms=months.filter(m=>m>=f.a&&m<=f.b),by=m=>R.filter(r=>r.month===m),rt=(m,k)=>100*sum(by(m),r=>r[k])/sum(by(m),r=>r.dl);
 chart('otif','line',{labels:ms,datasets:[line('On-time',ms.map(m=>rt(m,'ot')),C.blue),line('In-full',ms.map(m=>rt(m,'inf')),C.orange),line('OTIF',ms.map(m=>rt(m,'otif')),C.violet),line('Target 95%',ms.map(()=>95),C.gray,{borderDash:[5,4],pointRadius:0})]},
  {scales:{x:xcat(),y:axis('%',{suggestedMin:50,max:100})},plugins:{tooltip:{callbacks:{label:c=>c.dataset.label+': '+c.parsed.y.toFixed(1)+'%'}}}});
 chart('tkm','line',{labels:ms,datasets:[line('PKR per tonne-km',ms.map(m=>sum(by(m),r=>r.f)/sum(by(m),r=>r.tk)),C.blue)]},{scales:{x:xcat(),y:axis('PKR / t-km')}});
 const L={};R.forEach(r=>{const l=L[r.lane_id]??={id:r.lane_id,dc:r.dc,zone:r.zone,e:r.echelon,km:r.road_km,f:0,top:0,q:0,dl:0,otif:0,n:0,tk:0};['f','top','q','dl','otif','n','tk'].forEach(k=>l[k]+=r[k]);});
 const lanes=Object.values(L).sort((a,b)=>b.f-a.f),nm=l=>short(l.id.slice(2)).replace('-',' → '),top=lanes.slice(0,12);
 chart('lane','bar',{labels:top.map(nm),datasets:[bar('Rate-card + fuel',top.map(l=>l.f-l.top),C.blue),bar('Minimum-charge top-up',top.map(l=>l.top),C.orange)]},
  {indexAxis:'y',onClick:(e,a)=>{if(a.length){const l=top[a[0].index];l.zone?pick('zone',l.zone):pick('dc',l.dc)}},onHover:hand,scales:{x:axis('PKR',{stacked:true}),y:xcat({stacked:true})},plugins:{tooltip:{callbacks:{label:c=>c.dataset.label+': '+pkr(c.parsed.x)}}}});
 const dcs=[...new Set(prim.map(r=>r.dc))].sort(),u=dcs.map(d=>{const x=prim.filter(r=>r.dc===d);return 100*sum(x,r=>r.q)/(sum(x,r=>r.n)*D.cap)});
 chart('fleet','bar',{labels:dcs.map(short),datasets:[bar('Utilisation %',u,C.blue),{type:'line',label:'Target 70%',data:dcs.map(()=>70),borderColor:C.gray,borderDash:[5,4],pointRadius:0,borderWidth:2}]},{onClick:(e,a)=>{if(a.length)pick('dc',dcs[a[0].index])},onHover:hand,scales:{x:xcat(),y:axis('%',{min:0,max:100})}});
 const zs=[...new Set(R.map(r=>r.zone||r.dc))].sort(),zv=(z,fn)=>sum(R.filter(r=>(r.zone||r.dc)===z),fn);
 chart('zones','bar',{labels:zs.map(short),datasets:[bar('On time and in full',zs.map(z=>zv(z,r=>r.otif)),C.blue),bar('Failed (late or short)',zs.map(z=>zv(z,r=>r.dl-r.otif)),C.orange),bar('In transit',zs.map(z=>zv(z,r=>r.tr)),C.gray)]},{onClick:(e,a)=>{if(a.length){const z=zs[a[0].index];pick(z.startsWith('Z-')?'zone':'dc',z)}},onHover:hand,scales:{x:xcat({stacked:true}),y:axis('shipments',{stacked:true})}});
 const bd=[...new Set(R.map(r=>r.dc))].sort();
 table('breach',[['DC'],['Late','r'],['Not in full','r'],['Damaged packs','r'],['Trips over vehicle capacity','r']],bd.map(d=>{const x=R.filter(r=>r.dc===d);return[short(d),n0(sum(x,r=>r.dl-r.ot)),n0(sum(x,r=>r.dl-r.inf)),n0(sum(x,r=>r.dam)),sum(x,r=>r.over)?flag(n0(sum(x,r=>r.over)),'bad'):flag('0','ok')]}));
 const ex=lanes.filter(l=>l.otif/l.dl<.75||l.top/l.f>.25).sort((a,b)=>b.top-a.top);
 table('exc',[['Lane'],['Leg'],['km','r'],['Shipments','r'],['Freight','r'],['PKR/pack','r'],['Top-up share','r'],['OTIF','r'],['Flag']],ex.map(l=>[nm(l),l.e,n0(l.km),n0(l.n),pkr(l.f),(l.f/l.q).toFixed(2),pct(l.top/l.f),pct(l.otif/l.dl),
  l.otif/l.dl<.75?flag('Service','bad'):flag('Small drops','warn')]),'No lane breaches either threshold.');
 const lt=D.late.filter(r=>ok(r)&&(!f.e||r.echelon===f.e)).slice(0,60);
 table('late',[['Shipment'],['Leg'],['DC'],['Zone'],['Dispatched'],['Promised'],['Delivered'],['Packs','r'],['Days late','r'],['Status']],lt.map(r=>[r.shipment_id,r.echelon,short(r.dc),short(r.zone)||'–',r.dispatch_date,r.promised_date,r.delivered_date||'–',n0(r.shipped_qty),r.days_late??'–',r.status==='In transit'?flag('In transit','warn'):flag('Late','bad')]));
 const worst=lanes.filter(l=>l.dl>20).sort((a,b)=>a.otif/a.dl-b.otif/b.dl)[0];
 $('insight').innerHTML=`<ul><li>In-full (${pct(t('inf')/dl)}) is ${t('inf')<t('ot')?'a bigger':'a smaller'} OTIF problem than on-time (${pct(t('ot')/dl)}). Short shipments come from stockouts under the Assignment 1 current policy, not from transport.</li>
 <li>Minimum charges add ${pkr(t('top'))} (${pct(t('top')/t('f'))} of freight in this selection): many drops are too small to cover the charge.</li>${worst?`<li>Weakest lane: <b>${nm(worst)}</b>, OTIF ${pct(worst.otif/worst.dl)} over ${n0(worst.km)} km.</li>`:''}</ul>`;
 $('action').innerHTML=`<ul><li><b>Consolidate to one drop per distributor per week.</b> On the planning year this cuts minimum-charge top-ups from PKR 1.06m to about PKR 0.10m. Agree the lower delivery frequency with distributors first, and pilot it in one region.</li>
 <li><b>Fix availability before buying more transport:</b> adopt the Assignment 1 recommended reorder points to lift in-full.</li><li><b>Raise vehicle fill</b> on plant → DC trips by fortnightly or combined loads where cover allows.</li></ul>`;
}
const pick=(id,v)=>{if(![...$(id).options].some(o=>o.value===v))return;$(id).value=$(id).value===v?'':v;setTimeout(render,0)};
init();render();document.querySelectorAll('select').forEach(e=>e.onchange=render);$('reset').onclick=()=>{init();render()};
"""
    page("1_Distribution_Manager.html","Distribution Manager Dashboard","Lane cost, on-time delivery, fleet use and exceptions · synthetic shipments Dec 2024 – Nov 2026",body,mgr,js)

    nodes=pd.read_csv(DATA/"nodes.csv"); flows=load("plan_flows"); util=load("dc_utilisation"); pu=load("plant_utilisation"); mon=load("plan_monthly"); sc=load("scenario_results"); loss=load("dc_loss_matrix"); ps=load("plan_summary"); duals=load("lp_duals")
    coo=dict(nodes=rec(nodes[["node_id","name","node_type","latitude","longitude"]]),flows=rec(flows),util=rec(util),pu=rec(pu),mon=rec(mon.fillna(0)),sc=rec(sc),loss=rec(loss),sum=rec(ps),
             cap={k:v[2] for k,v in DC_COST.items()},mineq=float(duals.loc[duals.constraint=="min_PLT_LAN","shadow_price_pkr"].iloc[0]))
    body=f"""<div class="filters"><label>Network plan<select id="plan"></select></label><label>Month (flows stay annual)<select id="month"></select></label><label>Focus DC (or click map)<select id="focus"></select></label><label>Disruption scenario<select id="scen"></select></label><button id="reset">Reset filters</button></div>
<p class="hint">Click a DC on the map or in the utilisation chart to focus on it. Click a table heading to sort.</p>
<div class="tiles" id="tiles"></div><div class="grid">
{card("c6","Network flows","annual packs, planning year Dec 2025 – Nov 2026",'<div id="map"></div>')}
{card("c6","DC capacity utilisation","% of throughput capacity · average month vs peak month · 80% watch line",cv("util",True)+'<div id="plants" style="margin-top:10px"></div>')}
{card("c8","Monthly DC utilisation trend","% of monthly throughput capacity, selected plan",cv("trend"))}
{card("c4","Bottlenecks and exceptions","selected plan",'<div class="scroll" id="bott"></div>')}
{card("c7","Disruption scenario: fill rate and service coverage","% of annual demand, by design and response",cv("scen_chart",True))}
{card("c5","Scenario detail","annual values · *includes production and forgone sales, so lost volume shows as a cost",'<div class="scroll" id="scen_tbl" style="max-height:330px"></div>')}
{card("c12","Loss of any single DC (full year)","every DC of each design removed in turn",'<div class="scroll" id="loss"></div>')}
<section class="card c6 insight"><h2>Insight</h2><div id="insight"></div></section><section class="card c6 action"><h2>Recommendation</h2><div id="action"></div></section></div>"""
    js="""
const plans=D.sum.map(s=>s.plan),months=[...new Set(D.mon.map(m=>m.month))];
select('plan',plans,'Recommended: Stage 1');select('month',[['','Full year'],...months.map(m=>[m,m])],'');
select('focus',[['','All DCs'],...Object.keys(D.cap).map(x=>[x,short(x)])],'');
const scn=[...new Map(D.sc.filter(r=>r.scenario_id!=='S0').map(r=>[r.scenario_id,r.scenario_id+' · '+r.scenario])).entries()].sort();select('scen',scn,'S3');
function render(){
 const p=$('plan').value,m=$('month').value,fo=$('focus').value,sid=$('scen').value,s=D.sum.find(x=>x.plan===p),U=D.util.filter(u=>u.plan===p&&u.is_open),M=D.mon.filter(x=>x.plan===p),mm=M.find(x=>x.month===m);
 const F=D.flows.filter(f=>f.plan===p);
 netmap('map',D.nodes,F,PC[p],{focus:fo,onClick:id=>{$('focus').value=$('focus').value===id?'':id;render()}});
 const uv=u=>mm?mm['util_'+u.dc_id]:u.avg_utilisation, peak=U.reduce((a,b)=>a.peak_utilisation>b.peak_utilisation?a:b), kor=D.pu.find(x=>x.plan===p&&x.plant_id==='PLT-KOR');
 tiles('tiles',[['DCs stocking',s.n_dcs,s.open_dcs.replace(/DC-/g,'').replaceAll(' | ',', ')],['Packs'+(m?' ('+m+')':' per year'),n0(mm?mm.demand_packs:s.demand_packs),'demand served: '+pct(s.fill_rate)],
  ['Network cost'+(m?' (month)':''),pkr(mm?mm.network_cost_pkr:s.network_cost_pkr),'excludes production'],['Highest DC peak use',pct(peak.peak_utilisation),short(peak.dc_id),peak.peak_utilisation>.8?'bad':'good'],
  ['Korangi peak use',pct(kor.peak_utilisation),'single main source','' ],['Total landed cost'+(m?' (year)':''),pkr(s.total_landed_pkr),'PKR '+s.landed_cost_per_pack.toFixed(2)+' per pack'],['Within service window',pct(s.service_within_window),'expected on-time '+pct(s.expected_on_time),'good'],['Avg DC → zone distance',n0(s.avg_dc_zone_km)+' km',n0(s.safety_stock_packs)+' packs safety stock']]);
 const sel=fo?U.filter(u=>u.dc_id===fo):U;
 chart('util','bar',{labels:sel.map(u=>short(u.dc_id)),datasets:[bar(m?'Selected month':'Average month',sel.map(u=>100*uv(u)),PC[p]),bar('Peak month',sel.map(u=>100*u.peak_utilisation),C.orange),{type:'line',label:'80% watch',data:sel.map(()=>80),borderColor:C.gray,borderDash:[5,4],pointRadius:0,borderWidth:2}]},{onClick:(e,a)=>{if(a.length){const id=sel[a[0].index].dc_id;$('focus').value=$('focus').value===id?'':id;setTimeout(render,0)}},onHover:hand,scales:{x:xcat(),y:axis('%',{min:0,max:100})}});
 table('plants',[['Site'],['Packs/year','r'],['Average use','r'],['Peak use','r']],D.pu.filter(x=>x.plan===p).map(x=>[(short(x.plant_id)==='KOR'?'Korangi':'Landhi')+' plant',n0(x.packs),pct(x.avg_utilisation),pct(x.peak_utilisation)]).concat(sel.map(u=>[short(u.dc_id)+' DC throughput',n0(u.throughput_packs),pct(u.avg_utilisation),pct(u.peak_utilisation)])));
 const cols=[C.blue,C.aqua,C.violet,C.orange,'#eda100','#e87ba4'],ids=Object.keys(D.cap);
 chart('trend','line',{labels:months,datasets:sel.map(u=>line(short(u.dc_id),M.map(x=>100*x['util_'+u.dc_id]),cols[ids.indexOf(u.dc_id)]))},{scales:{x:xcat(),y:axis('%',{min:0,max:100})}});
 const b=[];U.forEach(u=>{if(u.peak_utilisation>.8)b.push([short(u.dc_id)+' DC',flag('Peak '+pct(u.peak_utilisation),'bad')]);else if(u.peak_utilisation>.7)b.push([short(u.dc_id)+' DC',flag('Peak '+pct(u.peak_utilisation),'warn')])});
 F.filter(f=>f.echelon==='secondary'&&f.road_km>300&&(!fo||f.origin_id===fo)).sort((a,b)=>b.road_km-a.road_km).forEach(f=>b.push([short(f.origin_id)+' → '+short(f.destination_id),flag(n0(f.road_km)+' km, '+n0(f.packs)+' packs','warn')]));
 b.push(['Korangi line',flag('Single point of failure','bad')]);b.push(['Landhi minimum commitment',flag('costs PKR '+D.mineq.toFixed(1)+'/pack (LP shadow price)','warn')]);
 table('bott',[['Where'],['Issue']],b);
 const S=D.sc.filter(r=>r.scenario_id===sid),lab=r=>[r.design.replace(' (base)',''),r.response.length>34?r.response.slice(0,33)+'…':r.response];
 chart('scen_chart','bar',{labels:S.map(lab),datasets:[bar('Fill rate',S.map(r=>100*r.fill_rate),C.blue),bar('Within service window',S.map(r=>100*r.service_within_window),C.aqua)]},{indexAxis:'y',scales:{x:axis('%',{min:0,max:100}),y:xcat({ticks:{font:{size:10}}})}});
 const base=d=>D.sc.find(r=>r.scenario_id==='S0'&&r.design===d)||D.sc.find(r=>r.scenario_id==='S0'&&r.design==='Full redesign for scenario');
 table('scen_tbl',[['Design / response'],['Network cost','r'],['Total cost vs base*','r'],['Unmet packs','r']],S.map(r=>[`<b>${r.design.replace(' (base)','')}</b><br>${r.response}<br><span class="unit">${r.open_dcs.replace(/DC-/g,'')}</span>`,pkr(r.network_cost_pkr),pkr(r.economic_cost_pkr-base(r.design).economic_cost_pkr),n0(r.unmet_packs)]));
 table('loss',[['Design'],['DC lost'],['Response'],['Fill rate','r'],['In window','r'],['Unmet packs','r'],['Network cost','r']],D.loss.filter(r=>!fo||r.lost_dc===fo).map(r=>[r.design,short(r.lost_dc),r.response,r.fill_rate<.995?flag(pct(r.fill_rate),'bad'):pct(r.fill_rate),r.service_within_window<.9?flag(pct(r.service_within_window),'warn'):pct(r.service_within_window),n0(r.unmet_packs),pkr(r.network_cost_pkr)]));
 const o=D.sc.filter(r=>r.scenario_id==='S3'&&r.design==='Recommended: Stage 1');
 $('insight').innerHTML=`<ul><li>Capacity is not the constraint in a normal year: the busiest DC peaks at ${pct(peak.peak_utilisation)} in this plan.</li>
 <li>The real exposure is supply. If Korangi is down in the peak month, fill rate for that month falls to <b>${pct(o[0].outage_month_fill_rate)}</b>; with a Landhi second shift and pre-built stock it is <b>${pct(o[1].outage_month_fill_rate)}</b>.</li>
 <li>Re-allocating flows across the same four DCs saves almost nothing; the saving comes from changing the footprint.</li></ul>`;
 $('action').innerHTML=`<ul><li>Keep Karachi, Lahore and Islamabad as stocking points; transfer Peshawar's zones to Islamabad after a service pilot.</li>
 <li>Write a Korangi outage plan: qualify the Landhi second shift and hold about 12,000 packs of pre-built stock before the winter–Ramadan peak.</li>
 <li>Name Multan as the standby site if Lahore is lost.</li></ul>`;
}
render();document.querySelectorAll('select').forEach(e=>e.onchange=render);
$('reset').onclick=()=>{$('plan').value='Recommended: Stage 1';$('month').value='';$('focus').value='';$('scen').value='S3';render()};
"""
    page("2_COO.html","COO Dashboard","DC utilisation, network flows, bottlenecks and disruption scenarios",body,coo,js)

    sens=load("sensitivity"); en=load("footprint_enumeration"); rev=load("reversal_tests"); memo=load("min_charge_memo")
    fix={k:v[0] for k,v in DC_COST.items()}
    cts=[]
    for plan,fl in flows.groupby("plan"):
        u=util[util.plan==plan].set_index("dc_id"); pri=fl[fl.echelon=="primary"].groupby("destination_id").freight_pkr.sum()
        hr={k:v[1] for k,v in DC_COST.items()}
        for r in fl[fl.echelon=="secondary"].itertuples():
            j=r.origin_id; shared=(pri[j]+u.fixed_pkr[j]+u.holding_pkr[j])/u.throughput_packs[j]
            cts.append(dict(plan=plan,zone=r.destination_id,dc=j,packs=r.packs,per_pack=round(shared+hr[j]+r.freight_pkr/r.packs,3)))
    ct=pd.DataFrame(cts); chk=(ct.per_pack*ct.packs).groupby(ct.plan).sum()
    for r in ps.itertuples(): assert abs(chk[r.plan]-r.network_cost_pkr)<2000,(r.plan,chk[r.plan],r.network_cost_pkr)
    ct.to_csv(OUT/"cost_to_serve.csv",index=False)
    ceo=dict(cts=rec(ct),nodes=coo["nodes"],flows=coo["flows"],sum=rec(ps),mon=rec(mon[["month","plan","network_cost_pkr"]]),sens=rec(sens),en=rec(en),sc=rec(sc),rev=rec(rev),fix=fix,existing=EXISTING)
    body=f"""<div class="filters"><label>Compare as-is with<select id="plan"></select></label><label>Under scenario<select id="scen"></select></label><button id="reset">Reset what-if</button></div>
<p class="hint">Move the sliders to test fixed costs, or click a plan's bar in the cost chart to compare it with today.</p>
<section class="card" style="margin-top:12px"><h2>What-if: fixed cost allocated to Surbex-Z at each DC</h2><p class="unit">The least certain and most influential assumption. Flows do not depend on fixed cost for a given footprint, so the saving updates exactly.</p><div class="sliders" id="sliders"></div></section>
<div class="tiles" id="tiles"></div><div class="grid">
{card("c5","Network footprint","stocking points and annual flows",'<div id="map"></div>')}
{card("c7","Annual network cost by component","PKR million, planning year · production (≈ PKR 93m, same in every plan) excluded",cv("stack",True)+'<div id="sumtbl" style="margin-top:8px"></div>')}
{card("c6","Cumulative saving trend","PKR, month by month through the planning year",cv("cum"))}
{card("c6","Cost vs service for every possible footprint","network cost incl. forgone sales, all DC combinations · lower and further right is better · hover for the DC list",cv("scatter"))}
{card("c7","Cost-to-serve by demand zone","network PKR per pack · primary freight, DC fixed and holding allocated by DC throughput · base fixed costs",cv("cts"))}
{card("c5","Scenario resilience","annual advantage over as-is in each scenario, PKR (incl. forgone sales) · S4 compares each design's own worst DC loss",cv("resil"))}
{card("c6","What moves the saving (top five)","change in annual saving versus base, PKR · low and high assumption values",cv("torn"))}
{card("c6","What would reverse the footprint choice","tested on the mathematical optimum (Karachi, Islamabad, Multan)",'<div class="scroll" id="rev"></div>')}
{card("c12","Risk and fixed-cost exposure","",'<div id="risk"></div>')}
<section class="card c6 insight"><h2>Insight</h2><div id="insight"></div></section><section class="card c6 action"><h2>Decision requested</h2><div id="action"></div></section></div>"""
    js="""
const plans=D.sum.map(s=>s.plan).filter(p=>p!=='As-is'),A=D.sum.find(s=>s.plan==='As-is');
select('plan',plans,'Recommended: Stage 1');
select('scen',[['S0','Base case'],['S1','Fuel +15%'],['S2','Demand +20%'],['S3','Plant outage (with response)'],['S4','Worst single DC loss (with response)'],['S5','Volume freight discount']],'S0');
const dmap={'LP: re-allocate (same 4 DCs)':'As-is rules','Recommended: Stage 1':'Recommended: Stage 1','MILP optimum':'MILP optimum (base)'};
const mult=Object.fromEntries(Object.keys(D.fix).map(k=>[k,1]));
function sliders(){$('sliders').innerHTML=Object.keys(D.fix).filter(k=>k!=='DC-SUK').map(k=>`<label>${short(k)}: <b id="v_${k}"></b><input type="range" min="0.4" max="1.8" step="0.05" value="${mult[k]}" data-k="${k}" aria-label="${k} fixed cost multiplier"></label>`).join('');
 $('sliders').querySelectorAll('input').forEach(i=>i.oninput=()=>{mult[i.dataset.k]=+i.value;render()});}
const openOf=s=>s.open_dcs.split(' | ');
const fixedOf=s=>12*openOf(s).reduce((t,k)=>t+D.fix[k]*mult[k],0);
const adj=s=>s.network_cost_pkr-s.dc_fixed_pkr+fixedOf(s);
function render(){
 const p=$('plan').value,sid=$('scen').value,s=D.sum.find(x=>x.plan===p);
 Object.keys(D.fix).forEach(k=>{const e=$('v_'+k);if(e)e.textContent='PKR '+n0(D.fix[k]*mult[k]/1000)+'k / month'});
 const saving=adj(A)-adj(s);
 const sa=D.sc.filter(r=>r.scenario_id===sid&&r.design==='As-is rules').at(-1),sp=D.sc.filter(r=>r.scenario_id===sid&&r.design===dmap[p]).at(-1);
 const ssave=sa.economic_cost_pkr-sp.economic_cost_pkr+(fixedOf(A)-A.dc_fixed_pkr)-(fixedOf(s)-s.dc_fixed_pkr);
 const shown=sid==='S0'?saving:ssave,pay=shown>1000?s.one_off_cost_pkr/shown:NaN;
 tiles('tiles',[['Annual saving vs as-is',pkr(shown),sid==='S0'?pct(saving/adj(A))+' of network cost':'under selected scenario',shown>0?'good':'bad'],['Network cost per year',pkr(sid==='S0'?adj(s):sp.network_cost_pkr),'as-is '+pkr(sid==='S0'?adj(A):sa.network_cost_pkr)],
  ['One-off cost',pkr(s.one_off_cost_pkr),'assumed exit / set-up'],['Payback',isFinite(pay)?pay.toFixed(1)+' years':'none',s.one_off_cost_pkr?'simple, undiscounted':'no change to sites'],
  ['Fixed-cost exposure',pkr(fixedOf(s)),pkr(fixedOf(s)-fixedOf(A))+' vs as-is'],['Footprint',s.n_dcs+' DCs',openOf(s).map(short).join(', ')],['Service coverage',pct(sp.service_within_window),'fill rate '+pct(sp.fill_rate),sp.service_within_window<.9?'bad':'good']]);
 netmap('map',D.nodes,D.flows.filter(f=>f.plan===p),PC[p]);
 const P=D.sum,comp=[['Primary freight','primary_freight_pkr',C.blue],['Secondary freight','secondary_freight_pkr',C.aqua],['Handling','handling_pkr','#eda100'],['DC fixed',null,C.violet],['Inventory holding','holding_pkr',C.orange]];
 chart('stack','bar',{labels:['As-is','LP re-allocate','Stage 1','MILP optimum'],datasets:comp.map(c=>bar(c[0],P.map(x=>(c[1]?x[c[1]]:fixedOf(x))/1e6),c[2]))},{onClick:(e,a)=>{if(a.length&&a[0].index>0){$('plan').value=D.sum[a[0].index].plan;setTimeout(render,0)}},onHover:hand,scales:{x:xcat({stacked:true}),y:axis('PKR million',{stacked:true})},plugins:{tooltip:{callbacks:{label:c=>c.dataset.label+': PKR '+c.parsed.y.toFixed(2)+'m',footer:i=>'Total: PKR '+i.reduce((t,x)=>t+x.parsed.y,0).toFixed(2)+'m'}}}});
 table('sumtbl',[['Plan'],['Network cost','r'],['Per pack','r'],['Saving','r']],P.map(x=>[x.plan===p?'<b>'+x.plan+'</b>':x.plan,pkr(adj(x)),'PKR '+(adj(x)/x.served_packs).toFixed(2),pkr(adj(A)-adj(x))]));
 const months=[...new Set(D.mon.map(m=>m.month))];
 chart('cum','line',{labels:months,datasets:['Recommended: Stage 1','MILP optimum'].map(q=>{let c=0;const x=D.sum.find(v=>v.plan===q);const fd=(fixedOf(A)-A.dc_fixed_pkr-(fixedOf(x)-x.dc_fixed_pkr))/12;
   return line(q,months.map(m=>{c+=D.mon.find(r=>r.month===m&&r.plan==='As-is').network_cost_pkr-D.mon.find(r=>r.month===m&&r.plan===q).network_cost_pkr+fd;return c}),PC[q])})},{scales:{x:xcat(),y:axis('PKR',{ticks:{callback:v=>(v/1e6).toFixed(1)+'m'}})},plugins:{tooltip:{callbacks:{label:c=>c.dataset.label+': '+pkr(c.parsed.y)}}}});
 const pts=D.en.filter(e=>e.status==='Optimal').map(e=>{const o=e.open_dcs.split(' | ');return{x:100*e.service_within_window,y:(e.economic_cost_pkr-D.sum[0].production_pkr+12*o.reduce((t,k)=>t+D.fix[k]*(mult[k]-1),0))/1e6,o:e.open_dcs}});
 const tag=q=>pts.filter(x=>x.o===D.sum.find(v=>v.plan===q).open_dcs);
 chart('scatter','scatter',{datasets:[{label:'Other footprints',data:pts,backgroundColor:'#b9bec6',pointRadius:4},...['As-is','Recommended: Stage 1','MILP optimum'].map((q,i)=>({label:q,data:tag(q),backgroundColor:PC[q],borderColor:'#fff',borderWidth:2,pointRadius:8,pointStyle:['circle','rectRot','triangle'][i]}))].reverse()},
  {interaction:{mode:'nearest',intersect:true},scales:{x:axis('Demand within service window %',{max:101}),y:axis('PKR million',{max:20})},plugins:{tooltip:{callbacks:{label:c=>[c.raw.o.replace(/DC-/g,''),'Service '+c.raw.x.toFixed(1)+'% · PKR '+c.raw.y.toFixed(2)+'m']}}}});
 const zl=D.cts.filter(r=>r.plan==='As-is').map(r=>r.zone),cts=q=>zl.map(z=>D.cts.find(r=>r.plan===q&&r.zone===z).per_pack);
 chart('cts','bar',{labels:zl.map(short),datasets:[bar('As-is',cts('As-is'),C.blue),bar(p,cts(p),PC[p]===C.blue?C.orange:PC[p])]},{scales:{x:xcat(),y:axis('PKR per pack')}});
 const ids=['S0','S1','S2','S3','S4','S5'];
 chart('resil','bar',{labels:['Base','Fuel +15%','Demand +20%','Plant outage','DC loss','Discount'],datasets:['Recommended: Stage 1','MILP optimum (base)'].map(d=>bar(d.replace(' (base)',''),ids.map(i=>D.sc.filter(r=>r.scenario_id===i&&r.design==='As-is rules').at(-1).economic_cost_pkr-D.sc.filter(r=>r.scenario_id===i&&r.design===d).at(-1).economic_cost_pkr),PC[d]))},
  {scales:{x:xcat(),y:axis('PKR',{ticks:{callback:v=>(v/1e6).toFixed(1)+'m'}})},plugins:{tooltip:{callbacks:{label:c=>c.dataset.label+': '+pkr(c.parsed.y)}}}});
 const des=p==='MILP optimum'?'MILP optimum (base)':'Recommended: Stage 1',T=D.sens.filter(r=>r.design===des).sort((a,b)=>a.rank-b.rank).slice(0,5);
 chart('torn','bar',{labels:T.map(r=>r.parameter),datasets:[bar('Low value',T.map(r=>r.saving_low_pkr-r.saving_base_pkr),C.blue,{borderWidth:0}),bar('High value',T.map(r=>r.saving_high_pkr-r.saving_base_pkr),C.orange,{borderWidth:0})]},
  {indexAxis:'y',scales:{x:axis('Change in saving, PKR',{ticks:{callback:v=>(v/1e3)+'k'}}),y:xcat({stacked:true})},plugins:{tooltip:{callbacks:{label:c=>{const r=T[c.dataIndex],lo=c.datasetIndex===0;return`${c.dataset.label} (×${(+(lo?r.low_multiplier:r.high_multiplier)).toFixed(2)}): ${pkr(c.parsed.x)}`}}}}});
 table('rev',[['Assumption'],['Direction'],['Changes at','r'],['New footprint']],D.rev.filter(r=>r.first_multiplier_that_changes_footprint!=null).map(r=>[r.parameter,r.direction,'× '+r.first_multiplier_that_changes_footprint,r.new_footprint.replace(/DC-/g,'')]));
 table('risk',[['Risk'],['Exposure'],['Control'],['Rating']],[
  ['Korangi line outage in peak month','About half of that month\\'s demand unserved without a response','Landhi second shift + pre-built stock',flag('High','bad')],
  ['Loss of Karachi DC','Southern zones served from far away; service coverage drops sharply','Temporary Sukkur or third-party site',flag('High','bad')],
  ['Fixed-cost assumption wrong','Saving is driven almost entirely by DC fixed cost','Obtain actual space, staff and lease cost before deciding',flag('High','bad')],
  ['Longer last leg after closing Peshawar','Expected on-time slightly lower','Pilot for 3 months with exit criteria',flag('Medium','warn')],
  ['New site (Multan, Stage 2)','Extra one-off cost; Lahore market served from 380 km','Do not approve until Stage 1 is measured',flag('Medium','warn')],
  ['Fuel +15% or demand +20%','Cost rises; Stage 1 footprint still saves','Quarterly review of rates and capacity',flag('Low','ok')]]);
 const rs=D.sum[2],mi=D.sum[3];
 $('insight').innerHTML=`<ul><li><b>Stage 1</b> (stop stocking in Peshawar) saves ${pkr(adj(A)-adj(rs))} a year, ${pct((adj(A)-adj(rs))/adj(A))} of network cost.</li>
 <li>The mathematical optimum also moves Lahore stock to Multan and saves ${pkr(adj(A)-adj(mi))}; the extra ${pkr(adj(rs)-adj(mi))} rests on an assumed fixed-cost gap and adds distance to the largest market.</li>
 <li>The saving is small against about PKR 93m of production cost in the model: this is a footprint tidy-up, not a transformation.</li></ul>`;
 $('action').innerHTML=`<p><b>Approve Stage 1 as a pilot, not the Multan move.</b></p><ul><li>Before closing: confirm the real Surbex-Z fixed cost at Peshawar and the real distributor delivery windows.</li><li>Go live only if on-time stays at or above 94% in a 3-month pilot.</li><li>Fund the Korangi outage plan regardless of the footprint decision.</li></ul>`;
}
sliders();render();document.querySelectorAll('select').forEach(e=>e.onchange=render);$('reset').onclick=()=>{Object.keys(mult).forEach(k=>mult[k]=1);sliders();render()};
"""
    page("3_CEO.html","CEO Dashboard","Annual savings, network footprint, fixed-cost exposure and risk",body,ceo,js)
    write_pages()
    print("dashboards built")
if __name__=="__main__": main()
