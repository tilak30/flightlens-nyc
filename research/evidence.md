# Evidence behind FlightLens

## Related work and design decisions

| Prior work | What it established | FlightLens decision and tradeoff |
|---|---|---|
| U.S. Bureau of Transportation Statistics, *Airline On-Time Statistics and Delay Causes* [1] | BTS already publishes delayed, cancelled and diverted shares. A flight arriving at least 15 minutes late meets its arrival delay threshold. BTS allocates delay minutes among broad cause categories. | Use the same threshold and preserve the underlying outcome counts. Pair two rates on one axis to show how including cancellations and diversions changes comparisons. The inclusive disruption rate is a project-defined measure. |
| Heer and Moritz, *Mosaic*, and UW Interactive Data Lab’s *Flight Delays* example [2, 3] | Mosaic supports linked queries at scale. Its flight example uses BTS records and cross-filters histograms of departure time, arrival delay and distance. | Linking makes it easy to narrow a question, but a delay histogram alone cannot represent cancelled flights. FlightLens links the histogram back to the schedule denominator and an airport-specific reference. |
| Cleveland and McGill, *Graphical Perception* [4] | Experiments on quantitative judgments motivated using shared positions and grouped dot charts. Their findings address visual comparison accuracy. | Use common-scale dots for two closely spaced rates and show numerical values. A map of three airports would encode location but make close rate comparisons difficult. The experiment gives a reason for the mark choice; the usability of this interface still requires testing. |
| Shneiderman, *The Eyes Have It* [5] | The task taxonomy includes overview, filtering, relating and detail retrieval. | A reader can inspect the year, select a date window, compare cohorts and inspect underlying counts. Keeping a stable reference avoids moving the baseline when the reader selects a spike. |
| NIST/SEMATECH, *Histogram* [6] | Relative frequency makes each cohort’s bin counts sum to one. The distribution displays shape and tail behavior that a single center cannot convey. | Compare completed flights with common bins and percentages, preserving early arrivals and identifying open-ended tail groups. Median and P90 provide values that binning alone cannot resolve. Unequal cohort sizes still require visible counts. |
| Fleurquin, Ramasco and Eguiluz, *Systemic delay propagation in the US airport network* [7] | The authors modeled delay propagation through aircraft rotations, flight connections and airport congestion using US network data. A downstream delay can have an upstream origin. | A storm at a departure airport and a late arrival at its destination need separate evidence. The event drawer supplies a source and its geographic scope. An airport baseline describes usual experience without estimating a runway or weather effect. |

The contribution is an inspectable comparison of reliability definitions. A reader can follow the same flight selection from completed-arrival lateness through cancelled and diverted services, then inspect the distribution of delays and the evidence behind an unusual date. The domain work already supports outcome summaries and interactive cross-filtering. The specific addition here is tracing denominators, tail severity and event evidence together for scheduled NYC-area departures.

## Event evidence and geographic scope

The catalogue contains five purposively selected, dated examples from carrier or FAA records. Entries cover winter weather, carrier technology failure and summer traffic management. An unlabelled spike can still be important. A date match establishes when the events overlapped. Direct attribution to a particular flight would require linked operational records identifying that event. BTS's cause categories can span multiple events and initiating circumstances [1, 8].

