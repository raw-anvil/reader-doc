import {contribute,refresh} from './community.mjs';
import {plan, invitationSlots, arms, score, validate, summarize, timingStatus, balanced} from './metrics.mjs';

const $ = id => document.getElementById(id);
const names = {react:'React', spring:'Spring', kafka:'Kafka', fastapi:'FastAPI', axios:'Axios'};
const types = {explain:'Explanation', deep:'Deep dive'};
const labels = {plain:'Without skill', skill:'With reader-doc'};
const params = new URLSearchParams(location.search);
const random = n => Math.floor(Math.random() * n);
const hex = bytes => Array.from(bytes, b => b.toString(16).padStart(2,'0')).join('');
const seconds = ms => (ms/1000).toFixed(1) + ' s';
const signed = value => (value > 0 ? '+' : '') + Number(value.toFixed(1));
let pages, study, session, current, started, interval;

function el(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}
function show(id) {
  for (const section of document.querySelectorAll('main > section')) section.hidden = section.id !== id;
  $(id).querySelector('[tabindex="-1"]')?.focus({preventScroll:true});
  window.scrollTo(0,0);
}
function shuffled() {
  const order = [0,1,2];
  for (let i = 2; i > 0; i--) {
    const j = random(i+1);
    [order[i],order[j]] = [order[j],order[i]];
  }
  return order;
}
function progress() {
  const count = $('quiz').querySelectorAll(':checked').length;
  $('progress').textContent = count + ' / 4 answered';
  $('quiz').querySelector('button').disabled = count !== 4;
}
function interrupt() {
  if (!current) return;
  current.interrupted = true;
  $('warning').textContent = 'Tab left during this round. Your answers count, but this session’s timing will be excluded from team statistics.';
}
document.addEventListener('visibilitychange', () => { if (document.hidden) interrupt(); });
window.addEventListener('pagehide', interrupt);
$('quiz').onchange = progress;

function prepare(button) {
  button.disabled = true;
  const number = session.rounds.length;
  const next = plan(session.slot)[number];
  const frame = document.createElement('iframe');
  frame.title = names[next.project] + ' reading material';
  frame.setAttribute('sandbox','');
  frame.referrerPolicy = 'no-referrer';
  frame.onload = () => {
    frame.onload = null;
    const questions = $('questions');
    questions.replaceChildren();
    study.items[next.project].forEach(([question,...options], i) => {
      const field = el('fieldset','');
      field.append(el('legend', (i+1) + '. ' + question));
      for (const index of shuffled()) {
        const radio = document.createElement('input');
        radio.type = 'radio';
        radio.name = 'q' + i;
        radio.value = index;
        radio.required = true;
        const label = el('label','');
        label.append(radio, document.createTextNode(options[index]));
        field.append(label);
      }
      questions.append(field);
    });
    $('round').textContent = 'Round ' + (number+1) + ' of 2 · ' + names[next.project];
    $('timer').textContent = '0:00';
    $('warning').textContent = '';
    progress();
    show('play');
    questions.scrollTop = 0;
    current = {...next, interrupted:false};
    started = performance.now();
    if (document.hidden) interrupt();
    interval = setInterval(() => {
      const t = Math.floor((performance.now()-started)/1000);
      $('timer').textContent = Math.floor(t/60) + ':' + String(t%60).padStart(2,'0');
    }, 250);
  };
  frame.srcdoc = pages[next.project+'-'+session.kind][next.arm].html;
  $('paper').replaceChildren(frame);
}

$('start').onclick = () => {
  const slot = params.has('slot') ? Number(params.get('slot')) : random(20);
  session = {id:hex(crypto.getRandomValues(new Uint8Array(16))), version:study.version,
             kind:$('kind').value, slot, rounds:[]};
  prepare($('start'));
};
$('second').onclick = () => prepare($('second'));
$('quiz').onsubmit = event => {
  event.preventDefault();
  if (!current || !$('quiz').checkValidity()) return;
  const ms = Math.max(1, Math.round(performance.now()-started));
  clearInterval(interval);
  const data = new FormData($('quiz'));
  const answers = Array.from({length:4}, (_,i) => Number(data.get('q'+i)));
  session.rounds.push({...current, answers, ms});
  current = null;
  $('paper').replaceChildren();
  if (session.rounds.length === 1) show('break');
  else finish();
};

