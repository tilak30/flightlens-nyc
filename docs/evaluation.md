# Evaluation and performance

## Formative course feedback

The abstract review asked whether spikes could be attributed to specific events and whether rates could be normalized by airport. The dashboard now provides both a flight-weighted annual airport baseline and evidence scoped to the dates, airports or carriers named in its sources. Where source scope permits, BTS cancellation categories help identify affected outcomes. For example, carriers coded 179 of 223 outbound cancellations at EWR and LGA on January 16 as weather-related. The FAA advisory specifically covers inbound restrictions.

| Observation from the earlier demo | Revision and verification |
| --- | --- |
| Reviewer 1 found the views intuitive and responsive and wanted to know how event examples were found. | The report and [event methods](../research/evidence.md) describe a curated catalogue from FAA advisories and a carrier filing, its selection procedure and its limits. |
| Reviewer 2 said a 0.40 percentage-point gap was too small to support the headline and questioned the three-row ranking. | The January view reports a paired three-day-block 95% interval from -2.94 to +3.80 percentage points. A carrier breakdown adds a comparison while keeping the geographic scope on the three NYC airports. |
| Reviewer 2 wanted timeline markers, less page density and better contrast at the low end of the heatmap. | Event markers anchor to the observed line, date windows appear in place, and selectable markers open evidence. Methods and exact-value tables expand on demand. The heatmap separates low values, empty cells and exclusions. |
| Reviewer 2 flagged two project versions and requested related work on on-time metrics. | The report, deck and code use the FlightLens name and the same examples. The literature survey compares BTS and DOT reporting with FlightLens’s two denominators. |

These observations are from two course reviewers who saw the earlier demo. A [first-time user protocol](peer-test.md) is included for follow-up. Browser regression and automated accessibility checks are documented in the [verification record](review.md).

## Performance at three flight counts

| Flights | Input | Median | 95th percentile |
| ---: | --- | ---: | ---: |
| 414,759 | Shipped BTS extract | 24.8 ms | 27.2 ms |
| 829,518 | Two copies of that extract | 54.0 ms | 58.1 ms |
| 1,659,036 | Four copies of that extract | 111.9 ms | 120.9 ms |

Run `node scripts/benchmark.mjs` from the repository root with Node 22.12+. See [recorded results](benchmark.json). The benchmark warms up each input five times, then measures 30 runs of the dashboard’s aggregation with both outcome definitions, date/hour counts and delay distribution. It checks that total and disrupted counts scale as expected. The recorded run used Linux/x64, Node v24.24.0 and an AMD EPYC 9V74 CPU.

The shipped gzip is 1,976,274 bytes. The fourfold input took about 4.5 times as long at the median. Repeated flights test input size with a fixed mix of airports and outcomes. The timings cover aggregation after parsing. Separate local Chromium measurements found 513 ms to first ready and a 50 ms median across nine airport changes (45–69 ms). Those observations include local browser work. Performance on slower devices and networks remains open.