| Local dates in 2024 | Source and documented event | Permissible reading for NYC departures |
|---|---|---|
| Jan 16 | FAA advisory 032 says snow or ice prompted ground-delay programs for EWR and LGA [E1]. | The two airports faced arrival restrictions. The same advisory describes JFK's stop as carrier-requested. Apply the weather annotation only to EWR/LGA. |
| Jul 19–23 | Delta's SEC disclosure attributes roughly 7,000 cancellations throughout its network to the July 19 outage over five days [E2]. | The carrier confirms the network effect. Compare DL-reported departures at the three study airports with a reference period. The disclosure provides no NYC-specific attribution or count. Regional affiliates have their own reporting-carrier codes. |
| Aug 3 | FAA advisory 096 documents programs at EWR, JFK and LGA to manage severe-weather operations and expected surface/gate congestion [E3]. | The advisory confirms restrictions on inbound traffic serving the three airports. An unusually bad departure day may coexist with other constraints. |
| Aug 8 | FAA advisory 067 explicitly ties EWR's program to low ceilings. The same advisory describes regional rain associated with Debby [E4]. | Use EWR for the event. Forecast possibilities at JFK/LGA in this advisory do not document active programs there. |
| Aug 18 | FAA advisory 169 reported storm-related ground stops at JFK and LGA. It separately identified gate constraints for United/affiliates at Newark [E5]. | Converting 0000 UTC on Aug 19 to 20:00 EDT on Aug 18 places the observation on the correct local date. The thunderstorm annotation applies to JFK/LGA only. |

The FAA defines a ground-delay program as metering flights at their departure point while they await arrival at the named airport [9]. Thus a confirmed program at Newark can directly concern a flight headed **to** Newark. Its effect on an outbound Newark flight would need another link, such as a documented late inbound aircraft. Distinguishing these directions protects the interpretation of the departure dashboard. Daily time windows are coarser than the individual advisories.

### Local evidence for two spikes

On January 16, 760 of 799 reported departures from EWR and LGA were disrupted (95.12%). Among 223 cancellations, 179 carried code B for weather, 34 code A for air carrier and 10 code C for the national aviation system [11]. Weather accounted for 80.27% of cancellations in this two-airport cohort. NOAA station observations independently recorded 1.7 inches of snowfall at Newark and 2.0 inches at LaGuardia that day [12]. Those three records answer different questions about the spike. NOAA observed snow at the airports, FAA linked inbound controls to snow or ice, and carriers attributed specific outbound cancellations to weather. The broad code also allows weather elsewhere along the route. An estimate of the fraction caused by this particular storm would require incident-level linkage.

Across the three airports, Delta's reporting code DL accounted for 886 scheduled departures on July 19–23. Of these, 398 arrived late, 289 were cancelled and four diverted, yielding a disruption rate of 77.99%. All 289 cancellations carried the air-carrier code [11]. Delta attributed network-wide losses to the technology outage in its SEC disclosure [E2]. Neither data source identifies precisely which NYC departures the outage affected.

Run `python research/check_event_counts.py` from the repository root to reproduce the counts for all five event scopes. Each record is filtered by the inclusive date range and the listed airports and carriers. The airport-day weather values are point observations and use standard units from NOAA's Daily Summaries.

## Airport normalization

An airport's own reference asks how unusual a day was **for that airport**. An absolute percentage answers a different question about the share of scheduled flights disrupted. Comparing both avoids treating a generally busy or disruption-prone departure airport as unusual on every date. Calculate the reference as a ratio of total disruptions to scheduled flights over the designated reference period. Averaging unweighted daily percentages would give a quiet day the same influence as a busy one. Neither operation adjusts for route mix, time of day, runway use or weather.

The FAA's historic EWR capacity study identifies weather, runway configuration and the balance of arrival and departure demand as determinants of achievable throughput [10]. Use this to motivate a within-airport baseline. Inferring capacity from a simple runway count would require evidence that FlightLens does not collect. The historic study's throughput values do not describe the 2024 sample.

## References

