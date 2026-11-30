import { ISO, MONTHS, BINS, bin, eligible, disrupted, lateRate, recordedRate } from './metrics.js';

export const $ = (id) => document.getElementById(id);
export const pct = (v) => (v === null || !Number.isFinite(v) ? '—' : (100 * v).toFixed(1) + '%');
export const fmt = (n) => n.toLocaleString('en-US');
export const dec = (n) => (n === null ? '—' : Number(n.toFixed(1)).toString());
export const pp = (v) => (v === null ? '—' : (v > 0 ? '+' : '') + (100 * v).toFixed(1) + ' pp');
export const signed = (n) => (n === null ? '—' : (n > 0 ? '+' : '') + dec(n));
export const dayLabel = (iso) =>
  new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    timeZone: 'UTC',
  });
const blue = '#176684',
  copper = '#a3441e',
  ink = '#20394a',
  gray = '#516471',
  grid = '#d9e2e6';
const ns = 'http://www.w3.org/2000/svg';
function draw(tag, attrs, parent, value) {
  const node = document.createElementNS(ns, tag);
  Object.entries(attrs).forEach(([key, val]) => node.setAttribute(key, val));
  if (value !== undefined) node.textContent = value;
  parent.append(node);
  return node;
}
function body(id, h, label) {
  const frame = $(id),
    w = Math.max(236, Math.floor(frame.getBoundingClientRect().width));
  frame.replaceChildren();
  const svg = draw(
    'svg',
    { viewBox: '0 0 ' + w + ' ' + h, role: 'img', 'aria-label': label },
    frame
  );
  draw('title', {}, svg, label);
  return { svg, w };
}
const line = (s, x1, y1, x2, y2, attrs = {}) =>
  draw('line', { x1, y1, x2, y2, stroke: grid, ...attrs }, s);
const txt = (s, x, y, str, attrs = {}) =>
  draw('text', { x, y, fill: gray, 'font-size': 11, ...attrs }, s, str);
const rect = (s, x, y, width, height, attrs = {}) =>
  draw('rect', { x, y, width, height, ...attrs }, s);
