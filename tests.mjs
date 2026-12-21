import test from 'node:test';
import assert from 'node:assert/strict';
import {createLab,run,contain,filterEvents,exportJSON,exportCSV,checkpoints,LIMIT} from './public/lab.mjs';

test('seeded fictional evidence is deterministic',()=>{
 const one=createLab(),two=createLab();
 assert.deepEqual(one.events,two.events);
 assert.equal(one.events.length,4);
 assert.ok(one.events.every(e=>e.actor.endsWith('.invalid')&&e.ip==='192.0.2.44'));
});
test('read-only observations generate predictable telemetry and progress',()=>{
 const s=createLab();
 assert.match(run(s,'whoami').output,/fictional identity/);
 assert.match(run(s,'ps').output,/demo-session/);
 assert.match(run(s,'cat access.log').output,/synthetic/);
 assert.match(run(s,'network').output,/No actual sockets/);
 assert.equal(s.completed.size,4);assert.equal(s.events.length,8);
});
test('arbitrary or composite input rejected without echoing into evidence',()=>{
 const s=createLab();
 for(const command of ['unknown-command','whoami; extra','cat ../private.txt','__proto__','constructor','<script>test</script>','network additional']){
  assert.match(run(s,command).output,/Unsupported/);
  assert.equal(s.events.at(-1).outcome,'DENIED');
  assert.equal(s.events.at(-1).target,'Unsupported virtual input');
 }
 assert.ok(!JSON.stringify(s.events).includes('private.txt'));
 assert.match(run(s,'x'.repeat(121)).output,/rejected/);
});
test('containment is idempotent and stops virtual observations',()=>{
 const s=createLab();run(s,'ps');assert.equal(contain(s),true);
 assert.equal(contain(s),false);const n=s.events.length;
 assert.match(run(s,'whoami').output,/contained/i);assert.equal(s.events.length,n);
 assert.match(run(s,'status').output,/contained/i);
 assert.ok(s.completed.has('contain'));
 assert.equal(createLab().contained,false);
});
test('all guided checkpoints can be completed',()=>{
 const s=createLab();for(const c of ['whoami','ps','cat access.log','network'])run(s,c);contain(s);
 assert.deepEqual([...s.completed].sort(),checkpoints.map(x=>x.id).sort());
});
test('filter scopes by event category and notices',()=>{
 const s=createLab();run(s,'whoami');run(s,'ps');contain(s);
 assert.ok(filterEvents(s,'Process',true).every(e=>e.category==='Process'&&e.severity==='notice'));
 assert.equal(filterEvents(s,'Response').length,1);
});
test('bounded in-memory events and monotonic ids',()=>{
 const s=createLab();for(let i=0;i<300;i++)run(s,'ls');
 assert.equal(s.events.length,LIMIT);
 assert.ok(s.events.every((e,i)=>!i||e.id>s.events[i-1].id));
});
test('exports are inert, versioned and filtered',()=>{
 const s=createLab(),rows=filterEvents(s,'Network');
 const j=JSON.parse(exportJSON(rows));
 assert.equal(j.schemaVersion,1);assert.equal(j.projectType,'loglab');
 assert.equal(j.metadata.synthetic,true);assert.equal(j.payload.events.length,1);
 const csv=exportCSV(rows);assert.match(csv,/shelllab.connection.observed/);
 assert.match(exportCSV([{event:'=1+1'}]),/"'=1\+1"/);
});
test('empty virtual input and clear do not create telemetry',()=>{
 const s=createLab(),n=s.events.length;assert.equal(run(s,'clear').clear,true);run(s,'  ');assert.equal(s.events.length,n);
});
