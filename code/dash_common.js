const C={blue:'#2a78d6',aqua:'#1baf7a',violet:'#4a3aa7',orange:'#eb6834',gray:'#8a8f98',grid:'#e8e9ec',ink:'#1c2430',muted:'#5d6673'};
const PC={"As-is":C.blue,"LP: re-allocate (same 4 DCs)":C.gray,"Recommended: Stage 1":C.aqua,"MILP optimum":C.violet,
 "As-is rules":C.blue,"MILP optimum (base)":C.violet,"Full redesign for scenario":C.orange};
Chart.defaults.font.family='system-ui,-apple-system,Segoe UI,Arial,sans-serif';Chart.defaults.color=C.muted;Chart.defaults.font.size=11.5;
Chart.defaults.animation.duration=350;Chart.defaults.maintainAspectRatio=false;
const $=id=>document.getElementById(id), sum=(a,f)=>a.reduce((s,x)=>s+(+f(x)||0),0);
const n0=v=>Math.round(v).toLocaleString('en-US'), pct=v=>isFinite(v)?(100*v).toFixed(1)+'%':'–';
const pkr=v=>{const a=Math.abs(v),s=v<0?'−':'';return s+'PKR '+(a>=1e6?(a/1e6).toFixed(2)+'m':a>=1e4?(a/1e3).toFixed(0)+'k':n0(a))};
const short=s=>String(s).replace(/DC-|Z-|PLT-/g,'');
const charts={};
const hand=(e,a)=>{e.native.target.style.cursor=a.length?'pointer':'default'};
function chart(id,type,data,options={}){if(charts[id])charts[id].destroy();
 const o=Object.assign({interaction:{mode:'index',intersect:false},plugins:{},scales:{}},options);
 o.plugins.legend=Object.assign({display:data.datasets.length>1,position:'top',align:'start',labels:{boxWidth:10,boxHeight:10}},o.plugins.legend||{});
 charts[id]=new Chart($(id),{type,data,options:o});}
