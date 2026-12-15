# FlightLens

An interactive study of 414,759 reported U.S. domestic departures from Newark, JFK and LaGuardia in 2024. It follows one question from the airport rankings into the flight records. Does the answer change when cancelled and diverted flights count?

[Open the live dashboard](https://tilak30.github.io/flightlens-nyc/) · [Final report](deliverables/FlightLens_Final_Report.pdf) · [Presentation slides](deliverables/FlightLens_Presentation.pdf) · [Live demo walkthrough](communications/FlightLens_Demo_Walkthrough.md)

[Approved proposal](deliverables/FlightLens_Final_Project_Proposal_Tilak_Bhansali.pdf) · [Evaluation and performance](docs/evaluation.md) · [Submission checklist](docs/submission-checklist.md)

## Run the dashboard

Unzip the submission or clone the repository. Open a terminal in the folder containing `app.py`. The dependencies are Python 3.11+ and a modern browser with JavaScript enabled. The ZIP includes the full reduced dataset and runs offline.

```sh
git clone https://github.com/tilak30/flightlens-nyc.git
cd flightlens-nyc
```

Start the local server from either copy.

```sh
python app.py
```

Open **http://127.0.0.1:8050/** in a current Chrome, Edge, Firefox or Safari browser with JavaScript enabled. Use `python3` on systems that provide that command. The standard-library server serves the bundled data. No account, API key, pip installation or internet connection is needed to explore the dashboard locally. Official event-source links open online. If port 8050 is busy, run `python app.py --port 8052` and open the matching port. Press Ctrl+C to stop.

## Explore five questions in the dashboard

1. **Compare two definitions in January.** Choose **Explore January** above the shared filters. Sort the airport ranking by each measure and open **Ranking and outcome counts**. EWR changes from the lowest late share among eligible completions (20.38%) to the highest disruption share among scheduled flights (26.12%). The observed EWR–JFK disruption gap is +0.40 percentage points. The paired-day-block 95% interval spans −2.94 to +3.80 pp, so the data do not establish a durable gap. Select Newark’s row to follow its flights through the other views while the ranking keeps the other airports in sight.
2. **Normalize a spike.** Reset, select EWR and the August 3 date, then show **Difference from airport baseline (pp)**. The day had 183 disruptions in 305 departures (60.00%). Newark's flight-weighted annual rate was 24.47%, a difference of +35.53 percentage points. The date filter uses the reported flight date. The hour filter uses scheduled local departure time.
3. **Investigate the evidence.** Select the January 16 snow-and-ice event. Its airport scope is Newark and LaGuardia. Carriers reported weather for 179 of 223 outbound cancellations there. The FAA advisory describes restrictions on inbound traffic. Select the July Delta case to see how the evidence differs for a carrier-wide event.
4. **Compare a route.** Reset, set destination ORD and airport EWR, and pin the cohort as A. Switch the airport to LGA, keeping ORD, then pin B. Both medians are early. The 90th-percentile arrival delays are +64 and +52 minutes respectively.
5. **Read an hour precisely.** On a narrow screen, expand **Filter flights** to enter dates or a scheduled hour. Select a month and hour in the heatmap. Use the adjacent table for its denominator and the date/hour inputs for the same action from a keyboard. Reset restores the initial analysis.

## Design and scope

The four coordinated views use a paired-dot ranking, a daily timeline, a month-by-hour heatmap and aligned percentage histograms. Each view has an equivalent data table. Each airport's annual reference uses the same carrier, destination and hour filters. For multi-airport selections, each day's traffic counts determine the weights. An annual reference answers “unusual for this airport?” Changes in runway capacity, weather and schedule composition require other evidence.

The data preparation script uses Python to extract and validate the source records. The browser decompresses the bundled data, stores the analysis columns in typed arrays, and recomputes the linked views when filters change. GitHub Pages serves the same HTML, CSS, JavaScript, and data files.

## Repository guide

| Location | Contents |
| --- | --- |
| `app.py`, `index.html`, `ui/` | Local Python server and browser application |
| `data/` | Complete reduced dataset, source URLs, SHA-256 fingerprints, data dictionary and rebuild instructions |
| `assets/events.json`, `research/` | Five sourced event windows, literature comparisons and scope checks |
| `scripts/prepare_data.py`, `scripts/benchmark.mjs` | Rebuild the BTS subset and measure aggregation at three input sizes |
| `tests/`, `docs/review.md` | Statistical, source and browser verification with exact reproduction commands |
| `communications/` | Report and slide generation, reproducible numerical findings, and speaker notes |
| `docs/media/`, `docs/peer-test.md` | Dashboard screenshots and three tasks for a peer evaluation |
| `deliverables/` | Final report, presentation slides and approved proposal |

## Check the results

```sh
python -m unittest discover -s tests -v
python communications/findings.py
python research/january_comparison.py
python research/check_event_counts.py
```

With Node 18 or newer installed, run `node --test tests/metrics.test.mjs` for browser metric regression tests and `node scripts/benchmark.mjs` to reproduce the scale benchmark. The [submission checklist](docs/submission-checklist.md) maps the final package to the reviewer feedback. Source-file reconciliation and browser interaction tests are documented in [the verification record](docs/review.md). For the data source, field definitions and extraction details, see [the data dictionary](data/README.md).

Tilak Bhansali · NYU Tandon School of Engineering · CS-GY 6313 Information Visualization · Fall 2026
