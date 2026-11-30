/** Flight records and deterministic aggregations shared by the four views. */
export const YEAR = 2024;
export const DAYS = 366;
export const EPOCH = Date.UTC(YEAR, 0, 1);
export const ISO = Array.from({ length: DAYS }, (_, day) =>
  new Date(EPOCH + day * 86400000).toISOString().slice(0, 10)
);
export const MONTH = ISO.map((date) => Number(date.slice(5, 7)) - 1);
export const MONTHS = [
  'Jan',
  'Feb',
  'Mar',
  'Apr',
  'May',
  'Jun',
  'Jul',
  'Aug',
  'Sep',
  'Oct',
  'Nov',
  'Dec',
];
export const OUTCOMES = ['ontime', 'late', 'cancelled', 'diverted', 'unknown'];
export const BINS = [
  '< −60',
  ...Array.from({ length: 16 }, (_, i) => {
    const lo = -60 + i * 15;
    return lo + ' to ' + (lo + 14);
  }),
  '≥ 180',
];
export function bin(delay) {
  return delay < -60 ? 0 : delay >= 180 ? BINS.length - 1 : 1 + Math.floor((delay + 60) / 15);
}
const catalogue = (values) => new Map(values.map((value, index) => [value, index]));
const days = catalogue(ISO);
const outcomes = catalogue(OUTCOMES);
function category(map, key) {
  if (!map.has(key)) map.set(key, map.size);
  return map.get(key);
}

export function parseFlights(csv) {
  const first = csv.indexOf('\n');
  const header = csv.slice(0, first).trim().split(',');
  const expected = ['date', 'origin', 'carrier', 'dest', 'hour', 'delay', 'outcome', 'cancel_code'];
  const indices = expected.map((key) => header.indexOf(key));
  if (indices.some((i) => i < 0)) throw new Error('Unexpected flight file columns.');
  const length = (csv.match(/\n/g) || []).length - (csv.endsWith('\n') ? 1 : 0);
  const rows = {
    length,
    day: new Uint16Array(length),
    origin: new Uint16Array(length),
    carrier: new Uint16Array(length),
    dest: new Uint16Array(length),
    hour: new Uint8Array(length),
    delay: new Int32Array(length),
    outcome: new Uint8Array(length),
    reason: new Uint8Array(length),
    codes: { origin: new Map(), carrier: new Map(), dest: new Map() },
  };
  let pos = first + 1,
    i = 0;
  while (pos < csv.length) {
    let end = csv.indexOf('\n', pos);
    if (end === -1) end = csv.length;
    const s = csv.slice(pos, end).trimEnd().split(',');
    pos = end + 1;
    const [di, oi, ci, ti, hi, li, vi, ri] = indices;
    const day = days.get(s[di]),
      outcome = outcomes.get(s[vi]);
    if (day === undefined || outcome === undefined)
      throw new Error('Unknown day or outcome in flight data.');
    rows.day[i] = day;
    rows.origin[i] = category(rows.codes.origin, s[oi]);
    rows.carrier[i] = category(rows.codes.carrier, s[ci]);
    rows.dest[i] = category(rows.codes.dest, s[ti]);
    rows.hour[i] = Number(s[hi]);
    rows.delay[i] = Number(s[li]);
    rows.outcome[i] = outcome;
    rows.reason[i] = ' ABCD'.indexOf(s[ri] || ' ');
    i++;
  }
  return rows;
}

function counts() {
  return { n: 0, outcomes: [0, 0, 0, 0, 0], reasons: [0, 0, 0, 0, 0] };
}
function add(c, outcome, reason) {
  c.n++;
  c.outcomes[outcome]++;
  if (outcome === 2) c.reasons[reason >= 1 && reason <= 4 ? reason : 0]++;
}
export const eligible = (c) => c.outcomes[0] + c.outcomes[1];
export const disrupted = (c) => c.outcomes[1] + c.outcomes[2] + c.outcomes[3];
export const ratio = (n, d) => (d > 0 ? n / d : null);
export const lateRate = (c) => ratio(c.outcomes[1], eligible(c));
export const recordedRate = (c) => ratio(disrupted(c), c.n);
export function quantile(sorted, n, q) {
  if (!n) return null;
  const rank = (n - 1) * q,
    lo = Math.floor(rank),
    hi = Math.ceil(rank);
  let seen = 0,
    a,
    b;
  for (const [value, count] of sorted) {
    seen += count;
    if (seen > lo && a === undefined) a = value;
    if (seen > hi) {
      b = value;
      break;
    }
  }
  return a + (b - a) * (rank - lo);
}

