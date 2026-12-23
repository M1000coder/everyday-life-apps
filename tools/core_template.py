# -*- coding: utf-8 -*-
"""Shared, dependency-free core for Wave 1 life apps. MIT."""
import json

CSS = r"""
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:var(--font);background:var(--bg);color:var(--ink);line-height:1.5}
a{color:var(--accent)}:focus-visible{outline:3px solid var(--accent2);outline-offset:2px;border-radius:6px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:var(--surface);padding:10px 14px;z-index:50}
.wrap{max-width:1180px;margin:0 auto;padding:20px 16px 64px}
.hero{position:relative;overflow:hidden;border-radius:calc(var(--radius)*1.6);padding:34px 30px;color:#fff;background:linear-gradient(135deg,var(--accent),var(--accent2));box-shadow:0 18px 40px rgba(0,0,0,.18)}
.hero::after{content:"";position:absolute;inset:0;opacity:.22;pointer-events:none;background:var(--pattern)}
.hero>*{position:relative;z-index:1}
.eyebrow{text-transform:uppercase;letter-spacing:.16em;font-size:.72rem;font-weight:800;opacity:.92}
h1{margin:.15em 0;font-size:clamp(2rem,6vw,3.4rem);line-height:1.02;letter-spacing:-.02em}
.tag{max-width:640px;font-size:1.05rem;opacity:.96;margin:0}
.hero-actions{margin-top:18px;display:flex;gap:10px;flex-wrap:wrap}
.btn{appearance:none;border:1px solid var(--border);background:var(--surface);color:var(--ink);padding:10px 16px;border-radius:var(--radius);font:inherit;font-weight:700;cursor:pointer;min-height:44px}
.btn:hover{transform:translateY(-1px)}.btn.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.btn.ghost{background:rgba(255,255,255,.16);color:#fff;border-color:rgba(255,255,255,.5)}
.btn.danger{color:#b42318}.btn.small{padding:6px 10px;min-height:36px;font-size:.88rem}
.grid{display:grid;gap:16px}.stats{grid-template-columns:repeat(auto-fit,minmax(160px,1fr));margin:18px 0}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px;box-shadow:0 6px 20px rgba(0,0,0,.06)}
.stat b{display:block;font-size:1.7rem;line-height:1.1}.stat span{color:var(--muted);font-size:.85rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.cols{grid-template-columns:1.15fr .85fr;align-items:start}@media(max-width:860px){.cols{grid-template-columns:1fr}.hero{padding:26px 20px}}
h2{margin:0 0 6px;font-size:1.25rem}h3{margin:0 0 4px}.muted{color:var(--muted)}
label{display:block;font-weight:700;font-size:.88rem;margin:10px 0 4px}
input,select,textarea{width:100%;padding:11px 12px;border:1px solid var(--border);border-radius:calc(var(--radius)*.7);background:var(--surface);color:var(--ink);font:inherit;min-height:44px}
textarea{min-height:70px}.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:560px){.row{grid-template-columns:1fr}}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}.toolbar>*{flex:1 1 160px}.toolbar .btn{flex:0 1 auto}
.items{display:grid;gap:12px}.items.cards{grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.item{background:var(--surface);border:1px solid var(--border);border-left:6px solid var(--accent);border-radius:var(--radius);padding:15px}
.item.done{opacity:.62}.item.done h3{text-decoration:line-through}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;background:var(--chip);color:var(--ink);font-size:.78rem;font-weight:800}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;color:var(--muted);font-size:.9rem}
.big{font-size:1.35rem;font-weight:900}.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
table{width:100%;border-collapse:collapse;background:var(--surface)}th,td{padding:10px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}
.kanban{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}.kanban .col{background:var(--chip);border-radius:var(--radius);padding:12px}
.timeline{border-left:3px solid var(--accent);padding-left:18px}.timeline .item{margin-bottom:12px;position:relative}
.timeline .item::before{content:"";position:absolute;left:-27px;top:18px;width:13px;height:13px;border-radius:50%;background:var(--accent2);border:3px solid var(--surface)}
.empty{border:2px dashed var(--border);border-radius:var(--radius);padding:28px;text-align:center;color:var(--muted)}
.toast{position:fixed;left:50%;transform:translateX(-50%);bottom:22px;background:#111;color:#fff;padding:12px 16px;border-radius:12px;display:none;gap:14px;align-items:center;z-index:60;box-shadow:0 12px 30px rgba(0,0,0,.3)}
.toast.show{display:flex}.toast button{background:#fff;border:0;border-radius:8px;padding:6px 12px;font-weight:800;cursor:pointer}
.result{background:var(--chip);border-radius:var(--radius);padding:14px;margin-top:12px;white-space:pre-wrap;word-break:break-word}
.bar{height:10px;background:var(--chip);border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2))}
footer{color:var(--muted);font-size:.88rem;margin-top:28px}
@media print{.toolbar,.actions,.hero-actions,#formCard{display:none}body{background:#fff}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

CORE_JS = r"""
"use strict";
const AppCore=(()=>{
 const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,8);
 const num=v=>{const n=parseFloat(v);return Number.isFinite(n)?n:0};
 const fmt=(n,u)=>{const s=Math.abs(n)>=1000?n.toLocaleString("en-GB",{maximumFractionDigits:0}):(Math.round(n*100)/100).toString();return s+(u?" "+u:"")};
 function validate(cfg,it){const e=[];if(!it.title||!it.title.trim())e.push("Title is required.");
  if(cfg.cats&&!cfg.cats.includes(it.cat))e.push("Choose a valid category.");
  if(it.value!==undefined&&it.value!==""&&!Number.isFinite(parseFloat(it.value)))e.push(cfg.valueLabel+" must be a number.");
  if(cfg.minValue!==undefined&&num(it.value)<cfg.minValue)e.push(cfg.valueLabel+" must be at least "+cfg.minValue+".");
  if(cfg.maxValue!==undefined&&num(it.value)>cfg.maxValue)e.push(cfg.valueLabel+" must be at most "+cfg.maxValue+".");
  if(it.date&&!/^\d{4}-\d{2}-\d{2}$/.test(it.date))e.push("Date must be YYYY-MM-DD.");return e}
 function seed(cfg){const today=new Date();return cfg.demo.map((d,i)=>{const dt=new Date(today);dt.setDate(dt.getDate()+(d[4]||0));
  return{id:"demo"+i,title:d[0],cat:d[1],value:d[2],value2:d[3],date:dt.toISOString().slice(0,10),status:cfg.statuses[i%cfg.statuses.length],note:d[5]||"",done:i===cfg.demo.length-1}})}
 function createStore(cfg,storage){const key="wave1:"+cfg.id;let items=null,undoStack=[];
  function load(){try{const raw=storage.getItem(key);if(raw){const p=JSON.parse(raw);if(Array.isArray(p.items)){items=p.items;return items}}}catch(e){}
   items=seed(cfg);save();return items}
  function save(){storage.setItem(key,JSON.stringify({app:cfg.id,version:1,items}))}
  function snapshot(){undoStack.push(JSON.stringify(items));if(undoStack.length>30)undoStack.shift()}
  return{key,get items(){return items||load()},load,save,
   add(it){const e=validate(cfg,it);if(e.length)return{ok:false,errors:e};snapshot();
    const item={id:uid(),done:false,...it,value:num(it.value),value2:num(it.value2)};items.unshift(item);save();return{ok:true,item}},
   update(id,patch){const i=items.findIndex(x=>x.id===id);if(i<0)return{ok:false,errors:["Not found"]};
    const merged={...items[i],...patch};const e=validate(cfg,merged);if(e.length)return{ok:false,errors:e};
    snapshot();items[i]={...merged,value:num(merged.value),value2:num(merged.value2)};save();return{ok:true,item:items[i]}},
   remove(id){snapshot();const before=items.length;items=items.filter(x=>x.id!==id);save();return before!==items.length},
   toggle(id){const it=items.find(x=>x.id===id);if(!it)return false;snapshot();it.done=!it.done;save();return it.done},
   duplicate(id){const it=items.find(x=>x.id===id);if(!it)return null;snapshot();const c={...it,id:uid(),title:it.title+" (copy)",done:false};items.unshift(c);save();return c},
   undo(){if(!undoStack.length)return false;items=JSON.parse(undoStack.pop());save();return true},
   reset(){snapshot();items=seed(cfg);save();return items},
   exportJSON(){return JSON.stringify({app:cfg.id,version:1,exportedAt:new Date().toISOString(),items},null,2)},
   importJSON(text){let p;try{p=JSON.parse(text)}catch(e){return{ok:false,errors:["Invalid JSON"]}}
    const arr=Array.isArray(p)?p:p.items;if(!Array.isArray(arr))return{ok:false,errors:["No items array"]};
    for(const it of arr){const e=validate(cfg,it);if(e.length)return{ok:false,errors:e}}
    snapshot();items=arr.map(it=>({id:it.id||uid(),done:!!it.done,title:String(it.title),cat:it.cat,value:num(it.value),value2:num(it.value2),date:it.date||"",status:it.status||cfg.statuses[0],note:it.note||""}));save();return{ok:true,count:items.length}}}}
 function filterItems(items,q,cat,status){q=(q||"").toLowerCase();return items.filter(it=>
   (!q||(it.title+" "+it.cat+" "+(it.note||"")).toLowerCase().includes(q))&&
   (!cat||cat==="All"||it.cat===cat)&&(!status||status==="All"||it.status===status))}
 function sortItems(items,mode){const a=[...items];if(mode==="value-desc")a.sort((x,y)=>y.value-x.value);
  else if(mode==="value-asc")a.sort((x,y)=>x.value-y.value);
  else if(mode==="date")a.sort((x,y)=>(x.date||"9999").localeCompare(y.date||"9999"));
  else if(mode==="title")a.sort((x,y)=>x.title.localeCompare(y.title));return a}
 function stats(cfg,items){const total=items.reduce((s,i)=>s+num(i.value),0);
  const done=items.filter(i=>i.done).length;const today=new Date().toISOString().slice(0,10);
  const overdue=items.filter(i=>!i.done&&i.date&&i.date<today).length;
  const byCat={};items.forEach(i=>{byCat[i.cat]=(byCat[i.cat]||0)+num(i.value)});
  const top=Object.entries(byCat).sort((a,b)=>b[1]-a[1])[0]||["—",0];
  let custom="—";try{custom=new Function("items","num","fmt",cfg.customStat.code)(items,num,fmt)}catch(e){custom="—"}
  return{count:items.length,total,avg:items.length?total/items.length:0,done,overdue,byCat,topCat:top[0],topVal:top[1],custom,
   pct:items.length?Math.round(done/items.length*100):0}}
 function chartData(cfg,items){const s=stats(cfg,items);return Object.entries(s.byCat).map(([label,value])=>({label,value:Math.abs(value)}))
   .sort((a,b)=>b.value-a.value).slice(0,8)}
 function runTool(cfg,values){const v={};cfg.tool.inputs.forEach(inp=>{v[inp.id]=inp.type==="text"||inp.type==="select"?values[inp.id]:num(values[inp.id])});
  return new Function("v","num","fmt",cfg.tool.code)(v,num,fmt)}
 return{uid,num,fmt,validate,seed,createStore,filterItems,sortItems,stats,chartData,runTool};
})();
if(typeof module!=="undefined")module.exports=AppCore;
"""

UI_JS = r"""
const cfg=window.APP_CONFIG, store=AppCore.createStore(cfg,window.localStorage);
let editingId=null,lastDeleted=null;
const $=s=>document.querySelector(s), esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function toast(msg,undo){const t=$("#toast");t.innerHTML="<span>"+esc(msg)+"</span>"+(undo?'<button id="undoBtn">Undo</button>':"");
 t.classList.add("show");if(undo)$("#undoBtn").onclick=()=>{store.undo();render();t.classList.remove("show")};
 setTimeout(()=>t.classList.remove("show"),6000)}
