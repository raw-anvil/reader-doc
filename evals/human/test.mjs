import assert from 'node:assert/strict';
import {plan, projects, invitationSlots, validate, summarize, timingStatus, balanced} from '../../docs/metrics.mjs';

const block = Array.from({length:20}, (_,slot) => ({slot}));
const counts = new Map();
for (const {slot} of block) {
  const pair = plan(slot);
  assert.notEqual(pair[0].project, pair[1].project);
  assert.notEqual(pair[0].arm, pair[1].arm);
  pair.forEach(({project,arm}, i) => {
    const key = [project,arm,i].join('/');
    counts.set(key, (counts.get(key) || 0)+1);
  });
}
assert.equal(counts.size,20);
for (const n of counts.values()) assert.equal(n,2);
assert(balanced(block));
assert(!balanced([...block.slice(1),block[1]]));
for (const slot of [-1,0.5,20,'2']) assert.throws(() => plan(slot));

function sample(slot, plain, skill, interrupted=false) {
  return validate({version:'v', kind:'deep', id:String(slot).padStart(32,'0'), slot,
    rounds:plan(slot).map(({arm,project},i) => ({
      arm, project, interrupted:interrupted && i===0,
      ms:arm==='plain' ? plain : skill,
      answers:arm==='plain' ? [0,1,2,2] : [0,0,0,2]
    }))}, 'v');
}
const a = sample(0,1000,700);
const b = sample(5,2000,1000);
const c = sample(7,9000,9100,true);
for (const change of [{answers:[0,1,2,3]}, {answers:[]}, {arm:'skill'}, {ms:0}, {interrupted:1}]) {
  const record = structuredClone(a);
  Object.assign(record.rounds[0],change);
  assert.throws(() => validate(record,'v'));
}
assert.throws(() => validate(a,'old'));
assert.deepEqual(summarize([a,b,c],true), {
  count:3,timed:2,plain:{correct:3,percent:25,ms:1500},
  skill:{correct:9,percent:75,ms:850},points:50,delta:-650
});
assert.equal(summarize([c]).delta,null);
assert.equal(summarize([a,b,sample(3,100,2000)],true).delta,-300);

// All possible invitation lists, including teams smaller than a full block.
for (let seed = 0; seed < 20; seed++) {
  const slots = invitationSlots(seed);
  assert.deepEqual([...slots].sort((a,b)=>a-b), block.map(row=>row.slot));
  const first = {plain:0, skill:0};
  const topics = Object.fromEntries(projects.map(project=>[project,0]));
  const perPosition = new Map([...counts.keys()].map(key=>[key,0]));
  for (const [i,slot] of slots.entries()) {
    const rounds = plan(slot);
    first[rounds[0].arm]++;
    if (i % 2) {
      const previous = plan(slots[i-1]);
      assert.deepEqual(rounds.map(r=>r.project), previous.map(r=>r.project));
      assert.notEqual(rounds[0].arm,previous[0].arm);
    }
    rounds.forEach(({project,arm},position)=>{
      topics[project]++;
      const key = [project,arm,position].join('/');
      perPosition.set(key, perPosition.get(key)+1);
    });
    assert(Math.abs(first.plain-first.skill) <= 1);
    const values = Object.values(topics);
    assert(Math.max(...values)-Math.min(...values) <= 2);
    if (i===9 || i===19) {
      for (const n of perPosition.values()) assert.equal(n,(i+1)/10);
    }
  }
}

// Both arms must qualify before either duration enters team statistics.
for (const slot of [0,5]) {
  for (const ms of [4999,3600001]) {
    for (const pair of [sample(slot,ms,7000),sample(slot,6000,ms)]) {
      assert.equal(timingStatus(pair),'duration');
      assert.equal(summarize([pair]).delta,null);
      assert.equal(summarize([pair],true).timed,1);
    }
  }
  assert.equal(timingStatus(sample(slot,5000,3600000)),'eligible');
  assert.equal(timingStatus(sample(slot,4999,8000,true)),'interrupted');
}
const mixed = [
  sample(0,8000,6000), sample(1,4999,6000),
  sample(2,11000,3600001), sample(3,9000,10000,true)
];
assert.deepEqual(summarize(mixed), {
  count:4,timed:1,plain:{correct:4,percent:25,ms:8000},
  skill:{correct:12,percent:75,ms:6000},points:50,delta:-2000
});
assert.equal(summarize(mixed,true).timed,3);
assert.equal(summarize(mixed,true).delta,1001);
