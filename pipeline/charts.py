"""Registry timeline charts (four panels). Placeholders filled by site.py."""
TL_CSS = r'''
:root{--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s4:#eda100;--s5:#e87ba4;--s6:#008300;--s7:#6250d6;--grid:#e4e7eb}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--s5:#d55181;--s6:#008300;--s7:#9085e9;--grid:#2c3541}}
:root[data-theme="dark"]{--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--s5:#d55181;--s6:#008300;--s7:#9085e9;--grid:#2c3541}
.tl{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:16px;display:flex;flex-direction:column;gap:14px;min-width:0}
.tl>h2{font-size:17px;margin:0;text-wrap:balance}
.tl .lede{color:var(--muted);margin:0;font-size:13px;line-height:1.5;max-width:80ch}
.panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:20px 28px;min-width:0}
.pn{display:flex;flex-direction:column;gap:6px;min-width:0}
.pn h3{font-size:14px;margin:0;text-wrap:balance}
.pn .q{font-size:12px;color:var(--muted);margin:0;line-height:1.45}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--muted)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:2px}
.legend i.ln{height:2px;width:16px;border-radius:1px}
.chartbox{position:relative;width:100%;min-width:0}
.chartbox svg{display:block;width:100%;height:auto;overflow:visible}
.chartbox svg:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.chartbox text{font-family:var(--mono);font-size:11px;fill:var(--muted)}
.tip{position:absolute;pointer-events:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px 10px;font-size:12px;box-shadow:0 4px 14px rgba(0,0,0,.12);min-width:170px;z-index:2}
.tip .yr{font-weight:600;margin-bottom:4px}
.tip .row{display:flex;align-items:center;gap:8px;line-height:1.6}
.tip .row b{font-variant-numeric:tabular-nums;min-width:4ch;text-align:right;color:var(--fg)}
.tip .row em{font-style:normal;color:var(--muted)}
.tip .key{display:inline-block;width:12px;height:2px;border-radius:1px}
.tl details{font-size:12px;color:var(--muted)}
.tl details summary{cursor:pointer;color:var(--accent)}
.tl .tblwrap{overflow-x:auto;max-height:300px;margin-top:8px}
.tl table{min-width:520px;font-size:12px}
.tl table td,.tl table th{padding:4px 10px;font-variant-numeric:tabular-nums;text-align:right}
.tl table td:first-child,.tl table th:first-child{text-align:left}
.tl .fine{font-size:12px;color:var(--muted);line-height:1.5;margin:0;max-width:95ch}
'''
TL_HTML = r'''
<section class="tl" aria-labelledby="tlh">
<h2 id="tlh">Cyprus tech through the company registry, 1980–__LASTYEAR__</h2>
<p class="lede">Built from every company in the Cyprus registry whose name contains a strong tech keyword (software, technology, digital, cyber, computer, ΛΟΓΙΣΜΙΚΟ and similar): __NTECH__ registrations in all, active or not.</p>
<div class="panels">
<div class="pn"><h3>Tech's share of all new companies</h3><p class="q">Controls for Cyprus's overall company-formation booms and busts.</p><div class="chartbox" id="p1"><div class="tip" hidden></div></div></div>
<div class="pn"><h3>New tech-named companies per year</h3><div class="legend" aria-hidden="true"><span><i style="background:var(--s1)"></i>Still active today</span><span><i style="background:var(--s2)"></i>Since closed or at risk</span></div><div class="chartbox" id="p2"><div class="tip" hidden></div></div></div>
<div class="pn"><h3>Tech-named registrations closed per year</h3><p class="q">Registry actions by year of closure. Spikes look like strike-off clean-up rounds, not market events.</p><div class="chartbox" id="p3"><div class="tip" hidden></div></div></div>
<div class="pn"><h3>What tech companies were named, by decade</h3><div class="legend" id="p4leg" aria-hidden="true"></div><div class="chartbox" id="p4"><div class="tip" hidden></div></div></div>
</div>
<details><summary>Show panels 1–3 as a table</summary><div class="tblwrap"><table><thead><tr><th>Year</th><th>All new companies</th><th>New tech-named</th><th>Tech share</th><th>Still active</th><th>Closed or at risk</th><th>Closed that year</th></tr></thead><tbody id="tlrows"></tbody></table></div></details>
<details><summary>Show the decade name mix as a table</summary><div class="tblwrap"><table><thead id="mixhead"></thead><tbody id="mixrows"></tbody></table></div></details>
<p class="fine" id="tlfine"></p>
</section>
'''
TL_JS = r'''
(function(){
const T=__TL__;
const NS="http://www.w3.org/2000/svg",css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const el=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
const fmt=n=>n.toLocaleString("en-US"),pct=(v,d=1)=>(v*100).toFixed(d)+"%";
const N=T.years.length,share=T.years.map((_,i)=>T.all[i]?T.tech[i]/T.all[i]:0);
const FAMC=["--s1","--s2","--s3","--s4","--s5","--s6","--s7"];
const txt=(tag,s)=>{const e=document.createElement(tag);e.textContent=s;return e};
// tables
const tb=document.getElementById("tlrows");
T.years.forEach((y,i)=>{const tr=document.createElement("tr");[String(y),fmt(T.all[i]),fmt(T.tech[i]),pct(share[i]),fmt(T.active[i]),fmt(T.closed[i]),fmt(T.closures[i])].forEach(v=>tr.appendChild(txt("td",v)));tb.appendChild(tr)});
const mh=document.createElement("tr");mh.appendChild(txt("th","Name family"));T.decades.forEach(d=>mh.appendChild(txt("th",d)));document.getElementById("mixhead").appendChild(mh);
const dTot=T.mix.map(r=>r.reduce((a,b)=>a+b,0));
T.families.forEach((f,j)=>{const tr=document.createElement("tr");tr.appendChild(txt("td",f));T.decades.forEach((_,k)=>tr.appendChild(txt("td",pct(T.mix[k][j]/dTot[k],0))));document.getElementById("mixrows").appendChild(tr)});
const tr=document.createElement("tr");tr.appendChild(txt("td","Companies in decade"));dTot.forEach(t=>tr.appendChild(txt("td",fmt(t))));document.getElementById("mixrows").appendChild(tr);
const leg=document.getElementById("p4leg");T.families.forEach((f,j)=>{const s=document.createElement("span");const i=document.createElement("i");i.style.background=`var(${FAMC[j]})`;s.append(i,document.createTextNode(f));leg.appendChild(s)});
document.getElementById("tlfine").textContent=`Counted from names, not activity: many registrations never traded, and some tech firms have no tech word in their name. Naming fashions change, so the same keyword net catches different kinds of business in different decades (1980s "electronics" were often shops and repairers). Survivorship: recent cohorts look healthier partly because they have had less time to close. ${fmt(T.pre1980)} tech-named registrations from before 1980 are not shown. __LASTYEAR__ is partial (to __THROUGH__) and the 2020s decade is incomplete. Source: Registrar of Companies open data, data.gov.cy, CC BY 4.0.`;
// shared year-axis panels
let sel=-1;const panels=[];
function roundTop(x0,y0,w,h,r){if(h<=0)return"";r=Math.min(r,h,w/2);return`M${x0} ${y0+h}V${y0+r}Q${x0} ${y0} ${x0+r} ${y0}H${x0+w-r}Q${x0+w} ${y0} ${x0+w} ${y0+r}V${y0+h}Z`}
function tipRows(tip,title,rows){tip.replaceChildren(txt("div",title));tip.firstChild.className="yr";rows.forEach(([c,v,l])=>{const r=document.createElement("div");r.className="row";const k=document.createElement("span");k.className="key";k.style.background=`var(${c})`;const b=txt("b",v);const e=document.createElement("em");e.textContent=l;r.append(k,b,e);tip.appendChild(r)})}
function placeTip(box,tip,px,W){tip.hidden=false;const p=box.getBoundingClientRect(),s=p.width/W,x=px*s,tw=tip.offsetWidth;tip.style.left=Math.max(0,Math.min(p.width-tw,x+12>p.width-tw?x-tw-12:x+12))+"px";tip.style.top="4px"}
function yearPanel(id,kind){
  const box=document.getElementById(id),tip=box.querySelector(".tip");let g={};
  function draw(){
    box.querySelectorAll("svg").forEach(s=>s.remove());
    const W=Math.max(280,box.clientWidth),H=W<520?200:230,m={t:10,r:kind==="share"?(W<520?84:92):12,b:24,l:kind==="share"?44:44},iw=W-m.l-m.r,ih=H-m.t-m.b,band=iw/N,bw=Math.min(24,Math.max(2,band-2));
    const vals=kind==="share"?share:kind==="stack"?T.years.map((_,i)=>T.active[i]+T.closed[i]):T.closures;
    const raw=Math.max(...vals);let step,ymax;
    if(kind==="share"){step=0.01;ymax=Math.ceil(raw/step)*step}else{step=raw>800?200:raw>400?100:50;ymax=Math.ceil(raw/step)*step}
    const y=v=>m.t+ih-(v/ymax)*ih,x=i=>m.l+band*i+band/2;
    const lbl={share:"Line chart of tech-named companies as a share of all new companies per year, 1980 to __LASTYEAR__.",stack:"Stacked column chart of new tech-named companies per year, split into still active and since closed or at risk.",close:"Column chart of tech-named registrations closed per year."}[kind];
    const svg=el("svg",{viewBox:`0 0 ${W} ${H}`,role:"img",tabindex:"0","aria-label":lbl+" Use left and right arrow keys to read each year; the table view lists every value."});
    for(let v=0;v<=ymax+1e-9;v+=step){svg.appendChild(el("line",{x1:m.l,x2:m.l+iw,y1:y(v),y2:y(v),stroke:css("--grid"),"stroke-width":1}));const t=el("text",{x:m.l-6,y:y(v)+4,"text-anchor":"end"});t.textContent=kind==="share"?Math.round(v*100)+"%":fmt(v);svg.appendChild(t)}
    const every=W<520?10:5;T.years.forEach((yr,i)=>{if(yr%every===0){const t=el("text",{x:x(i),y:H-6,"text-anchor":"middle"});t.textContent=yr;svg.appendChild(t)}});
    const gm=el("g",{});svg.appendChild(gm);const r=Math.min(4,bw/2);
    if(kind==="stack"){T.years.forEach((_,i)=>{const a=T.active[i],c=T.closed[i],x0=x(i)-bw/2,gap=(a&&c)?2:0,ya=y(a);
      if(a)gm.appendChild(el("path",{d:roundTop(x0,ya,bw,y(0)-ya,c?0:r),fill:css("--s1"),"data-i":i}));
      if(c){const yc=y(a+c),h=Math.max(0,(ya-gap)-yc);if(h>0)gm.appendChild(el("path",{d:roundTop(x0,yc,bw,h,Math.min(r,h)),fill:css("--s2"),"data-i":i}))}})}
    if(kind==="close"){T.closures.forEach((v,i)=>{if(v)gm.appendChild(el("path",{d:roundTop(x(i)-bw/2,y(v),bw,y(0)-y(v),r),fill:css("--s3"),"data-i":i}))})}
    if(kind==="share"){let d="";share.slice(0,N-1).forEach((v,i)=>{d+=(i?"L":"M")+x(i).toFixed(1)+" "+y(v).toFixed(1)});gm.appendChild(el("path",{d,fill:"none",stroke:css("--s1"),"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"}));
      const li=N-2;gm.appendChild(el("circle",{cx:x(li),cy:y(share[li]),r:4,fill:css("--s1"),stroke:css("--panel"),"stroke-width":2}));const t=el("text",{x:x(li)-6,y:y(share[li])-10,"text-anchor":"end"});t.textContent=pct(share[li]);t.style.fill=css("--fg");svg.appendChild(t);
      const pi=N-1;gm.appendChild(el("circle",{cx:x(pi),cy:y(share[pi]),r:4,fill:css("--panel"),stroke:css("--s1"),"stroke-width":2}));const pt=el("text",{x:x(pi)+8,y:y(share[pi])+4});pt.textContent="__LASTYEAR__, partial";svg.appendChild(pt)}
    const cross=el("line",{y1:m.t,y2:m.t+ih,stroke:css("--muted"),"stroke-width":1,opacity:0});svg.appendChild(cross);
    const dot=kind==="share"?el("circle",{r:4,fill:css("--s1"),stroke:css("--panel"),"stroke-width":2,opacity:0}):null;if(dot)svg.appendChild(dot);
    const hit=el("rect",{x:m.l,y:m.t,width:iw,height:ih,fill:"transparent"});svg.appendChild(hit);
    box.insertBefore(svg,tip);g={svg,cross,dot,gm,x,y,W};
    const at=ev=>{const p=svg.getBoundingClientRect(),sx=(ev.clientX-p.left)*(W/p.width);return Math.max(0,Math.min(N-1,Math.floor((sx-m.l)/band)))};
    hit.addEventListener("pointermove",ev=>setSel(at(ev),panel));hit.addEventListener("pointerdown",ev=>setSel(at(ev),panel));hit.addEventListener("pointerleave",()=>setSel(-1));
    svg.addEventListener("keydown",ev=>{if(ev.key==="ArrowRight"||ev.key==="ArrowLeft"){ev.preventDefault();setSel(Math.max(0,Math.min(N-1,(sel<0?N-1:sel)+(ev.key==="ArrowRight"?1:-1))),panel)}else if(ev.key==="Escape")setSel(-1)});
    svg.addEventListener("blur",()=>setSel(-1));
  }
  function mark(i,owner){
    if(!g.svg)return;const on=i>=0;g.cross.setAttribute("opacity",on?.5:0);
    if(on){g.cross.setAttribute("x1",g.x(i));g.cross.setAttribute("x2",g.x(i))}
    g.gm.querySelectorAll("path[data-i]").forEach(p=>p.style.opacity=!on||+p.dataset.i===i?1:.55);
    if(g.dot){g.dot.setAttribute("opacity",on?1:0);if(on){g.dot.setAttribute("cx",g.x(i));g.dot.setAttribute("cy",g.y(share[i]))}}
    if(owner===panel&&on){const yr=String(T.years[i])+(T.years[i]===__LASTYEAR__?" (to __THROUGH__)":"");
      if(kind==="share")tipRows(tip,yr,[["--s1",pct(share[i]),"tech share"],["--muted",fmt(T.tech[i]),"tech-named"],["--muted",fmt(T.all[i]),"all new companies"]]);
      else if(kind==="stack")tipRows(tip,yr,[["--s1",fmt(T.active[i]),"still active"],["--s2",fmt(T.closed[i]),"closed or at risk"]]);
      else tipRows(tip,yr,[["--s3",fmt(T.closures[i]),"closed that year"]]);
      placeTip(box,tip,g.x(i),g.W)}else tip.hidden=true;
  }
  const panel={draw,mark};return panel;
}
function setSel(i,owner){sel=i;panels.forEach(p=>p.mark(i,owner))}
panels.push(yearPanel("p1","share"),yearPanel("p2","stack"),yearPanel("p3","close"));
// panel 4: 100% stacked bars by decade
function mixPanel(){
  const box=document.getElementById("p4"),tip=box.querySelector(".tip");let segs=[],cur=[0,0],W=0,svgR=null;
  function draw(){
    box.querySelectorAll("svg").forEach(s=>s.remove());
    W=Math.max(280,box.clientWidth);const rowH=24,gapY=14,m={t:6,r:8,b:6,l:58},iw=W-m.l-m.r,H=m.t+m.b+T.decades.length*(rowH+gapY)-gapY;
    const svg=el("svg",{viewBox:`0 0 ${W} ${H}`,role:"img",tabindex:"0","aria-label":"100% stacked bars: share of new tech-named companies by name family, for each decade from the 1980s to the 2020s. Arrow keys move between segments; the table view lists every value."});
    segs=[];
    T.decades.forEach((d,k)=>{const y0=m.t+k*(rowH+gapY),tot=dTot[k];const t=el("text",{x:m.l-8,y:y0+rowH/2+4,"text-anchor":"end"});t.textContent=d;svg.appendChild(t);
      let xc=m.l;const nz=T.mix[k].map((v,j)=>[v,j]).filter(([v])=>v>0);
      nz.forEach(([v,j],q)=>{const w=iw*v/tot,gw=q<nz.length-1?2:0,ww=Math.max(0,w-gw);
        const first=q===0,last=q===nz.length-1,r=4;
        const d=`M${xc+(first?r:0)} ${y0}H${xc+ww-(last?r:0)}${last?`Q${xc+ww} ${y0} ${xc+ww} ${y0+r}V${y0+rowH-r}Q${xc+ww} ${y0+rowH} ${xc+ww-r} ${y0+rowH}`:`V${y0+rowH}`}H${xc+(first?r:0)}${first?`Q${xc} ${y0+rowH} ${xc} ${y0+rowH-r}V${y0+r}Q${xc} ${y0} ${xc+r} ${y0}`:`V${y0}`}Z`;
        const p=el("path",{d,fill:css(FAMC[j])});svg.appendChild(p);
        const sh=v/tot;if(ww>=34){const c=css(FAMC[j]);const lt=el("text",{x:xc+ww/2,y:y0+rowH/2+4,"text-anchor":"middle"});lt.textContent=Math.round(sh*100)+"%";lt.style.fill=lum(c)>0.45?"#0b0b0b":"#ffffff";lt.style.fontWeight="600";svg.appendChild(lt)}
        segs.push({k,j,v,sh,x:xc,w:ww,y:y0,h:rowH,p});xc+=w});
    });
    const hit=el("rect",{x:0,y:0,width:W,height:H,fill:"transparent"});svg.appendChild(hit);
    box.insertBefore(svg,tip);svgR=svg;
    const find=ev=>{const p=svg.getBoundingClientRect(),s=W/p.width,sx=(ev.clientX-p.left)*s,sy=(ev.clientY-p.top)*s;return segs.find(g=>sy>=g.y-6&&sy<=g.y+g.h+6&&sx>=g.x-1&&sx<=g.x+g.w+2)};
    hit.addEventListener("pointermove",ev=>show(find(ev)));hit.addEventListener("pointerdown",ev=>show(find(ev)));hit.addEventListener("pointerleave",()=>show(null));
    svg.addEventListener("keydown",ev=>{const ks={ArrowRight:[0,1],ArrowLeft:[0,-1],ArrowDown:[1,0],ArrowUp:[-1,0]}[ev.key];if(!ks){if(ev.key==="Escape")show(null);return}ev.preventDefault();
      let k=Math.max(0,Math.min(T.decades.length-1,cur[0]+ks[0]));const row=segs.filter(s=>s.k===k);let idx=row.findIndex(s=>s.j===cur[1]);idx=idx<0?0:Math.max(0,Math.min(row.length-1,idx+ks[1]));show(row[idx])});
    svg.addEventListener("blur",()=>show(null));
  }
  function show(s){segs.forEach(g=>g.p.style.opacity=!s||g===s?1:.55);if(!s){tip.hidden=true;return}cur=[s.k,s.j];
    tipRows(tip,T.decades[s.k],[[FAMC[s.j],pct(s.sh,0),T.families[s.j]],["--muted",fmt(s.v),"companies"]]);placeTip(box,tip,s.x+s.w/2,W)}
  return {draw};
}
function lum(hex){const h=hex.replace("#","");if(h.length<6)return .5;const c=[0,2,4].map(i=>{let v=parseInt(h.substr(i,2),16)/255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
const mixp=mixPanel();
const all=()=>{panels.forEach(p=>p.draw());mixp.draw();if(sel>=0)setSel(sel)};
all();
let rt;new ResizeObserver(()=>{clearTimeout(rt);rt=setTimeout(all,80)}).observe(document.querySelector(".panels"));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change",all);
new MutationObserver(all).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
})();
'''
