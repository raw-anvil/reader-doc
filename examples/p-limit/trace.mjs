import assert from 'node:assert/strict';
import pLimit from './index.mjs';

const tick = () => new Promise(resolve => setImmediate(resolve));
const limit = pLimit(2);
const a = Promise.withResolvers();
const b = Promise.withResolvers();
const started = [];
const first = limit(() => { started.push('A'); return a.promise; });
const second = limit(() => { started.push('B'); return b.promise; });
const third = limit(() => { started.push('C'); return 'done'; });
assert.deepEqual([limit.activeCount, limit.pendingCount, started.length], [2, 1, 0]);
await tick();
assert.deepEqual(started, ['A', 'B']);
const failure = new Error('A failed');
const observed = first.catch(error => {
  assert.equal(error, failure);
  assert.deepEqual(started, ['A', 'B', 'C']);
  return error;
});
a.reject(failure);
await tick();
assert.deepEqual(started, ['A', 'B', 'C']);
assert.equal(limit.activeCount, 1);
assert.equal(await third, 'done');
assert.equal(await observed, failure);
b.resolve();
await second;
console.log('A rejects with the original error. C runs before B finishes.');

for (const rejectOnClear of [false, true]) {
  const queue = pLimit({concurrency: 1, rejectOnClear});
  const gate = Promise.withResolvers();
  const running = queue(() => gate.promise);
  let state = 'pending';
  queue(() => 'never').then(() => { state = 'fulfilled'; }, error => { state = error.name; });
  await tick();
  queue.clearQueue();
  gate.resolve();
  await running;
  await tick();
  assert.equal(state, rejectOnClear ? 'AbortError' : 'pending');
  console.log({rejectOnClear, state});
}

const pool = pLimit(1);
const gates = Array.from({length: 3}, () => Promise.withResolvers());
const tasks = gates.map(gate => pool(() => gate.promise));
pool.concurrency = 2;
assert.equal(pool.activeCount, 1);
await tick();
assert.equal(pool.activeCount, 2);
pool.concurrency = 1;
assert.equal(pool.activeCount, 2);
gates[0].resolve();
await tick();
assert.deepEqual([pool.activeCount, pool.pendingCount], [1, 1]);
gates[1].resolve();
await tick();
assert.deepEqual([pool.activeCount, pool.pendingCount], [1, 0]);
gates[2].resolve();
await Promise.all(tasks);
console.log('Raising the limit schedules work. Lowering it preserves active jobs.');
