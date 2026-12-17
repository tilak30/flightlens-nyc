import {
  ISO,
  MONTHS,
  BINS,
  parseFlights,
  analyze,
  eligible,
  disrupted,
  recordedRate,
  lateRate,
  peakIndex,
  heatCellInScope,
} from './metrics.js';
import {
  $,
  pct,
  pp,
  dec,
  fmt,
  dayLabel,
  signed,
  hideTip,
  rankChart,
  timeChart,
  heatChart,
  histChart,
  accessibleTable,
} from './charts.js';

let records,
  events = [],
  januaryComparison,
  result,
  ordered = [],
  displayed = [],
  selectedEvent = '';
const pins = { A: null, B: null };
const fields = ['airport', 'carrier', 'dest', 'hour', 'start', 'end'];
const details = ['rank-table', 'time-table', 'heat-table', 'hist-table'];
const airportNames = { EWR: 'Newark Liberty', JFK: 'John F. Kennedy', LGA: 'LaGuardia' };
function option(value, label) {
  const o = new Option(label, value);
  return o;
}
function clear(el) {
  el.replaceChildren();
}
function el(tag, value, cls) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  if (cls) node.className = cls;
  return node;
}
function setSelect(id, first, items) {
  const s = $(id);
  s.replaceChildren(option('', first));
  for (const [value, text] of items) s.add(option(value, text));
}
function filter() {
  return {
    origin: $('airport').value,
    carrier: $('carrier').value,
    dest: $('dest').value,
    hour: $('hour').value,
    start: $('start').value,
    end: $('end').value,
  };
}
function interval(a, b) {
  return a === b ? dayLabel(a) : dayLabel(a) + ' – ' + dayLabel(b);
}
function name(f) {
  const items = [f.origin ? f.origin.replaceAll(',', ' + ') : 'All airports'];
  if (f.carrier) items.push(f.carrier);
  if (f.dest) items.push('to ' + f.dest);
  if (f.hour !== '') items.push(String(f.hour).padStart(2, '0') + ':00–:59');
  items.push(interval(f.start, f.end));
  return items.join(' · ');
}
function setDates(a, b) {
  $('start').value = a;
  $('end').value = b;
  selectedEvent = '';
  $('event').value = '';
  refresh();
}
function applicable(e, f) {
  return (
    (!f.origin || f.origin.split(',').some((a) => e.airports.includes(a))) &&
    (!f.carrier || !e.carriers.length || e.carriers.includes(f.carrier))
  );
}
function sortGroup(groups) {
  const by = $('sort').value,
    metric = by === 'late' ? lateRate : recordedRate;
  return [...groups].sort((a, b) => {
    if (by === 'volume') return b.n - a.n || a.code.localeCompare(b.code);
    return (metric(a) ?? Infinity) - (metric(b) ?? Infinity) || a.code.localeCompare(b.code);
  });
}
function snapshots() {
  const live = { hist: result.hist, name: name(filter()), key: 'Now' };
  if (pins.A && pins.B) return [pins.A, pins.B];
  if (pins.A) return [pins.A, live];
  if (pins.B) return [live, pins.B];
  return [live];
}
function renderCohorts() {
  const box = $('cohorts');
  clear(box);
  for (const s of displayed) {
    const p = el('p', undefined, 'pin-info'),
      b = el('b', s.key + ' · ' + s.name + ' ');
    p.append(
      b,
      el('strong', fmt(s.hist.n) + ' eligible completions', 'cohort-count'),
      document.createTextNode(
        ' · Median ' +
          signed(s.hist.median) +
          ' min · P90 ' +
          signed(s.hist.p90) +
          ' min'
      )
    );
    box.append(p);
  }
  box.append(el('p', 'P90 is the arrival delay that about 9 in 10 eligible flights stayed at or below.', 'chart-note'));
  box.append(el('p', 'Solid = median · dashed = P90 · dotted = zero. Outer bars pool all delays below −60 or at least +180 minutes.', 'chart-note'));
  if (pins.A && pins.B) {
    const a = pins.A.hist.p90, b = pins.B.hist.p90;
    const comparison = a === null || b === null ? 'A P90 comparison needs eligible flights in both cohorts.'
      : a === b ? 'The two pinned cohorts have the same P90.'
      : 'P90 is ' + dec(Math.abs(a - b)) + ' min later for cohort ' + (a > b ? 'A' : 'B') + '.';
    box.append(el('p', comparison + ' Re-pin a cohort to update it.', 'chart-note'));
  }
  $('clear-pins').disabled = !pins.A && !pins.B;
}
function renderCharts() {
  const f = filter();
  ordered = sortGroup(result.groups);
  const dimension = $('group').value;
  const selectedGroups = dimension === 'origin' ? f.origin : f.carrier;
  rankChart(ordered, dimension, selectedGroups, (code) => {
    const field = $('group').value === 'origin' ? 'airport' : 'carrier';
    $(field).value = code;
    $(field).dispatchEvent(new Event('change'));
  });
  $('all-groups').hidden = !selectedGroups;
  const comparable = ordered.filter((g) => eligible(g));
  const insight = $('rank-insight');
  if (comparable.length < 2) {
    insight.textContent = 'These filters leave fewer than two groups with eligible completions.';
  } else {
    const rank = (group, measure) =>
      1 + comparable.filter((g) => measure(g) < measure(group)).length;
    const shifts = comparable.map((g) => ({
      code: g.code,
      a: rank(g, lateRate),
      b: rank(g, recordedRate),
    }));
    shifts.sort(
      (a, b) => Math.abs(b.a - b.b) - Math.abs(a.a - a.b) || a.code.localeCompare(b.code)
    );
    const shift = shifts[0];
    insight.textContent =
      shift.a === shift.b
        ? 'The order agrees across all ' +
          comparable.length +
          ' comparable ' +
          (dimension === 'origin' ? 'airports' : 'carriers') +
          '.'
        : shift.code +
          ' moves from rank ' +
          shift.a +
          ' to ' +
          shift.b +
          ' when cancellations and diversions count.';
  }
  const isJanuaryComparison = dimension === 'origin' && !f.origin && !f.carrier &&
    !f.dest && f.hour === '' && f.start === '2024-01-01' && f.end === '2024-01-31';
  if (isJanuaryComparison) {
    const comparison = januaryComparison.pairwise['EWR-JFK'];
    const bound = (x) => (x < 0 ? '−' : '+') + Math.abs(x).toFixed(2);
    const summarize = ({ gap_pp, interval_pp }) =>
      bound(gap_pp) + ' pp (' + interval_pp.map(bound).join(' to ') + ' pp)';
    insight.append(el('span', 'EWR minus JFK, observed gaps and 95% date-block intervals. ' +
      'Completed late: ' + summarize(comparison.completed_late) + '. Disrupted: ' +
      summarize(comparison.disruption) + '. Both intervals include zero.', 'rank-interval'));
  }
  const relative = $('mode').value === 'relative';
  const peak = peakIndex(result, relative);
  timeChart(
    result,
    $('mode').value,
    events.filter((e) => applicable(e, f)),
    peak,
    setDates
  );
  const readout = $('timeline-readout');
  clear(readout);
  if (peak !== null) {
    const d = result.daily[peak];
    const scope = result.start === result.end ? 'Selected day' : relative ? 'Largest difference' : 'Highest rate';
    readout.append(
      el('strong', scope + ' · ' + dayLabel(ISO[peak]) + '. '),
      document.createTextNode(pct(recordedRate(d)) + ' disrupted (' + fmt(disrupted(d)) + '/' + fmt(d.n) +
        '), against a ' + pct(d.expected) + ' baseline (' + pp(d.delta) + ').')
    );
  } else {
    readout.textContent = 'No scheduled flights in the selected dates.';
  }
  $('timeline-note').textContent =
    (relative ? 'Zero marks the full-year airport reference under the current carrier, destination and hour filters. ' : '') +
    'Drag to filter dates. Select an event marker or window label to inspect its source and filters.';
  heatChart(result.heat, f, (m, h) => {
    $('hour').value = String(h);
    const prefix = '2024-' + String(m + 1).padStart(2, '0');
    const lo = ISO.find((v) => v.startsWith(prefix)),
      hi = ISO.filter((v) => v.startsWith(prefix)).at(-1);
    const a = $('start').value,
      b = $('end').value;
    setDates(a > lo ? a : lo, b < hi ? b : hi);
  });
  displayed = snapshots();
  histChart(displayed);
  renderCohorts();
  for (const id of details) {
    if ($(id).open) renderTable(id);
  }
}
function showEvidence() {
  const pick = events.find((e) => e.id === selectedEvent),
    f = filter();
  const peak = peakIndex(result);
  const day = peak === null ? null : result.daily[peak];
  const peakDay = peak === null ? null : ISO[peak];
  const matching = pick
    ? [pick]
    : events.filter((e) => applicable(e, f) && peakDay >= e.start && peakDay <= e.end);
  const evidence = $('event-evidence'),
    spike = $('spike');
  clear(evidence);
  clear(spike);
  if (!matching.length) {
    evidence.append(
      el('h3', 'Evidence for this selection'),
      el(
        'p',
        day
          ? 'No curated event covers this peak day and selected group. Select a documented window above to inspect its scope.'
          : 'Choose a documented window above to inspect an event and its source.'
      )
    );
  }
  for (const event of matching) {
    evidence.append(
      el('p', event.evidence, 'case-tag'),
      el('h3', event.title),
      el('p', interval(event.start, event.end) + ' · ' + event.scope),
      el('p', event.description)
    );
    if (pick) {
      const c = result.total;
      evidence.append(
        el(
          'p',
          'Full selected event window · ' +
            pct(recordedRate(c)) +
            ' disrupted (' +
            fmt(disrupted(c)) +
            ' / ' +
            fmt(c.n) +
            ' scheduled).',
          'event-window'
        )
      );
    }
    const link = el('a', event.sourceLabel + ' ↗', 'source');
    link.href = event.sourceUrl;
    link.target = '_blank';
    link.rel = 'noreferrer';
    evidence.append(link);
  }
  if (!day) {
    spike.append(
      el('h3', 'Peak day in selection'),
      el('p', 'No daily observations in this selection.')
    );
    return;
  }
  spike.append(
    el('h3', 'Highest daily disruption share · ' + dayLabel(peakDay)),
    el('div', pct(recordedRate(day)), 'peak-num'),
    el(
      'p',
      fmt(disrupted(day)) +
        ' of ' +
        fmt(day.n) +
        ' scheduled · ' +
        pp(day.delta) +
        ' versus the airport baseline.'
    ),
    el(
      'p',
      fmt(day.outcomes[1]) +
        ' late · ' +
        fmt(day.outcomes[2]) +
        ' cancelled · ' +
        fmt(day.outcomes[3]) +
        ' diverted · ' +
        fmt(day.outcomes[4]) +
        ' unknown.'
    )
  );
  if (day.outcomes[2]) {
    const codes = ['unspecified', 'carrier', 'weather', 'National Airspace System', 'security'];
    const reasons = day.reasons.flatMap((n, i) => (n ? [fmt(n) + ' ' + codes[i]] : []));
    spike.append(el('p', 'BTS cancellation codes for this day: ' + reasons.join(', ') + '.'));
  }
  spike.append(
    el('p', 'Highest observed share within the filters. Ties use the earliest date.', 'chart-note')
  );
}
function renderTable(id) {
  if (id === 'rank-table') {
    const f = filter();
    const selected = $('group').value === 'origin' ? f.origin : f.carrier;
    const peers = selected ? 'Focused on ' + selected.replaceAll(',', ' + ') + '; showing peer groups with the same other filters. ' : '';
    const rows = ordered.map((g) => [
      g.code,
      fmt(g.n),
      fmt(eligible(g)),
      ...g.outcomes.map(fmt),
      pct(lateRate(g)),
      pct(recordedRate(g)),
    ]);
    accessibleTable(
      id,
      peers + 'On time includes early arrivals and arrivals less than 15 minutes late.',
      [
        'Group',
        'Scheduled',
        'Valid completed',
        'On time',
        'Late',
        'Cancelled',
        'Diverted',
        'Unknown',
        'Late / completed',
        'Disrupted / scheduled',
      ],
      rows
    );
  }
  if (id === 'time-table') {
    const rows = result.daily.map((c, i) => [
      ISO[i],
      fmt(c.n),
      fmt(disrupted(c)),
      pct(recordedRate(c)),
      pct(c.expected),
      pp(c.delta),
      i >= result.start && i <= result.end ? 'Yes' : 'No',
    ]);
    accessibleTable(
      id,
      'Daily values across the full year, with the current non-date filters.',
      ['Date', 'Scheduled', 'Disrupted', 'Rate', 'Airport baseline', 'Difference', 'Selected'],
      rows
    );
  }
  if (id === 'heat-table') {
    const f = filter();
    const rows = result.heat.map((c, i) => [
      MONTHS[Math.floor(i / 24)],
      String(i % 24).padStart(2, '0') + ':00',
      fmt(c.n),
      fmt(disrupted(c)),
      pct(recordedRate(c)),
      heatCellInScope(Math.floor(i / 24), i % 24, f) ? 'Within selection' : 'Outside selection',
    ]);
    accessibleTable(
      id,
      'Counts reflect only the selected days within each month. Times are local to the origin airport.',
      ['Month', 'Hour', 'Scheduled', 'Disrupted', 'Rate', 'Filter scope'],
      rows
    );
  }
  if (id === 'hist-table') {
    const rows = BINS.map((label, i) => [
      label,
      ...displayed.flatMap((s) => [
        fmt(s.hist.bins[i]),
        pct(s.hist.n ? s.hist.bins[i] / s.hist.n : null),
      ]),
    ]);
    accessibleTable(
      id,
      'Shares of eligible completions. Exact median and P90 for each cohort are listed above.',
      ['Delay, min', ...displayed.flatMap((s) => [s.key + ' flights', s.key + ' share'])],
      rows
    );
  }
}
function refresh() {
  hideTip();
  const f = filter();
  result = analyze(records, f, $('group').value);
  const c = result.total;
  const fullOverview = !f.origin && !f.carrier && !f.dest && f.hour === '' &&
    f.start === ISO[0] && f.end === ISO.at(-1);
  const context = $('filter-context');
  context.classList.toggle('active-filters', !fullOverview);
  context.textContent = (fullOverview ? 'Full-year overview · ' : 'Active filters · ') + name(f);
  $('total').textContent = fmt(c.n);
  $('interval').textContent = interval(f.start, f.end) + ' · 2024';
  $('late').textContent = pct(lateRate(c));
  $('late-den').textContent = fmt(c.outcomes[1]) + ' / ' + fmt(eligible(c)) + ' valid completions';
  $('disruption').textContent = pct(recordedRate(c));
  $('dis-den').textContent = fmt(disrupted(c)) + ' / ' + fmt(c.n) + ' scheduled';
  $('p90').textContent = result.hist.p90 === null ? '—' : signed(result.hist.p90) + ' min';
  $('no-results').hidden = !!c.n;
  renderCharts();
  showEvidence();
}
function chooseEvent(id) {
  const e = events.find((v) => v.id === id);
  selectedEvent = e?.id || '';
  if (e) {
    $('airport').value =
      e.airports.length === records.codes.origin.size ? '' : [...e.airports].sort().join(',');
    $('carrier').value = e.carriers.length === 1 ? e.carriers[0] : '';
    $('dest').value = '';
    $('hour').value = '';
    $('start').value = e.start;
    $('end').value = e.end;
  }
  $('event').value = selectedEvent;
  refresh();
}
function setup() {
  const openMethods = () => { $('methods').open = true; };
  document.querySelector('nav a[href="#methods"]').addEventListener('click', openMethods);
  if (location.hash === '#methods') openMethods();
  const categories = (key) => [...records.codes[key].keys()].sort();
  const airports = categories('origin').map((a) => [a, a + ' · ' + (airportNames[a] || a)]);
  const sets = new Set(
    events
      .map((e) => [...e.airports].sort().join(','))
      .filter((v) => v.includes(',') && v.split(',').length < records.codes.origin.size)
  );
  for (const set of sets) airports.push([set, set.replaceAll(',', ' + ')]);
  setSelect('airport', 'All airports', airports);
  setSelect(
    'carrier',
    'All carriers',
    categories('carrier').map((c) => [c, c])
  );
  setSelect(
    'dest',
    'All destinations',
    categories('dest').map((c) => [c, c])
  );
  setSelect(
    'hour',
    'All hours',
    Array.from({ length: 24 }, (_, i) => [String(i), String(i).padStart(2, '0') + ':00–:59'])
  );
  setSelect(
    'event',
    'Peak in current selection',
    events.map((e) => [e.id, dayLabel(e.start) + ' · ' + e.title])
  );
  fields.forEach((id) =>
    $(id).addEventListener('change', () => {
      if (id === 'start' || id === 'end') {
        const s = $('start'),
          e = $('end');
        if (!ISO.includes($(id).value)) $(id).value = id === 'start' ? ISO[0] : ISO.at(-1);
        if (s.value > e.value) {
          if (id === 'start') e.value = s.value;
          else s.value = e.value;
        }
      }
      selectedEvent = '';
      $('event').value = '';
      refresh();
    })
  );
  $('january').addEventListener('click', () => {
    resetFilters('2024-01-31');
    $('ranking').focus();
    $('ranking').scrollIntoView({ block: 'start' });
  });
  $('all-groups').addEventListener('click', () => {
    const g = $($('group').value === 'origin' ? 'airport' : 'carrier');
    g.value = '';
    g.dispatchEvent(new Event('change'));
  });
  $('group').addEventListener('change', refresh);
  $('mode').addEventListener('change', renderCharts);
  $('sort').addEventListener('change', renderCharts);
  $('all-dates').addEventListener('click', () => setDates(ISO[0], ISO.at(-1)));
  $('event').addEventListener('change', () => chooseEvent($('event').value));
  function resetFilters(end) {
    fields.slice(0, 4).forEach((id) => ($(id).value = ''));
    $('group').value = 'origin';
    $('sort').value = 'late';
    $('mode').value = 'rate';
    pins.A = pins.B = null;
    setDates(ISO[0], end);
  }
  const expandButtons = [...document.querySelectorAll('.chart-expand')];
  function setExpanded(button, expanded) {
    button.closest('.card').classList.toggle('chart-expanded', expanded);
    const action = expanded ? 'Collapse' : 'Expand';
    button.textContent = action;
    button.setAttribute('aria-label', action + ' ' + button.dataset.chart);
    button.setAttribute('aria-expanded', String(expanded));
  }
  $('reset').addEventListener('click', () => {
    expandButtons.forEach((button) => setExpanded(button, false));
    $('workspace').querySelectorAll('details[open]').forEach((panel) => (panel.open = false));
    hideTip();
    resetFilters(ISO.at(-1));
  });
  for (const button of expandButtons) {
    const card = button.closest('.card');
    button.addEventListener('click', () => {
      setExpanded(button, !card.classList.contains('chart-expanded'));
      hideTip();
      renderCharts();
      card.scrollIntoView({ block: 'start' });
    });
  }
  for (const key of ['A', 'B'])
    $('pin' + key).addEventListener('click', () => {
      pins[key] = { key, hist: result.hist, name: name(filter()) };
      // Filtering builds fresh aggregate arrays; pinned values are immutable snapshots.
      renderCharts();
    });
  $('clear-pins').addEventListener('click', () => {
    pins.A = pins.B = null;
    renderCharts();
  });
  details.forEach((id) =>
    $(id).addEventListener('toggle', () => {
      if ($(id).open) renderTable(id);
    })
  );
  let width = 0;
  const observer = new ResizeObserver((entries) => {
    const now = Math.round(entries[0].contentRect.width);
    if (now !== width) {
      width = now;
      if (result) renderCharts();
    }
  });
  observer.observe($('workspace'));
}
async function boot() {
  try {
    const [flightResponse, eventResponse, comparisonResponse] = await Promise.all([
      fetch('data/flights.csv.gz'),
      fetch('assets/events.json'),
      fetch('assets/january-comparison.json'),
    ]);
    if (!flightResponse.ok || !eventResponse.ok || !comparisonResponse.ok)
      throw new Error('A dashboard data file is unavailable.');
    const blob = await flightResponse.blob();
    const signature = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
    // Some hosts transparently decode gzip. Detect its signature to avoid decoding twice.
    const csv =
      signature[0] === 31 && signature[1] === 139
        ? await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).text()
        : await blob.text();
    records = parseFlights(csv);
    events = await eventResponse.json();
    januaryComparison = await comparisonResponse.json();
    setup();
    $('load').hidden = true;
    $('workspace').hidden = false;
    const eventId = new URLSearchParams(location.search).get('event');
    if (eventId) chooseEvent(eventId);
    else refresh();
  } catch (error) {
    $('workspace').hidden = true;
    $('load').hidden = false;
    $('load').textContent =
      'Could not load FlightLens. Start python app.py from the project folder and open it in a current browser. ' +
      error.message;
    console.error(error);
  }
}
boot();
