const origin = 'https://raw-anvil.github.io';
const legacy = 'bdcefd9326c786df';
const current = 'ff75d216fe143c3e';
const headers = {
  'Access-Control-Allow-Origin': origin,
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Cache-Control': 'no-store'
};
const reply = (body, status=200) => Response.json(body, {headers, status});
const invalid = () => reply({error:'Invalid contribution'},400);

function valid(data, version) {
  const score = n => Number.isInteger(n) && n >= 0 && n <= 4;
  const time = n => Number.isInteger(n) && n >= 5 && n <= 3600;
  return data && Object.keys(data).sort().join() === 'after,before,consent,id,kind,plain,skill,version' &&
    data.consent === true && data.version === version && ['explain','deep'].includes(data.kind) &&
    typeof data.id === 'string' && /^[a-f0-9]{32}$/.test(data.id) &&
    score(data.plain) && score(data.skill) &&
    ((data.before === null && data.after === null) || (time(data.before) && time(data.after)));
}

// Publish only full blocks. Timing has a separate denominator for interrupted pairs.
const summary = `WITH ranked AS (
 SELECT kind, plain, skill, before, after,
 row_number() OVER (PARTITION BY kind ORDER BY rowid) AS n,
 count(*) OVER (PARTITION BY kind) AS total,
 count(before) OVER (PARTITION BY kind ORDER BY rowid) AS t,
 count(before) OVER (PARTITION BY kind) AS timed
 FROM sessions WHERE version = ?
)
SELECT kind, max(total) AS submitted,
 count(CASE WHEN n <= total-total%5 THEN 1 END) AS scored,
 avg(CASE WHEN n <= total-total%5 THEN plain*25 END) AS plain,
 avg(CASE WHEN n <= total-total%5 THEN skill*25 END) AS skill,
 count(CASE WHEN t <= timed-timed%5 THEN before END) AS timed,
 avg(CASE WHEN t <= timed-timed%5 THEN before END) AS before,
 avg(CASE WHEN t <= timed-timed%5 THEN after END) AS after
 FROM ranked GROUP BY kind`;

export default {
  async fetch(request, {DB}) {
    const url = new URL(request.url);
    if (url.pathname !== '/') return reply({},404);
    const version = url.searchParams.get('version') ?? legacy;
    if (![current,legacy].includes(version)) return invalid();
    if (request.method === 'GET') {
      const {results} = await DB.prepare(summary).bind(version).all();
      return reply({version, results});
    }
    if (request.headers.get('Origin') !== origin) return reply({},403);
    if (request.method === 'OPTIONS') return new Response(null,{status:204,headers});
    if (request.method !== 'POST') return reply({},405);
    const length = Number(request.headers.get('Content-Length'));
    if (!length || length > 512 || request.headers.get('Content-Type') !== 'application/json') return invalid();
    const data = await request.json().catch(() => null);
    if (!valid(data, version)) return invalid();
    const {id,kind,plain,skill,before,after} = data;
    await DB.prepare(`INSERT INTO sessions (id,version,kind,plain,skill,before,after)
      VALUES (?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING`)
      .bind(id,version,kind,plain,skill,before,after).run();
    return reply({accepted:true});
  }
};
