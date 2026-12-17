import { ISO, MONTHS, BINS, bin, disrupted, lateRate, recordedRate, heatCellInScope } from './metrics.js';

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
    Math.max(3, e.clientY + box.height + 15 < innerHeight ? e.clientY + 12 : e.clientY - box.height - 10) +
    'px';
}
function tooltip(node, msg) {
  node.dataset.tooltip = msg;
  node.addEventListener('pointermove', (e) => tip(e, msg));
  node.addEventListener('pointerleave', hideTip);
}
function barscale(max, step = 0.1) {
  return Math.min(1, Math.max(step, Math.ceil((max - 1e-10) / step) * step));
}
export function rankChart(groups, group, selection, go) {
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
    left = 41,
    right = w - (w < 370 ? 99 : 116);
  const max = barscale(
    Math.max(...groups.map((g) => Math.max(lateRate(g) || 0, recordedRate(g) || 0))),
    0.1
  );
  const X = (v) => left + ((right - left) * v) / max,
    tx = w - 70,
    tx2 = w - 2;
  const selected = new Set(selection ? selection.split(',') : []);
  const step = w < 370 ? Math.ceil(max * 100 / 2 / 5) * 5 : Math.max(5, Math.ceil(max * 100 / 4 / 5) * 5);
  for (let percent = 0; percent <= Math.round(max * 100); percent += step) {
    line(svg, X(percent / 100), top - 2, X(percent / 100), bottom);
    txt(svg, X(percent / 100), bottom + 16, percent + '%', { 'text-anchor': 'middle' });
  }
  txt(svg, tx, 14, 'Late', { 'text-anchor': 'end' });
  txt(svg, tx2, 14, 'Disrupted', { 'text-anchor': 'end' });
  groups.forEach((g, i) => {
    const y = top + i * 29 + 12,
      a = lateRate(g),
      b = recordedRate(g),
      x = X(b);
    const focused = selected.has(g.code);
    if (focused) {
      rect(svg, 0, y - 12, w, 25, { fill: '#e8f1f5', opacity: 0.72 });
      rect(svg, 0, y - 9, 3, 18, { fill: ink });
    }
    txt(svg, 7, y + 4, g.code, { fill: ink, 'font-weight': focused ? 800 : 650 });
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
        ' disrupted. ' + (focused ? 'Selected group.' : 'Select to focus this group.')
    );
    hit.addEventListener('click', () => go(g.code));
  });
}
export function timeChart(result, mode, events, peak, selectDates) {
  const height = $('timeline').classList.contains('chart-expanded') ? 304 : 196,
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
    top = 41,
    base = height - 23;
  const X = (i) => left + ((right - left) * i) / (ISO.length - 1),
    value = (d) => (mode === 'relative' ? d.delta : recordedRate(d));
  const values = result.daily.map(value).filter((v) => v !== null);
  const relative = mode === 'relative';
  const seriesColor = relative ? ink : copper;
  const keyStart = w < 345 ? 5 : left;
  line(svg, keyStart, 8, keyStart + 14, 8, { stroke: seriesColor, 'stroke-width': 2.2 });
  txt(svg, keyStart + 19, 12, relative ? 'Baseline difference' : 'Disruption rate');
  if (events.length) {
    const eventKey = keyStart + (relative ? 126 : 103);
    draw('circle', { cx: eventKey + 4, cy: 8, r: 3.8, fill: 'white', stroke: ink, 'stroke-width': 2 }, svg);
    txt(svg, eventKey + 14, 12, 'Event day');
  }
  const highest = Math.max(0, ...values);
  const lowest = relative ? Math.min(0, ...values) : 0;
  const span = (highest - lowest) * 100;
  const tickPct = [5, 10, 20, 25, 50].find((n) => span <= 5 * n);
  const hiPct = Math.max(relative ? 0 : tickPct, tickPct * Math.ceil((highest * 100 - 1e-9) / tickPct));
  const loPct = Math.min(hiPct - tickPct, tickPct * Math.floor((lowest * 100 + 1e-9) / tickPct));
  const Y = (v) => base - ((100 * v - loPct) / (hiPct - loPct)) * (base - top);
  for (let pc = loPct; pc <= hiPct; pc += tickPct) {
    const y = Y(pc / 100);
    line(svg, left, y, right, y, {
      stroke: pc === 0 ? '#6c818e' : grid,
      'stroke-width': pc === 0 ? 1.5 : 1,
    });
    const label = relative ? (pc > 0 ? '+' : '') + pc + ' pp' : pc + '%';
    txt(svg, left - 5, y + 3, label, { 'text-anchor': 'end' });
  }
  const halfDay = (right - left) / 730;
  for (const event of events.filter((event) => event.start !== event.end)) {
    const x1 = Math.max(left, X(ISO.indexOf(event.start)) - halfDay);
    const x2 = Math.min(right, X(ISO.indexOf(event.end)) + halfDay);
    rect(svg, x1, top, x2 - x1, base - top, {
      fill: '#c3b4d7', opacity: 0.55, 'pointer-events': 'none', 'data-window': event.id,
    });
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
      draw('circle', { cx: X(i), cy: Y(v), r: 2, fill: seriesColor }, svg);
    path += (inRun ? ' L' : ' M') + X(i).toFixed(2) + ' ' + Y(v).toFixed(2);
    inRun = true;
  });
  draw(
    'path',
    { d: path, fill: 'none', stroke: seriesColor, 'stroke-width': 1.7, 'stroke-linejoin': 'round' },
    svg
  );
  const step = w < 450 ? 2 : 1;
  MONTHS.forEach((m, i) => {
    if (i % step === 0) {
      const x = X(ISO.indexOf('2024-' + String(i + 1).padStart(2, '0') + '-01'));
      txt(svg, x, base + 16, m, { 'text-anchor': 'middle' });
    }
  });
  if (result.start > 0)
    rect(svg, left, top, Math.max(0, X(result.start) - halfDay - left), base - top, {
      fill: '#e4e9eb',
      opacity: 0.43,
    });
  if (result.end < 365)
    rect(
      svg,
      Math.min(right, X(result.end) + halfDay),
      top,
      Math.max(0, right - X(result.end) - halfDay),
      base - top,
      { fill: '#e4e9eb', opacity: 0.43 }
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
  if (peak !== null) {
    const peakX = X(peak), peakY = Y(value(result.daily[peak]));
    const anchor = peakX < (left + right) / 2 ? 'start' : 'end';
    const xLabel = peakX + (anchor === 'start' ? 6 : -6);
    const labelY = peakY < top + 15 ? peakY + 17 : peakY - 9;
    draw('circle', { cx: peakX, cy: peakY, r: 4.2, fill: seriesColor, stroke: 'white', 'stroke-width': 1.7 }, svg);
    txt(svg, xLabel, labelY, dayLabel(ISO[peak]), {
      'text-anchor': anchor, 'font-weight': 700, fill: ink,
      stroke: 'white', 'stroke-width': 3, 'paint-order':'stroke',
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
  const interactions = draw('g', {}, svg);
  const active = rect(interactions, left, top, right - left, base - top, {
    fill: 'transparent',
    style: 'cursor:crosshair;touch-action:none',
  });
  const dayAt = (e) => {
    const r = svg.getBoundingClientRect(),
      local = ((e.clientX - r.left) * w) / r.width;
    return Math.max(0, Math.min(365, Math.round(((local - left) / (right - left)) * 365)));
  };
  let first = null;
  let pressedEvent = null;
  let downX = 0, downY = 0;
  interactions.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    pressedEvent = e.target.closest('[data-event-id]')?.dataset.eventId;
    downX = e.clientX;
    downY = e.clientY;
    first = dayAt(e);
    active.setPointerCapture(e.pointerId);
    hideTip();
  });
  interactions.addEventListener('pointermove', (e) => {
    const i = dayAt(e),
      d = result.daily[i];
    if (first !== null) {
      brush.setAttribute('x', X(Math.min(first, i)));
      brush.setAttribute('width', Math.max(2, Math.abs(X(first) - X(i))));
      brush.setAttribute('visibility', 'visible');
      return;
    }
    const eventMark = e.target.closest('[data-event-id]');
    if (eventMark) {
      hoverLine.setAttribute('visibility', 'hidden');
      tip(e, eventMark.dataset.tooltip);
      return;
    }
    hoverLine.setAttribute('x1', X(i));
    hoverLine.setAttribute('x2', X(i));
    hoverLine.setAttribute('visibility', 'visible');
    tip(
      e,
      [
        dayLabel(ISO[i]) + ' · ' + fmt(d.n) + ' scheduled',
        'Observed disruption ' + pct(recordedRate(d)),
        'Full-year reference ' + pct(d.expected),
        'Difference ' + pp(d.delta),
      ].join('\n')
    );
  });
  interactions.addEventListener('pointerup', (e) => {
    if (first === null) return;
    const i = dayAt(e),
      a = first;
    first = null;
    if (active.hasPointerCapture(e.pointerId)) active.releasePointerCapture(e.pointerId);
    hideTip();
    if (pressedEvent && Math.hypot(e.clientX - downX, e.clientY - downY) < 4) {
      $('event').value = pressedEvent;
      $('event').dispatchEvent(new Event('change'));
      $('event').focus();
    } else {
      selectDates(ISO[Math.min(i, a)], ISO[Math.max(i, a)]);
    }
  });
  interactions.addEventListener('pointercancel', () => {
    first = null;
    brush.setAttribute('visibility', 'hidden');
    hideTip();
  });
  interactions.addEventListener('pointerleave', () => {
    hoverLine.setAttribute('visibility', 'hidden');
    hideTip();
  });
  for (const event of events) {
    const start = ISO.indexOf(event.start);
    const x = X(start);
    const date = dayLabel(event.start);
    const daily = value(result.daily[start]);
    const singleDay = event.start === event.end;
    if (singleDay && daily === null) continue;
    const mark = draw('g', { 'data-event-id': event.id, class: 'svg-hit' }, interactions);
    if (singleDay) {
      draw('circle', { cx: x, cy: Y(daily), r: 4.1, fill: 'white', stroke: ink, 'stroke-width': 2 }, mark);
      draw('circle', { cx: x, cy: Y(daily), r: 7, fill: 'transparent' }, mark);
      mark.dataset.tooltip = date + ' · ' + (relative ? pp(daily) : pct(daily)) + ' · ' + event.title + '. Select for evidence.';
    } else {
      const end = dayLabel(event.end);
      const label = date + '–' + end + ' window';
      const xMid = (x + X(ISO.indexOf(event.end))) / 2;
      line(mark, xMid, top - 10, xMid, top, { stroke: '#705983' });
      txt(mark, xMid, top - 13, label, { 'text-anchor': 'middle', fill: '#593e70', 'font-weight': 650 });
      rect(mark, xMid - 50, top - 24, 100, 16, { fill: 'transparent' });
      mark.dataset.tooltip = label + ' · ' + event.title + '. Select for evidence.';
    }
  }
}
// Stable rate thresholds retain detail in the typical 0–40% range across selections.
const thresholds = [0, 0.1, 0.2, 0.3, 0.4, 0.6];
const shades = ['#d9f4e3', '#a6dcbc', '#6ebeb0', '#409da1', '#267784', '#124d65'];
const heatLabels = ['0–<10%', '10–<20%', '20–<30%', '30–<40%', '40–<60%', '60–100%'];
export function heatChart(cells, filter, selectCell) {
  const rh = $('timing').classList.contains('chart-expanded') ? 24 : 14,
    h = 77 + 12 * rh,
    { svg, w } = body(
      'heat-chart',
      h,
      'Recorded disruption rate by calendar month and scheduled local departure hour'
    );
  const left = 34,
    right = w - 3,
    top = 23,
    cw = (right - left) / 24;
  const defs = draw('defs', {}, svg),
    pat = draw(
      'pattern',
      { id: 'no-service', width: 5, height: 5, patternUnits: 'userSpaceOnUse' },
      defs
    );
  rect(pat, 0, 0, 5, 5, { fill: '#f6f6f3' });
  line(pat, 0, 5, 5, 0, { stroke: '#828781', 'stroke-width': 0.8 });
  const excluded = draw(
    'pattern',
    { id: 'outside-selection', width: 5, height: 5, patternUnits: 'userSpaceOnUse' },
    defs
  );
  rect(excluded, 0, 0, 5, 5, { fill: '#f1f1f1' });
  draw('circle', { cx: 2.5, cy: 2.5, r: 0.65, fill: '#6c7780' }, excluded);
  for (let i = 0; i < 24; i += w < 420 ? 4 : 3)
    txt(svg, left + cw * (i + 0.5), 14, String(i).padStart(2, '0'), { 'text-anchor': 'middle' });
  MONTHS.forEach((m, i) => txt(svg, left - 5, top + rh * (i + 0.5) + 4, m, { 'text-anchor': 'end' }));
  cells.forEach((c, i) => {
    const p = recordedRate(c),
      hour = i % 24,
      month = Math.floor(i / 24);
    const inScope = heatCellInScope(month, hour, filter);
    const cell = rect(svg, left + cw * hour, top + rh * month, cw - 0.9, rh - 0.8, {
      fill: !inScope ? 'url(#outside-selection)' : p === null ? 'url(#no-service)' : shades[thresholds.findLastIndex((t) => p >= t)],
      class: c.n ? 'svg-hit' : '',
    });
    tooltip(
      cell,
      MONTHS[month] +
        ' · ' +
        String(hour).padStart(2, '0') +
        ':00–:59 · ' +
        (!inScope ? 'Outside the selected dates or hour.' : !c.n ? 'No scheduled flights.' :
        pct(p) +
        ' disrupted (' +
        fmt(disrupted(c)) +
        '/' +
        fmt(c.n) +
        ')')
    );
    if (c.n)
      cell.addEventListener('click', () => {
        hideTip();
        selectCell(month, hour);
      });
  });
  const ly = top + 12 * rh + 7;
  const bw = Math.min((w - left - 15) / 6, 53);
  shades.forEach((v, i) => {
    rect(svg, left + bw * i, ly, bw, 7, { fill: v });
    txt(svg, left + bw * (i + 0.5), ly + 19, heatLabels[i], {
      'font-size': bw < 44 ? 8 : 10,
      'text-anchor': 'middle',
    });
  });
  const keyY = ly + 26;
  rect(svg, left, keyY, 12, 9, { fill: 'url(#no-service)', stroke: grid });
  txt(svg, left + 17, keyY + 9, 'No flights', { 'font-size': 11 });
  if (filter.start > ISO[0] || filter.end < ISO.at(-1) || filter.hour !== '') {
    rect(svg, left + 90, keyY, 12, 9, { fill: 'url(#outside-selection)', stroke: grid });
    txt(svg, left + 107, keyY + 9, 'Outside selection', { 'font-size': 11 });
  }
}
export function histChart(series) {
  if (series.every((s) => !s.hist.n)) {
    empty('hist-chart', 'No completed flights with valid arrival delay for these cohorts.');
    return;
  }
  const rowHeight = 99,
    h = rowHeight * series.length + 33;
  const { svg, w } = body(
    'hist-chart',
    h,
    'Percent of valid completions in shared signed-delay bins, with median and 90th percentile'
  );
  const left = 39,
    right = w - 7,
    bw = (right - left) / BINS.length,
    top = 24,
    barH = 64;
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
      color = blue;
    const cohort = s.name.split(' · ')[0];
    const header = s.key === 'Now' ? (w < 375 ? 'Current' : 'Current selection') : s.key + ' · ' + cohort;
    txt(svg, left, y - 8, header, { fill: ink, 'font-size': 11, 'font-weight': 750 });
    if (s.hist.n) {
      txt(svg, right, y - 8, 'Median ' + signed(s.hist.median) + '  ·  P90 ' + signed(s.hist.p90) + ' min', {
        'text-anchor':'end', fill: ink, 'font-size': 11,
      });
    }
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
    // The first and last categories pool unbounded ranges. Separate them visually
    // from the contiguous 15-minute bins while keeping their percentages comparable.
    for (const boundary of [1, BINS.length - 1]) {
      line(svg, X(boundary), y, X(boundary), base, { stroke: grid, 'stroke-width': 1.2 });
    }
    s.hist.bins.forEach((n, i) => {
      const height = ((n / s.hist.n) * barH) / ymax;
      const pad = i === 0 || i === BINS.length - 1 ? Math.min(4, bw / 4) : 0.6;
      const b = rect(svg, X(i) + pad, base - height, Math.max(1, bw - 2 * pad), height, {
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
