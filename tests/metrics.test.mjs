import assert from 'node:assert/strict';
import test from 'node:test';
import {analyze, bin, eligible, lateRate, parseFlights, recordedRate, peakIndex, heatCellInScope} from '../ui/metrics.js';

// Deliberately small artificial *test fixture*. The application uses real BTS data.
const header = 'date,origin,carrier,dest,hour,delay,outcome,cancel_code';
const csv = [header,
  '2024-01-01,EWR,UA,ORD,10,-72,ontime,',
  '2024-01-01,EWR,UA,ORD,10,15,late,',
  '2024-01-01,EWR,UA,ORD,10,,cancelled,B',
  '2024-01-01,LGA,AA,ORD,10,0,ontime,',
  '2024-01-02,EWR,UA,ORD,10,,unknown,',
  '2024-01-02,LGA,AA,ORD,10,199,late,',
  '2024-01-02,LGA,AA,ORD,10,,diverted,',
  '2024-01-02,LGA,AA,ORD,10,14,ontime,',
].join('\n') + '\n';
const records = parseFlights(csv);
const all = {origin: '', carrier: '', dest: '', hour: '', start: '2024-01-01', end: '2024-12-31'};
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `expected ${a} ≈ ${b}`);

test('completed and scheduled denominators differ, with unknown outcome retained', () => {
  const a = analyze(records, all, 'origin');
  assert.equal(a.total.n, 8);
  assert.equal(eligible(a.total), 5);
  assert.deepEqual(a.total.outcomes, [3, 2, 1, 1, 1]);
  close(lateRate(a.total), 2 / 5);
  close(recordedRate(a.total), 4 / 8);
});

test('signed distribution includes both open tails and interpolates percentiles', () => {
  const h = analyze(records, all, 'origin').hist;
  assert.equal(h.bins.reduce((x, y) => x + y), h.n);
  assert.equal(h.bins[0], 1);
  assert.equal(h.bins.at(-1), 1);
  assert.equal(h.median, 14);
  close(h.p90, 125.4); // Between 15 and 199 at sorted index 3.6.
  assert.equal(bin(-61), 0);
  assert.equal(bin(-60), 1);
  assert.equal(bin(179), 16);
  assert.equal(bin(180), 17);
});

test('daily reference uses same-filter annual airport rates and daily volume weights', () => {
  // EWR 2/4 and LGA 2/4 under both dates. Add one uneventful EWR departure
  // to make their annual reference rates different and the weighting observable.
  const larger = parseFlights(csv + '2024-01-02,EWR,UA,ORD,10,0,ontime,\n');
  const jan1 = analyze(larger, {...all, end:'2024-01-01'}, 'origin');
  const ref = (3 * (2 / 5) + 1 * (2 / 4)) / 4;
  close(jan1.daily[0].expected, ref);
  close(jan1.daily[0].delta, 2 / 4 - ref);
  assert.equal(jan1.daily[1].n, 5); // Full-year context remains visible.
  assert.equal(jan1.total.n, 4);
  const onlyUA = analyze(larger, {...all, carrier:'UA', end:'2024-01-01'}, 'origin');
  close(onlyUA.daily[0].expected, 2 / 5);
  close(onlyUA.daily[0].delta, 2 / 3 - 2 / 5);
});

test('zero scheduled and zero eligible are represented separately', () => {
  const unknownOnly = analyze(records, {...all, origin:'EWR', start:'2024-01-02', end:'2024-01-02'}, 'origin');
  assert.equal(unknownOnly.total.n, 1);
  assert.equal(recordedRate(unknownOnly.total), 0);
  assert.equal(lateRate(unknownOnly.total), null);
  assert.equal(unknownOnly.hist.p90, null);
  const empty = analyze(records, {...all, hour:'0'}, 'origin');
  assert.equal(recordedRate(empty.total), null);
  assert.equal(empty.daily[0].expected, null);
});

test('group selection retains rank peers while other views follow the selected cohort', () => {
  const ewr = analyze(records, {...all, origin:'EWR'}, 'origin');
  assert.deepEqual(ewr.groups.map(g => [g.code,g.n]), [['EWR',4],['LGA',4]]);
  assert.equal(ewr.total.n, 4);
  const ua = analyze(records, {...all, carrier:'UA'}, 'carrier');
  assert.deepEqual(ua.groups.map(g => [g.code,g.n]), [['UA',4],['AA',4]]);
  assert.equal(ua.total.n, 4);
  const restricted = analyze(records, {...all, origin:'EWR', carrier:'UA', end:'2024-01-01'}, 'origin');
  assert.deepEqual(restricted.groups.map(g => [g.code,g.n]), [['EWR',3]]);
});

test('raw and above-baseline peaks can fall on different days', () => {
  const daily = [
    {n:10, outcomes:[4,6,0,0,0], delta:.2},
    {n:10, outcomes:[5,5,0,0,0], delta:.4},
    {n:0, outcomes:[0,0,0,0,0], delta:null},
  ];
  assert.equal(peakIndex({daily,start:0,end:2}), 0);
  assert.equal(peakIndex({daily,start:0,end:2}, true), 1);
  assert.equal(peakIndex({daily,start:2,end:2}, true), null);
});

test('month/hour cells outside filters are distinct from in-scope empty cells', () => {
  const range = {...all,start:'2024-01-25',end:'2024-02-03',hour:'0'};
  assert.equal(heatCellInScope(0,0,range), true);
  assert.equal(heatCellInScope(1,0,range), true);
  assert.equal(heatCellInScope(2,0,range), false);
  assert.equal(heatCellInScope(1,1,range), false);
});
