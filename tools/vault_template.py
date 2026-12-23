# -*- coding: utf-8 -*-
"""Local Password Vault: WebCrypto PBKDF2 + AES-GCM, zero network. MIT."""
from core_template import CSS, PATTERNS
import json

VAULT_CORE = r"""
"use strict";
const VaultCore=(()=>{
 const enc=new TextEncoder(),dec=new TextDecoder();
 const b64=buf=>btoa(String.fromCharCode(...new Uint8Array(buf)));
 const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 async function deriveKey(password,salt){
  const base=await crypto.subtle.importKey("raw",enc.encode(password),"PBKDF2",false,["deriveKey"]);
  return crypto.subtle.deriveKey({name:"PBKDF2",salt,iterations:210000,hash:"SHA-256"},base,
   {name:"AES-GCM",length:256},false,["encrypt","decrypt"])}
 async function encryptJSON(password,obj){
  const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
  const key=await deriveKey(password,salt);
  const ct=await crypto.subtle.encrypt({name:"AES-GCM",iv},key,enc.encode(JSON.stringify(obj)));
  return{v:1,kdf:"PBKDF2-SHA256-210k",cipher:"AES-256-GCM",salt:b64(salt),iv:b64(iv),data:b64(ct)}}
 async function decryptJSON(password,blob){
  const key=await deriveKey(password,unb64(blob.salt));
  const pt=await crypto.subtle.decrypt({name:"AES-GCM",iv:unb64(blob.iv)},key,unb64(blob.data));
  return JSON.parse(dec.decode(pt))}
 function generate(length,opts){
  opts=opts||{};let pool="abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789";
  if(opts.symbols!==false)pool+="!@#$%^&*()-_=+[]{}";
  const rnd=crypto.getRandomValues(new Uint32Array(length));
  return[...rnd].map(n=>pool[n%pool.length]).join("")}
 function strength(pw){if(!pw)return{score:0,label:"empty"};
  let pool=0;if(/[a-z]/.test(pw))pool+=26;if(/[A-Z]/.test(pw))pool+=26;
  if(/[0-9]/.test(pw))pool+=10;if(/[^A-Za-z0-9]/.test(pw))pool+=32;
  const bits=Math.round(pw.length*Math.log2(Math.max(pool,2)));
  const label=bits<50?"weak":bits<75?"fair":bits<100?"strong":"excellent";
  return{score:Math.min(100,bits),bits,label}}
 return{encryptJSON,decryptJSON,generate,strength};
})();
if(typeof module!=="undefined")module.exports=VaultCore;
"""