function chartSVG(){const d=AppCore.chartData(cfg,store.items);if(!d.length)return '<p class="muted">No data yet — add your first item.</p>';
 const max=Math.max(...d.map(x=>x.value),1);
 if(cfg.chart==="donut"){const tot=d.reduce((s,x)=>s+x.value,0)||1;let a=-Math.PI/2;const cols=["var(--accent)","var(--accent2)","#f2b134","#4caf7d","#7c6bd9","#e05d7a","#3aa6b9","#999"];
  const paths=d.map((x,i)=>{const sweep=x.value/tot*Math.PI*2,a2=a+sweep,r=70,cx=90,cy=90;
   const p=`M ${cx} ${cy} L ${cx+r*Math.cos(a)} ${cy+r*Math.sin(a)} A ${r} ${r} 0 ${sweep>Math.PI?1:0} 1 ${cx+r*Math.cos(a2)} ${cy+r*Math.sin(a2)} Z`;a=a2;
   return `<path d="${p}" fill="${cols[i%8]}"><title>${esc(x.label)}: ${AppCore.fmt(x.value,cfg.unit)}</title></path>`}).join("");
  return `<svg viewBox="0 0 180 180" width="180" role="img" aria-label="Donut chart by category">${paths}<circle cx="90" cy="90" r="34" fill="var(--surface)"/></svg>`+
   d.map((x,i)=>`<div><span class="pill">${esc(x.label)}</span> ${AppCore.fmt(x.value,cfg.unit)}</div>`).join("")}
 if(cfg.chart==="line"){const pts=d.map((x,i)=>`${20+i*(260/Math.max(d.length-1,1))},${130-(x.value/max)*105}`).join(" ");
  return `<svg viewBox="0 0 300 150" width="100%" role="img" aria-label="Line chart by category"><polyline points="${pts}" fill="none" stroke="var(--accent)" stroke-width="3"/>`+
   d.map((x,i)=>`<circle cx="${20+i*(260/Math.max(d.length-1,1))}" cy="${130-(x.value/max)*105}" r="5" fill="var(--accent2)"><title>${esc(x.label)}: ${AppCore.fmt(x.value,cfg.unit)}</title></circle>`).join("")+"</svg>"+
   d.map(x=>`<div><span class="pill">${esc(x.label)}</span> ${AppCore.fmt(x.value,cfg.unit)}</div>`).join("")}
 return d.map(x=>`<div style="margin:8px 0"><div style="display:flex;justify-content:space-between"><span>${esc(x.label)}</span><b>${AppCore.fmt(x.value,cfg.unit)}</b></div>
  <div class="bar" role="img" aria-label="${esc(x.label)} ${AppCore.fmt(x.value,cfg.unit)}"><i style="width:${Math.round(x.value/max*100)}%"></i></div></div>`).join("")}