1. U.S. Bureau of Transportation Statistics. *Airline On-Time Statistics and Delay Causes*. [BTS comparison tool](https://www.transtats.bts.gov/ot_delay/). [Reporting-carrier field dictionary](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ).
2. J. Heer and D. Moritz. *Mosaic: An Architecture for Scalable & Interoperable Data Views*. IEEE Transactions on Visualization and Computer Graphics, 2024. DOI 10.1109/TVCG.2023.3327189. [Author publication](https://idl.uw.edu/papers/mosaic).
3. University of Washington Interactive Data Lab. *Flight Delays*. Mosaic + Framework. [Interactive example](https://idl.uw.edu/mosaic-framework-example/flight-delays).
4. W. S. Cleveland and R. McGill. *Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods*. Journal of the American Statistical Association 79(387), 531–554, 1984. [DOI](https://doi.org/10.1080/01621459.1984.10478080).
5. B. Shneiderman. *The Eyes Have It: A Task by Data Type Taxonomy for Information Visualizations*. Proceedings of the IEEE Symposium on Visual Languages, 336–343, 1996. [Author paper](https://www.cs.umd.edu/~ben/papers/Shneiderman1996eyes.pdf).
6. NIST/SEMATECH. *e-Handbook of Statistical Methods*, §1.3.3.14, Histogram. [Methods and normalization](https://www.itl.nist.gov/div898/handbook/eda/section3/eda33e.htm).
7. P. Fleurquin, J. J. Ramasco and V. M. Eguiluz. *Systemic delay propagation in the US airport network*. Scientific Reports 3, 1159, 2013. [Published article](https://doi.org/10.1038/srep01159). [Author manuscript](https://arxiv.org/abs/1301.1136).
8. U.S. Bureau of Transportation Statistics. *Airline On-Time Performance and Causes of Flight Delays*. [Delay cause categories](https://www.bts.gov/explore-topics-and-geography/topics/airline-time-performance-and-causes-flight-delays).
9. Federal Aviation Administration. *Ground Delay Program*. [FAA program description](https://www.fly.faa.gov/ais/Help/ais_message_help.html).
10. Federal Aviation Administration. *Newark Liberty International Airport Capacity Profile*, 2014. [FAA capacity study](https://www.faa.gov/sites/faa.gov/files/airports/planning_capacity/profiles/EWR-Airport-Capacity-Profile-2014.pdf).
11. U.S. Bureau of Transportation Statistics. *On-Time Reporting*, cancellation codes. [Reporting directive](https://www.bts.gov/topics/airlines-and-airports/number-14-time-reporting).
12. NOAA National Centers for Environmental Information. *Daily Summaries*, January 16, 2024, stations USW00014732, USW00094789 and USW00014734, snowfall in inches. [Station observations](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00014732,USW00094789,USW00014734&startDate=2024-01-16&endDate=2024-01-16&dataTypes=SNOW,PRCP&units=standard&includeStationName=true&format=json).

### Contemporary operational records

- **E1.** FAA Air Traffic Control System Command Center. January 16, 2024, advisory 032. [Operations plan](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=01162024&advn=32&facId=ATCSCC&title=ATCSCC+ADVZY+032+DCC+01%2F16%2F2024+OPERATIONS+PLAN&titleDate=01%2F16%2F2024).
- **E2.** Delta Air Lines, Inc. Form 8-K, Item 7.01. August 8, 2024. [SEC disclosure](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm).
- **E3.** FAA Air Traffic Control System Command Center. August 3, 2024, advisory 096. [Operations plan](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=08032024&advn=96&facId=ATCSCC&title=ATCSCC+ADVZY+096+DCC+08%2F03%2F2024+OPERATIONS+PLAN&titleDate=08%2F03%2F2024).
- **E4.** FAA Air Traffic Control System Command Center. August 8, 2024, advisory 067. [Operations plan](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=08082024&advn=67&facId=ATCSCC&title=ATCSCC+ADVZY+067+DCC+08%2F08%2F2024+OPERATIONS+PLAN&titleDate=08%2F08%2F2024).
- **E5.** FAA Air Traffic Control System Command Center. August 18, 2024, advisory 169. [Operations plan](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=08182024&advn=169&facId=ATCSCC&title=ATCSCC+ADVZY+169+DCC+08%2F18%2F2024+OPERATIONS+PLAN&titleDate=08%2F18%2F2024).
