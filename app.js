'use strict';

const app = document.getElementById('app');
const dialog = document.createElement('dialog');
document.body.append(dialog);
const KEY = 'simulacro-mir-2027:v1';
const DURATION = 270 * 60 * 1000;
let bank, state, screen = 'home', filter = 'all', storageOK = true;
const escapeText = text => String(text).replace(/[&<>"']/g, c =>
  ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' })[c]);
const button = (action, label, cls = 'secondary', disabled = false, extra = '') =>
  `<button type="button" class="${cls}" data-action="${action}" ${disabled ? 'disabled' : ''} ${extra}>${label}</button>`;
const count = arr => arr.filter(Boolean).length;
const isAnswer = value => Number.isInteger(value) && value >= 0 && value <= 3;
const answered = i => isAnswer(state.answers[i]);
const correct = i => state.answers[i] === bank[i].correcta;
const practice = () => state.mode === 'practice';
const reviewed = i => state.finished || (practice() && state.checked[i]);
const number = n => n.toLocaleString('es-ES', { maximumFractionDigits: 2 });
const currentTime = () => Math.max(0, Math.ceil((state.deadline - Date.now()) / 1000));
function timeText() {
  const t = currentTime();
  return [Math.floor(t / 3600), Math.floor(t / 60) % 60, t % 60]
    .map(x => String(x).padStart(2, '0')).join(':');
}

// La misma permutación en cada sesión mantiene estables las referencias de examen.
function arrange(items) {
  let seed = 23012027;
  for (let i = 199; i > 0; i--) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const j = Math.floor((seed / 4294967296) * (i + 1));
    [items[i],items[j]] = [items[j],items[i]];
  }
  return items;
}

function restore() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s && ['practice','exam'].includes(s.mode) && Number.isInteger(s.i) && s.i >= 0 && s.i < 210 &&
        Number.isFinite(s.deadline) && typeof s.finished === 'boolean' &&
        [s.answers,s.checked,s.flags].every(a => Array.isArray(a) && a.length === 210) &&
        s.answers.every(a => a === null || isAnswer(a)) &&
        [...s.checked,...s.flags].every(v => typeof v === 'boolean')) return s;
  } catch (error) { storageOK = error instanceof SyntaxError; }
  return null;
}
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); storageOK = true; }
  catch { storageOK = false; }
}
function start(mode) {
  state = { mode, deadline: Date.now() + DURATION, i: 0, finished:false,
    answers: Array(210).fill(null), flags: Array(210).fill(false), checked: Array(210).fill(false) };
  filter = 'all';
  screen = 'question';
  save();
  render();
}
function home() {
  const saved = state ? `<div class="resume"><div><strong>${state.finished ? 'Último resultado' : 'Intento en curso'} · ${practice() ? 'Práctica' : 'Examen'}</strong>
    <p>${state.answers.filter(isAnswer).length} de 210 respondidas${!state.finished && !practice() ? ' · <time>'+timeText()+'</time> restantes' : ''}</p></div>
    ${button('resume', state.finished ? 'Ver resultados' : 'Continuar', 'primary')}</div>` : '';
  return `<section class="hero"><div><p class="kicker">Medicina · 23 de enero de 2027</p>
    <h1>Simulacro MIR 2027</h1>
    <p class="lead">Elige cómo entrenar. Al corregir cada caso encontrarás el razonamiento clínico y su fuente española.</p>
    <div class="facts"><span>200 preguntas</span><span>10 de reserva</span><span>4 opciones</span></div></div></section>
    ${saved}
    <div class="modes">
    <article class="card"><p class="kicker">4 h 30 min · Con reloj</p><h2>Modo examen</h2>
    <p>Responde a tu ritmo dentro del tiempo oficial. Podrás cambiar tus respuestas hasta entregar. El reloj sigue en marcha aunque cierres la página.</p>
    ${button('exam', 'Empezar examen', 'primary')}</article>
    <article class="card"><p class="kicker">Sin límite de tiempo</p><h2>Modo práctica</h2>
    <p>Comprueba cada respuesta cuando tú decidas. Lee la explicación y consulta la referencia antes de continuar con el siguiente caso.</p>
    ${button('practice', 'Empezar práctica')}</article></div>
    <p class="muted">+3 por acierto · −1 por fallo · 0 en blanco. Las reservas se corrigen aparte. El progreso se guarda en este navegador.</p>`;
}

