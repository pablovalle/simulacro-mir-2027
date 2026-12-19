'use strict';
const byId = id => document.getElementById(id);
const fmt = n => n.toLocaleString('es-ES', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const element = (tag, text, cls = '') => {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  return node;
};

function chart(data) {
  let expanded = false;
  function paint() {
    const {areas, totales, inicio} = data[byId('source').value];
    const i = Number(byId('period').value);
    const prev = i ? '2021–2023' : inicio + '–2020';
    byId('period').options[1].textContent = inicio + '–2020';
    const rows = Object.entries(areas).map(([name, count]) => {
      const now = count[2] * 100 / totales[2];
      const before = count[i] * 100 / totales[i];
      return { name, count, now, before, diff: now - before };
    });
    const sort = byId('order').value;
    rows.sort((a,b) => sort === 'rise' ? b.diff - a.diff : sort === 'fall' ? a.diff - b.diff : b.now - a.now);
    const max = Math.max(...rows.flatMap(r => [r.now, r.before]));
    byId('legend').replaceChildren(element('span', '2024–2026 · ' + totales[2] + ' preguntas', 'now'),
      element('span', prev + ' · ' + totales[i] + ' preguntas', 'before'));
    const bars = byId('bars');
    bars.replaceChildren();
    for (const r of rows.slice(0, expanded ? rows.length : 8)) {
      const row = element('div', '', 'row');
      const label = element('b', r.name);
      const series = element('div', '', 'series');
      for (const [v, n, year, cls] of [[r.now, r.count[2], '2024–2026', 'now'], [r.before, r.count[i], prev, 'before']]) {
        const bar = element('div', '', cls);
        bar.style.width = (100 * v / max) + '%';
        const value = element('span', fmt(v) + ' % · ' + n);
        value.prepend(element('span', year + ' ', 'sr'));
        series.append(bar, value);
      }
      const change = element('span', (r.diff > 0 ? '+' : '') + fmt(r.diff) + ' pp', 'diff');
      row.append(label, series, change);
      bars.append(row);
    }
    byId('more').textContent = expanded ? 'Ver menos' : 'Ver las ' + rows.length + ' áreas';
    byId('more').setAttribute('aria-expanded', String(expanded));
    byId('sourceNote').textContent = 'Cada barra muestra el porcentaje y el número de preguntas. ' +
      'La fuente seleccionada clasifica ' + totales.reduce((a,b) => a+b) + ' preguntas de ' + inicio + ' a 2026.';
  }
  for (const id of ['source','period','order']) byId(id).addEventListener('change', paint);
  byId('more').addEventListener('click', () => { expanded = !expanded; paint(); });
  paint();
}
fetch('./data/tendencias.json').then(r => r.json()).then(chart).catch(() => {
  document.querySelector('.chart').textContent = 'No se pudo cargar el gráfico. Puedes consultar los recuentos en los enlaces siguientes.';
});
