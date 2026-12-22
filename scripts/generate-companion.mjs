import {createHash} from 'node:crypto';
import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {FIXTURES,createFixturePacket,FIXTURE_VERSION} from '../public/fixtures.mjs';

export function renderCompanion(){
 const css=`*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;background:#f4f6f5;color:#182722;margin:0;padding:24px}main{max-width:660px;margin:32px auto;background:#fff;border:1px solid #c8d2ce;border-radius:12px;padding:24px}h1{font-size:30px;line-height:1.2;margin:0}p{color:#40554c}label{display:block;font-weight:600;margin:24px 0 8px}select,button{font:inherit;min-height:44px;max-width:100%;padding:8px 12px;border-radius:6px;border:1px solid #587367}select{width:100%;background:#fff;color:#182722}button{background:#236a51;color:white;cursor:pointer;margin-top:16px;font-weight:600}select:focus-visible,button:focus-visible{outline:3px solid #236a51;outline-offset:3px}footer{margin-top:24px;color:#40554c;font-size:13px}@media(prefers-color-scheme:dark){body{background:#17201d;color:#eef6f1}main{background:#222e29;border-color:#53675d}p,footer{color:#c1d0c7}select{background:#19221e;color:#eef6f1}button{background:#8cddbb;color:#17201d}button:focus-visible,select:focus-visible{outline-color:#a1e5c7}}`;
 const packets=Object.fromEntries(FIXTURES.map(f=>[f.id,createFixturePacket(f.id)]));
 // The script's embedded data consists exclusively of static build-time fixture strings.
 const script=`const packets=${JSON.stringify(packets)};const scenario=document.getElementById('scenario');const status=document.getElementById('status');document.getElementById('save').addEventListener('click',()=>{if(!Object.hasOwn(packets,scenario.value))return;const file=new Blob([JSON.stringify(packets[scenario.value],null,2)],{type:'application/json'});const url=URL.createObjectURL(file);const link=document.createElement('a');link.href=url;link.download='shelllab-'+scenario.value+'.json';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);status.textContent='Fixture prepared. Select the downloaded JSON in ShellLab and import the scenario.';});`;
 const hash=x=>"sha256-"+createHash('sha256').update(x).digest('base64');
 const options=FIXTURES.map(f=>`<option value="${f.id}">${f.title}</option>`).join('');
 return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src '${hash(script)}'; style-src '${hash(css)}'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; worker-src 'none'">
<title>ShellLab offline telemetry companion</title><style>${css}</style></head>
<body><main><h1>ShellLab companion</h1><p>Offline fixture generator · v${FIXTURE_VERSION}</p>
<p>Choose a fictional security alert, then save a JSON fixture. Return to ShellLab and import that file to investigate the evidence.</p>
<p>This is a self-contained HTML file. It does not collect host information, execute commands, install anything or connect to a server.</p>
<label for="scenario">Training scenario</label><select id="scenario">${options}</select>
<button type="button" id="save">Generate fixture JSON</button>
<p id="status" role="status">No file is generated until you press the button.</p>
<footer>ShellLab · Andrew Wurster · v${FIXTURE_VERSION} · Synthetic evidence only</footer>
</main><script>${script}</script></body></html>\n`;
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
 writeFileSync(new URL('../public/companion.html',import.meta.url),renderCompanion());
}
