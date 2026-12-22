"""Read-only, memory-only same-origin dashboard served as a fixed string."""

import base64
import hashlib

CSS = """*{box-sizing:border-box}html{color-scheme:light}html[data-theme=dark]{color-scheme:dark}:root{--bg:#f4f6f5;--surface:#fff;--text:#182722;--muted:#40564c;--border:#c4d2cb;--accent:#236a51;--notice:#8d5508}html[data-theme=dark]{--bg:#17201d;--surface:#222c28;--text:#edf5ef;--muted:#b3c6bc;--border:#50635a;--accent:#91dfbb;--notice:#f0c283}body{margin:0;color:var(--text);background:var(--bg);font:15px/1.5 system-ui,sans-serif}main{max-width:1080px;padding:clamp(16px,3vw,32px);margin:auto}header,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}h1{font-size:clamp(27px,4vw,36px);margin:0;letter-spacing:-.04em}h2{font-size:16px;margin:0}p{margin:4px 0;color:var(--muted)}.panel,.metrics>div{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:16px;min-width:0}.panel{margin-top:14px}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:14px}.metrics span,small{font-size:12px;color:var(--muted)}.metrics strong{color:var(--accent);display:block;font-size:clamp(18px,3vw,25px);overflow-wrap:anywhere;font-variant-numeric:tabular-nums}label{display:flex;flex-direction:column;flex:1;min-width:min(100%,210px);gap:4px;font-size:13px;font-weight:600}.controls{display:flex;align-items:flex-end;gap:8px;flex-wrap:wrap;margin:12px 0}button,input{font:inherit;color:var(--text);background:var(--surface);border:1px solid var(--border);border-radius:6px;min-height:44px;padding:7px 12px;max-width:100%}button{cursor:pointer}button:disabled{opacity:.55;cursor:default}button:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:2px}.tablewrap{overflow:auto;max-height:460px;margin-top:12px}table{border-collapse:collapse;width:100%;font-size:13px;text-align:left}th,td{padding:9px 10px;border-bottom:1px solid var(--border);vertical-align:top}th{white-space:nowrap}td{overflow-wrap:anywhere}td.notice{color:var(--notice);font-weight:600}.exports{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}.theme{font-size:18px}.tag{color:var(--accent);font-size:12px;font-weight:600}footer{margin-top:20px;text-align:center;color:var(--muted);font-size:12px}@media(max-width:620px){.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.controls>button{flex:1}}"""

