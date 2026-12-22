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

import {FIXTURES,createFixturePacket,MAX_FIXTURE_BYTES,parseFixturePacket} from './public/fixtures.mjs';
import {importFixture,VERSION} from './public/lab.mjs';
import {renderCompanion} from './scripts/generate-companion.mjs';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

test('companion generated HTML matches canonical fixture source and uses a strict local CSP',()=>{
 const html=readFileSync(new URL('./public/companion.html',import.meta.url),'utf8');
 assert.equal(html,renderCompanion());
 for(const tag of ['script','style']){
  const code=html.match(new RegExp('<'+tag+'>([\\s\\S]*?)</'+tag+'>'))[1];
  assert.ok(html.includes('sha256-'+createHash('sha256').update(code).digest('base64')));
 }
 assert.match(html,/connect-src 'none'/);
 assert.match(html,/name="robots" content="noindex"/);
 assert.ok(!/https?:\/\//.test(html));
 assert.ok(!/\b(fetch|WebSocket|XMLHttpRequest|eval|Function)\s*\(/.test(html));
});

test('each fixture imports only static fictional observations plus an audit record',()=>{
 const s=createLab();
 for(const fixture of FIXTURES){
  const n=s.events.length,packet=createFixturePacket(fixture.id);
  const r=importFixture(s,JSON.stringify(packet));
  assert.equal(r.ok,true);
  assert.equal(r.count,fixture.observations.length);
  assert.equal(s.events.length,n+r.count+1);
  assert.equal(s.events[n].event,'shelllab.fixture.imported');
  assert.equal(s.events[n].target,fixture.title);
  assert.deepEqual(s.events.slice(n+1).map(({category,event,target,severity})=>({category,event:event.replace('shelllab.',''),target,severity})),fixture.observations);
 }
 assert.equal(s.imported.size,FIXTURES.length);
 assert.ok(s.events.every(e=>e.actor.endsWith('.invalid')&&e.ip==='192.0.2.44'));
 assert.match(exportJSON(s.events),/fixture\.imported/);
 assert.equal(JSON.parse(exportJSON(s.events)).metadata.version,VERSION);
 assert.match(exportCSV(s.events),/fixture\.imported/);
});

test('unsupported, oversized and modified fixture data is rejected without storing user input',()=>{
 const id=FIXTURES[0].id,base=createFixturePacket(id);
 const s=createLab();
 for(const packet of [
  'broken','null','[]',' '.repeat(MAX_FIXTURE_BYTES+1),
  JSON.stringify({...base,extra:'private-value'}),
  JSON.stringify({...base,metadata:{...base.metadata,synthetic:false}}),
  JSON.stringify({...base,payload:{...base.payload,scenario:'unknown'}}),
  JSON.stringify({...base,payload:{...base.payload,observations:[{...base.payload.observations[0],target:'private-value'}]}}),
  JSON.stringify({...base,payload:{...base.payload,observations:[...base.payload.observations].reverse()}}),
  JSON.stringify({...base,payload:{...base.payload,observations:base.payload.observations.map(o=>({...o,nested:{a:1}}))}})
 ]){
  assert.equal(parseFixturePacket(packet),null);
  assert.equal(importFixture(s,packet).ok,false);
 }
 assert.equal(s.events.length,4);assert.equal(s.imported.size,0);
 assert.ok(!JSON.stringify(s.events).includes('private-value'));
});

test('scenario ordering is not affected by harmless object key order, duplicate import is blocked, reset clears imports',()=>{
 const id=FIXTURES[0].id,p=createFixturePacket(id);
 const packet=JSON.stringify({payload:p.payload,metadata:p.metadata,projectType:p.projectType,schemaVersion:p.schemaVersion});
 const s=createLab();
 assert.equal(importFixture(s,packet).ok,true);const n=s.events.length;
 assert.equal(importFixture(s,packet).ok,false);assert.equal(s.events.length,n);
 assert.equal(importFixture(createLab(),packet).ok,true);
});

test('containment blocks imported data, caps retention, and does not reopen session',()=>{
 const s=createLab();for(let i=0;i<200;i++)run(s,'ls');
 assert.equal(importFixture(s,JSON.stringify(createFixturePacket(FIXTURES[0].id))).ok,true);
 assert.equal(s.events.length,LIMIT);
 contain(s);
 const n=s.events.length;
 assert.equal(importFixture(s,JSON.stringify(createFixturePacket(FIXTURES[1].id))).ok,false);
 assert.equal(s.events.length,n);assert.equal(s.contained,true);
});

test('noindex preference is present on the main app and static Pages routes',()=>{
 assert.match(readFileSync(new URL('./public/index.html',import.meta.url),'utf8'),/name="robots" content="noindex"/);
 assert.match(readFileSync(new URL('./public/_headers',import.meta.url),'utf8'),/X-Robots-Tag: noindex/);
});
