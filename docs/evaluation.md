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

## Peer feedback

Two peers each tried the three dashboard tasks and submitted written feedback. The observations below are anonymized and self-reported.

| Task | Peer 1 | Peer 2 |
| --- | --- | --- |
| Compare January airport rankings | Explore January and the outcome table helped explain why Newark’s rank depends on which outcomes count. The peer correctly distinguished how each measure handles cancellations. | Identified JFK as highest for completed-flight lateness and Newark as highest for recorded disruptions. Used the Newark counts to explain the two denominators. |
| Investigate Newark on August 8 | Compared the day with Newark’s annual reference, distinguished event context from flight-level attribution, and asked to see all three figures together on hover. | Read 204 of 347 departures as disrupted (58.8%), about 34.3 percentage points above the annual reference. Explained that the low-ceiling advisory documented an inbound ground-delay program and could not identify the cause of individual departure outcomes. |
| Inspect Chicago O’Hare delay tails | Found pinning useful, asked for a plain-language P90 explanation and wanted the eligible-flight counts to be more prominent. | Used the pins and filters to compare Newark (+64 minutes, 5,942 eligible arrivals) with LaGuardia (+52 minutes, 10,697). Identified Newark’s longer delay tail and suggested a larger heatmap for easier reading. |

Peer 1’s suggestions informed the active-filter styling, the labeled timeline tooltip, and the eligible-flight counts and P90 explanation beside the pinned cohorts. Peer 2 found the filters and pins useful. The heatmap’s existing **Expand** control provides a wider view. The two responses offer qualitative observations on the three tasks. The [peer protocol](peer-test.md) gives the task prompts and answer key.

## Performance at three flight counts

| Flights | Input | Airport median / p95 | Reporting carrier median / p95 |
| ---: | --- | ---: | ---: |
| 414,759 | Shipped BTS extract | 28.3 / 38.5 ms | 29.0 / 35.7 ms |
| 829,518 | Two copies | 54.1 / 73.0 ms | 58.4 / 63.4 ms |
| 1,659,036 | Four copies | 112.9 / 126.0 ms | 119.6 / 133.4 ms |

Run `node scripts/benchmark.mjs` from the repository root with Node 18 or newer. See [recorded results](benchmark.json). The benchmark warms up each input five times, then measures 30 runs of the dashboard’s aggregation with both outcome definitions, date/hour counts and delay distribution. It checks that total and disrupted counts scale as expected. The recorded run used Linux/x64, Node v24.24.0 and an AMD EPYC 9V74 CPU.

The shipped gzip is 1,976,274 bytes. The fourfold input took about four times as long at the median for each grouping. The two scenarios hold cardinality at three airports and fourteen reporting carriers as rows increase. Repeated flights test input size with a fixed mix of airports and outcomes. The timed section calls the in-memory aggregation function on parsed arrays. Gzip decompression, CSV parsing, network transfer and browser SVG updates are outside that section. Separate local Chromium measurements found 421 ms to first ready and a 50 ms median across nine airport changes (49–52 ms). Those observations include local browser work. Performance on slower devices and networks remains open.
