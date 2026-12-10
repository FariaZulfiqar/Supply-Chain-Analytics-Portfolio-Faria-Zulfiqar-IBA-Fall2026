"use strict";
const $=id=>document.getElementById(id);
const C={blue:'#2a78d6',aqua:'#1baf7a',yellow:'#eda100',violet:'#4a3aa7',red:'#d03b3b',orange:'#eb6834',gray:'#9aa3af',grid:'#eaedf2',ink:'#17202e',muted:'#5b6575'};
Chart.defaults.font.family='system-ui,-apple-system,Segoe UI,Arial,sans-serif';Chart.defaults.color=C.muted;Chart.defaults.font.size=11.5;
Chart.defaults.maintainAspectRatio=false;Chart.defaults.animation.duration=250;
const L=D.lines, N=L.m.length, M=D.months, NM=M.length;
const mlab=M.map(m=>new Date(m+'-01T00:00:00').toLocaleString('en-US',{month:'short'})+' '+m.slice(2,4));
const sum=(a,f)=>{let s=0;for(const x of a){const v=f(x);if(v===v&&v!==null)s+=v}return s};
const tot=(idx,col)=>sum(idx,i=>L[col][i]);
const mean=(idx,col)=>{let s=0,n=0;for(const i of idx){const v=L[col][i];if(v!==null){s+=v;n++}}return n?s/n:NaN};
const ratio=(a,b)=>b?a/b:NaN;
const n0=v=>isFinite(v)?Math.round(v).toLocaleString('en-US'):'–';
const d1=v=>isFinite(v)?v.toFixed(1):'–';
const pct=v=>isFinite(v)?(100*v).toFixed(1)+'%':'–';
const pkr=v=>{if(!isFinite(v))return'–';const a=Math.abs(v),s=v<0?'−':'';return s+'PKR '+(a>=1e6?(a/1e6).toFixed(a>=1e8?0:1)+'m':a>=1e3?(a/1e3).toFixed(0)+'k':n0(a))};
const sname=i=>D.suppliers[i].name.replace(' (synthetic)','');

/* ---------- filters ---------- */
const F={from:0,to:NM-1,cat:-1,sup:-1,imp:-1,crit:-1,eq:-1,sc:'S0'};
function opt(id,list,val){$(id).innerHTML=list.map(o=>`<option value="${o[0]}">${o[1]}</option>`).join('');$(id).value=val}
function initFilters(){
 opt('f_from',mlab.map((m,i)=>[i,m]),0);opt('f_to',mlab.map((m,i)=>[i,m]),NM-1);
 opt('f_cat',[[-1,'All categories'],...D.cats.map((c,i)=>[i,c])],-1);
 opt('f_sup',[[-1,'All suppliers'],...D.suppliers.map((s,i)=>[i,s.id+' · '+sname(i)])],-1);
 opt('f_imp',[[-1,'Local and import'],[0,'Local'],[1,'Import']],-1);
 opt('f_crit',[[-1,'All criticality'],[2,'High'],[1,'Medium'],[0,'Low']],-1);
 if($('f_eq'))opt('f_eq',[[-1,'All equipment'],...D.equipment.map((e,i)=>[i,e])],-1);
 if($('f_sc'))opt('f_sc',D.scen.filter(s=>s.plan==='Current practice').map(s=>[s.code,s.scenario]),'S0');
 for(const k of Object.keys(F)){const el=$('f_'+k);if(el)el.onchange=()=>{F[k]=k==='sc'?el.value:+el.value;if(F.from>F.to){if(k==='from'){F.to=F.from;$('f_to').value=F.to}else{F.from=F.to;$('f_from').value=F.from}}render()}}
 $('reset').onclick=()=>{Object.assign(F,{from:0,to:NM-1,cat:-1,sup:-1,imp:-1,crit:-1,eq:-1,sc:'S0'});for(const k in F){const el=$('f_'+k);if(el)el.value=F[k]}render()};
}
function setFilter(k,v){F[k]=F[k]===v?-1:v;const el=$('f_'+k);if(el)el.value=F[k];render()}
const dims=r=>(F.cat<0||r.c===F.cat)&&(F.sup<0||r.s===F.sup)&&(F.imp<0||D.suppliers[r.s].imp===F.imp)&&(F.crit<0||r.cr===F.crit);
const inP=m=>m>=F.from&&m<=F.to;
function select(){const out=[];for(let i=0;i<N;i++){if(inP(L.m[i])&&(F.cat<0||L.c[i]===F.cat)&&(F.sup<0||L.s[i]===F.sup)&&(F.imp<0||D.suppliers[L.s[i]].imp===F.imp)&&(F.crit<0||L.cr[i]===F.crit)&&(F.eq<0||!$('f_eq')||!onView('coo')||L.eq[i]===F.eq))out.push(i)}return out}
const byMonth=idx=>{const a=Array.from({length:NM},()=>[]);for(const i of idx)a[L.m[i]].push(i);return a.slice(F.from,F.to+1)};
const labels=()=>mlab.slice(F.from,F.to+1);
function group(idx,col){const g=new Map();for(const i of idx){const k=L[col][i];if(!g.has(k))g.set(k,[]);g.get(k).push(i)}return g}

