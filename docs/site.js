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
function navigate() {
  let [project, kind] = location.hash.slice(1).split('/');
  if (!Object.hasOwn(titles,project)) project='react';
  if (kind !== 'deep') kind='explain';
  active = project + '-' + kind;
  expanded = null;
  const pair=data[active];
  for (const button of $('projects').children) {
    button.setAttribute('aria-pressed', button.dataset.key===project);
    button.onclick = () => location.hash = button.dataset.key + '/' + kind;
  }
  for (const button of $('kinds').children) {
    button.setAttribute('aria-pressed', button.dataset.kind===kind);
    button.onclick = () => location.hash = project + '/' + button.dataset.kind;
  }
  $('topic').textContent=titles[project][1];
  $('source').href=pair.source;
  $('source').textContent=pair.file + ' @ ' + pair.sha.slice(0,8) + ' ↗';
  $('panels').replaceChildren();
  $('panels').className='';
  for (const arm of ['plain','skill']) {
    const row=pair[arm];
    const card=document.createElement('article');
    card.innerHTML='<div class="bar"><div><strong></strong><div class="cost"></div></div><div class="actions"><a>HTML ↗</a><button>Expand</button></div></div><iframe sandbox="" loading="eager" referrerpolicy="no-referrer"></iframe>';
    const label=arm==='plain'?'Without skill':'With reader-doc';
    card.querySelector('strong').textContent=label;
    card.querySelector('.cost').textContent='$'+row.usd.toFixed(3)+' · '+row.tokens.toLocaleString('en-US')+' output tokens';
    card.querySelector('a').href=repo+'/blob/main/evals/source-lab/results/'+active+'-1-'+arm+'/doc.html';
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
fetch('examples.json').then(r=>r.json()).then(json=>{
  data=json;
  for(const [key,[name]] of Object.entries(titles)) {
    const b=document.createElement('button');
    b.dataset.key=key;
    b.textContent=name;
    $('projects').append(b);
  }
  navigate();
  window.addEventListener('hashchange', navigate);
}).catch(()=>{$('topic').textContent='Could not load the comparisons. Reload this page or view the repository.'});
