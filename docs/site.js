const $ = id => document.getElementById(id);
const repo = 'https://github.com/raw-anvil/reader-doc';
const titles = {
  react: ['React', 'What does a lazy component throw while loading?'],
  spring: ['Spring', 'Who runs the listener if the executor rejects it?'],
  kafka: ['Kafka', 'How does jitter change a capped retry delay?'],
  fastapi: ['FastAPI', 'Which fields survive JSON encoding?'],
  axios: ['Axios', 'Can a stale interceptor ID remove a new handler?']
};
let data, active, expanded;
Array.from($('mobile').children).forEach((button,i) => {
  button.onclick=()=>{
    for(const b of $('mobile').children) b.setAttribute('aria-pressed', b===button);
    $('panels').dataset.mobile=i;
  };
});
const dialog = document.querySelector('dialog');
function show(title, text) {
  dialog.querySelector('h2').textContent = title;
  dialog.querySelector('pre').textContent = text;
  $('copy').textContent = 'Copy';
  dialog.showModal();
}
$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(dialog.querySelector('pre').textContent);
    $('copy').textContent = 'Copied';
  } catch {
    getSelection().selectAllChildren(dialog.querySelector('pre'));
    $('copy').textContent = 'Selected';
  }
};
$('install').onclick = () => show('Install for Claude Code and Codex',
  'git clone https://github.com/raw-anvil/reader-doc.git\ncd reader-doc\nsh install.sh both');
$('prompt').onclick = () => show('Shared prompt', data[active].prompt);
function route(project, kind, mode) {
  return project + '/' + kind + (mode === 'plain' ? '/plain' : '');
}
function selectComparison(project, kind, mode) {
  const hash = '#' + route(project, kind, mode);
  if (location.hash === hash) return;
  history.pushState(null, '', hash);
  navigate();
}
function navigate() {
  if (active && ['#community','#benchmark'].includes(location.hash)) return;
  let [project, kind, baseline] = location.hash.slice(1).split('/');
  if (!Object.hasOwn(titles,project)) project='react';
  if (kind !== 'deep') kind='explain';
  const mode = baseline === 'plain' ? 'plain' : 'revision';
  const url = new URL(location.pathname,location.origin);
  url.hash = route(project,kind,mode);
  $('share-link').disabled = false;
  $('share-link').onclick = () => show('Share this comparison',url.href);
  active = project + '-' + kind;
  expanded = null;
  const pair=data[active];
  for (const button of document.querySelectorAll('[data-mode]')) {
    button.setAttribute('aria-pressed',button.dataset.mode===mode);
    button.onclick = () => selectComparison(project,kind,button.dataset.mode);
  }
  const previous = mode==='revision';
  const {closed,full} = pair.after;
  const count = previous ? pair.before.closed.words+' → '+closed.words : String(closed.words);
  $('reading').textContent = (previous ? 'Default reading length · ' : 'Progressive version · ') +
    count + ' words in the default view · ' + full.words + ' with all evidence open in the new version. ' +
    (closed.folds ? 'Open any disclosure triangle to inspect the evidence.' : 'All evidence is visible.');
  for (const button of $('projects').children) {
    button.setAttribute('aria-pressed', button.dataset.key===project);
    button.onclick = () => selectComparison(button.dataset.key,kind,mode);
  }
  for (const button of $('kinds').children) {
    button.setAttribute('aria-pressed', button.dataset.kind===kind);
    button.onclick = () => selectComparison(project,button.dataset.kind,mode);
  }
  $('topic').textContent=titles[project][1];
  $('source').href=pair.source;
  $('source').textContent=pair.file + ' @ ' + pair.sha.slice(0,8) + ' ↗';
  $('panels').replaceChildren();
  $('panels').className='';
  for (const arm of [previous?'before':'plain','after']) {
    const row=pair[arm];
    const card=document.createElement('article');
    card.innerHTML='<div class="bar"><div><strong></strong><div class="cost"></div></div><div class="actions"><a>HTML ↗</a><button>Expand</button></div></div><iframe sandbox="" loading="eager" referrerpolicy="no-referrer"></iframe>';
    const label={plain:'Without skill',before:'Previous skill',after:'Progressive reader-doc'}[arm];
    $('mobile').children[arm==='after'?1:0].textContent=arm==='after'?'Progressive':label;
    card.querySelector('strong').textContent=label;
    card.querySelector('.cost').textContent='$'+row.usd.toFixed(3)+' · '+row.tokens.toLocaleString('en-US')+' output tokens';
    card.querySelector('a').href=repo+'/blob/main/evals/'+(arm==='plain'?'source-lab':'disclosure')+'/results/'+active+'-1-'+arm+'/doc.html';
    const frame=card.querySelector('iframe');
    frame.title=titles[project][0]+' '+kind+' '+label;
    frame.srcdoc=row.html;
    card.querySelector('button').onclick=()=>{
      expanded=expanded===card?null:card;
      $('panels').className=expanded?'single':'';
      for(const panel of $('panels').children){
        panel.hidden=!!expanded && panel!==expanded;
        panel.querySelector('button').textContent=expanded?'Compare':'Expand';
      }
    };
    $('panels').append(card);
  }
}
function benchmark(updated) {
  for (const [mode,label] of [['closed','Default view'],['full','All evidence open']]) {
    const card = document.createElement('div');
    const title = document.createElement('h3');
    title.textContent = label;
    const table = document.createElement('table');
    const rows = Object.values(updated);
    const totals = arm => {
      const sum = field => rows.reduce((n,pair)=>n+pair[arm][mode][field],0);
      return [Math.round(sum('words')/rows.length).toLocaleString('en-US'),sum('correct')+'/'+(rows.length*10)];
    };
    const before = totals('before'), after = totals('after');
    for (const [i,values] of [['Metric','Previous','Progressive'],['Mean words',before[0],after[0]],['Quiz',before[1],after[1]]].entries()) {
      const tr = table.insertRow();
      values.forEach((value,j)=>{
        const cell = document.createElement(i && j ? 'td' : 'th');
        cell.textContent = value;
        tr.append(cell);
      });
    }
    card.append(title,table);
    $('benchmarks').append(card);
  }
}
Promise.all(['examples.json','disclosure.json'].map(url=>fetch(url).then(r=>r.json()))).then(([original,updated])=>{
  benchmark(updated);
  data=original;
  for(const key of Object.keys(data)) Object.assign(data[key],updated[key]);
  for(const [key,[name]] of Object.entries(titles)) {
    const b=document.createElement('button');
    b.dataset.key=key;
    b.textContent=name;
    $('projects').append(b);
  }
  navigate();
  window.addEventListener('hashchange', navigate);
}).catch(()=>{$('topic').textContent='Could not load the comparisons. Reload this page or view the repository.'});