export function analyze(rows, filter, group) {
  const airportCodes = filter.origin
    ? new Set(filter.origin.split(',').map((v) => rows.codes.origin.get(v)))
    : null;
  const carrier = filter.carrier ? rows.codes.carrier.get(filter.carrier) : -1;
  const dest = filter.dest ? rows.codes.dest.get(filter.dest) : -1;
  const hour = filter.hour === '' ? -1 : Number(filter.hour);
  const start = days.get(filter.start),
    end = days.get(filter.end);
  const na = rows.codes.origin.size;
  const byAirport = Array.from({ length: na }, counts);
  const daily = Array.from({ length: DAYS }, () =>
    Object.assign(counts(), { weights: Array(na).fill(0) })
  );
  const heat = Array.from({ length: 12 * 24 }, counts);
  const groups = Array.from({ length: rows.codes[group].size }, counts);
  const total = counts(),
    minutes = new Map(),
    bins = Array(BINS.length).fill(0);
  for (let i = 0; i < rows.length; i++) {
    const a = rows.origin[i],
      h = rows.hour[i];
    if ((dest !== -1 && rows.dest[i] !== dest) || (hour !== -1 && h !== hour)) continue;
    const airportMatches = !airportCodes || airportCodes.has(a);
    const carrierMatches = carrier === -1 || rows.carrier[i] === carrier;
    const day = rows.day[i], oc = rows.outcome[i], reason = rows.reason[i];
    const inDateRange = day >= start && day <= end;

    // Keep peer rows visible when a reader selects the dimension shown in the ranking.
    const peerMatches = group === 'origin' ? carrierMatches : airportMatches;
    if (inDateRange && peerMatches) add(groups[rows[group][i]], oc, reason);
    if (!airportMatches || !carrierMatches) continue;
    add(byAirport[a], oc, reason);
    add(daily[day], oc, reason);
    daily[day].weights[a]++;
    if (!inDateRange) continue;
    add(heat[MONTH[day] * 24 + h], oc, reason);
    add(total, oc, reason);
    if (oc <= 1) {
      const d = rows.delay[i];
      minutes.set(d, (minutes.get(d) || 0) + 1);
      bins[bin(d)]++;
    }
  }
  for (const d of daily) {
    d.expected = d.n
      ? d.weights.reduce((s, n, a) => s + n * (recordedRate(byAirport[a]) || 0), 0) / d.n
      : null;
    d.delta = d.n ? recordedRate(d) - d.expected : null;
  }
  const sorted = [...minutes].sort((a, b) => a[0] - b[0]),
    n = eligible(total);
  const hist = { bins, n, median: quantile(sorted, n, 0.5), p90: quantile(sorted, n, 0.9) };
  const groupRows = [...rows.codes[group]]
    .map(([code, i]) => ({ code, ...groups[i] }))
    .filter((c) => c.n);
  return { total, daily, heat, groups: groupRows, byAirport, hist, start, end };
}

/** The earliest highest observed value is used if several days tie. */
export function peakIndex(result, relative = false) {
  let peak = null;
  for (let i = result.start; i <= result.end; i++) {
    const day = result.daily[i];
    if (!day.n) continue;
    const higher = peak === null || (relative
      ? day.delta > result.daily[peak].delta + 1e-12
      : disrupted(day) * result.daily[peak].n > disrupted(result.daily[peak]) * day.n);
    if (higher) peak = i;
  }
  return peak;
}

export function heatCellInScope(month, hour, filter) {
  const from = Number(filter.start.slice(5, 7)) - 1;
  const to = Number(filter.end.slice(5, 7)) - 1;
  return month >= from && month <= to && (filter.hour === '' || Number(filter.hour) === hour);
}