function itemHTML(it){return `<article class="item ${it.done?"done":""}"><span class="pill">${esc(it.cat)}</span> <span class="pill">${esc(it.status)}</span>
 <h3>${esc(it.title)}</h3><div class="big">${AppCore.fmt(it.value,cfg.unit)}</div>
 <div class="meta"><span>${esc(cfg.value2Label)}: ${AppCore.fmt(it.value2,cfg.unit2)}</span>${it.date?`<span>${esc(cfg.dateLabel)}: ${esc(it.date)}</span>`:""}</div>
 ${it.note?`<p class="muted">${esc(it.note)}</p>`:""}
 <div class="actions"><button class="btn small" data-act="toggle" data-id="${it.id}">${it.done?"Reopen":"Mark done"}</button>
 <button class="btn small" data-act="edit" data-id="${it.id}">Edit</button>
 <button class="btn small" data-act="dup" data-id="${it.id}">Duplicate</button>
 <button class="btn small danger" data-act="del" data-id="${it.id}">Delete</button></div></article>`}
function render(){const s=AppCore.stats(cfg,store.items);
 $("#stats").innerHTML=[[cfg.statTotal,AppCore.fmt(s.total,cfg.unit)],[cfg.customStat.label,s.custom],
  ["Completion",s.pct+"% ("+s.done+"/"+s.count+")"],["Needs attention",s.overdue+" overdue · top: "+s.topCat]]
  .map(x=>`<div class="card stat"><span>${esc(x[0])}</span><b>${esc(x[1])}</b></div>`).join("");
 $("#chart").innerHTML=chartSVG();
 $("#insight").textContent=cfg.insight.replace("{top}",s.topCat).replace("{count}",s.count).replace("{avg}",AppCore.fmt(s.avg,cfg.unit));
 const list=AppCore.sortItems(AppCore.filterItems(store.items,$("#q").value,$("#fcat").value,$("#fstatus").value),$("#sort").value);
 const box=$("#items");box.className="items "+(cfg.view==="cards"?"cards":cfg.view);
 if(!list.length){box.innerHTML='<div class="empty"><h3>Nothing here yet</h3><p>Try another search, or add your first item with the form.</p></div>';return}
 if(cfg.view==="table"){box.innerHTML=`<div style="overflow:auto"><table><thead><tr><th>Title</th><th>Category</th><th>${esc(cfg.valueLabel)}</th><th>${esc(cfg.dateLabel)}</th><th>Status</th><th>Actions</th></tr></thead><tbody>`+
  list.map(it=>`<tr><td><b>${esc(it.title)}</b>${it.done?" ✓":""}</td><td>${esc(it.cat)}</td><td>${AppCore.fmt(it.value,cfg.unit)}</td><td>${esc(it.date||"—")}</td><td>${esc(it.status)}</td>
  <td><button class="btn small" data-act="toggle" data-id="${it.id}">${it.done?"Reopen":"Done"}</button> <button class="btn small" data-act="edit" data-id="${it.id}">Edit</button> <button class="btn small danger" data-act="del" data-id="${it.id}">Delete</button></td></tr>`).join("")+"</tbody></table></div>";return}
 if(cfg.view==="kanban"){box.innerHTML='<div class="kanban">'+cfg.statuses.map(st=>`<section class="col" aria-label="${esc(st)}"><h3>${esc(st)} (${list.filter(i=>i.status===st).length})</h3>`+
   list.filter(i=>i.status===st).map(itemHTML).join("")+"</section>").join("")+"</div>";return}
 box.innerHTML=list.map(itemHTML).join("")}
