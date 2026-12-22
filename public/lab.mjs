// ShellLab is a finite, read-only browser simulation. These are literal responses,
// not commands sent to a shell, network, filesystem, or interpreter.
import {parseFixturePacket} from './fixtures.mjs?v=0.2.0';
export const VERSION='0.2.0', LIMIT=200;
const IP='192.0.2.44', ACTOR='web-service@lab.example.invalid';
const START=Date.UTC(2026,0,15,12,0,0);
const COMMANDS=Object.freeze({
 help:{output:'Available virtual commands:\n  whoami · pwd · ls · cat access.log · cat readme.txt\n  ps · network · status · clear\nUse the evidence panel to contain the simulated session.'},
 whoami:{output:'web-service (fictional identity)',event:'identity.inspect',category:'Process',target:'web-service',severity:'info',checkpoint:'identity'},
 pwd:{output:'/virtual/web',event:'directory.inspect',category:'File',target:'/virtual/web',severity:'info',checkpoint:'identity'},
 ls:{output:'access.log     readme.txt',event:'directory.list',category:'File',target:'/virtual/web',severity:'info'},
 'cat readme.txt':{output:'Fictional host. Read-only simulation; no real files are accessed.',event:'file.read',category:'File',target:'readme.txt',severity:'info'},
 'cat access.log':{output:'12:00:00  GET /health     200\n12:00:01  POST /demo      200\n12:00:02  Demo process started\n(all entries synthetic)',event:'file.read',category:'File',target:'access.log',severity:'notice',checkpoint:'file'},
 ps:{output:'PID   PARENT  PROCESS\n 10       1  web-service\n 42      10  demo-session\n 88       1  monitoring-agent',event:'process.inspect',category:'Process',target:'web-service → demo-session',severity:'notice',checkpoint:'process'},
 network:{output:'SIMULATED CONNECTIONS\n192.0.2.44 → 198.51.100.18  observed\nNo actual sockets opened.',event:'network.inspect',category:'Network',target:'198.51.100.18 (documentation address)',severity:'notice',checkpoint:'network'},
 status:{output:'Virtual host: demo-web-01\nMode: read-only simulation\nNo host access or network connection.'},
 clear:{output:'',clear:true}
});
export const suggestions=['whoami','ls','ps','network','cat access.log','status'];
export const checkpoints=[
 {id:'identity',label:'Identify the virtual service account'},
 {id:'process',label:'Inspect the web-service process relationship'},
 {id:'file',label:'Review the fictional access log'},
 {id:'network',label:'Identify the simulated connection'},
 {id:'contain',label:'Contain the simulated session'}
];
function add(state,category,event,target,severity='info',outcome='SUCCESS'){
 const item={time:new Date(START+state.nextId*1000).toISOString(),id:state.nextId++,source:'ShellLab',actor:ACTOR,event:'shelllab.'+event,category,outcome,ip:IP,target,severity};
 state.events.push(item);if(state.events.length>LIMIT)state.events.shift();
 return item;
}
export function createLab(){
 const state={nextId:0,events:[],completed:new Set(),contained:false,imported:new Set()};
 add(state,'Web','request.observed','/health');
 add(state,'Web','request.observed','/demo','notice');
 add(state,'Process','child.observed','web-service → demo-session','notice');
 add(state,'Network','connection.observed','198.51.100.18 (fictional)','notice');
 return state;
}
export function run(state,input){
 if(typeof input!=='string'||input.length>120)return {output:'Input rejected. Use a listed virtual command.',clear:false};
 const command=input.trim().toLowerCase();
 if(!command)return {output:'',clear:false};
 if(state.contained&&command!=='help'&&command!=='clear'&&command!=='status')return {output:'Session contained. Reset the exercise to continue.',clear:false};
 if(!Object.hasOwn(COMMANDS,command)){
   add(state,'Response','command.rejected','Unsupported virtual input','notice','DENIED');
   return {output:'Unsupported in this simulation. Type help for available commands.',clear:false};
 }
 const entry=COMMANDS[command];
 if(entry.event)add(state,entry.category,entry.event,entry.target,entry.severity);
 if(entry.checkpoint)state.completed.add(entry.checkpoint);
 return {output:command==='status'&&state.contained?'Session contained. No live host was contacted.':entry.output,clear:!!entry.clear};
}
export function contain(state){
 if(state.contained)return false;
 state.contained=true;state.completed.add('contain');
 add(state,'Response','session.contained','demo-session','notice');return true;
}
// Only exact built-in fictional packets are accepted. No imported text is retained.
export function importFixture(state,text){
 if(state.contained)return {ok:false,message:'Session contained. Reset the lab before importing.'};
 const scenario=parseFixturePacket(text);
 if(!scenario)return {ok:false,message:'Not a supported ShellLab fixture. Generate a fresh scenario using the offline companion.'};
 if(state.imported.has(scenario.id))return {ok:false,message:'This scenario is already imported. Reset the lab to replay it.'};
 state.imported.add(scenario.id);
 add(state,'Response','fixture.imported',scenario.title);
 for(const obs of scenario.observations)add(state,obs.category,obs.event,obs.target,obs.severity);
 return {ok:true,count:scenario.observations.length,message:scenario.title+' imported · '+scenario.observations.length+' synthetic observations plus an import audit event.'};
}
export function filterEvents(state,category='All',notices=false){
 return state.events.filter(e=>(category==='All'||e.category===category)&&(!notices||e.severity==='notice'));
}
export function exportJSON(events){
 return JSON.stringify({schemaVersion:1,projectType:'loglab',metadata:{origin:'ShellLab',synthetic:true,version:VERSION,description:'Inert simulated evidence, not actual host telemetry'},payload:{events:events.map(({time,source,actor,event,outcome,ip,target,category,severity,id})=>({time,source,actor,event,outcome,ip,target,category,severity,id}))}},null,2);
}
export function exportCSV(events){
 const cols=['time','source','actor','event','outcome','ip','target','category','severity','id'];
 const cell=v=>{let s=String(v??'');if(/^[\s\u0000-\u001f]*[=+@-]/.test(s)||/^[\t\r\n]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
 return [cols.join(','),...events.map(e=>cols.map(k=>cell(e[k])).join(','))].join('\r\n');
}
