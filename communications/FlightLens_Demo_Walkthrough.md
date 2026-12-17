# FlightLens final demo walkthrough

**Target roughly five minutes, including clicks.** Open FlightLens before you start recording and wait for the totals to load. Read the quoted text aloud. The on-screen cues are for you.

[Open FlightLens](https://tilak30.github.io/flightlens-nyc/)

## 0:00–0:40 · Start with the travel question

**On screen** Start on the full-year dashboard. Point to the flight count and then the two rate cards.

> Hi, I’m Tilak Bhansali. If one airport has fewer late arrivals but cancels more flights, which one would you rather fly from? I built FlightLens to explore that question using 414,759 scheduled domestic departures from Newark, JFK, and LaGuardia in 2024. The data come from the U.S. Bureau of Transportation Statistics.
>
> The blue rate asks how many completed flights arrived at least 15 minutes late. The rust rate asks how many scheduled flights were late, canceled, or diverted. That second rate still counts your flight if it never took off.

## 0:40–1:27 · Show where the ranking changes

**On screen** Click **Explore January**. Point to Newark’s blue circle and rust diamond. Open **Ranking and outcome counts**, then point to the intervals below the chart. Briefly switch **Group by → Reporting carrier**.

> In January, Newark had the lowest late-arrival rate, about 20 percent, and the highest disruption rate, about 26 percent. The table shows 706 cancellations and 28 diversions at Newark.
>
> The disruption gap with JFK was only 0.40 percentage points. I resampled blocks of dates because flights share operating conditions. Both Newark–JFK intervals include zero, so I’d be careful about expecting the ranking to repeat. The same comparison works by reporting carrier.

## 1:27–2:15 · Compare Newark with its own baseline

**On screen** Click **Reset dashboard**. Open **Filter flights**. Choose **Airport → EWR** and set both dates to **August 3, 2024**. Under the timeline’s **Show** menu, choose **Difference from airport baseline (pp)**. Point to the zero line and the readout.

> My professor asked how I’d account for airports having different usual disruption rates. Here I’m comparing Newark with itself. On August third, 183 of 305 scheduled departures were disrupted. That’s 60 percent against Newark’s full-year reference of 24.47 percent, or about 35 and a half percentage points higher.
>
> The zero line is Newark’s usual rate under the selected carrier, destination, and hour filters. The reference still uses the full year when I narrow the date range. To estimate a runway effect, I’d need data on runway configuration and traffic.

## 2:15–3:02 · Follow a spike to its source

**On screen** Click the **January 16 event marker** on the timeline and point to the FAA source and cancellation counts. If the marker is hard to select, use **Evidence → Event window → Jan 16 · Snow and ice at Newark and LaGuardia**.

> The other question was what caused these spikes. This January marker opens an FAA advisory documenting snow and ice restrictions on arrivals into Newark and LaGuardia. In the departure records, carriers marked 179 of 223 cancellations at those airports as weather-related.
>
> That gives us evidence about the event and the cancellations. To connect a specific departure to the FAA restriction, I’d need operational records that link them. The markers cover five documented examples. Other spikes still need investigation.

## 3:02–3:25 · Read a heatmap cell

**On screen** Reset. Scroll to **Which departure hours stand out?** Hover over **July at 18:00** and point to the tooltip.

> I can also look for patterns by month and departure hour. Darker cells mean higher disruption rates. Here, 1,121 of 2,086 scheduled departures were disrupted. The tooltip gives me the count behind the color, and the scale stays fixed when I change filters.

## 3:25–4:20 · Compare the Chicago delay tails

**On screen** Reset. Open **Filter flights**. Set **Destination → ORD** and **Airport → EWR**. Click **Pin current as A**. Switch the airport to **LGA**, keep ORD, and click **Pin current as B**. Point to the two P90 labels and the eligible-flight counts.

> Finally, I’m holding the destination fixed. Newark and LaGuardia both had early median arrivals into Chicago O’Hare. But follow the dashed lines. Newark’s 90th percentile was 64 minutes late, compared with 52 minutes for LaGuardia. For Newark, about nine in ten eligible arrivals were no more than 64 minutes late.
>
> Both distributions use the same delay bins and percentage scale. The counts are still visible, so you can see how many eligible flights are behind each comparison.

## 4:20–4:50 · Close on what changed

**On screen** Leave the two pinned distributions visible.

> A peer who tried the dashboard helped me spot where the numbers needed more explanation. I made the baseline tooltip easier to read and moved the eligible-flight counts and plain-language P90 explanation closer to the comparison. The takeaway is that an airport can look better or worse depending on which flights you count and how far into the delay distribution you look. Thanks for watching.

## Timing check

The timestamps are pacing cues. Do one timed run with the clicks. If you’re over five minutes, skip the reporting-carrier switch and read only the first two sentences of the heatmap section. If the live site is slow, run `python app.py` from the extracted project and open the local dashboard before recording.