function comparison(records, personal) {
  const stats = summarize(records, personal);
  const box = el('div','','report');
  const kind = types[records[0].kind];
  box.append(el('h2', personal ? kind + ' · 2 rounds' : kind + ' · ' + stats.count + ' sessions'));
  const cards = el('div','','metrics');
  for (const arm of arms) {
    const r = stats[arm];
    const round = personal && records[0].rounds.find(item => item.arm === arm);
    const card = el('div',labels[arm],'metric');
    if (personal) card.append(el('small', names[round.project]));
    card.append(el('b',Number(r.percent.toFixed(1))+'%'), el('small',r.correct+' / '+ (records.length*4) +' correct'));
    const bar = el('div','','meter');
    const fill = el('i','');
    fill.style.width = r.percent+'%';
    bar.append(fill);
    card.append(bar, el('b',personal ? seconds(round.ms) : r.ms === null ? '—' : seconds(r.ms)),
                el('small',personal ? (round.interrupted ? 'Elapsed · interrupted' : 'Elapsed') : 'Median elapsed'));
    cards.append(card);
  }
  box.append(cards);
  const difference = stats.delta === null ? 'Time comparison unavailable' :
    (personal ? 'Elapsed difference ' : 'Median paired difference ') + signed(stats.delta/1000) + ' s';
  box.append(el('strong', 'With minus without · ' + signed(stats.points) + ' percentage points · ' + difference));
  if (personal) {
    const message = {
      eligible:'Both rounds qualify for timing comparisons.',
      interrupted:'An interruption excludes both times from comparisons.',
      duration:'Your elapsed difference is for personal reference only. One or both rounds fell outside the 5-second to 1-hour range.'
    };
    box.append(el('p',message[timingStatus(records[0])]+' Both scores count. Lower times are faster.', 'note'));
  }
  if (!personal) {
    const timed = records.filter(s => timingStatus(s) === 'eligible');
    const interrupted = records.filter(s => timingStatus(s) === 'interrupted').length;
    const outside = records.length - timed.length - interrupted;
    box.append(el('p',stats.timed + ' of ' + stats.count + ' sessions included in timing. ' +
      interrupted + ' interrupted · ' + outside + ' outside the duration range. ' +
      'Each round must take 5 seconds to 1 hour. All scores count.', 'note'));
    if (outside) {
      const all = summarize(records, true);
      const details = el('details','');
      details.append(el('summary','Include all uninterrupted durations for comparison'));
      details.append(el('p',all.timed+' sessions · Median without skill '+seconds(all.plain.ms)+
        ' · Median with skill '+seconds(all.skill.ms)+' · Median paired difference '+
        signed(all.delta/1000)+' s', 'note'));
      box.append(details);
    }
    const coverage = rows => {
      const first = rows.filter(row => row.rounds[0].arm === 'plain').length;
      const blocks = balanced(rows) ? 'complete blocks' : 'partial or uneven blocks';
      return first+' without skill first, '+(rows.length-first)+' with skill first ('+blocks+')';
    };
    box.append(el('p', 'Accuracy sample · ' + coverage(records) +
      (timed.length ? '. Timing sample · ' + coverage(timed) : '') +
      '. Topic difficulty and reading order can affect these comparisons.', 'note'));
  }
  return box;
}

function finish() {
  validate(session,study.version);
  $('comparison').replaceChildren(comparison([session],true));
  for (const round of session.rounds) {
    const details = el('details','');
    details.append(el('summary',names[round.project] + ' · ' + labels[round.arm] + ' · '+score(round)+'/4'));
    const list = el('ol','');
    study.items[round.project].forEach(([q,...options],i) => {
      const item = el('li',q);
      const chosen = round.answers[i];
      item.append(el('span',chosen === 0 ? 'Correct · '+options[0] : 'Your answer: '+options[chosen]+' · Correct answer: '+options[0]));
      list.append(item);
    });
    details.append(list);
    $('review').append(details);
  }
  show('results');
  offerContribution();
}
$('download').onclick = () => {
  const a = document.createElement('a');
  a.download = 'reader-'+session.id+'.json';
  a.href = URL.createObjectURL(new Blob([JSON.stringify(session,null,2)],{type:'application/json'}));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href),1000);
};

