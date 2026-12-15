# FlightLens live-demo speech

Allow about five minutes, including clicks. Start on slide 1. Keep the dashboard open at its default full-year view. For an offline demo, run `python app.py` from the project folder and open http://127.0.0.1:8050. The bracketed directions are cues for you.

## 0:00–0:55 · Slides 1–3 · Motivation and data

[Show the cover and the two rates.]

“Hi, I’m Tilak Bhansali. Imagine comparing two airports and finding that one has fewer late arrivals. Would you still pick it if it cancelled more flights? That’s the question I wanted FlightLens to answer.

“I used 414,759 scheduled domestic departures from Newark, JFK, and LaGuardia in 2024. The data come from the Bureau of Transportation Statistics. Python prepares the data, and the browser recalculates the charts when I change a filter.

“The blue circle counts arrivals at least 15 minutes late among completed flights with a valid arrival delay. The rust diamond counts late arrivals, cancellations, and diversions among all scheduled departures. I put both marks on the same scale so you can compare them directly.”

## 0:55–1:45 · Slides 4–5 · The January reversal

[Switch to the dashboard. Click **Explore January**, sort by **Disruption**, then open **Ranking and outcome counts**.]

“Here’s what that choice does to the rankings. In January, Newark had the lowest late share among completed flights, at 20.38 percent. Once I count cancellations and diversions, Newark has the highest disruption share, at 26.12 percent. This table shows the difference clearly. There were 706 cancellations and 28 diversions.

“The observed lead over JFK on disruption was 0.40 percentage points. The 95 percent matched date-block interval spans minus 2.94 to plus 3.80 percentage points, so the observed lead does not establish an underlying difference. I also reran the comparison without January 16, the region’s most disrupted day. Newark still had the lowest completed-flight late rate and the highest disruption rate. I can click Newark to filter the other views and still see JFK and LaGuardia on this chart.”

## 1:45–2:35 · Slide 6 · Normalize a spike

[Click **Reset dashboard**. Open **Filter flights**, select **EWR** and set both dates to **August 3, 2024**. In the timeline’s **Show** menu, choose **Difference from airport baseline (pp)**. Click **Expand** for the full-width timeline.]

“One question from my proposal feedback was whether you could normalize the results per airport. This switch compares the airport with its own full-year disruption rate, using the same carrier, destination, and hour filters. The date selection changes the flights I’m examining. The reference still uses the full year.

“On August 3, 183 of Newark’s 305 scheduled departures were disrupted. That’s 60 percent. Newark’s annual reference is 24.47 percent, so the day sits 35.53 percentage points above its baseline. The zero line represents that baseline. We can measure how unusual the day was for Newark. Estimating the effect of its runway configuration would require additional operational data.”

## 2:35–3:22 · Slide 7 · Investigate an event

[Open **Evidence**. Under **Event window**, select **Jan 16 · Snow and ice at Newark and LaGuardia**. Point to the FAA advisory and cancellation counts.]

“The other question was whether specific events explain the spikes. On January 16, the FAA documented snow-and-ice restrictions on arrivals into Newark and LaGuardia. The dashboard shows outbound flights from those airports. Carriers coded 179 of 223 outbound cancellations as weather-related. That gives us evidence that weather contributed to the cancellations. Linking a particular departure to an inbound restriction would require more detailed records.”

[Select **Jul 19 · Delta’s technology outage**.]

“The Delta example shows why I keep the source in view. Delta attributed roughly 7,000 cancellations across its network to the outage. All 289 cancellations at our three origins during the selected window carried a general air-carrier code. That code alone cannot identify the outage for an individual flight.”

## 3:22–4:14 · Slide 8 · Compare the delay tails

[Reset. Open **Filter flights** if needed. Choose **ORD** under Destination and **EWR** under Airport. Click **Pin current as A**. Change Airport to **LGA**, keep ORD, then click **Pin current as B**.]

“Now I’m holding the destination and dates fixed to compare flights to Chicago O’Hare. Both arrival medians were early. Look at the dashed lines for the 90th percentiles. Newark’s was 64 minutes late and LaGuardia’s was 52. About 90 percent of the eligible Newark arrivals were no more than 64 minutes late. I used the same bins and percentage scale for both groups so the different numbers of flights don’t determine the height of the bars.”

## 4:14–5:00 · Slides 9–10 · Heatmap and takeaway

[Reset. Show the month-by-hour heatmap. Hover over **July, 18:00**. Point to **Month and hour counts**.]

“The heatmap lets me see which departure hours repeatedly had high disruption rates. Darker cells indicate higher rates. Here, 1,121 of the 2,086 July departures scheduled in the 6 p.m. hour were disrupted. The count tells me how many flights are behind that shade. Each chart has a table, and I can use the date and hour filters from the keyboard.

“The main finding is that an airport’s ranking can change when cancellations and diversions count. FlightLens shows how that happens, how unusual a spike was for the airport, and how far delays extended among flights that arrived. The results describe the reported domestic flights in 2024. The event sources help explain patterns within that scope.”

## If the professor asks

- **How do you handle several airports at once?** Compute an annual rate for each airport under the same non-date filters. Weight those rates by the number of flights each airport actually contributed on the selected day.
- **Have you ruled out runway capacity as an explanation?** The baseline answers how unusual the day was for each airport. To estimate runway effects, I’d need runway configuration and capacity by time, plus weather and traffic data.
- **Why use a year as the reference?** It makes the comparison stable when the date range changes. A future version could compare against a seasonal reference to see whether that changes which days stand out.
- **How did you check the results?** I ran ten automated tests and used independent SQL calculations to verify the values shown in the browser for the main interactions. I also tested keyboard controls and mobile layouts.

[FAA advisory](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=01162024&advn=32&facId=ATCSCC&title=ATCSCC+ADVZY+032+DCC+01%2F16%2F2024+OPERATIONS+PLAN&titleDate=01%2F16%2F2024) · [Delta Form 8-K](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm)
