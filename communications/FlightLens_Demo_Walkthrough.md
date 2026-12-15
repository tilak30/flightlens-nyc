# FlightLens live dashboard demo

**Target recording length: 4 minutes 50 seconds.** Start with the dashboard already loaded at 100% browser zoom. Use the widescreen layout if available. Read the quoted lines aloud and follow the on-screen instructions silently.

[Open FlightLens](https://tilak30.github.io/flightlens-nyc/)

## 0:00–0:37 · The question and the two rates

**On screen.** Start at the top. Point to the two rate cards and the scheduled-departure count.

> Hi, I’m Tilak Bhansali. This is FlightLens. I used more than 414,000 reported domestic departures from JFK, LaGuardia and Newark in 2024 to ask what makes an airport look reliable. The blue rate asks how often a completed flight arrived at least fifteen minutes late. The rust rate asks how often any scheduled flight was late, cancelled or diverted. A cancellation enters the second rate, because the traveler was still scheduled to fly. These are two different questions about the same flights.

## 0:37–1:29 · The January comparison

**On screen.** Click **Explore January**. Point to Newark’s circle and diamond and the interval below the chart. Open **Ranking and outcome counts** briefly. Use **Group by → Carrier** to show the breakdown, then leave it for the reset.

> In January, Newark had the lowest late share among completed flights, at 20.38 percent. Its disruption share was 26.12 percent, narrowly the highest of the three. The exact counts show what changed: 706 cancellations and 28 diversions enter the scheduled-flight measure. The ordering changed in the records. Both Newark–JFK intervals cross zero, so I’d be cautious about expecting that ordering to repeat. I can also group by reporting carrier under the same filters. That gives me a more detailed comparison while keeping the question about New York.

## 1:29–2:18 · Normalize a spike

**On screen.** Click **Reset dashboard**. Open **Filter flights**, select **EWR**, and set both dates to **August 3, 2024**. In the timeline’s **Show** menu, choose **Difference from airport baseline (pp)**. Point to zero and the August 3 readout.

> Now I’ll compare Newark with itself. On August third, 183 of its 305 scheduled departures recorded a disruption. That’s 60 percent. Newark’s full-year reference was 24.47 percent, so the day was 35.53 percentage points above its own baseline. Zero is Newark’s reference under these filters. That answers how unusual the day was for this airport. To test the effect of runway capacity, I’d need runway configuration and traffic data as well.

## 2:18–3:08 · Open the event evidence

**On screen.** Use the event selector under **Evidence** and choose **Jan 16 · Snow and ice at Newark and LaGuardia**. Point to the event dates, cancellation counts, and FAA link. Keep the dashboard visible.

> I use the event markers to find the source behind a spike. On January sixteenth, the FAA documented snow and ice restrictions on arrivals into Newark and LaGuardia. FlightLens shows departures from those airports. Carriers coded 179 of 223 outbound cancellations as weather-related. Those records give me evidence about the event and about the cancellations. Connecting one departure to an inbound restriction would take a record that links the two. The events are five documented examples. Other large spikes remain open questions.

## 3:08–3:28 · Show the heatmap

**On screen.** Reset. Scroll to **Which departure hours stand out?** Hover over a dark evening cell. Point to the six ranges, then use the reset in the next step.

> Here I can scan months and scheduled hours together. Darker cells mean more disruption. Hatching marks hours with zero flights. Hovering or opening the table gives me the exact count behind the color.

## 3:28–4:23 · Pin two cohorts for Chicago

**On screen.** Reset. Open **Filter flights**. Set **Destination → ORD** and **Airport → EWR**. In the delay distribution click **Pin current as A**. Change **Airport → LGA**, keeping ORD, and click **Pin current as B**. Point to both P90 labels.

> Finally, I’ll compare completed flights to Chicago O’Hare. I’ll pin Newark as A and LaGuardia as B. Both median arrivals were early. At the ninetieth percentile, Newark was 64 minutes late and LaGuardia was 52 minutes late. For Newark, about nine in ten eligible arrivals were no more than 64 minutes late. These groups include different schedules and carrier mixes, so I read this as a comparison of what travelers experienced on the route.

## 4:23–4:50 · Close

**On screen.** Leave the two distributions visible. Stop after the last line.

> FlightLens makes three things visible together: which flights count, how unusual a day was for its airport, and how severe the delay could be for flights that arrived. The same filters, counts and source links let a reader reproduce each finding. Thank you.

## Before recording

- Rehearse the clicks once with a timer. If you are behind at 3:30, skip hovering on the heatmap and go directly to the ORD pins.
- In the recording, pause briefly when the January intervals, the August baseline, and the two P90 values are visible.
- If the live site is slow, use the same dashboard locally with `python app.py`. Start recording after the totals have loaded.

## Questions you may get after the demo

- **Why a date-block interval?** Flights on the same day share operational conditions. I resampled matched days in short blocks and checked alternate block choices. Both Newark–JFK intervals cross zero.
- **Why three airports?** Those are the origins in the traveler’s NYC-area comparison. Grouping by reporting carrier adds detail while keeping the same geography.
- **Did weather cause this particular cancellation?** The cancellation code gives a broad category. Attributing a particular departure to a specific traffic restriction would require operational records that link them.
- **What does the performance number measure?** It measures aggregation after parsing, with the same airport and carrier counts at larger row counts. Browser rendering and network loading were outside that measurement.