function matches(i, choice = filter) {
  if (choice.startsWith('area')) {
    return i < 200 && bank[i].area === bank[Number(choice.slice(4))].area;
  }
  switch (choice) {
    case 'wrong': return state.finished && answered(i) && !correct(i);
    case 'blank': return !answered(i);
    case 'flag': return state.flags[i];
    case 'reserve': return i >= 200;
    default: return true;
  }
}
function indices(choice) {
  return bank.map((_,i) => i).filter(i => matches(i, choice));
}
function question() {
  const i = state.i, q = bank[i], locked = reviewed(i), done = state.finished;
  const list = indices(), pos = list.indexOf(i);
  const title = done ? (filter.startsWith('area') ? escapeText(q.area) : 'Revisión') : practice() ? 'Práctica' : 'Examen';
  const n = state.answers.filter(isAnswer).length;
  const opts = q.opciones.map((text,k) => {
    const selected = state.answers[i] === k;
    let cls = 'option', note = '';
    if (locked && k === q.correcta) { cls += ' correct'; note = ' ✓ Correcta'; }
    else if (locked && selected) { cls += ' wrong'; note = ' ✕ Tu respuesta'; }
    else if (selected) cls += ' selected';
    if (locked && k === q.correcta && selected) note += ' · Tu respuesta';
    return button('answer-'+k, `<span class="letter">${k+1}</span><span>${escapeText(text)}<strong>${note}</strong></span>`,cls,locked,`aria-pressed="${selected}"`);
  }).join('');
  const feedback = locked ? `<div class="feedback" aria-live="polite">
    <p class="kicker">${escapeText(q.area)} · ${escapeText(q.tema)}</p>
    <h3>${!answered(i) ? 'En blanco' : correct(i) ? 'Respuesta correcta' : 'Respuesta incorrecta'}</h3>
    <p>${escapeText(q.explicacion)}</p>
    <a target="_blank" rel="noopener noreferrer" href="${escapeText(q.url)}">${escapeText(q.fuente)} ↗</a>
    <p class="muted">Referencia del caso · ${q.id}</p></div>` : '';
  return `<div class="toolbar">
    ${button(done ? 'results' : 'home',done ? '← Resultados' : '← Inicio','quiet')}
    <span>${title} · ${done ? (pos+1)+' de '+list.length : n+' / 210 respondidas'}</span>
    ${!done && !practice() ? '<time aria-label="Tiempo restante">'+timeText()+'</time>' : ''}
    ${button('map','Mapa')}${done ? '' : button('finish','Finalizar','primary')}</div>
    <progress max="${done ? list.length : 210}" value="${done ? pos+1 : n}" aria-label="Progreso"></progress>
    <article class="card question">
    <div class="meta"><p class="kicker">Pregunta ${i+1} de 210${i>=200 ? ' · Reserva '+(i-199) : ''}</p>
    ${button('flag',state.flags[i] ? '★ Marcada' : '☆ Marcar',state.flags[i] ? 'active' : 'quiet',false,'aria-pressed="'+state.flags[i]+'"')}</div>
    <h2 tabindex="-1" class="enunciado">${escapeText(q.enunciado)}</h2>
    <div class="options" role="group" aria-label="Opciones de respuesta">${opts}</div>
    ${feedback}
    <div class="actions">
    ${button('prev','← Anterior','secondary',pos<=0)}
    ${!locked ? button('clear','Borrar selección','quiet',!answered(i)) : ''}
    ${!locked && practice() ? button('check','Corregir','primary',!answered(i)) : ''}
    ${pos < list.length-1 ? button('next','Siguiente →', !locked && practice() ? 'secondary':'primary') :
      done ? button('results','Volver al resultado','primary') : button('finish','Entregar','primary')}
    </div></article>`;
}
function score(start, end) {
  const ids = Array.from({length:end-start},(_,i) => start+i);
  const hits = ids.filter(correct).length;
  const blanks = ids.filter(i => !answered(i)).length;
  const errors = ids.length - hits - blanks;
  return { hits, blanks, errors, points: 3*hits-errors };
}
function byArea() {
  const groups = new Map();
  bank.slice(0,200).forEach(({area}, i) => {
    if (!groups.has(area)) groups.set(area,{area, first:i, hits:0, errors:0, blanks:0});
    const group = groups.get(area);
    group[!answered(i) ? 'blanks' : correct(i) ? 'hits' : 'errors']++;
  });
  const rows = [...groups.values()].sort((a,b) => b.errors - a.errors || a.area.localeCompare(b.area,'es'));
  return `<details class="areas"><summary>Resultados por especialidad</summary>
    <p class="muted">Solo preguntas ordinarias. Selecciona una especialidad para repasar sus casos.</p>
    <table><thead><tr><th scope="col">Especialidad</th><th scope="col">Aciertos</th><th scope="col">Fallos</th><th scope="col">Blancos</th></tr></thead>
    <tbody>${rows.map(r => `<tr><th scope="row">${button('review-area'+r.first, escapeText(r.area),'quiet')}</th>
      <td>${r.hits}</td><td>${r.errors}</td><td>${r.blanks}</td></tr>`).join('')}</tbody></table>
  </details>`;
}