$('files').onchange = async event => {
  const input = event.target;
  const records = new Map();
  let invalid = 0, duplicates = 0;
  input.disabled = true;
  for (const file of Array.from(input.files)) {
    try {
      if (file.size > 16384) throw Error('File too large');
      const record = validate(JSON.parse(await file.text()),study.version);
      if (records.has(record.id)) duplicates++;
      else records.set(record.id,record);
    } catch { invalid++; }
  }
  const group = $('group');
  group.replaceChildren(el('p',records.size+' loaded · '+duplicates+' duplicate · '+invalid+' invalid or incompatible'));
  for (const kind of Object.keys(types)) {
    const rows = [...records.values()].filter(s => s.kind === kind);
    if (rows.length) group.append(comparison(rows,false));
  }
  input.value = '';
  input.disabled = false;
  group.scrollIntoView({block:'start'});
};
const dialog = document.querySelector('dialog');
const invitations = invitationSlots(random(20));
const links = dialog.querySelector('textarea');
$('links').onclick = () => {
  links.value = invitations.map(slot => {
    const url = new URL('study.html',location.href);
    url.searchParams.set('kind',$('kind').value);
    url.searchParams.set('slot',slot);
    return url.href;
  }).join('\n');
  $('copy').textContent='Copy links';
  dialog.showModal();
};
$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText(links.value); $('copy').textContent='Copied'; }
  catch { links.select(); $('copy').textContent='Selected'; }
};

async function init() {
  $('files').disabled = true;
  $('links').disabled = true;
  const [a,b,c] = await Promise.all(['examples.json','study-data.json','disclosure.json'].map(url => fetch(url,{cache:'no-cache'})));
  const bytes = await a.arrayBuffer();
  study = await b.json();
  if (hex(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))) !== study.pages) throw Error('Version mismatch');
  const updated = await c.arrayBuffer();
  if (hex(new Uint8Array(await crypto.subtle.digest('SHA-256',updated))) !== study.progressive) throw Error('Version mismatch');
  pages = JSON.parse(new TextDecoder().decode(bytes));
  const revisions = JSON.parse(new TextDecoder().decode(updated));
  for (const key of Object.keys(pages)) pages[key].skill = revisions[key].after;
  if (params.has('slot')) {
    if (!/^(?:[0-9]|1[0-9])$/.test(params.get('slot')) || !Object.hasOwn(types,params.get('kind'))) {
      $('ready').textContent = 'Invalid invitation. Ask for a new link or open the test without an invitation.';
      return;
    }
    $('kind').value = params.get('kind');
    $('kind').disabled = true;
  }
  $('ready').textContent = 'Timing starts when the document appears. Keep this tab visible.';
  $('start').disabled = $('files').disabled = $('links').disabled = false;
}
init().catch(() => { $('ready').textContent = 'Documents unavailable. Reload the page over HTTPS or localhost.'; });


function offerContribution() {
  refresh($('community'));
  if (location.origin !== 'https://raw-anvil.github.io') return;
  const [plain,skill] = arms.map(arm => session.rounds.find(r => r.arm === arm));
  const timed = timingStatus(session) === 'eligible';
  const payload = {
    version:session.version, id:hex(crypto.getRandomValues(new Uint8Array(16))),
    kind:session.kind, plain:score(plain), skill:score(skill),
    before:timed ? Math.round(plain.ms/1000) : null,
    after:timed ? Math.round(skill.ms/1000) : null
  };
  $('eligibility').textContent = timed ? 'Both times qualify for sharing.' :
    'Only scores qualify. Timing requires two uninterrupted rounds of 5 seconds to 1 hour each.';
  $('share').hidden = false;
  $('agree').onchange = () => { $('send').disabled = !$('agree').checked; };
  $('send').onclick = async () => {
    if (!$('agree').checked || $('send').disabled) return;
    $('send').disabled = $('agree').disabled = true;
    $('sent').textContent = 'Sending…';
    try {
      await contribute({...payload,consent:true});
      $('sent').textContent = 'Shared. Thank you for contributing.';
      refresh($('community'));
    } catch {
      $('sent').textContent = 'Could not confirm receipt. You can safely retry this submission.';
      $('agree').disabled = $('send').disabled = false;
    }
  };
}
