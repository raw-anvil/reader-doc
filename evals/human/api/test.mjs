import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import worker from './worker.mjs';

const read = path => readFileSync(new URL(path, import.meta.url),'utf8');
const {version} = JSON.parse(read('../../../docs/study-data.json'));
const url = 'https://example.org/?version='+version;
const db = new DatabaseSync(':memory:');
db.exec(read('./schema.sql'));
const DB = {prepare: sql => ({bind: (...args) => ({
  all: () => ({results: db.prepare(sql).all(...args)}),
  run: () => db.prepare(sql).run(...args)
})})};
const send = (patch={},origin='https://raw-anvil.github.io') => {
  const body = JSON.stringify({version,id:'0'.repeat(32),kind:'deep',consent:true,
    plain:2,skill:3,before:90,after:60,...patch});
  return worker.fetch(new Request(url,{method:'POST',body,
    headers:{origin,'Content-Type':'application/json','Content-Length':String(body.length)}}),{DB});
};
const readStats = async () => (await (await worker.fetch(new Request(url),{DB})).json()).results;
assert.equal((await send({},'https://example.com')).status,403);
for (const patch of [{version:'x'},{consent:false},{consent:undefined},{answers:[]},{id:'x'},
                     {skill:5},{kind:'x'},{before:null},{after:1},{before:3601}]) {
  assert.equal((await send(patch)).status,400);
}
assert.deepEqual(await readStats(),[]);
await send();
await send({plain:4});
assert.equal((await readStats())[0].submitted,1);
assert.equal((await readStats())[0].plain,null);
for(let i=1;i<=3;i++) await send({id:String(i).repeat(32)});
await send({id:'4'.repeat(32),before:null,after:null});
assert.deepEqual(await readStats(),[{kind:'deep',submitted:5,scored:5,plain:50,skill:75,timed:0,before:null,after:null}]);
await send({id:'5'.repeat(32),plain:4,after:50});
await send({id:'6'.repeat(32),kind:'explain'});
assert.deepEqual((await readStats())[0],{kind:'deep',submitted:6,scored:5,plain:50,skill:75,timed:5,before:90,after:58});
assert.equal((await readStats())[1].skill,null);

const legacy = await worker.fetch(new Request('https://example.org/'),{DB});
assert.deepEqual((await legacy.json()).results,[]);
