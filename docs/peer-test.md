# FlightLens peer test

Use the shipped dashboard with two or three people who have not seen the project. Allow about 10–12 minutes per person. Give each person the three tasks below, in order, starting from Reset. Ask them to think aloud. Record their first answer and the number of hints before discussing the result. Let them skip any task. Start a timer for each task if you want to report duration. Read each prompt without explaining which controls to use.

## Tasks for the participant

1. **Compare the rankings.** Show January. Which airport has the highest completed-flight late share? Which has the highest recorded-disruption share? Explain what happens to a canceled flight in the two measures. Find the underlying counts for one airport.
2. **Investigate an unusual day.** Inspect Newark on August 8. Record its disruption rate, its reference rate and their difference in percentage points. What does the linked evidence establish about the event, and what can it tell you about a particular departing flight?
3. **Inspect a delay tail.** Over the full year, compare Newark and LaGuardia departures to Chicago O’Hare (ORD). Use the delay distribution and its exact values to identify the cohort with the higher 90th percentile. How would you explain that value to a traveler? Find how many completed flights contribute to each distribution.

## Observer sheet

For each participant use an anonymous identifier. Keep personal information out of the public repository. If the person chooses a different date or destination, record it so the answer can be verified from the same state.

| Participant / task | Airport, carrier, destination and dates | First answer and path taken | Hints | Correct / partial / unable | Observed difficulty |
|---|---|---|---:|---|---|
| P1 / 1 | | | | | |
| P1 / 2 | | | | | |
| P1 / 3 | | | | | |
| P2 / 1 | | | | | |
| P2 / 2 | | | | | |
| P2 / 3 | | | | | |
| P3 / 1 | | | | | |
| P3 / 2 | | | | | |
| P3 / 3 | | | | | |

## Evaluating the answers

- In January, JFK has the highest completed-flight late share (23.34%). EWR has the highest recorded disruption (26.12%). Newark has 9,442 eligible completions and 10,176 scheduled departures. A cancellation contributes to the disruption numerator and all-scheduled denominator. It has no completed arrival delay.
- At Newark on August 8, 204 of 347 departures were disrupted (58.79%). Its full-year reference is 31,562 of 128,979 (24.47%). The difference is +34.32 percentage points. The FAA reported a Newark arrival-flow restriction due to low cloud ceilings. Linking it to a particular outbound flight would require additional operational evidence.
- For ORD, Newark has P90 +64 minutes (5,942 eligible flights) and LaGuardia +52 minutes (10,697). Approximately 90% of eligible Newark arrivals at ORD were no more than 64 minutes late. The percentile excludes canceled, diverted and unknown-delay records.
- Have each participant suggest one change. Record the observation, resulting design decision, and how a repeat test verified the change. Record a duration only if you actually timed the task.

## Report the results

For each task, report the number who completed it without hints, the number who needed help, and one observation that informed a design decision. With a small convenience sample, give counts and observed behavior. Summarize the results without recording names or contact information. If a change is made afterward, describe which version each person tested.