const axis=(title,extra={})=>Object.assign({title:{display:!!title,text:title},grid:{color:C.grid},border:{display:false}},extra);
const xcat=(extra={})=>Object.assign({grid:{display:false}},extra);
const line=(label,data,color,extra={})=>Object.assign({label,data,borderColor:color,backgroundColor:color,borderWidth:2,pointRadius:2,pointHoverRadius:5,tension:0},extra);
const bar=(label,data,color,extra={})=>Object.assign({label,data,backgroundColor:color,borderRadius:3,maxBarThickness:30,borderColor:'#fff',borderWidth:1},extra);
function tiles(id,list){$(id).innerHTML=list.map(t=>`<div class="tile"><div class="lab">${t[0]}</div><div class="val">${t[1]}</div><div class="sub ${t[3]||''}">${t[2]||''}</div></div>`).join('');}
function table(id,cols,rows,empty='Nothing to show for this selection.'){
 $(id).innerHTML=rows.length?`<table><thead><tr>${cols.map(c=>`<th class="${c[1]||''}">${c[0]}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((v,i)=>`<td class="${cols[i][1]||''}">${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`:`<p class="empty">${empty}</p>`;
 $(id).querySelectorAll('th').forEach((th,i)=>th.onclick=()=>{const body=$(id).querySelector('tbody'),dir=th.dataset.dir==='1'?-1:1;th.dataset.dir=dir;
  const num=t=>{if(/^\d{4}-|^SH-/.test(t))return NaN;const m=t.replace(/,/g,'').replace('−','-').match(/^[^0-9-]*(-?[0-9.]+)([mk](?![a-z]))?/);return m?+m[1]*(m[2]==='m'?1e6:m[2]==='k'?1e3:1):NaN};
  [...body.rows].sort((x,y)=>{const a=x.cells[i].textContent.trim(),b=y.cells[i].textContent.trim(),p=num(a),q=num(b);return dir*(isNaN(p)||isNaN(q)?a.localeCompare(b):p-q)}).forEach(r=>body.appendChild(r));});}
function select(id,opts,val){$(id).innerHTML=opts.map(o=>Array.isArray(o)?`<option value="${o[0]}">${o[1]}</option>`:`<option>${o}</option>`).join('');if(val!==undefined)$(id).value=val;}
const flag=(txt,cls)=>`<span class="flag ${cls}">${cls==='bad'?'▲':cls==='warn'?'●':'✓'} ${txt}</span>`;
/* network map: nodes projected from lat/lon; flow width proportional to packs */
function netmap(id,nodes,flows,color,opts={}){
 const W=640,H=520,lon=[66.2,75.2],lat=[24.1,34.9];
 const X=l=>30+(l-lon[0])/(lon[1]-lon[0])*(W-90),Y=a=>H-20-(a-lat[0])/(lat[1]-lat[0])*(H-45);
 const N=Object.fromEntries(nodes.map(n=>[n.node_id,n]));const max=Math.max(...flows.map(f=>f.packs),1);
 const open=new Set(flows.map(f=>f.origin_id).concat(flows.filter(f=>f.echelon==='primary').map(f=>f.destination_id)));
 let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Network flow map">`;
 flows.slice().sort((a,b)=>b.packs-a.packs).forEach(f=>{const a=N[f.origin_id],b=N[f.destination_id];if(f.packs<1)return;
  const dim=opts.focus&&f.origin_id!==opts.focus&&f.destination_id!==opts.focus;
  const x1=X(a.longitude),y1=Y(a.latitude),x2=X(b.longitude),y2=Y(b.latitude),mx=(x1+x2)/2-(y2-y1)*.07,my=(y1+y2)/2+(x2-x1)*.07;
  s+=`<path d="M${x1},${y1} Q${mx},${my} ${x2},${y2}" fill="none" stroke="${f.echelon==='primary'?C.gray:color}" stroke-width="${(1+9*Math.sqrt(f.packs/max)).toFixed(1)}" opacity="${dim?.07:f.echelon==='primary'?.38:.7}" stroke-linecap="round"><title>${f.origin_id} → ${f.destination_id}: ${n0(f.packs)} packs, ${n0(f.road_km)} km</title></path>`;});
 nodes.forEach(n=>{if(n.node_type==='import_point')return;const x=X(n.longitude),y=Y(n.latitude);
  if(n.node_type==='demand_zone')s+=`<circle cx="${x}" cy="${y}" r="4" fill="#fff" stroke="${C.ink}" stroke-width="1.5"><title>${n.name}</title></circle>`;
  else if(n.node_type==='plant')s+=`<path d="M${x-8},${y+6} L${x},${y-9} L${x+8},${y+6}Z" fill="${C.orange}" stroke="#fff" stroke-width="1.5"><title>${n.name}</title></path>`;
  else{const on=open.has(n.node_id);s+=`<g class="dcn" data-id="${n.node_id}"><rect x="${x-7}" y="${y-7}" width="14" height="14" rx="2" fill="${on?C.ink:'#fff'}" stroke="${on?'#fff':C.gray}" stroke-width="1.5" stroke-dasharray="${on?'':'3 2'}"><title>${n.name}: ${on?'stocks Surbex-Z':'not stocked'}</title></rect></g>`;}});
 const lab={'DC-KHI':[-12,-12,'end','Karachi'],'DC-LHE':[10,16,'start','Lahore'],'DC-ISB':[10,-8,'start','Islamabad'],'DC-PEW':[-10,-10,'end','Peshawar'],'DC-MUL':[-11,-8,'end','Multan'],'DC-SUK':[-11,-8,'end','Sukkur'],'Z-QTA':[0,-10,'middle','Quetta'],'Z-FSD':[-9,0,'end','Faisalabad'],'Z-BWP':[8,14,'start','Bahawalpur'],'Z-HYD':[9,0,'start','Hyderabad']};
 nodes.forEach(n=>{const l=lab[n.node_id];if(l)s+=`<text x="${X(n.longitude)+l[0]}" y="${Y(n.latitude)+l[1]}" text-anchor="${l[2]}" font-size="12" fill="${C.ink}" paint-order="stroke" stroke="#fff" stroke-width="3">${l[3]}</text>`;});
 $(id).innerHTML=s+`</svg><div class="maplegend">▲ plant &nbsp; ■ DC stocking Surbex-Z &nbsp; ⬚ DC not used &nbsp; ○ demand zone &nbsp;|&nbsp; grey = plant→DC, colour = DC→zone; width ∝ packs</div>`;
 if(opts.onClick)$(id).querySelectorAll('.dcn').forEach(g=>g.onclick=()=>opts.onClick(g.dataset.id));
}
