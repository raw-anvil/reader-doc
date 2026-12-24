// In a block of 20, each project appears twice per condition in each position.
export const projects = ['react','spring','kafka','fastapi','axios'];
export const arms = ['plain','skill'];
export function plan(slot) {
  if (!Number.isInteger(slot) || slot < 0 || slot >= 20) throw Error('Invalid assignment');
  const start = slot % 5;
  const first = Math.floor(slot / 5) % 2;
  const next = (start + (slot < 10 ? 1 : 4)) % 5;
  return [{project:projects[start], arm:arms[first]}, {project:projects[next], arm:arms[1-first]}];
}

export function validate(record, version) {
  if (record.version !== version || !['explain','deep'].includes(record.kind) ||
      typeof record.id !== 'string' || !/^[a-f0-9]{32}$/.test(record.id) ||
      !Array.isArray(record.rounds) || record.rounds.length !== 2) throw Error('Invalid session');
  const expected = plan(record.slot);
  record.rounds.forEach((r, i) => {
    if (r.arm !== expected[i].arm || r.project !== expected[i].project ||
        typeof r.interrupted !== 'boolean' || !Number.isSafeInteger(r.ms) || r.ms <= 0 ||
        !Array.isArray(r.answers) || r.answers.length !== 4 ||
        !r.answers.every(a => [0,1,2].includes(a))) throw Error('Invalid round');
  });
  return record;
}

export function score(round) {
  // The canonical option index is saved, independent of shuffled display order.
  return round.answers.filter(a => a === 0).length;
}

function median(values) {
  if (!values.length) return null;
  const sorted = [...values].sort((a,b) => a-b);
  const mid = Math.floor(sorted.length / 2);
  return (sorted[mid] + sorted[sorted.length - 1 - mid]) / 2;
}

export function summarize(records) {
  const clean = records.filter(s => !s.rounds.some(r => r.interrupted));
  const stats = {count:records.length, timed:clean.length};
  for (const arm of arms) {
    const get = s => s.rounds.find(r => r.arm === arm);
    const correct = records.reduce((sum,s) => sum + score(get(s)), 0);
    stats[arm] = {correct, percent:100 * correct / (4 * records.length),
                  ms:median(clean.map(s => get(s).ms))};
  }
  stats.delta = median(clean.map(s => s.rounds.find(r => r.arm === 'skill').ms -
                                      s.rounds.find(r => r.arm === 'plain').ms));
  stats.points = stats.skill.percent - stats.plain.percent;
  return stats;
}

export function balanced(records) {
  const counts = Array(20).fill(0);
  for (const record of records) counts[record.slot]++;
  return counts[0] > 0 && counts.every(count => count === counts[0]);
}