function results() {
  const a = score(0,200), r = score(200,210);
  return `<section class="card"><p class="kicker">${practice() ? 'Práctica' : 'Examen'} · ${state.expired ? 'Tiempo agotado' : 'Finalizado'}</p>
    <h1>${number(a.points/3)} netas</h1>
    <div class="stats">${[[a.hits,'Aciertos'],[a.errors,'Fallos'],[a.blanks,'En blanco'],[a.points,'Puntos brutos']].map(([n,t])=>`<div><strong>${n}</strong><span>${t}</span></div>`).join('')}</div>
    <p>Preguntas 1–200 · Netas = aciertos − (fallos / 3). La puntuación bruta es 3 × aciertos − fallos.</p>
    <p><strong>Reservas 201–210</strong> · ${r.hits} aciertos, ${r.errors} fallos y ${r.blanks} en blanco. No se suman al resultado.</p>
    <h2>Repasar las 210 preguntas</h2><div class="actions">
    ${[['all','Todas'],['wrong','Fallos'],['blank','En blanco'],['flag','Marcadas'],['reserve','Reservas']].map(([key,title])=>{
      const total=indices(key).length;
      return button('review-'+key,title+' ('+total+')', key==='wrong' ? 'primary':'secondary', !total);
    }).join('')}</div>${byArea()}<p>${button('home','← Inicio y nuevo intento','quiet')}</p></section>`;
}
function render(reset = true) {
  const prev = document.activeElement?.dataset.action;
  app.innerHTML = (storageOK ? '' : '<p class="warning" role="alert">No se puede guardar en este navegador. Mantén abierta la pestaña para conservar tus respuestas.</p>') +
    (screen === 'home' ? home() : screen === 'results' ? results() : question());
  if (reset) {
    window.scrollTo(0,0);
    const heading = app.querySelector('h1,.enunciado');
    heading.tabIndex = -1;
    heading.focus({preventScroll:true});
  } else if (prev) {
    app.querySelector('[data-action="'+prev+'"]:not(:disabled)')?.focus({preventScroll:true});
  }
}
function popup(title, contents, cls = '') {
  dialog.className = cls;
  dialog.setAttribute('aria-labelledby','dialog-title');
  dialog.innerHTML = `<h2 id="dialog-title">${title}</h2>${contents}`;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}
function confirmAction(title,text,action,label) {
  popup(title,`<p>${text}</p><div class="actions">${button('close','Cancelar')}${button(action,label,'danger')}</div>`);
}
function showMap(choice = 'all') {
  const tabs = [['all','Todas'],['blank','En blanco'],['flag','Marcadas'],['reserve','Reservas']];
  if (state.finished) tabs.push(['wrong','Fallos']);
  const list = indices(choice);
  const items = list.map(i => {
    const status = !answered(i) ? 'En blanco' : !reviewed(i) ? 'Respondida' : correct(i) ? 'Correcta' : 'Incorrecta';
    const cls = [!answered(i) ? '' : !reviewed(i) ? 'answered' : correct(i) ? 'correct' : 'wrong',
      state.flags[i] ? 'flagged':'', i === state.i ? 'current':''].join(' ');
    return button('go-'+i,(i+1)+(state.flags[i] ? '★':''),cls,false,
      `aria-label="Pregunta ${i+1}, ${status}${state.flags[i] ? ', marcada':''}"`);
  });
  popup('Mapa de preguntas',`<div class="actions">${button('close','Cerrar','quiet')}
    ${tabs.map(([k,t]) => button('map-'+k,t+' ('+indices(k).length+')',choice===k ? 'active':'secondary')).join('')}</div>
    <p class="muted">★ Marcada · 201–210 de reserva</p>
    ${items.length ? '<div class="grid">'+items.join('')+'</div>' : '<p>No hay preguntas en este grupo.</p>'}`,'map');
}
function finish(expired) {
  if (dialog.open) dialog.close();
  state.finished = true;
  state.expired = expired;
  screen = 'results';
  save();
  render();
}
function tick() {
  if (!state || state.finished || practice()) return false;
  if (currentTime() === 0) { finish(true); return true; }
  const clock = app.querySelector('time');
  if (clock) {
    clock.textContent = timeText();
    clock.classList.toggle('warning',currentTime() <= 300);
  }
  return false;
}
function act(action) {
  if (tick()) return;
  const [cmd,arg] = action.split('-');
  if (cmd === 'close') return dialog.close();
  if (cmd === 'map') return showMap(arg);
  if (dialog.open) dialog.close();
  if (cmd === 'exam' || cmd === 'practice') {
    if (!state) return start(cmd);
    return confirmAction('¿Empezar un nuevo intento?', 'Se sustituirán las respuestas y el progreso del intento anterior.', 'start-'+cmd, 'Empezar de nuevo');
  }
  if (cmd === 'start') return start(arg);
  if (cmd === 'reload') return location.reload();
  if (cmd === 'home') { screen = 'home'; return render(); }
  if (!state) return;
  const i = state.i;
  switch (cmd) {
    case 'resume': screen = state.finished ? 'results':'question'; filter = 'all'; break;
    case 'results': screen = 'results'; break;
    case 'review':
      filter = arg;
      state.i = indices()[0];
      screen = 'question';
      break;
    case 'go':
      if (!matches(Number(arg))) filter = 'all';
      state.i = Number(arg);
      break;
    case 'next':
    case 'prev': {
      const list = indices();
      const next = list[list.indexOf(i) + (cmd === 'next' ? 1 : -1)];
      if (next === undefined) return;
      state.i = next;
      break;
    }
    case 'clear':
    case 'answer':
      if (reviewed(i)) return;
      state.answers[i] = cmd === 'clear' ? null : Number(arg);
      break;
    case 'flag':
      state.flags[i] = !state.flags[i];
      if (!matches(i)) filter = 'all';
      break;
    case 'check':
      if (!practice() || !answered(i) || reviewed(i)) return;
      state.checked[i] = true;
      break;
    case 'finish':
      return confirmAction(practice() ? '¿Finalizar la práctica?' : '¿Entregar el simulacro?',
        `Quedan en blanco ${score(0,200).blanks} preguntas ordinarias y ${score(200,210).blanks} de reserva. Hay ${count(state.flags)} marcadas. Al terminar ya no podrás cambiar las respuestas.`,
        'submit',practice() ? 'Finalizar y corregir' : 'Entregar y corregir');
    case 'submit': return finish(false);
    default: return;
  }
  save();
  render(!['answer','flag','clear','check'].includes(cmd));
  if (cmd === 'check') {
    const box = app.querySelector('.feedback');
    box.tabIndex = -1;
    box.focus({preventScroll:true});
    box.scrollIntoView({block:'nearest'});
  }
}

