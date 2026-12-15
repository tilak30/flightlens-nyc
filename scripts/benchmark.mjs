/** Measure full-year aggregation at the delivered size and with repeated rows. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { arch, cpus, platform } from 'node:os';
import { performance } from 'node:perf_hooks';
import { gunzipSync } from 'node:zlib';
import { analyze, disrupted, parseFlights } from '../ui/metrics.js';

const file = readFileSync(new URL('../data/flights.csv.gz', import.meta.url));
const csv = gunzipSync(file).toString('utf8');
const filter = { origin: '', carrier: '', dest: '', hour: '', start: '2024-01-01', end: '2024-12-31' };
const baseline = parseFlights(csv);
const repeats = 30;

function repeatedRows(factor) {
  const rows = { length: baseline.length * factor, codes: baseline.codes };
  for (const [key, values] of Object.entries(baseline)) {
    if (!ArrayBuffer.isView(values)) continue;
    const repeated = new values.constructor(rows.length);
    for (let copy = 0; copy < factor; copy++) repeated.set(values, copy * baseline.length);
    rows[key] = repeated;
  }
  return rows;
}

function measure(rows, factor, groupBy) {
  const run = () => analyze(rows, filter, groupBy);
  for (let i = 0; i < 5; i++) run();
  const times = [];
  for (let i = 0; i < repeats; i++) {
    const start = performance.now();
    const result = run();
    times.push(performance.now() - start);
    assert.equal(result.total.n, 414759 * factor);
    assert.equal(disrupted(result.total), 92482 * factor);
  }
  times.sort((a, b) => a - b);
  const percentile = (q) => Math.round(times[Math.ceil(q * times.length) - 1] * 10) / 10;
  return { flights: rows.length, median_ms: percentile(.5), p95_ms: percentile(.95) };
}

const sizes = [1, 2, 4].map((factor) => ({
  factor, rows: factor === 1 ? baseline : repeatedRows(factor),
}));
console.log(JSON.stringify({
  platform: platform() + '/' + arch(), node: process.version,
  cpu: cpus()[0]?.model, repeats, gzip_bytes: file.length,
  benchmark: sizes.map(({ rows, factor }) => measure(rows, factor, 'origin')),
  carrier_benchmark: sizes.map(({ rows, factor }) => measure(rows, factor, 'carrier')),
}, null, 2));