/* ---------- drawing ---------- */
const charts={};
function chart(id,type,data,o={}){if(charts[id])charts[id].destroy();
 const opts=Object.assign({interaction:{mode:o.indexAxis==='y'?'nearest':'index',intersect:false},plugins:{},scales:{}},o);
 if(o.indexAxis==='y')opts.interaction={mode:'index',intersect:false,axis:'y'};
 opts.plugins.legend=Object.assign({display:data.datasets.length>1,position:'top',align:'start',labels:{boxWidth:10,boxHeight:10}},(o.plugins||{}).legend||{});
 charts[id]=new Chart($(id),{type,data,options:opts});}
const ax=(title,x={})=>Object.assign({title:{display:!!title,text:title},grid:{color:C.grid},border:{display:false},beginAtZero:true},x);
const cat=(x={})=>Object.assign({grid:{display:false},ticks:{autoSkip:true,maxRotation:0}},x);
const line=(label,data,color,x={})=>Object.assign({label,data,borderColor:color,backgroundColor:color,borderWidth:2,pointRadius:1.5,pointHoverRadius:5,tension:0},x);
const bar=(label,data,color,x={})=>Object.assign({label,data,backgroundColor:color,borderRadius:3,maxBarThickness:26,borderColor:'#fff',borderWidth:1},x);
const click=fn=>({onClick:(e,a)=>{if(a.length)fn(a[0].index)},onHover:(e,a)=>{e.native.target.style.cursor=a.length?'pointer':'default'}});
function tiles(id,list){$(id).innerHTML=list.map(t=>`<div class="tile"><div class="lab">${t[0]}</div><div class="val">${t[1]}</div><div class="sub ${t[3]||''}">${t[2]||''}</div></div>`).join('')}
function table(id,cols,rows,onRow){
 const el=$(id);el.innerHTML=rows.length?`<table><thead><tr>${cols.map(c=>`<th class="${c[1]||''}">${c[0]}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr class="${onRow?'click':''}" data-k="${r.key??''}">${r.v.map((v,i)=>`<td class="${cols[i][1]||''}" data-s="${r.s?r.s[i]??'':''}">${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'<p class="empty">Nothing to show for this selection.</p>';
 el.querySelectorAll('th').forEach((th,i)=>th.onclick=()=>{const b=el.querySelector('tbody'),dir=th.dataset.d==='1'?-1:1;th.dataset.d=dir;
  const val=r=>{const c=r.cells[i];return c.dataset.s!==''?+c.dataset.s:c.textContent};
  [...b.rows].sort((x,y)=>{const a=val(x),c=val(y);return dir*(typeof a==='number'&&typeof c==='number'?a-c:String(a).localeCompare(String(c)))}).forEach(r=>b.appendChild(r))});
 if(onRow)el.querySelectorAll('tbody tr').forEach(tr=>tr.onclick=()=>onRow(+tr.dataset.k));
}
const flag=(t,c)=>`<span class="flag ${c}">${c==='bad'?'▲':c==='warn'?'●':'✓'} ${t}</span>`;
const say=(id,html)=>$(id).innerHTML=html;

/* ---------- supplier summary for the current selection ---------- */
function supplierRows(idx){const g=group(idx,'s');return [...g].map(([s,a])=>{const el=a.filter(i=>L.el[i]);const rec=a.filter(i=>L.rcv[i]);const bil=a.filter(i=>L.bil[i]);
  return {s,spend:tot(a,'inv'),otif:ratio(tot(el,'otif'),el.length),rej:ratio(tot(rec,'rej'),rec.length),mm:ratio(tot(bil,'exc'),bil.length),leak:tot(a,'leak'),ncr:tot(a,'ncr'),n:a.length,seg:D.suppliers[s].seg,score:D.suppliers[s].score}}).sort((a,b)=>b.spend-a.spend)}
const common=idx=>{const el=idx.filter(i=>L.el[i]);const live=idx.filter(i=>!L.cx[i]);const con=live.filter(i=>L.ca[i]);
 return {el,otif:ratio(tot(el,'otif'),el.length),contract:ratio(sum(con,i=>L.meth[i]===0?L.ov[i]:0),tot(con,'ov')),maverick:sum(con,i=>L.meth[i]===1?L.ov[i]:0)}};

/* ================= PROCUREMENT MANAGER ================= */
function viewPM(idx){
 const K=common(idx),bil=idx.filter(i=>L.bil[i]),rec=idx.filter(i=>L.rcv[i]);
 const rfq=D.rfq.filter(r=>inP(r.m)&&(F.cat<0||r.c===F.cat)&&(F.sup<0||r.s===F.sup));
 const ncr=D.ncr.filter(r=>inP(r.m)&&dims(r));
 const exc=D.exc.filter(r=>inP(r.m)&&dims(r));
 const real=tot(idx,'real'),neg=tot(idx,'neg'),leak=tot(idx,'leak');
 const mm=ratio(tot(bil,'exc'),bil.length), single=ratio(rfq.filter(r=>r.b===1).length,rfq.length);
 tiles('pm_tiles',[['Invoiced spend (ex tax)',pkr(tot(idx,'inv')),n0(idx.length)+' PO lines'],
  ['PR approval',d1(mean(idx,'pra'))+' days','target ≤ 2',mean(idx,'pra')<=2?'good':'warn'],['PR to PO issue',d1(mean(idx,'prpo'))+' days','target ≤ 5',mean(idx,'prpo')<=5?'good':'warn'],
  ['Contract compliance',pct(K.contract),'target ≥ 95% of contractable value',K.contract>=.95?'good':'bad'],
  ['OTIF',pct(K.otif),'target ≥ 85%, due lines only',K.otif>=.85?'good':'bad'],
  ['Bids per RFQ',d1(ratio(sum(rfq,r=>r.b),rfq.length)),pct(single)+' single-bid',single>.1?'warn':'good'],
  ['Price variance vs standard',pkr(tot(idx,'ppv')),'of which FX '+pkr(tot(idx,'fx')),tot(idx,'ppv')<=0?'good':'bad'],
  ['Realised savings',pkr(real),'negotiated '+pkr(neg)+' on same lines',real>=neg*.97?'good':'warn'],
  ['Leakage',pkr(leak),'off-contract '+pkr(tot(idx,'off')),'bad'],
  ['Invoice mismatch',pct(mm),exc.filter(e=>e.open).length+' exceptions open',mm<=.05?'good':'bad'],
  ['Bought off contract',pkr(K.maverick),'although an agreement existed',K.maverick?'warn':'good'],['NCRs raised',n0(ncr.length),ncr.filter(r=>r.open).length+' open · response '+d1(ratio(sum(ncr.filter(r=>r.rd!==null),r=>r.rd),ncr.filter(r=>r.rd!==null).length))+' d']]);
 const rows=supplierRows(idx),worst=rows.filter(r=>r.spend>0.01*tot(idx,'inv')&&isFinite(r.otif)).sort((a,b)=>a.otif-b.otif)[0];
 say('pm_insight',idx.length?`Contract compliance is <b>${pct(K.contract)}</b>; ${pkr(K.maverick)} was bought off contract although an agreement existed. ${worst?`Weakest material supplier on delivery: <b>${worst.s!==undefined?D.suppliers[worst.s].id+' '+sname(worst.s):''}</b> at ${pct(worst.otif)} OTIF.`:''} Invoice mismatches touch ${pct(mm)} of invoiced lines.`:'No lines in this selection.');
 const bm=byMonth(idx);
 chart('pm_cycle','line',{labels:labels(),datasets:[line('PR approval',bm.map(a=>mean(a,'pra')),C.blue),line('PR to PO issue',bm.map(a=>mean(a,'prpo')),C.aqua),line('PO to final receipt',bm.map(a=>mean(a,'porc')),C.violet)]},{scales:{y:ax('average days'),x:cat()}});
 const gc=[...group(idx,'c')].map(([c,a])=>[c,tot(a,'inv')/1e6]).sort((a,b)=>b[1]-a[1]);
 chart('pm_cat','bar',{labels:gc.map(x=>D.cats[x[0]]),datasets:[bar('Invoiced PKR m',gc.map(x=>x[1]),C.blue)]},{indexAxis:'y',scales:{x:ax('PKR million'),y:cat({ticks:{autoSkip:false}})},...click(i=>setFilter('cat',gc[i][0]))});
 const top=rows.slice(0,10);
 chart('pm_sup','bar',{labels:top.map(r=>D.suppliers[r.s].id),datasets:[bar('Invoiced PKR m',top.map(r=>r.spend/1e6),C.blue)]},{scales:{y:ax('PKR million'),x:cat({ticks:{autoSkip:false}})},plugins:{tooltip:{callbacks:{title:t=>sname(top[t[0].dataIndex].s)}}},...click(i=>setFilter('sup',top[i].s))});
 chart('pm_bids','bar',{labels:['1 bid','2 bids','3 bids'],datasets:[bar('Annual contract tenders',[1,2,3].map(k=>rfq.filter(r=>r.p===1&&r.b===k).length),C.blue),bar('Spot RFQs',[1,2,3].map(k=>rfq.filter(r=>r.p===0&&r.b===k).length),C.aqua)]},{scales:{y:ax('number of RFQs'),x:cat()}});
 chart('pm_ppv','bar',{labels:labels(),datasets:[bar('Price effect',bm.map(a=>(tot(a,'ppv')-tot(a,'fx'))/1e6),C.blue,{stack:'a'}),bar('FX effect',bm.map(a=>tot(a,'fx')/1e6),C.yellow,{stack:'a'})]},{scales:{y:ax('PKR million (+ = above standard)',{beginAtZero:false,stacked:true}),x:cat({stacked:true})}});
 chart('pm_sav','line',{labels:labels(),datasets:[line('Negotiated',bm.map(a=>tot(a,'neg')/1e6),C.blue),line('Realised',bm.map(a=>tot(a,'real')/1e6),C.aqua),line('Leakage',bm.map(a=>tot(a,'leak')/1e6),C.red)]},{scales:{y:ax('PKR million',{beginAtZero:false}),x:cat()}});
 chart('pm_otif','line',{labels:labels(),datasets:[line('OTIF',bm.map(a=>{const e=a.filter(i=>L.el[i]);return 100*ratio(tot(e,'otif'),e.length)}),C.blue),line('Target 85%',bm.map(()=>85),C.gray,{borderDash:[5,4],pointRadius:0})]},{scales:{y:ax('% of due lines',{beginAtZero:false,suggestedMin:50,max:100}),x:cat()}});
 const types=D.exctypes.map((t,k)=>({t,n:exc.filter(e=>e.t===k).length,v:sum(exc.filter(e=>e.t===k),e=>e.v)}));
 chart('pm_exc','bar',{labels:types.map(x=>x.t),datasets:[bar('Exceptions',types.map(x=>x.n),C.orange)]},{indexAxis:'y',scales:{x:ax('number of exceptions'),y:cat({ticks:{autoSkip:false}})},plugins:{tooltip:{callbacks:{afterLabel:c=>'Value '+pkr(types[c.dataIndex].v)}}}});
 const def=D.defects.map((t,k)=>[t,ncr.filter(r=>r.d===k).length]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]).slice(0,8);
 chart('pm_ncr','bar',{labels:def.map(x=>x[0]),datasets:[bar('NCRs',def.map(x=>x[1]),C.violet)]},{indexAxis:'y',scales:{x:ax('number of NCRs'),y:cat({ticks:{autoSkip:false}})}});
 table('pm_table',[['Supplier'],['Segment'],['Spend PKR','n'],['Lines','n'],['OTIF','n'],['Lines rejected','n'],['Mismatch','n'],['Leakage PKR','n'],['Risk flag']],
  rows.map(r=>({key:r.s,v:[D.suppliers[r.s].id+' · '+sname(r.s),r.seg,n0(r.spend),n0(r.n),pct(r.otif),pct(r.rej),pct(r.mm),n0(r.leak),
   r.otif<.6?flag('Delivery','bad'):r.rej>.045?flag('Quality','bad'):r.otif<.8?flag('Watch','warn'):flag('OK','good')],s:['','',r.spend,r.n,r.otif||0,r.rej||0,r.mm||0,r.leak,'']})),k=>setFilter('sup',k));
 const open=exc.slice().sort((a,b)=>b.open-a.open||b.v-a.v).slice(0,40);
 table('pm_exclist',[['Exception'],['Supplier'],['Type'],['Value PKR','n'],['Status']],open.map(e=>({v:[e.id,D.suppliers[e.s].id,D.exctypes[e.t],n0(e.v),e.open?flag('Open','bad'):e.lk?flag('Paid (leaked)','warn'):flag('Recovered','good')],s:['','','',e.v,'']})));
}

/* ================= COO ================= */
function viewCOO(idx){
 const K=common(idx),dir=idx.filter(i=>L.dir[i]&&L.late[i]!==null),spares=idx.filter(i=>L.sp[i]&&L.cr[i]===2&&L.late[i]!==null);
 const avail=ratio(sum(dir,i=>L.late[i]<=0?1:0),dir.length),spav=ratio(sum(spares,i=>L.late[i]<=0?1:0),spares.length);
 const openL=idx.filter(i=>L.oq[i]>0),overdue=openL.filter(i=>L.od[i]>0);
 const ncr=D.ncr.filter(r=>inP(r.m)&&dims(r)),done=ncr.filter(r=>r.res!==null),resp=ncr.filter(r=>r.rd!==null);
 tiles('coo_tiles',[['Direct material on time to need date',pct(avail),n0(dir.length)+' receipts due',avail>=.95?'good':'bad'],
  ['Late direct-material lines',n0(sum(dir,i=>L.late[i]>0?1:0)),'arrived after production need date','bad'],
  ['Critical spares on time',pct(spav),'high-criticality MRO',spav>=.9?'good':'bad'],
  ['Open PO lines',n0(openL.length),pkr(tot(openL,'oc'))+' still to arrive'],
  ['Overdue open lines',n0(overdue.length),pkr(tot(overdue,'oc'))+' past promise',overdue.length?'bad':'good'],
  ['Supplier OTIF',pct(K.otif),'due lines',K.otif>=.85?'good':'bad'],
  ['Open NCRs',n0(ncr.filter(r=>r.open).length),n0(ncr.length)+' raised in period',ncr.filter(r=>r.open).length?'warn':'good'],
  ['Quality recovery',d1(ratio(sum(done,r=>r.res),done.length))+' days','NCR to closure; response '+d1(ratio(sum(resp,r=>r.rd),resp.length))+' d']]);
 const g=[...group(dir,'it')].map(([it,a])=>({it,rate:ratio(sum(a,i=>L.late[i]<=0?1:0),a.length),late:sum(a,i=>L.late[i]>0?1:0),n:a.length})).sort((a,b)=>a.rate-b.rate);
 const w=g[0];
 say('coo_insight',w?`<b>${D.items[w.it].split(' (')[0]}</b> is the weakest material: ${w.late} of ${w.n} receipts came after the date production needed them (${pct(1-w.rate)}). Imported inputs drive most of the exposure; ${overdue.length} open lines are already past their promised date.`:`${overdue.length} open lines are past their promised date. No direct-material receipts in this selection.`);
 const bm=byMonth(idx),rate=(a,f)=>{const x=a.filter(i=>L.late[i]!==null&&f(i));return x.length?100*sum(x,i=>L.late[i]<=0?1:0)/x.length:null};
 chart('coo_avail','line',{labels:labels(),datasets:[line('Direct materials',bm.map(a=>rate(a,i=>L.dir[i])),C.blue,{spanGaps:true}),line('Critical spares',bm.map(a=>rate(a,i=>L.sp[i]&&L.cr[i]===2)),C.aqua,{spanGaps:true}),line('Target 95%',bm.map(()=>95),C.gray,{borderDash:[5,4],pointRadius:0})]},{scales:{y:ax('% received by need date',{beginAtZero:false,max:100,suggestedMin:60}),x:cat()}});
 chart('coo_mat','bar',{labels:g.map(x=>D.items[x.it].split(' (')[0].slice(0,28)),datasets:[bar('Late share',g.map(x=>100*(1-x.rate)),C.orange)]},{indexAxis:'y',scales:{x:ax('% of receipts after need date'),y:cat({ticks:{autoSkip:false}})},plugins:{tooltip:{callbacks:{afterLabel:c=>g[c.dataIndex].late+' late of '+g[c.dataIndex].n}}}});
 const eqg=D.equipment.map((e,k)=>{const a=idx.filter(i=>L.eq[i]===k&&L.sp[i]&&L.late[i]!==null);return{k,e,late:sum(a,i=>L.late[i]>0?1:0),days:sum(a,i=>Math.max(0,L.late[i])),n:a.length}}).filter(x=>x.n).sort((a,b)=>b.days-a.days);
 chart('coo_eq','bar',{labels:eqg.map(x=>x.e.slice(0,30)),datasets:[bar('Days late (sum)',eqg.map(x=>x.days),C.violet)]},{indexAxis:'y',scales:{x:ax('spare-part days late beyond need'),y:cat({ticks:{autoSkip:false}})},plugins:{tooltip:{callbacks:{afterLabel:c=>eqg[c.dataIndex].late+' late spare lines of '+eqg[c.dataIndex].n}}},...click(i=>setFilter('eq',eqg[i].k))});
 chart('coo_dis','line',{labels:labels(),datasets:[line('Import suppliers',bm.map(a=>mean(a.filter(i=>L.el[i]&&D.suppliers[L.s[i]].imp===1&&L.dir[i]),'ltv')),C.blue,{spanGaps:true}),line('Local suppliers',bm.map(a=>mean(a.filter(i=>L.el[i]&&D.suppliers[L.s[i]].imp===0&&L.dir[i]),'ltv')),C.aqua,{spanGaps:true})]},{scales:{y:ax('days vs promise (direct materials)',{beginAtZero:false}),x:cat()}});
 const stages=[['PR approval','pra'],['Approval to PO issue','sou'],['PO to receipt','porc'],['Receipt to QA release','qa'],['Receipt to invoice','rinv'],['Invoice to payment','ipay']];
 chart('coo_stage','bar',{labels:stages.map(s=>s[0]),datasets:[bar('Average days',stages.map(s=>mean(idx,s[1])),C.blue)]},{indexAxis:'y',scales:{x:ax('average days per PO line'),y:cat({ticks:{autoSkip:false}})}});
 chart('coo_ncr','line',{labels:labels(),datasets:[line('Response days',M.slice(F.from,F.to+1).map((_,k)=>{const a=ncr.filter(r=>r.m===k+F.from&&r.rd!==null);return a.length?sum(a,r=>r.rd)/a.length:null}),C.blue,{spanGaps:true}),line('Closure days',M.slice(F.from,F.to+1).map((_,k)=>{const a=ncr.filter(r=>r.m===k+F.from&&r.res!==null);return a.length?sum(a,r=>r.res)/a.length:null}),C.violet,{spanGaps:true})]},{scales:{y:ax('days'),x:cat()}});
 const op=openL.slice().sort((a,b)=>L.cr[b]-L.cr[a]||L.od[b]-L.od[a]).slice(0,60);
 table('coo_open',[['PO line'],['Item'],['Supplier'],['Criticality'],['Promised'],['Open value PKR','n'],['Days overdue','n']],op.map(i=>({v:[L.id[i],D.items[L.it[i]].slice(0,34),D.suppliers[L.s[i]].id,['Low','Medium','High'][L.cr[i]],L.prom[i],n0(L.oc[i]),L.od[i]>0?flag(L.od[i],'bad'):'0'],s:['','','',L.cr[i],'',L.oc[i],L.od[i]]})));
 table('coo_ncrlist',[['NCR'],['Supplier'],['Item'],['Severity'],['Status']],D.ncr.filter(r=>dims(r)&&inP(r.m)).sort((a,b)=>b.open-a.open||b.m-a.m).slice(0,30).map(r=>({v:[r.id,D.suppliers[r.s].id,D.items[r.it].slice(0,28),r.sev,r.open?flag(r.st,'warn'):flag('Closed','good')]})));
}

/* ================= CEO ================= */
function viewCEO(idx){
 const K=common(idx),rows=supplierRows(idx),inv=tot(idx,'inv');
 const shares=rows.map(r=>r.spend/inv),hhi=sum(shares,s=>(100*s)**2),top5=sum(shares.slice(0,5),x=>x);
 const open=tot(idx,'op'),over=tot(idx,'ov_'),neg=tot(idx,'neg'),real=tot(idx,'real'),leak=tot(idx,'leak');
 const strat=sum(rows.filter(r=>r.seg==='Strategic'),r=>r.spend)/inv;
 const cube=D.cube.filter(r=>(F.cat<0||r.c===F.cat)&&(F.sup<0||r.s===F.sup)&&(F.imp<0||D.suppliers[r.s].imp===F.imp)&&(F.crit<0||r.cr===F.crit));
 const series=k=>M.slice(F.from,F.to+1).map((_,j)=>sum(cube.filter(r=>r.m===j+F.from),r=>r[k])/1e6);
 const last3=sum(cube.filter(r=>r.m>NM-4),r=>r.g), allOpen=sum([...Array(N).keys()].filter(i=>(F.cat<0||L.c[i]===F.cat)&&(F.sup<0||L.s[i]===F.sup)&&(F.imp<0||D.suppliers[L.s[i]].imp===F.imp)&&(F.crit<0||L.cr[i]===F.crit)),i=>L.op[i]);
 const dpo=ratio(allOpen,last3/91);
 const cur=D.scen.find(s=>s.code===F.sc&&s.plan==='Current practice'),rec=D.scen.find(s=>s.code===F.sc&&s.plan==='Recommended plan');
 tiles('ceo_tiles',[['Committed (PO value, ex tax)',pkr(tot(idx,'ov')),pkr(tot(idx,'oc'))+' still open'],['Invoiced (ex tax)',pkr(inv),'paid '+pkr(tot(idx,'paid'))+' incl. tax'],
  ['Realised savings vs standard',pkr(real),pct(ratio(real,neg))+' of negotiated',ratio(real,neg)>=.97?'good':'warn'],['Leakage',pkr(leak),'off-contract + unrecovered billing','bad'],
  ['Top-5 supplier share',pct(top5),'HHI '+n0(hhi),hhi>1800?'bad':'good'],['Spend with strategic suppliers',pct(strat),'high impact and high risk',strat>.4?'warn':'good'],
  ['Payables outstanding',pkr(open),'overdue '+pkr(over),over>0?'warn':'good'],['Days payable outstanding',d1(dpo)+' days','at 30 Nov 2026'],
  ['Contract compliance',pct(K.contract),'governance target ≥ 95%',K.contract>=.95?'good':'bad'],
  ['Modelled material availability',rec.material_availability_pct.toFixed(1)+'%','recommended; current practice '+cur.material_availability_pct.toFixed(1)+'%','good'],
  ['Open match exceptions',n0(D.exc.filter(r=>r.open&&inP(r.m)&&dims(r)).length),pkr(sum(D.exc.filter(r=>r.open&&inP(r.m)&&dims(r)),r=>r.v))+' disputed','warn'],['Expected annual saving',pkr(cur.annual_cost_PKR-rec.annual_cost_PKR),'recommended plan, selected scenario',cur.annual_cost_PKR>rec.annual_cost_PKR?'good':'bad']]);
 say('ceo_insight',`Spend in this selection is <b>${hhi>1800?'concentrated':'diversified'}</b> (HHI ${n0(hhi)}); the largest supplier holds <b>${pct(shares[0])}</b> of invoiced spend. Imported vitamin inputs remain the concentrated exposure (HHI ${n0(D.hhi_api)}). Under <b>${cur.scenario}</b>, current practice gives ${cur.material_availability_pct.toFixed(1)}% material availability against ${rec.material_availability_pct.toFixed(1)}% with the recommended plan.`);
 chart('ceo_spend','line',{labels:labels(),datasets:[line('Committed (PO issued)',series('o'),C.blue),line('Invoiced (invoice month)',series('i'),C.aqua),line('Paid, incl. tax (payment month)',series('p'),C.violet)]},{scales:{y:ax('PKR million'),x:cat()}});
 const bm=byMonth(idx);let a=0,b=0,c=0;
 chart('ceo_sav','line',{labels:labels(),datasets:[line('Negotiated (cumulative)',bm.map(x=>(a+=tot(x,'neg'))/1e6),C.blue),line('Realised (cumulative)',bm.map(x=>(b+=tot(x,'real'))/1e6),C.aqua),line('Leakage (cumulative)',bm.map(x=>(c+=tot(x,'leak'))/1e6),C.red)]},{scales:{y:ax('PKR million',{beginAtZero:false}),x:cat()}});
 const top=rows.slice(0,8),other=inv-sum(top,r=>r.spend);
 chart('ceo_conc','bar',{labels:[...top.map(r=>D.suppliers[r.s].id),'Others'],datasets:[bar('Share of invoiced spend',[...top.map(r=>100*r.spend/inv),100*other/inv],[...top.map(()=>C.blue),C.gray])]},{scales:{y:ax('% of invoiced spend'),x:cat({ticks:{autoSkip:false}})},plugins:{tooltip:{callbacks:{title:t=>t[0].dataIndex<top.length?sname(top[t[0].dataIndex].s):'All other suppliers'}}},...click(i=>{if(i<top.length)setFilter('sup',top[i].s)})});
 const segs=[['Strategic',C.red,'rectRot'],['Bottleneck',C.yellow,'triangle'],['Leverage',C.blue,'rect'],['Routine',C.gray,'circle']];
 chart('ceo_risk','scatter',{datasets:segs.map(s=>({label:s[0],data:rows.filter(r=>r.seg===s[0]).map(r=>({x:D.suppliers[r.s].risk,y:100*r.spend/inv,s:r.s})),backgroundColor:s[1],borderColor:'#fff',pointStyle:s[2],pointRadius:6,pointHoverRadius:9}))},
  {interaction:{mode:'nearest',intersect:true},scales:{x:ax('supply-risk index (0–1)',{max:1.05}),y:ax('% of invoiced spend')},plugins:{tooltip:{callbacks:{label:c=>`${D.suppliers[c.raw.s].id} ${sname(c.raw.s)}: risk ${c.raw.x}, share ${c.raw.y.toFixed(1)}%`}}}});
 const cutoff=D.cutoff_day;const bk=['Not yet due','1–30 days','31–60 days','Over 60 days'],v=[0,0,0,0];
 for(const r of D.age){if((F.cat<0||r.c===F.cat)&&(F.sup<0||r.s===F.sup)&&(F.imp<0||D.suppliers[r.s].imp===F.imp)&&(F.crit<0||r.cr===F.crit)&&inP(r.m))v[r.b]+=r.v}
 chart('ceo_age','bar',{labels:bk,datasets:[bar('Open payables',v.map(x=>x/1e6),[C.gray,C.yellow,C.orange,C.red])]},{scales:{y:ax('PKR million incl. tax'),x:cat()}});
 const rfq=D.rfq.filter(r=>inP(r.m)&&(F.cat<0||r.c===F.cat)&&(F.sup<0||r.s===F.sup)),bil=idx.filter(i=>L.bil[i]),exc=D.exc.filter(r=>inP(r.m)&&dims(r));
 const urgent=ratio(sum(idx,i=>L.urg[i]),idx.length),direct=ratio(sum(idx,i=>L.meth[i]===3?L.ov[i]:0),tot(idx,'ov'));
 const gov=[['Contract compliance (value)',K.contract,'≥ 95%',K.contract>=.95],['Direct awards without competition (value)',direct,'≤ 5%',direct<=.05],['Single-bid RFQs',ratio(rfq.filter(r=>r.b===1).length,rfq.length),'≤ 5%',ratio(rfq.filter(r=>r.b===1).length,rfq.length)<=.05],
  ['Urgent PO lines',urgent,'≤ 5%',urgent<=.05],['Invoice lines with a match exception',ratio(tot(bil,'exc'),bil.length),'≤ 5%',ratio(tot(bil,'exc'),bil.length)<=.05],['Exceptions still open',ratio(exc.filter(e=>e.open).length,exc.length),'≤ 5%',ratio(exc.filter(e=>e.open).length,exc.length)<=.05]];
 table('ceo_gov',[['Governance control'],['Actual','n'],['Target','n'],['Status']],gov.map(g=>({v:[g[0],pct(g[1]),g[2],g[3]?flag('Within','good'):flag('Breach','bad')]})));
 const codes=D.scen.filter(s=>s.plan==='Current practice'),R_=D.scen.filter(s=>s.plan==='Recommended plan');
 const short=['Base','Supplier failure','FX +15%','Material +12%','Defects ×2','Lead time +25%'];
 const hl=(col)=>codes.map(s=>s.code===F.sc?col:col+'66');
 chart('ceo_sc_cost','bar',{labels:short,datasets:[bar('Current practice',codes.map(s=>s.annual_cost_PKR/1e6),hl(C.gray)),bar('Recommended plan',R_.map(s=>s.annual_cost_PKR/1e6),hl(C.blue))]},{scales:{y:ax('expected annual cost, PKR million',{beginAtZero:false,suggestedMin:100}),x:cat({ticks:{autoSkip:false,maxRotation:35}})},...click(i=>{F.sc=codes[i].code;$('f_sc').value=F.sc;render()})});
 chart('ceo_sc_av','bar',{labels:short,datasets:[bar('Current practice',codes.map(s=>s.material_availability_pct),hl(C.gray)),bar('Recommended plan',R_.map(s=>s.material_availability_pct),hl(C.blue))]},{scales:{y:ax('material availability %',{beginAtZero:false,min:80,max:100}),x:cat({ticks:{autoSkip:false,maxRotation:35}})}});
 table('ceo_policy',[['Material'],['2nd-source share now','n'],['Recommended','n'],['Safety days now','n'],['Recommended','n'],['Expected saving PKR/yr','n']],D.policy.map(p=>({v:[p.item_id+' '+p.item_name.split(' (')[0].slice(0,30),pct(p.current_alt_share),pct(p.recommended_alt_share),p.current_safety_days,p.recommended_safety_days,n0(p.saving_PKR)],s:['',p.current_alt_share,p.recommended_alt_share,p.current_safety_days,p.recommended_safety_days,p.saving_PKR]})));
}

const VIEWS={pm:viewPM,coo:viewCOO,ceo:viewCEO};
let current=D.views[0];
const onView=v=>current===v;
function render(){const idx=select();$('count').textContent=n0(idx.length)+' of '+n0(N)+' PO lines selected';VIEWS[current](idx)}
function show(v){current=v;document.querySelectorAll('.view').forEach(e=>e.classList.toggle('on',e.id==='view_'+v));
 document.querySelectorAll('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.v===v));
 document.querySelectorAll('[data-only]').forEach(e=>e.style.display=e.dataset.only===v?'':'none');render()}
initFilters();
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>show(b.dataset.v));
const h=location.hash.slice(1);show(D.views.includes(h)?h:D.views[0]);
