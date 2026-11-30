# FlightLens data

The dashboard ships the complete 2024 NYC-origin subset of the U.S. Bureau of Transportation Statistics Reporting Carrier On-Time Performance table. Each row represents a reported scheduled domestic departure from Newark Liberty (EWR), John F. Kennedy (JFK), or LaGuardia (LGA). The 12 official monthly source ZIPs contain 7,079,061 U.S. rows. The airport filter retains 414,759 departures on all 366 dates, across 14 reporting carriers and 119 destinations. Use this subset to study flights departing these airports. International service, inbound NYC flights, and operations outside this reporting series are beyond its coverage.

**Source materials** · [Monthly download directory](https://www.transtats.bts.gov/PREZIP/) · [Field definitions](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) · [BTS explanation of cause categories](https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations).

## Files

- `flights.csv.gz` contains the eight columns below. It is a standard gzip-compressed, UTF-8 CSV with a header. Aggregation happens after filtering so the same flight population feeds every view.
- `manifest.json` records the original link, byte length, SHA-256, national row count, retained row count, airport counts and coverage for each monthly archive. It also records the SHA-256 of the shipped extract.

| Column | Interpretation |
| --- | --- |
| `date` | BTS flight date in YYYY-MM-DD format |
| `origin`, `dest` | Three-letter airport codes |
| `carrier` | BTS unique reporting carrier code. Regional operating carriers retain their own codes. |
| `hour` | Scheduled local departure hour, 0 to 23. It remains available on cancelled flights. |
| `delay` | Actual minus scheduled arrival in minutes for completed, non-diverted flights. Negative values mean early. Other outcomes are blank. |
| `outcome` | One exclusive category per record, given below. |
| `cancel_code` | Recorded reason on cancelled flights. A = air carrier, B = weather, C = National Aviation System, D = security. Blank for other outcomes. |

## Definitions and checks

| Outcome | Derivation | 2024 count |
| --- | --- | ---: |
| On time (`ontime`) | Completed, non-diverted with signed arrival delay under 15 minutes | 322,277 |
| Late (`late`) | Completed, non-diverted with signed arrival delay of 15 minutes or more | 82,073 |
| Cancelled (`cancelled`) | Source cancellation indicator set | 9,389 |
| Diverted (`diverted`) | Diversion indicator set and cancellation indicator zero | 1,020 |
| Unknown (`unknown`) | Remaining unresolved flags or missing eligible delay | 0 |

The completed-flight late rate divides late arrivals by completed, non-diverted flights with valid delays. The recorded-disruption rate divides late arrivals plus cancellations plus diversions by all scheduled records in the selection. Both calculations retain their own denominators. Unknown outcomes stay in the scheduled count. Signed delay quantiles exclude cancellations and diversions. A cancellation code explains the reported category for that flight. It carries no incident identifier and may reflect conditions elsewhere in the network.

Extraction uses named source columns, checks the source ArrDel15 flag against the signed-minute threshold wherever available, and preserves one row per matching source record. No averaging, resampling or deduplication is applied. In this extract no rows have overlapping cancellation/diversion flags and each cancellation has a recorded reason. The source files use local HHMM scheduled times. A 2400 value, if encountered, is mapped to hour 00 on the reported flight date.

## Reproduce

From the project root with Python 3.11 or later, run the commands below. The first downloads about 338 MiB to a reusable cache, streams the national CSVs, and creates the reduced file and manifest. The second checks the shipped extract, date coverage and field invariants.

```sh
python scripts/prepare_data.py
python -m unittest discover -s tests -p test_data.py -v
```

Pass `--cache PATH` to reuse locally downloaded ZIPs named `2024-01.zip` through `2024-12.zip`. Pass `--output PATH` to write a second copy for comparison. BTS may update historical releases. Use the monthly archive fingerprints to identify the exact source version analyzed here.

For an independent row-by-row audit against the original archives, run the command below after fetching or caching all months. It reads the BTS binary late-arrival indicator, reconstructs the expected eight display fields, and checks every retained row in source order.

```sh
python tests/check_raw_archives.py --cache PATH
```