function fillForm(it){editingId=it?it.id:null;$("#f-title").value=it?it.title:"";$("#f-cat").value=it?it.cat:cfg.cats[0];
 $("#f-value").value=it?it.value:"";$("#f-value2").value=it?it.value2:"";$("#f-date").value=it?it.date:"";
 $("#f-status").value=it?it.status:cfg.statuses[0];$("#f-note").value=it?it.note:"";
 $("#formTitle").textContent=it?"Edit item":"Add item";$("#f-title").focus()}
document.addEventListener("click",e=>{const b=e.target.closest("[data-act]");if(!b)return;const id=b.dataset.id;
 if(b.dataset.act==="toggle"){store.toggle(id);render()}
 if(b.dataset.act==="del"){store.remove(id);render();toast("Deleted.",true)}
 if(b.dataset.act==="dup"){store.duplicate(id);render();toast("Duplicated.",true)}
 if(b.dataset.act==="edit"){fillForm(store.items.find(x=>x.id===id));$("#formCard").scrollIntoView({behavior:"smooth"})}});
$("#itemForm").addEventListener("submit",e=>{e.preventDefault();
 const it={title:$("#f-title").value,cat:$("#f-cat").value,value:$("#f-value").value,value2:$("#f-value2").value,
  date:$("#f-date").value,status:$("#f-status").value,note:$("#f-note").value};
 const r=editingId?store.update(editingId,it):store.add(it);
 if(!r.ok){$("#formError").textContent=r.errors.join(" ");return}
 $("#formError").textContent="";fillForm(null);render();toast(editingId?"Saved.":"Added.",true);editingId=null});