document.addEventListener('click', event => {
  const btn = event.target.closest('button[data-action]');
  if (btn && !btn.disabled) act(btn.dataset.action);
});
document.addEventListener('keydown', event => {
  if (dialog.open || screen !== 'question' || event.altKey || event.ctrlKey || event.metaKey || event.repeat) return;
  if (/^[1-4]$/.test(event.key)) act('answer-'+(Number(event.key)-1));
  if (event.key === 'ArrowLeft') act('prev');
  if (event.key === 'ArrowRight') act('next');
});
document.addEventListener('visibilitychange',tick);
window.addEventListener('pageshow',tick);
window.addEventListener('storage', e => {
  if (e.key !== KEY || !bank) return;
  if (dialog.open) dialog.close();
  state = restore();
  screen = 'home';
  render();
});

async function init() {
  let received = false;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30000);
  try {
    const res = await fetch('./data/banco.json', {signal: controller.signal});
    if (res.status === 404) {
      app.innerHTML = `<section class="hero"><div><p class="kicker">Medicina · 23 de enero de 2027</p>
        <h1>Simulacro MIR 2027</h1>
        <p class="lead">El banco de preguntas aún no está disponible. Puedes consultar el análisis de los exámenes de 2000 a 2026 y las novedades clínicas en España.</p></div></section>
        <section class="card"><h2>Qué repasar para el MIR</h2><p>Compara especialidades por periodo y consulta los temas de los cinco últimos cuadernos oficiales.</p>
        <div class="actions"><a href="./estudio.html">Abrir la guía de estudio →</a>${button('reload','Reintentar')}</div></section>`;
      return;
    }
    if (!res.ok) throw Error('HTTP '+res.status);
    const body = await res.text();
    received = true;
    const items = JSON.parse(body);
    if (!Array.isArray(items) || items.length !== 210 || !items.every((q,i) =>
        q.id === i+1 && Array.isArray(q.opciones) && q.opciones.length === 4 &&
        isAnswer(q.correcta) && [q.area,q.tema,q.enunciado,q.explicacion,q.fuente,q.url,...q.opciones]
          .every(s => typeof s === 'string' && s.trim()) && new URL(q.url).protocol === 'https:'))
      throw Error('Banco incompleto');
    bank = arrange(items);
    state = restore();
    if (!tick()) render();
    setInterval(tick,1000);
  } catch (error) {
    console.error(error);
    const message = received ? 'El banco de preguntas tiene datos incompletos o incompatibles. Si el problema continúa, comunícalo en el repositorio.' : 'Comprueba la conexión e inténtalo de nuevo.';
    app.innerHTML = `<section class="card" role="alert"><h1>No se pudo abrir el simulacro</h1>
      <p>${message} El progreso guardado se conserva.</p>${button('reload','Reintentar','primary')}</section>`;
  } finally { clearTimeout(timeout); }
}
init();
