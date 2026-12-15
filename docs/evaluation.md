# Evaluation and performance

## Formative course feedback

The abstract review asked whether spikes could be attributed to specific events and whether rates could be normalized by airport. The dashboard now provides both a flight-weighted annual airport baseline and evidence scoped to the dates, airports or carriers named in its sources. Where source scope permits, BTS cancellation categories help identify affected outcomes. For example, carriers coded 179 of 223 outbound cancellations at EWR and LGA on January 16 as weather-related. The FAA advisory specifically covers inbound restrictions.

| Observation from the earlier demo | Revision and verification |
| --- | --- |
| Reviewer 1 found the views intuitive and responsive and wanted to know how event examples were found. | The report and [event methods](../research/evidence.md) describe a curated catalogue from FAA advisories and a carrier filing, the date and scope alignment, the unrecorded discovery order, and the limits of the catalogue. |
| Reviewer 2 said a 0.40 percentage-point gap was too small to support the headline and questioned the three-row ranking. | The January view displays intervals for both EWR–JFK measures. All six pairwise intervals include zero, including when blocks cannot wrap across January’s boundaries. A carrier breakdown adds a comparison while keeping the geographic scope on the three NYC airports. |
| Reviewer 2 wanted timeline markers, less page density and better contrast at the low end of the heatmap. | Event markers anchor to the observed line, date windows appear in place, and selectable markers open evidence. Methods and exact-value tables expand on demand. The heatmap uses six labeled ranges, diagonal hatching for empty cells and a dotted pattern for exclusions. |
| Reviewer 2 flagged two project versions and requested related work on on-time metrics. | The report, deck and code use the FlightLens name and the same examples. The literature survey compares BTS and DOT reporting with FlightLens’s two denominators. |

These observations are from two course reviewers who saw the earlier demo. A [first-time user protocol](peer-test.md) is included for follow-up. Browser regression and automated accessibility checks are documented in the [verification record](review.md).

## Performance at three flight counts

| Flights | Input | Airport median / p95 | Reporting carrier median / p95 |
| ---: | --- | ---: | ---: |
| 414,759 | Shipped BTS extract | 28.3 / 38.5 ms | 29.0 / 35.7 ms |
| 829,518 | Two copies | 54.1 / 73.0 ms | 58.4 / 63.4 ms |
| 1,659,036 | Four copies | 112.9 / 126.0 ms | 119.6 / 133.4 ms |

Run `node scripts/benchmark.mjs` from the repository root with Node 18 or newer. See [recorded results](benchmark.json). The benchmark warms up each input five times, then measures 30 runs of the dashboard’s aggregation with both outcome definitions, date/hour counts and delay distribution. It checks that total and disrupted counts scale as expected. The recorded run used Linux/x64, Node v24.24.0 and an AMD EPYC 9V74 CPU.

The shipped gzip is 1,976,274 bytes. The fourfold input took about four times as long at the median for each grouping. The two scenarios hold cardinality at three airports and fourteen reporting carriers as rows increase. Repeated flights test input size with a fixed mix of airports and outcomes. The timed section calls the in-memory aggregation function on parsed arrays. Gzip decompression, CSV parsing, network transfer and browser SVG updates are outside that section. Separate local Chromium measurements found 421 ms to first ready and a 50 ms median across nine airport changes (49–52 ms). Those observations include local browser work. Performance on slower devices and networks remains open.