["q","fcat","fstatus","sort"].forEach(id=>$("#"+id).addEventListener("input",render));
$("#exportBtn").onclick=()=>{const blob=new Blob([store.exportJSON()],{type:"application/json"});
 const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=cfg.id+".json";a.click();URL.revokeObjectURL(a.href)};
$("#importFile").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;
 const r=store.importJSON(await f.text());if(r.ok){render();toast("Imported "+r.count+" items.",true)}else toast("Import failed: "+r.errors.join(" "))});
$("#resetBtn").onclick=()=>{store.reset();render();toast("Demo data restored.",true)};
$("#toolBtn").onclick=async()=>{const vals={};cfg.tool.inputs.forEach(i=>vals[i.id]=$("#tool-"+i.id).value);
 const out=$("#toolResult");out.textContent="Calculating…";
 try{let r=AppCore.runTool(cfg,vals);if(r&&r.then)r=await r;out.textContent=String(r)}
 catch(err){out.textContent="Could not calculate: "+err.message+" — check the inputs and try again."}};
document.addEventListener("keydown",e=>{if(e.target.matches("input,textarea,select"))return;
 if(e.key==="/"){e.preventDefault();$("#q").focus()}if(e.key.toLowerCase()==="n"){fillForm(null)}});
render();
"""

PATTERNS = {
 "dots":"radial-gradient(circle at 8px 8px,rgba(255,255,255,.9) 2px,transparent 2.5px) 0 0/26px 26px",
 "grid":"linear-gradient(rgba(255,255,255,.7) 1px,transparent 1px) 0 0/100% 28px,linear-gradient(90deg,rgba(255,255,255,.7) 1px,transparent 1px) 0 0/28px 100%",
 "diag":"repeating-linear-gradient(45deg,rgba(255,255,255,.55) 0 2px,transparent 2px 18px)",
 "rings":"radial-gradient(circle at 85% 20%,transparent 40px,rgba(255,255,255,.8) 41px,transparent 43px),radial-gradient(circle at 85% 20%,transparent 80px,rgba(255,255,255,.6) 81px,transparent 83px),radial-gradient(circle at 85% 20%,transparent 125px,rgba(255,255,255,.4) 126px,transparent 128px)",
 "waves":"radial-gradient(ellipse 120px 34px at 20% 110%,rgba(255,255,255,.8),transparent 70%),radial-gradient(ellipse 160px 44px at 70% 115%,rgba(255,255,255,.6),transparent 70%)",
}

def render_app(cfg):
    dark = cfg.get("dark")
    bg, surface, ink, muted, border, chip = (
        ("#12141c","#1d2030","#f2f3f8","#a8adc0","#343950","#262b42") if dark else
        (cfg.get("bg","#f6f4ef"),"#ffffff","#1c1e26","#5d6274","#e2ded2","#f0ecdf"))
    style = (f"--bg:{bg};--surface:{surface};--ink:{ink};--muted:{muted};--border:{border};--chip:{chip};"
             f"--accent:{cfg['accent']};--accent2:{cfg['accent2']};--radius:{cfg.get('radius',16)}px;"
             f"--font:{cfg.get('font','system-ui,-apple-system,Segoe UI,Roboto,sans-serif')};"
             f"--pattern:{PATTERNS[cfg.get('pattern','dots')]}")
    tool_inputs = ""
    for inp in cfg["tool"]["inputs"]:
        if inp["type"] == "select":
            opts = "".join(f'<option{" selected" if o==inp.get("value") else ""}>{o}</option>' for o in inp["options"])
            field = f'<select id="tool-{inp["id"]}">{opts}</select>'
        else:
            field = (f'<input id="tool-{inp["id"]}" type="{inp["type"]}" value="{inp.get("value","")}"'
                     + (f' min="{inp["min"]}"' if "min" in inp else "") + (f' step="{inp.get("step","any")}"' if inp["type"]=="number" else "") + '>')
        tool_inputs += f'<div><label for="tool-{inp["id"]}">{inp["label"]}</label>{field}</div>'
    cat_opts = "".join(f"<option>{c}</option>" for c in cfg["cats"])
    status_opts = "".join(f"<option>{s}</option>" for s in cfg["statuses"])
    cfg_json = json.dumps(cfg, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{cfg['name']} — {cfg['tagline']}</title>
<meta name="description" content="{cfg['tagline']} Free, offline, private: data stays in your browser.">
<style>:root{{{style}}}{CSS}</style></head>
<body><a class="skip" href="#main">Skip to content</a><div class="wrap">
<header class="hero"><div class="eyebrow">{cfg['family']} · free · offline · private</div>
<h1>{cfg['icon']} {cfg['name']}</h1><p class="tag">{cfg['tagline']}</p>
<div class="hero-actions"><button class="btn ghost" onclick="document.querySelector('#f-title').focus()">+ Add item (N)</button>
<button class="btn ghost" id="exportBtn">Export JSON</button>
<label class="btn ghost" style="margin:0">Import JSON<input id="importFile" type="file" accept="application/json" hidden></label>
<button class="btn ghost" id="resetBtn">Restore demo</button></div></header>
<main id="main">
<section class="grid stats" id="stats" aria-live="polite" aria-label="Key figures"></section>
<div class="grid cols"><div>
<section class="card" aria-label="Items">
<h2>Your {cfg['itemsLabel']}</h2><p class="muted" id="insight"></p>
<div class="toolbar" role="search">
<input id="q" type="search" placeholder="Search…  ( / )" aria-label="Search items">
<select id="fcat" aria-label="Filter by category"><option>All</option>{cat_opts}</select>
<select id="fstatus" aria-label="Filter by status"><option>All</option>{status_opts}</select>
<select id="sort" aria-label="Sort items"><option value="new">Sort: newest</option><option value="value-desc">Highest {cfg['valueLabel']}</option>
<option value="value-asc">Lowest {cfg['valueLabel']}</option><option value="date">By date</option><option value="title">By title</option></select></div>
<div id="items"></div></section></div>
<div style="display:grid;gap:16px">
<section class="card" id="formCard"><h2 id="formTitle">Add item</h2>
<form id="itemForm" novalidate>
<label for="f-title">Title *</label><input id="f-title" required maxlength="120" placeholder="{cfg['titleHint']}">
<div class="row"><div><label for="f-cat">Category</label><select id="f-cat">{cat_opts}</select></div>
<div><label for="f-status">Status</label><select id="f-status">{status_opts}</select></div></div>
<div class="row"><div><label for="f-value">{cfg['valueLabel']} ({cfg['unit']})</label><input id="f-value" type="number" step="any"></div>
<div><label for="f-value2">{cfg['value2Label']} ({cfg['unit2']})</label><input id="f-value2" type="number" step="any"></div></div>
<label for="f-date">{cfg['dateLabel']}</label><input id="f-date" type="date">
<label for="f-note">Note</label><textarea id="f-note" maxlength="500"></textarea>
<p id="formError" role="alert" style="color:#b42318;font-weight:700"></p>
<button class="btn primary" type="submit">Save item</button></form></section>
<section class="card" aria-label="Chart"><h2>{cfg['chartTitle']}</h2><div id="chart"></div></section>
<section class="card" aria-label="Studio tool"><h2>{cfg['tool']['title']}</h2><p class="muted">{cfg['tool']['desc']}</p>
<div class="row">{tool_inputs}</div>
<button class="btn primary" id="toolBtn" style="margin-top:14px">{cfg['tool']['button']}</button>
<div class="result" id="toolResult" aria-live="polite">Fill the fields and run the calculation.</div></section>
</div></div>
<footer>{cfg['name']} runs 100% locally: no account, no tracking, no network needed. Data is stored only in this browser (localStorage) — export JSON regularly as a backup. {cfg.get('disclaimer','')} MIT licence.</footer>
</main></div>
<div class="toast" id="toast" role="status"></div>
<script>window.APP_CONFIG={cfg_json};</script>
<script id="app-core">{CORE_JS}</script>
<script>{UI_JS}</script>
</body></html>"""
