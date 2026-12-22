// Fixed fictional scenarios. This module has no telemetry collection or host access.
export const FIXTURE_VERSION = '0.2.0';
export const MAX_FIXTURE_BYTES = 16_384;
const catalog = [
  {id:'service-activity', title:'Unexpected service activity', observations:[
    {category:'Web',event:'fixture.request',target:'/training',severity:'info'},
    {category:'Process',event:'fixture.process',target:'fictional worker → fictional helper',severity:'notice'},
    {category:'Response',event:'fixture.alert',target:'Review process relationship',severity:'notice'}
  ]},
  {id:'file-review', title:'Unexpected file access', observations:[
    {category:'File',event:'fixture.file',target:'/virtual/training/example.txt',severity:'notice'},
    {category:'Response',event:'fixture.alert',target:'Verify fictional access authorization',severity:'notice'}
  ]},
  {id:'connection-review', title:'Unexpected connection alert', observations:[
    {category:'Network',event:'fixture.connection',target:'203.0.113.8 (documentation address)',severity:'notice'},
    {category:'Response',event:'fixture.alert',target:'Review fictional network evidence',severity:'notice'}
  ]}
];
for(const item of catalog){for(const obs of item.observations)Object.freeze(obs);Object.freeze(item.observations);Object.freeze(item);}
export const FIXTURES=Object.freeze(catalog);
export function createFixturePacket(id){
  const scenario=FIXTURES.find(f=>f.id===id);
  if(!scenario)return null;
  return {schemaVersion:1,projectType:'shelllab-fixture',metadata:{synthetic:true,version:FIXTURE_VERSION},
    payload:{scenario:id,observations:scenario.observations.map(o=>({...o}))}};
}
function exactMatch(actual,expected){
  if(actual===expected)return true;
  if(!actual||!expected||typeof actual!=='object'||typeof expected!=='object')return false;
  if(Array.isArray(actual)!==Array.isArray(expected))return false;
  const keys=Object.keys(expected);
  return Object.keys(actual).length===keys.length&&keys.every(k=>Object.hasOwn(actual,k)&&exactMatch(actual[k],expected[k]));
}
export function parseFixturePacket(text){
  if(typeof text!=='string'||new TextEncoder().encode(text).length>MAX_FIXTURE_BYTES)return null;
  try{
    const packet=JSON.parse(text), expected=createFixturePacket(packet?.payload?.scenario);
    return expected&&exactMatch(packet,expected)?FIXTURES.find(x=>x.id===expected.payload.scenario):null;
  }catch{return null;}
}