SCRIPT = """'use strict';
const $=id=>document.getElementById(id);
let token='',epoch=0,timer=null,rows=[];
let dark=matchMedia('(prefers-color-scheme: dark)').matches;
function applyTheme(){document.documentElement.dataset.theme=dark?'dark':'light';$('theme').textContent=dark?'☾':'☼';$('theme').setAttribute('aria-pressed',String(dark));}
$('theme').addEventListener('click',()=>{dark=!dark;applyTheme();});applyTheme();
function render(data){
 const table=$('evidence');table.replaceChildren();rows=data?data.events:[];
 $('session').textContent=data?data.status:'Not connected';
 $('messages').textContent=data?String(data.accepted):'—';
 $('events').textContent=data?String(rows.length):'—';
 $('expires').textContent=data?String(data.remaining)+' s':'—';
 for(const item of [...rows].reverse()){
  const row=document.createElement('tr');
  for(const key of ['time','event','category','target','severity']){
   const cell=document.createElement('td');cell.textContent=String(item[key]);
   if(key==='severity'&&item[key]==='notice')cell.className='notice';
   row.append(cell);
  }
  table.append(row);
 }
 if(!rows.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=5;td.textContent='No synthetic events yet.';tr.append(td);table.append(tr);}
 $('json').disabled=$('csv').disabled=!rows.length;
}
function reset(message){
 epoch++;token='';clearTimeout(timer);timer=null;$('token').value='';
 $('token').disabled=false;$('connect').disabled=false;$('disconnect').disabled=true;
 $('status').textContent=message;render(null);
}
async function refresh(n){
 if(!token||n!==epoch)return;
 try{
  const response=await fetch('/v1/dashboard',{headers:{Authorization:'Bearer '+token},cache:'no-store',credentials:'omit'});
  if(n!==epoch)return;
  if(!response.ok){reset('Dashboard consent expired or rejected. Reconnect with the local token.');return;}
  const data=await response.json();
  if(n!==epoch)return;
  if(data.v!==1||!['idle','active','stopped'].includes(data.status)||!Array.isArray(data.events)||data.events.length>24||!Number.isInteger(data.accepted)||!Number.isInteger(data.remaining)){
   reset('Unexpected local response.');return;
  }
  render(data);$('status').textContent='Read-only dashboard connected. No control actions are available.';
  timer=setTimeout(()=>refresh(n),1000);
 }catch{if(n===epoch)reset('Local server unavailable.');}
}
$('connect').addEventListener('click',()=>{
 const value=$('token').value.trim();
 if(!/^[A-Za-z0-9_-]{32}$/.test(value)){$('status').textContent='Enter the 32-character dashboard token shown in the server terminal.';return;}
 token=value;$('token').value='';$('token').disabled=true;$('connect').disabled=true;$('disconnect').disabled=false;
 $('status').textContent='Connecting to the local dashboard…';refresh(++epoch);
});
$('disconnect').addEventListener('click',()=>reset('Dashboard disconnected. The client session is unchanged.'));
function download(name,mime,text){const url=URL.createObjectURL(new Blob([text],{type:mime}));const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);}
$('json').addEventListener('click',()=>download('shelllab-local-evidence.json','application/json',JSON.stringify({schemaVersion:1,projectType:'loglab',metadata:{origin:'ShellLab local lab',synthetic:true,version:'0.2.0'},payload:{events:rows}},null,2)));
$('csv').addEventListener('click',()=>{const cols=['time','source','actor','event','outcome','ip','target','category','severity','id'];const cell=v=>{let s=String(v??'');if(/^[\\s\\u0000-\\u001f]*[=+@-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"';};download('shelllab-local-evidence.csv','text/csv;charset=utf-8',[cols.join(','),...rows.map(r=>cols.map(k=>cell(r[k])).join(','))].join('\\r\\n'));});
reset('Paste the read-only dashboard token printed by the local server.');"""


def _hash(value):
    return "sha256-" + base64.b64encode(hashlib.sha256(value.encode("utf-8")).digest()).decode("ascii")


def dashboard_csp():
    return (f"default-src 'none'; script-src '{_hash(SCRIPT)}'; style-src '{_hash(CSS)}'; "
            "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; worker-src 'none'")


def dashboard_html():
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>ShellLab local dashboard</title><style>""" + CSS + """</style></head>
<body><main><header><div><h1>ShellLab local</h1><p>Consented loopback client · synthetic defensive telemetry</p></div><button id="theme" class="theme" type="button" aria-label="Dark mode" aria-pressed="false">☼</button></header>
<section class="panel"><div class="row"><h2>Read-only dashboard</h2><span class="tag">Local training only</span></div><p>Start and stop the client from its own terminal. This dashboard never sends commands or control messages.</p>
<div class="controls"><label for="token">Dashboard token<input id="token" type="password" maxlength="32" autocomplete="off" spellcheck="false"></label><button id="connect" type="button">Connect dashboard</button><button id="disconnect" type="button" disabled>Disconnect dashboard</button></div><p id="status" role="status"></p></section>
<section class="metrics" aria-label="Local session counters"><div><span>Session</span><strong id="session">—</strong></div><div><span>Accepted messages</span><strong id="messages">—</strong></div><div><span>Synthetic events</span><strong id="events">—</strong></div><div><span>Consent remaining</span><strong id="expires">—</strong></div></section>
<section class="panel"><h2>Evidence timeline</h2><p>No host data is collected. Connection status belongs to this demonstration only. All evidence events are fictional.</p><div class="tablewrap"><table><thead><tr><th>UTC time</th><th>Event</th><th>Category</th><th>Target</th><th>Severity</th></tr></thead><tbody id="evidence"></tbody></table></div><div class="exports"><button id="json" type="button" disabled>JSON</button><button id="csv" type="button" disabled>CSV</button></div><small>Export synthetic evidence to LogLab while consent is active.</small></section>
<footer>Created by Andrew Wurster · ShellLab v0.2.0 · Local training dashboard</footer>
</main><script>""" + SCRIPT + """</script></body></html>"""
