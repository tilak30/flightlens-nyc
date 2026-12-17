# Verification record

## Reproducing the numerical checks

From the repository root with Python 3.11 or later, run the complete data tests. The bundled extract is sufficient for the first command. The second command compares all eight fields of each retained flight with the original monthly archives, in source order.

```sh
python -m unittest discover -s tests -v
python tests/check_raw_archives.py --cache /path/to/bts-archives
```

The reviewed release contains 414,759 reported domestic departures from the three airports. A separate multiset comparison against the 12 source ZIPs reproduced all eight analysis fields and preserved duplicate-looking rows. Using the independently published BTS `ArrDel15` flag reproduced the late/on-time split derived from signed minutes. The packaged manifest records the source versions.

With Node 18 or later, run the browser calculation tests directly. Their small artificial fixtures exercise cases with an unknown outcome or no eligible completions. These cases need a fixture because all 2024 records in the shipped extract have known outcomes.

```sh
node --test tests/metrics.test.mjs
```

Seven numerical tests verify the two distinct denominators, both open-ended bins, the boundary at 15 minutes, percentile interpolation, conditional null values, daily volume weighting, the fixed full-year reference when dates are narrowed, peer rankings under focus, mode-specific daily maxima and the difference between excluded and empty heatmap cells.

## Browser regression

The optional regression runner starts the normal Python application on a free local port and opens Chromium. It uses the visible interface and an independent SQLite calculation from the shipped extract. The only optional dependency for this runner is Playwright. Chromium can be installed through Playwright or supplied through the `CHROMIUM_PATH` environment variable.

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/check_dashboard.py
```

| Chromium 140 interaction | Independently checked result |
|---|---|
| Open the dashboard | 414,759 scheduled, 404,350 valid completions, 20.3% late among eligible, 22.3% disrupted among scheduled and P90 +48 minutes. |
| Pin Newark and LaGuardia flights to ORD | The displayed P90s are +64 and +52 minutes. Every histogram-bin count sums to its own cohort denominator (5,942 and 10,697). |
| Open the January example from the pinned ORD comparison, sort airports, focus Newark, clear group selection, then narrow to January 16 | January clears ORD and the pins and transfers keyboard focus to the ranking. Focusing EWR preserves the ranking’s three peer rows while the other views narrow. The LGA peer counts, selected totals and all 366 daily context rows match SQLite. The ranking identifies Newark's shift from 1st to 3rd. On January 16 its full-year reference remains 24.5%; its rate is 91.2%, a difference of +66.7 percentage points. |
| Select a carrier event, then an airport event | The Delta event selects reporting carrier DL and July 19–23 and exposes the SEC filing. January 16 selects EWR and LGA. Its daily reference matches independently weighted airport rates, and 179 of 223 cancellations have BTS weather codes. |
| Select the January 07:00 heatmap cell and brush the timeline | The January filter distinguishes an in-scope 00:00 cell with zero flights from excluded February. The 07:00 cell applies its month and hour to totals. A pointer drag selects a contiguous date interval whose totals, both rates and P90 match SQL. |
| Select LGA departures to HNL, then reset | The empty selection yields zero scheduled and undefined rates/P90. Reset restores the full inventory and removes the empty-state message. |
| Hover and leave the July 18:00 cell | Exactly one tooltip appears and clears when the pointer leaves. |
| Expand and collapse charts with an active selection | Destination, dates and airport-baseline mode persist. |
| Compare recorded and airport-adjusted peak days for February flights to Charlotte | Switching modes moves the highlighted day from February 17 (17/28, 60.7% disrupted) to February 13 (20/33, 60.6% disrupted, +38.2 percentage points above its airport-weighted reference). The independent aggregate selects the same two days. |
| Expand charts and reset after opening disclosures | In the desktop grid, each expanded chart and its adjacent chart fill their rows in reading order. Reset closes filters, methods and data tables, collapses charts and restores the full year. |

The independent run passed all ten workflows and recorded no page-level JavaScript exceptions. The automated suite tests a fixed dataset and specified paths; general user learnability requires observations from participants.

An additional clean-directory startup check copied only the application, UI assets and bundled data. The Python server started with third-party package loading disabled (`python -I -S app.py`) from outside that directory. Chromium loaded the 414,759 records and all four charts while its network policy allowed only the local server.

## Human evaluation

The [peer protocol](peer-test.md) includes three repeatable tasks, answer keys and an observation sheet. The [evaluation](evaluation.md#peer-feedback) records two peers’ self-reported feedback and the interface changes it informed. See the [browser review](usability.md) for measured timings, viewport checks and automated accessibility results.
