# FlightLens final submission

Tilak Bhansali · CS-GY 6313 Information Visualization · Section A · Professor Raz Saremi  
Final Project · December 17, 2026

## What to upload

- [ ] Upload the final report PDF. Its cover carries the course, section, instructor, project title, student name, and date. Update the date if submitting on a different day.
- [ ] Upload the revised ZIP with the dashboard, complete reduced data, requirements, tests, and README. Extract it and run `python app.py` from the project folder. Open the localhost address in the README. Internet access is only necessary for opening external evidence links.
- [ ] Upload the presentation PDF if the final dropbox requests slides. The posted final instructions list a deck and describe the short video as optional. Follow any later instructor directions for the same final dropbox.
- [ ] If including a recording, submit a single demo that shows this FlightLens version and runs 2–5 minutes. The previously submitted recording runs 8:02 and ends with EWR vs JFK to ORD. The revised report and slides use EWR vs LGA to ORD. Use only a matching video or the current screenshots in the deck.
- [ ] Confirm classmates or graders have the intended access before relying on a private URL. The downloadable ZIP works independently of GitHub and the hosted site.

## Reviewer requests

| Request | Response to verify |
|---|---|
| Explain where events came from | The report and `research/evidence.md` describe the curated FAA and carrier source catalogue, its selection limits, and what dates and geographic scope tell us. |
| Qualify the January ranking | The report and dashboard give the observed +0.40 pp gap and a −2.94 to +3.80 pp paired three-day-block interval. `research/january_comparison.py` reproduces the comparison. |
| Justify the small airport ranking | The three airports define the NYC study scope. The annotation carries the key result and the ranking offers a carrier breakdown. |
| Show events in the timeline | Dated event markers and ranges link the plot to evidence with the source, applicable airport or carrier, and date window. |
| Show details on demand | Filters, data tables, and Methods open when needed. The larger timeline and heatmap views remain available. |
| Improve the heatmap | The new palette separates the lower ranges more clearly. Missing and excluded cells use distinct encodings, and exact counts are available in the table. |
| Use one version of the project | FlightLens is the project name on the report, slides and code. The published build and archived code use the same dashboard files. |
| Expand related work | The report compares its two denominators with published BTS on-time performance measures and explains how visualization research informed the design. |

## Check before submitting

Run `python -m unittest discover -s tests -v`, `node --test tests/metrics.test.mjs`, and `python research/january_comparison.py`. The README also explains how to run the optional browser checks. In the browser, open **Explore January**, select an event on the timeline, expand the heatmap, and pin EWR and LGA to ORD. Open the report and deck after upload to confirm both render.

## Final review against the rubric

| Criterion | Evidence in the final package |
|---|---|
| Problem and data (15) | Report pp. 2 and 4 state the tasks, scope, denominators, preprocessing, and reporting limitations. |
| Visualization (25) | Report p. 5 and the live charts show the shared ranking scale, annotated timeline, revised heatmap ramp, and exact-value tables. |
| Implementation (20) | The offline app bundles its data. Python and JavaScript suites, browser workflows, and the rerunnable bootstrap provide verification. |
| Interaction (10) | Click an airport, brush a date range, open the Methods details, expand a view, and pin two cohorts. |
| Innovation (10) | Compare the consequences of using different denominators, and distinguish the measured outcomes from the evidence about why a spike occurred. |
| Literature (10) | Report pp. 3 and 10 connect DOT/BTS, interactive flight analysis, and graphical perception to the design. |
| Presentation (10) | The 10-slide deck uses captures from this dashboard. Oral and demo delivery are assessed using the material actually submitted. |

The 31-day January series limits inference about airport reliability in other periods. The accessibility audit covers automated checks in the tested desktop and mobile states. There is no completed human usability study.
