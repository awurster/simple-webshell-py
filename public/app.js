import {createLab,run,contain,filterEvents,exportJSON,exportCSV,suggestions,checkpoints,importFixture} from './lab.mjs?v=0.2.0';
import {MAX_FIXTURE_BYTES} from './fixtures.mjs?v=0.2.0';
const $=id=>document.getElementById(id);let state=createLab();
const terminal=$('terminal');let importing=false,importEpoch=0;
function syncImport(){const file=$('fixture-file');file.disabled=state.contained||importing;$('fixture-import').disabled=state.contained||importing||!file.files.length;}
function line(value,kind='line'){
 const p=document.createElement('p');p.className=kind;p.textContent=value;terminal.append(p);
 while(terminal.childElementCount>150)terminal.firstElementChild.remove();
 terminal.scrollTop=terminal.scrollHeight;
}
function welcome(){terminal.replaceChildren();line('ShellLab · virtual session');line('Read-only fictional host. Type help or choose an observation.');line('No real commands, host files or network connections.','notice-line');}
function submit(value){
 if(!value.trim())return;
 line('❯ '+value.slice(0,120),'command-line');
 const result=run(state,value);
 if(result.clear)terminal.replaceChildren();else if(result.output)line(result.output);
 $('command').value='';render();$('command').focus();
}
function render(){
 $('session').textContent=state.contained?'Contained':'Active';
 $('total').textContent=state.events.length;
 $('notices').textContent=state.events.filter(e=>e.severity==='notice').length;
 $('progress').textContent=state.completed.size+' / '+checkpoints.length;
 $('contain').disabled=state.contained;syncImport();
 const list=$('events'),rows=filterEvents(state,$('category').value,$('only-notices').checked);
 list.replaceChildren();
 for(const event of [...rows].reverse()){
   const detail=document.createElement('details');detail.className='event';
   const summary=document.createElement('summary');const eventName=document.createElement('span');eventName.className='event-name';eventName.textContent=event.event.replace('shelllab.','');
   const head=document.createElement('span');head.className='event-top';
   const time=document.createElement('span');time.className='event-time';time.textContent=event.time.slice(11,19)+' UTC';
   const cat=document.createElement('span');cat.className='event-category';cat.textContent=event.category;
   const severity=document.createElement('span');severity.className=event.severity==='notice'?'event-level':'event-category';severity.textContent=event.severity==='notice'?'Notice':'Info';
   head.append(time,cat,severity);
   const target=document.createElement('span');target.className='event-target';target.textContent=event.target;
   const fields=document.createElement('div');fields.className='event-details';
   for(const [label,value] of [['Actor',event.actor],['Observed IP',event.ip],['Outcome',event.outcome],['Evidence ID',String(event.id)]]){const p=document.createElement('p');p.textContent=label+': '+value;fields.append(p)}
   summary.append(eventName,head,target);detail.append(summary,fields);list.append(detail);
 }
 if(!rows.length){const p=document.createElement('p');p.className='event';p.textContent='No matching events.';list.append(p)}
 $('shown').textContent=rows.length+' of '+state.events.length+' events · up to 200 retained';
 $('json').disabled=$('csv').disabled=$('print').disabled=!rows.length;
 const goals=$('checkpoints');goals.replaceChildren();
 for(const item of checkpoints){
   const el=document.createElement('div');const done=state.completed.has(item.id);el.className='checkpoint'+(done?' done':'');el.textContent=(done?'✓ Completed · ':'○ Pending · ')+item.label;goals.append(el);
 }
 $('status').textContent=state.completed.size===checkpoints.length?'Investigation complete. Export the fictional evidence or reset the exercise.':state.contained?'Session contained. Reset to explore any remaining observations.':'Observe evidence, then contain the simulated session.';
}
function download(name,mime,contents){
 const url=URL.createObjectURL(new Blob([contents],{type:mime}));const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
}
function rows(){return filterEvents(state,$('category').value,$('only-notices').checked)}
$('command-form').addEventListener('submit',e=>{e.preventDefault();submit($('command').value)});
for(const command of suggestions){const b=document.createElement('button');b.type='button';b.textContent=command;b.onclick=()=>submit(command);$('suggestions').append(b)}
$('category').onchange=render;$('only-notices').onchange=render;
$('contain').onclick=()=>{if(contain(state)){line('Simulated containment recorded. No host action taken.','notice-line');render();}};
$('reset').onclick=()=>{importEpoch++;importing=false;$('fixture-file').value='';$('fixture-status').textContent='No scenario imported. Only exact companion-generated fixtures are accepted.';state=createLab();$('category').value='All';$('only-notices').checked=false;$('command').value='';welcome();render()};
$('fixture-file').onchange=()=>{syncImport();$('fixture-status').textContent='Select Import scenario when ready.'};
$('fixture-import').onclick=async()=>{
 const file=$('fixture-file').files[0];
 if(!file||importing||state.contained)return;
 const epoch=++importEpoch;importing=true;syncImport();
 let result;
 try{
  result=file.size>MAX_FIXTURE_BYTES?{ok:false,message:'Fixture exceeds the 16 KiB limit.'}:null;
  if(!result){const value=await file.text();if(epoch!==importEpoch)return;result=importFixture(state,value);}
 }catch{result={ok:false,message:'Unable to read the selected fixture.'};}
 if(epoch!==importEpoch)return;
 importing=false;$('fixture-file').value='';$('fixture-status').textContent=result.message;render();
};
$('json').onclick=()=>download('shelllab-evidence.json','application/json',exportJSON(rows()));
$('csv').onclick=()=>download('shelllab-evidence.csv','text/csv;charset=utf-8',exportCSV(rows()));
$('print').onclick=()=>window.print();
welcome();render();