function empty(id, message) {
  const p = document.createElement('p');
  p.className = 'empty';
  p.textContent = message;
  $(id).replaceChildren(p);
}
export function hideTip() {
  $('tooltip').hidden = true;
}
function tip(e, msg) {
  const t = $('tooltip');
  t.textContent = msg;
  t.hidden = false;
  const box = t.getBoundingClientRect();
  t.style.left = Math.max(3, Math.min(innerWidth - box.width - 5, e.clientX + 12)) + 'px';
  t.style.top =
    (e.clientY + box.height + 15 < innerHeight ? e.clientY + 12 : e.clientY - box.height - 10) +
    'px';
}
function tooltip(node, msg) {
  draw('title', {}, node, msg);
  node.addEventListener('pointermove', (e) => tip(e, msg));
  node.addEventListener('pointerleave', hideTip);
}
function barscale(max, step = 0.1) {
  return Math.min(1, Math.max(step, Math.ceil((max - 1e-10) / step) * step));
}
export function rankChart(groups, group, go) {
  if (!groups.length) {
    empty('rank-chart', 'No groups in this cohort.');
    return;
  }
  const height = 56 + groups.length * 29,
    { svg, w } = body(
      'rank-chart',
      height,
      'Comparison of completed late and recorded disruption shares by ' + group
    );
  const top = 24,
    bottom = top + groups.length * 29 - 4,
    left = 36,
    right = w - 116;
  const max = barscale(
    Math.max(...groups.map((g) => Math.max(lateRate(g) || 0, recordedRate(g) || 0))),
    0.1
  );
  const X = (v) => left + ((right - left) * v) / max,
    tx = w - 70,
    tx2 = w - 2;
  for (let i = 0; i <= 4; i++) {
    const v = (max * i) / 4;
    line(svg, X(v), top - 2, X(v), bottom);
    txt(svg, X(v), bottom + 16, dec(v * 100) + '%', { 'text-anchor': 'middle' });
  }
  txt(svg, tx, 14, 'Late', { 'text-anchor': 'end' });
  txt(svg, tx2, 14, 'Disrupted', { 'text-anchor': 'end' });
  groups.forEach((g, i) => {
    const y = top + i * 29 + 12,
      a = lateRate(g),
      b = recordedRate(g),
      x = X(b);
    txt(svg, 0, y + 4, g.code, { fill: ink, 'font-weight': 700 });
    if (a !== null) {
      line(svg, X(a), y, x, y, { stroke: '#899eaa', 'stroke-width': 2 });
    }
    draw('path', { d: 'M ' + x + ' ' + (y - 5) + ' l 5 5 -5 5 -5 -5 Z', fill: copper }, svg);
    if (a !== null) {
      draw(
        'circle',
        { cx: X(a), cy: y, r: 5.5, fill: 'none', stroke: blue, 'stroke-width': 2 },
        svg
      );
    }
    txt(svg, tx, y + 4, pct(a), { 'text-anchor': 'end', fill: blue });
    txt(svg, tx2, y + 4, pct(b), { 'text-anchor': 'end', fill: copper });
    const hit = rect(svg, 0, y - 13, w, 26, { fill: 'transparent', class: 'svg-hit' });
    tooltip(
      hit,
      g.code +
        ' · ' +
        fmt(g.n) +
        ' scheduled · ' +
        pct(a) +
        ' completed late · ' +
        pct(b) +
        ' disrupted. Select to filter.'
    );
    hit.addEventListener('click', () => go(g.code));
  });
}
export function timeChart(result, mode, events, selectDates) {
  const height = 181,
    { svg, w } = body(
      'time-chart',
      height,
      'Full-year timeline of ' +
        (mode === 'relative'
          ? 'disruption percentage-point differences from airport baselines'
          : 'daily recorded disruption percentages')
    );
  const left = 41,
    right = w - 10,
    top = 21,
    base = height - 24;
  const X = (i) => left + ((right - left) * i) / (ISO.length - 1),
    value = (d) => (mode === 'relative' ? d.delta : recordedRate(d));
  const values = result.daily.map(value).filter((v) => v !== null);
  const hi = barscale(Math.max(0.1, ...values.map(Math.abs)), 0.2),
    lo = mode === 'relative' ? -hi : 0;
  const Y = (v) => base - ((v - lo) / (hi - lo)) * (base - top);
  for (let i = 0; i <= 4; i++) {
    const v = lo + ((hi - lo) * i) / 4;
    line(svg, left, Y(v), right, Y(v), {
      stroke: v === 0 ? '#7e949f' : grid,
      'stroke-width': v === 0 ? 1.3 : 1,
    });
    txt(
      svg,
      left - 5,
      Y(v) + 3,
      mode === 'relative' ? (v > 0 ? '+' : '') + Math.round(v * 100) : Math.round(v * 100) + '%',
      { 'text-anchor': 'end' }
    );
  }
  let path = '',
    inRun = false;
  result.daily.forEach((d, i) => {
    const v = value(d);
    if (v === null) {
      inRun = false;
      return;
    }
    if (!inRun && (i === 365 || value(result.daily[i + 1]) === null))
      draw('circle', { cx: X(i), cy: Y(v), r: 2, fill: blue }, svg);
    path += (inRun ? ' L' : ' M') + X(i).toFixed(2) + ' ' + Y(v).toFixed(2);
    inRun = true;
  });
  draw(
    'path',
    { d: path, fill: 'none', stroke: blue, 'stroke-width': 1.7, 'stroke-linejoin': 'round' },
    svg
  );
  const step = w < 450 ? 2 : 1;
  MONTHS.forEach((m, i) => {
    if (i % step === 0) {
      const x = X(ISO.indexOf('2024-' + String(i + 1).padStart(2, '0') + '-01'));
      txt(svg, x, base + 16, m, { 'text-anchor': 'middle' });
    }
  });
  const halfDay = (right - left) / 730;
  if (result.start > 0)
    rect(svg, left, top, Math.max(0, X(result.start) - halfDay - left), base - top, {
      fill: '#e4e9eb',
      opacity: 0.72,
    });
  if (result.end < 365)
    rect(
      svg,
      Math.min(right, X(result.end) + halfDay),
      top,
      Math.max(0, right - X(result.end) - halfDay),
      base - top,
      { fill: '#e4e9eb', opacity: 0.72 }
    );
  if (result.start > 0 || result.end < 365) {
    line(svg, X(result.start), top, X(result.start), base, {
      stroke: ink,
      'stroke-dasharray': '3 2',
    });
    if (result.end !== result.start)
      line(svg, X(result.end), top, X(result.end), base, {
        stroke: ink,
        'stroke-dasharray': '3 2',
      });
  }
  const hoverLine = line(svg, left, top, left, base, {
    stroke: ink,
    visibility: 'hidden',
    'stroke-dasharray': '2 2',
  });
  const brush = rect(svg, left, top, 0, base - top, {
    fill: '#72abbe',
    opacity: 0.3,
    visibility: 'hidden',
  });
  const active = rect(svg, left, top, right - left, base - top, {
    fill: 'transparent',
    style: 'cursor:crosshair;touch-action:none',
  });
  const dayAt = (e) => {
    const r = svg.getBoundingClientRect(),
      local = ((e.clientX - r.left) * w) / r.width;
    return Math.max(0, Math.min(365, Math.round(((local - left) / (right - left)) * 365)));
  };
  let first = null;
  active.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    first = dayAt(e);
    active.setPointerCapture(e.pointerId);
    hideTip();
  });
  active.addEventListener('pointermove', (e) => {
    const i = dayAt(e),
      d = result.daily[i];
    if (first !== null) {
      brush.setAttribute('x', X(Math.min(first, i)));
      brush.setAttribute('width', Math.max(2, Math.abs(X(first) - X(i))));
      brush.setAttribute('visibility', 'visible');
      return;
    }
    hoverLine.setAttribute('x1', X(i));
    hoverLine.setAttribute('x2', X(i));
    hoverLine.setAttribute('visibility', 'visible');
    tip(
      e,
      dayLabel(ISO[i]) +
        ' · ' +
        fmt(d.n) +
        ' scheduled · ' +
        pct(recordedRate(d)) +
        ' disrupted · baseline ' +
        pct(d.expected) +
        ' · ' +
        pp(d.delta)
    );
  });
  active.addEventListener('pointerup', (e) => {
    if (first === null) return;
    const i = dayAt(e),
      a = first;
    first = null;
    if (active.hasPointerCapture(e.pointerId)) active.releasePointerCapture(e.pointerId);
    hideTip();
    selectDates(ISO[Math.min(i, a)], ISO[Math.max(i, a)]);
  });
  active.addEventListener('pointercancel', () => {
    first = null;
    brush.setAttribute('visibility', 'hidden');
    hideTip();
  });
  active.addEventListener('pointerleave', () => {
    hoverLine.setAttribute('visibility', 'hidden');
    hideTip();
  });
  for (const event of events) {
    const x = X(ISO.indexOf(event.start)),
      x2 = X(ISO.indexOf(event.end));
    const mark = rect(svg, x - 2, top - 10, Math.max(4, x2 - x + 4), 8, {
      rx: 1,
      fill: copper,
      class: 'svg-hit',
    });
    tooltip(mark, dayLabel(event.start) + ' · ' + event.title + '. Select event.');
    mark.addEventListener('click', () => {
      $('event').value = event.id;
      $('event').dispatchEvent(new Event('change'));
    });
  }
}
// Stable rate thresholds retain detail in the typical 0–40% range across selections.
const thresholds = [0, 0.1, 0.2, 0.3, 0.4, 0.6];
const shades = ['#eaf3f1', '#c9e2e1', '#9bc9cd', '#68a9b5', '#367f95', '#114b64'];
export function heatChart(cells, selectCell) {
  const h = 237,
    { svg, w } = body(
      'heat-chart',
      h,
      'Recorded disruption rate by calendar month and scheduled local departure hour'
    );
  const left = 34,
    right = w - 3,
    top = 23,
    cw = (right - left) / 24,
    rh = 14;
  const defs = draw('defs', {}, svg),
    pat = draw(
      'pattern',
      { id: 'no-service', width: 5, height: 5, patternUnits: 'userSpaceOnUse' },
      defs
    );
  rect(pat, 0, 0, 5, 5, { fill: '#f6f6f3' });
  line(pat, 0, 5, 5, 0, { stroke: '#b2b6b1', 'stroke-width': 0.8 });
  for (let i = 0; i < 24; i += w < 420 ? 4 : 3)
    txt(svg, left + cw * (i + 0.5), 14, String(i).padStart(2, '0'), { 'text-anchor': 'middle' });
  MONTHS.forEach((m, i) => txt(svg, left - 5, top + rh * i + 11, m, { 'text-anchor': 'end' }));
  cells.forEach((c, i) => {
    const p = recordedRate(c),
      hour = i % 24,
      month = Math.floor(i / 24);
    const cell = rect(svg, left + cw * hour, top + rh * month, cw - 0.9, rh - 0.8, {
      fill: p === null ? 'url(#no-service)' : shades[thresholds.findLastIndex((t) => p >= t)],
      class: c.n ? 'svg-hit' : '',
    });
    tooltip(
      cell,
      MONTHS[month] +
        ' · ' +
        String(hour).padStart(2, '0') +
        ':00–:59 · ' +
        pct(p) +
        ' disrupted (' +
        fmt(disrupted(c)) +
        '/' +
        fmt(c.n) +
        ')'
    );
    if (c.n)
      cell.addEventListener('click', () => {
        hideTip();
        selectCell(month, hour);
      });
  });
  const ly = top + 12 * rh + 9,
    bw = Math.min((w - left - 87) / 6, 45);
  shades.forEach((v, i) => {
    rect(svg, left + bw * i, ly, bw, 8, { fill: v });
    txt(svg, left + bw * i, ly + 21, i === 5 ? '60–100%' : thresholds[i] * 100 + '%', {
      'font-size': 10,
    });
  });
  const nx = left + 6 * bw + 17;
  rect(svg, nx, ly, 11, 9, { fill: 'url(#no-service)', stroke: grid });
  const far = nx + 15;
  txt(svg, far, ly + 8, w < 380 ? 'No data' : 'No flights', { 'font-size': 10 });
}
export function histChart(series) {
  if (series.every((s) => !s.hist.n)) {
    empty('hist-chart', 'No completed flights with valid arrival delay for these cohorts.');
    return;
  }
  const rowHeight = 76,
    h = 30 + rowHeight * series.length + 27;
  const { svg, w } = body(
    'hist-chart',
    h,
    'Percent of valid completions in shared signed-delay bins, with median and 90th percentile'
  );
  const left = 39,
    right = w - 7,
    bw = (right - left) / BINS.length,
    top = 16,
    barH = 51;
  const peak = Math.max(
    ...series.flatMap((s) => s.hist.bins.map((v) => (s.hist.n ? v / s.hist.n : 0)))
  );
  const ymax = barscale(peak, 0.1),
    X = (i) => left + i * bw;
  function markerX(q) {
    if (q < -60 || q >= 180) return X(bin(q) + 0.5);
    return X(1 + (q + 60) / 15);
  }
  series.forEach((s, j) => {
    const y = top + j * rowHeight,
      base = y + barH,
      color = s.key === 'B' ? copper : blue;
    txt(svg, left, y - 4, s.key, { fill: color, 'font-size': 11, 'font-weight': 750 });
    [0, ymax].forEach((v) => {
      const yy = base - (barH * v) / ymax;
      line(svg, left, yy, right, yy);
      txt(svg, left - 4, yy + 4, Math.round(v * 100) + '%', {
        'text-anchor': 'end',
        'font-size': 10,
      });
    });
    if (!s.hist.n) {
      txt(svg, left + 10, y + 30, 'No eligible completions');
      return;
    }
    s.hist.bins.forEach((n, i) => {
      const height = ((n / s.hist.n) * barH) / ymax;
      const b = rect(svg, X(i) + 0.6, base - height, Math.max(1, bw - 1.2), height, {
        fill: color,
        opacity: 0.84,
      });
      tooltip(
        b,
        s.name +
          ' · ' +
          BINS[i] +
          ' minutes · ' +
          pct(n / s.hist.n) +
          ' (' +
          fmt(n) +
          '/' +
          fmt(s.hist.n) +
          ')'
      );
    });
    const zero = X(5);
    line(svg, zero, y, zero, base, {
      stroke: '#465a66',
      'stroke-width': 1,
      'stroke-dasharray': '2 2',
    });
    for (const [value, dash] of [
      [s.hist.median, 'none'],
      [s.hist.p90, '5 3'],
    ]) {
      // White underlay keeps the marker visible on both bars and the plot background.
      const x = markerX(value);
      line(svg, x, y, x, base, { stroke: 'white', 'stroke-width': 4, 'stroke-dasharray': dash });
      line(svg, x, y, x, base, { stroke: '#182d3c', 'stroke-width': 2, 'stroke-dasharray': dash });
    }
  });
  const axis = top + (series.length - 1) * rowHeight + barH + 15;
  const labels =
    w < 370
      ? [
          [0.5, '<−60'],
          [5, '0'],
          [9, '60'],
          [13, '120'],
          [17.5, '180+'],
        ]
      : [
          [0.5, '<−60'],
          [3, '−30'],
          [5, '0'],
          [9, '60'],
          [13, '120'],
          [17.5, '180+'],
        ];
  labels.forEach(([i, l]) => txt(svg, X(i), axis, l, { 'text-anchor': 'middle', 'font-size': 10 }));
  txt(svg, (left + right) / 2, axis + 17, 'Signed arrival delay (minutes)', {
    'text-anchor': 'middle',
  });
}
export function accessibleTable(id, caption, headers, rows) {
  const table = document.createElement('table'),
    cap = table.createCaption();
  cap.textContent = caption;
  const h = table.createTHead().insertRow();
  for (const v of headers) {
    const th = document.createElement('th');
    th.scope = 'col';
    th.textContent = v;
    h.append(th);
  }
  const body = table.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    for (const v of row) {
      tr.insertCell().textContent = v;
    }
  }
  $(id).querySelector('div').replaceChildren(table);
}
