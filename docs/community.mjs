const version = 'ff75d216fe143c3e';
const endpoint = 'https://reader-doc-results.publicthyme64.chatgpt.site/?version='+version;
const options = {credentials:'omit', referrerPolicy:'no-referrer', cache:'no-store'};
const kinds = {explain:'Explanation',deep:'Deep dive'};

export async function contribute(data) {
  if (location.origin !== 'https://raw-anvil.github.io' || data.version !== version) throw Error();
  const response = await fetch(endpoint, {...options,method:'POST',signal:AbortSignal.timeout(12000),
    headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  if (!response.ok || (await response.json()).accepted !== true) throw Error();
}

function node(tag,text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}

function card(kind, row) {
  const box = node('div','');
  box.append(node('h3',kinds[kind] + ' · ' + (row?.submitted ?? 0) + ' submitted'));
  if (!row?.scored) {
    box.append(node('p','Waiting for the first 5 sessions.'));
    return box;
  }
  const table = node('table','');
  const head = table.insertRow();
  for (const text of ['Metric','Without skill','With reader-doc','Change']) head.append(node('th',text));
  function metric(name,n,a,b,unit) {
    const line = table.insertRow();
    line.append(node('th',name+' (n='+n+')'));
    for (const value of [a,b]) line.insertCell().textContent = n ? value.toFixed(1)+unit : '—';
    line.insertCell().textContent = n ? ((b>a?'+':'')+(b-a).toFixed(1)+(unit==='%'?' pp':unit)) : '—';
  }
  metric('Accuracy',row.scored,row.plain,row.skill,'%');
  metric('Mean time',row.timed,row.before,row.after,' s');
  box.append(table);
  return box;
}

export async function refresh(panel) {
  const target = panel.querySelector('.totals');
  try {
    const response = await fetch(endpoint,{...options,signal:AbortSignal.timeout(10000)});
    const data = await response.json();
    if (!response.ok || data.version !== version) throw Error();
    target.replaceChildren(...Object.keys(kinds).map(k => card(k,data.results.find(r => r.kind === k))));
  } catch {
    target.replaceChildren(node('p','Community results unavailable. Please refresh later.'));
  }
}

for (const panel of document.querySelectorAll('#community')) {
  panel.querySelector('button').onclick = () => refresh(panel);
  if (!panel.closest('#results')) refresh(panel);
}