VAULT_UI = r"""
const KEY="wave1:password-vault";let master=null,entries=[];
const $=s=>document.querySelector(s),esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function msg(t){$("#msg").textContent=t}
async function persist(){const blob=await VaultCore.encryptJSON(master,{entries});
 localStorage.setItem(KEY,JSON.stringify(blob));render()}
function render(){const unlocked=!!master;
 $("#lockCard").style.display=unlocked?"none":"block";
 $("#vaultCard").style.display=unlocked?"block":"none";
 $("#stats").innerHTML=[[ "Entries",entries.length],
  ["Avg strength",entries.length?Math.round(entries.reduce((s,e)=>s+VaultCore.strength(e.secret).score,0)/entries.length)+"/100":"—"],
  ["Weak entries",entries.filter(e=>VaultCore.strength(e.secret).bits<65).length],
  ["Storage","AES-256-GCM · local only"]]
  .map(x=>`<div class="card stat"><span>${esc(x[0])}</span><b>${esc(x[1])}</b></div>`).join("");
 const q=($("#q").value||"").toLowerCase();
 const list=entries.filter(e=>!q||(e.title+" "+e.username+" "+e.cat).toLowerCase().includes(q));
 $("#items").innerHTML=list.length?list.map((e,i)=>{const st=VaultCore.strength(e.secret);return `
  <article class="item"><span class="pill">${esc(e.cat)}</span> <span class="pill">${st.label} · ${st.bits} bits</span>
  <h3>${esc(e.title)}</h3><div class="meta"><span>User: ${esc(e.username)}</span><span>Updated: ${esc(e.updated)}</span></div>
  <div class="bar" role="img" aria-label="Password strength ${st.score} of 100"><i style="width:${st.score}%"></i></div>
  ${e.note?`<p class="muted">${esc(e.note)}</p>`:""}
  <div class="actions"><button class="btn small" data-reveal="${i}">Reveal</button>
  <button class="btn small" data-copy="${i}">Copy password</button>
  <button class="btn small danger" data-del="${i}">Delete</button></div>
  <p class="result" id="secret-${i}" hidden></p></article>`}).join("")
  :'<div class="empty"><h3>No entries</h3><p>Add your first entry, or load the demo vault.</p></div>'}
document.addEventListener("click",async e=>{
 const r=e.target.closest("[data-reveal]"),c=e.target.closest("[data-copy]"),d=e.target.closest("[data-del]");
 if(r){const el=$("#secret-"+r.dataset.reveal);el.hidden=!el.hidden;el.textContent=entries[r.dataset.reveal].secret}
 if(c){try{await navigator.clipboard.writeText(entries[c.dataset.copy].secret);msg("Copied. Clipboard clears are up to your OS — paste soon.")}catch(err){msg("Copy blocked by browser; use Reveal instead.")}}
 if(d){entries.splice(d.dataset.del,1);await persist();msg("Entry deleted and vault re-encrypted.")}});
$("#unlockBtn").onclick=async()=>{const pw=$("#master").value;
 if(pw.length<8){msg("Master password needs at least 8 characters (12+ strongly recommended).");return}
 const raw=localStorage.getItem(KEY);
 if(!raw){master=pw;entries=[];await persist();msg("New vault created and encrypted. Remember this password — it cannot be recovered.");return}
 try{const data=await VaultCore.decryptJSON(pw,JSON.parse(raw));master=pw;entries=data.entries||[];render();msg("Vault unlocked.")}
 catch(err){msg("Wrong master password (decryption failed). Nothing was changed.")}};
$("#demoBtn").onclick=async()=>{master="demo-pass-1234";
 entries=[{title:"Demo email",username:"you@example.com",secret:VaultCore.generate(18),cat:"Email",note:"Demo entry — delete me",updated:new Date().toISOString().slice(0,10)},
 {title:"Demo bank",username:"customer-42",secret:VaultCore.generate(20),cat:"Bank",note:"Demo entry",updated:new Date().toISOString().slice(0,10)},
 {title:"Old forum (weak!)",username:"nickname",secret:"sunshine1",cat:"Social",note:"Example of a weak password to replace",updated:"2024-01-15"}];
 await persist();msg("Demo vault loaded. Master password for this demo: demo-pass-1234 — create your own vault by locking and clearing, or just replace entries.")};
$("#lockBtn").onclick=()=>{master=null;entries=[];$("#master").value="";render();msg("Locked. Secrets cleared from this tab's memory.")};
$("#addForm").addEventListener("submit",async e=>{e.preventDefault();
 entries.unshift({title:$("#f-title").value,username:$("#f-user").value,secret:$("#f-secret").value,
  cat:$("#f-cat").value,note:$("#f-note").value,updated:new Date().toISOString().slice(0,10)});
 e.target.reset();await persist();msg("Entry saved (vault re-encrypted).")});
$("#genBtn").onclick=()=>{const pw=VaultCore.generate(parseInt($("#genLen").value)||18);
 $("#genOut").textContent=pw+"  ("+VaultCore.strength(pw).bits+" bits, "+VaultCore.strength(pw).label+")";
 $("#f-secret").value=pw};
$("#q").addEventListener("input",render);
$("#exportBtn").onclick=()=>{const raw=localStorage.getItem(KEY);if(!raw){msg("No vault yet.");return}
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([raw],{type:"application/json"}));
 a.download="password-vault-encrypted.json";a.click()};
$("#importFile").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;
 try{const blob=JSON.parse(await f.text());if(!blob.data||!blob.salt)throw new Error("not a vault file");
  localStorage.setItem(KEY,JSON.stringify(blob));master=null;entries=[];render();
  msg("Encrypted vault imported. Unlock with its master password.")}catch(err){msg("Import failed: "+err.message)}});
render();
"""

def render_vault(cfg):
    style=(f"--bg:#12141c;--surface:#1d2030;--ink:#f2f3f8;--muted:#a8adc0;--border:#343950;--chip:#262b42;"
           f"--accent:{cfg['accent2']};--accent2:{cfg['accent2']};--radius:14px;"
           f"--font:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;--pattern:{PATTERNS['grid']}")
    cats="".join(f"<option>{c}</option>" for c in cfg["cats"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{cfg['name']} — {cfg['tagline']}</title>
<meta name="description" content="{cfg['tagline']}">
<style>:root{{{style}}}{CSS}</style></head>
<body><a class="skip" href="#main">Skip to content</a><div class="wrap">
<header class="hero" style="background:linear-gradient(135deg,#111827,#065f46)"><div class="eyebrow">Security · free · offline · zero server</div>
<h1>{cfg['icon']} {cfg['name']}</h1><p class="tag">{cfg['tagline']}</p>
<div class="hero-actions"><button class="btn ghost" id="exportBtn">Export encrypted vault</button>
<label class="btn ghost" style="margin:0">Import encrypted vault<input id="importFile" type="file" accept="application/json" hidden></label>
<button class="btn ghost" id="demoBtn">Load demo vault</button></div></header>
<main id="main">
<section class="grid stats" id="stats" aria-live="polite" aria-label="Vault figures"></section>
<p id="msg" role="alert" style="font-weight:700"></p>
<section class="card" id="lockCard"><h2>Unlock or create your vault</h2>
<p class="muted">First visit? Choose a master password (12+ characters) and click Unlock to create an encrypted vault.
Returning? Enter the same password. There is <b>no recovery</b> — by design, nobody else can open it.</p>
<label for="master">Master password</label><input id="master" type="password" autocomplete="current-password">
<button class="btn primary" id="unlockBtn" style="margin-top:12px">Unlock / create vault</button></section>
<div id="vaultCard" style="display:none" aria-label="Unlocked vault"><div class="grid cols"><div>
<section class="card"><h2>Your entries</h2>
<div class="toolbar"><input id="q" type="search" placeholder="Search entries…" aria-label="Search entries">
<button class="btn" id="lockBtn">🔒 Lock now</button></div>
<div id="items" class="items cards"></div></section></div>
<div style="display:grid;gap:16px">
<section class="card"><h2>Add entry</h2><form id="addForm">
<label for="f-title">Site / service *</label><input id="f-title" required maxlength="80">
<label for="f-user">Username</label><input id="f-user" maxlength="120" autocomplete="off">
<label for="f-cat">Category</label><select id="f-cat">{cats}</select>
<label for="f-secret">Password *</label><input id="f-secret" required autocomplete="new-password">
<label for="f-note">Note</label><textarea id="f-note" maxlength="300"></textarea>
<button class="btn primary" type="submit" style="margin-top:10px">Save encrypted</button></form></section>
<section class="card" aria-label="Password generator"><h2>Password generator</h2><p class="muted">Cryptographically random (WebCrypto), generated on this device.</p>
<label for="genLen">Length</label><input id="genLen" type="number" value="18" min="8" max="64">
<button class="btn primary" id="genBtn" style="margin-top:10px">Generate</button>
<div class="result" id="genOut" aria-live="polite">Your generated password appears here and fills the form.</div></section>
</div></div></div>
<footer>How it works: PBKDF2-SHA256 (210,000 iterations) derives an AES-256-GCM key from your master password;
only ciphertext is stored in localStorage. Honest limits: anyone with your unlocked device/browser profile can attack the vault;
a weak master password can be brute-forced offline; export the encrypted file as backup. MIT licence.</footer>
</main></div>
<script>window.APP_CONFIG={json.dumps(cfg,ensure_ascii=False)};</script>
<script id="app-core">{VAULT_CORE}</script>
<script>{VAULT_UI}</script>
</body></html>"""
