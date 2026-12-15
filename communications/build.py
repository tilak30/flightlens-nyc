"""Rebuild the final report and slide PDFs from the verified local data.

Run 'python communications/build.py' from the repository root after making
the captures listed in docs/media. The application itself has no dependency
on the report-authoring packages.
"""
from pathlib import Path
import json
from findings import get_findings, AIRPORTS
from layout import Sheet, link, INK, TEAL, MUTED, FAINT, PAPER, WHITE

ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/"docs/media"
OUT=ROOT/"deliverables"
OUT.mkdir(exist_ok=True)
A=get_findings()
T=A["total"]
E=json.loads((ROOT/"assets/events.json").read_text())
J=json.loads((ROOT/"assets/january-comparison.json").read_text())
JAN_RANGE=f"-{abs(J['interval_pp'][0]):.2f} to +{J['interval_pp'][1]:.2f} pp"
REPO="https://github.com/tilak30/flightlens-nyc"
LIVE="https://tilak30.github.io/flightlens-nyc/"
BENCH=json.loads((ROOT/"docs/benchmark.json").read_text())["benchmark"]
F=lambda n:f"{n:,}"
R=lambda n:f"{n:.2f}%"
LATE_BLUE = "#176684"
DISRUPTION_RUST = "#a3441e"
BASELINE_INK = "#20394a"
TITLE="Comparing the reliability of domestic flights departing NYC-area airports"
COURSE="CS-GY 6313 Information Visualization · Section A"
DUE_DATE="December 17, 2026"
SOURCES=[
 ("1", "U.S. Bureau of Transportation Statistics. Reporting Carrier On-Time Performance (1987–present). 2024 monthly archives and field definitions.", "Field dictionary", "https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ"),
 ("2", "U.S. Bureau of Transportation Statistics. Airline On-Time Statistics and Delay Causes. Public comparison interface.", "BTS tool","https://www.transtats.bts.gov/ot_delay/"),
 ("3", "J. Heer and D. Moritz (2024). Mosaic: An Architecture for Scalable &amp; Interoperable Data Views. IEEE Transactions on Visualization and Computer Graphics. The Flight Delays example uses BTS records.", "Mosaic and interactive examples","https://idl.uw.edu/papers/mosaic"),
 ("4", "W. S. Cleveland and R. McGill (1984). Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods. JASA 79(387), 531–554.", "Journal article","https://doi.org/10.1080/01621459.1984.10478080"),
 ("5", "B. Shneiderman (1996). The Eyes Have It: A Task by Data Type Taxonomy for Information Visualizations. IEEE Symposium on Visual Languages, 336–343.", "Author’s paper","https://www.cs.umd.edu/~ben/papers/Shneiderman1996eyes.pdf"),
 ("6", "NIST/SEMATECH. e-Handbook of Statistical Methods, §1.3.3.14, Histogram. Relative-frequency normalization and distribution shape.", "Methods","https://www.itl.nist.gov/div898/handbook/eda/section3/eda33e.htm"),
 ("7", "P. Fleurquin, J. J. Ramasco and V. M. Eguíluz (2013). Systemic delay propagation in the US airport network. Scientific Reports 3, 1159.", "Journal article","https://doi.org/10.1038/srep01159"),
 ("8", "FAA Air Traffic Control System Command Center (Jan 16, 2024). Advisory 032, operations plan. EWR and LGA arrival restrictions.", "Operational record",E[0]["sourceUrl"]),
 ("9", "Delta Air Lines, Inc. (Aug 8, 2024). Form 8-K, Item 7.01. Carrier disclosure on its July 19 technology outage and five-day recovery.", "SEC filing",E[1]["sourceUrl"]),
 ("10", "FAA Air Traffic Control System Command Center (Aug 3, 2024). Advisory 096, operations plan for the New York airports.", "Operational record",E[2]["sourceUrl"]),
 ("11", "U.S. Department of Transportation, Office of Aviation Consumer Protection. Air Travel Consumer Report, March 2024. January operating-carrier tables 1A, 3, 4 and 6A.", "Consumer report","https://www.transportation.gov/sites/dot.gov/files/2024-04/March%202024%20ATCR_1.pdf"),
 ("12", "U.S. Bureau of Transportation Statistics. Airline On-Time Performance and Causes of Flight Delays. Scope of the five reported delay categories.", "Delay definitions","https://www.bts.gov/explore-topics-and-geography/topics/airline-time-performance-and-causes-flight-delays"),
]
def sub(s,y,title,body,size=11):
    s.label(48,y,title,12.5,TEAL)
    return s.p(48,y+22,516,body,size,16.6)+16

def report():
    s=Sheet(OUT/"FlightLens_Final_Report.pdf",(612,792),"FlightLens | Final Project Report")
    s.n=1
    s.rect(0,0,612,15,TEAL)
    s.label(48,64,"FINAL PROJECT REPORT",12,TEAL)
    s.p(45,132,516,"FlightLens",56,68,INK,"Serif")
    s.p(48,216,495,TITLE,23,32,INK)
    s.line(48,329,564,329,FAINT,1)
    y=357
    for k,v in [("Author","Tilak Bhansali"),("Institution","New York University, Tandon School of Engineering"),
                ("Course",COURSE),("Instructor","Raz Saremi, Ph.D."),
                ("Assignment","Final Project"),("Term","Fall 2026"),("Submission date",DUE_DATE)]:
        s.label(48,y,k,10,MUTED);s.label(172,y-2,v,12,INK,"Body");y+=34
    s.rect(48,618,516,79,PAPER)
    s.p(64,632,484,"Newark had the smallest late-arrival share among January completions. Including cancellations and diversions put its disruption rate just 0.40 percentage points above JFK’s.",13,20,INK,"Serif")
    s.finish()

    y=s.page("01   /   Introduction and motivation","What does “reliable” mean to a traveler?")
    y=s.p(48,y,516,"A passenger whose flight is cancelled never enters an arrival-delay histogram. Yet a person booking a ticket cares about whether the flight arrives as scheduled. This distinction can change an airport comparison. FlightLens follows both outcomes through a common set of flights and makes the choice of denominator visible.",11.5,18)+21
    y=sub(s,y,"Audience and use","A traveler can compare service to a shared destination and inspect the spread of arrival times. A local transportation reporter can investigate whether an unusually disruptive day coincided with an independently documented event. Both readers need to see how many scheduled flights stand behind a percentage.")
    y=s.table(48,y,[112,202,202],[
      ("Visual task","User question","How the system answers"),
      ("Compare groups","Does an airport or carrier change rank when cancelled and diverted flights count?","Sort the same groups under two measures. Open the counts to recover each numerator and denominator."),
      ("Investigate a spike","How unusual was a day for this airport? What operational record covers it?","Read the raw rate and its difference from a full-year airport baseline. Check the event’s dates, scope and cancellation codes."),
      ("Compare delay tails","Do two origins serving the same destination expose travelers to different severe delays?","Pin two airport cohorts with the same destination and dates. Compare their median and 90th percentile on shared bins."),
    ],size=9.3,pad=7)
    y=sub(s,y+22,"Why the tasks need linked views","A rank reveals an ordering, a timeline reveals a particularly disruptive day and a histogram shows what happened to flights that arrived. Linking the selections lets readers carry a question from one view to the next while keeping the year and the reference values in sight.")
    s.finish()

    y=s.page("02   /   Related work","What earlier tools explain","Federal on-time reports distinguish gate performance, cancellations and reasons for delay. FlightLens asks how those distinctions change a comparison of departure airports.")
    y=s.table(48,y,[123,195,198],[
      ("Source","What it contributes","Decision or tradeoff in FlightLens"),
      ("DOT consumer report [11]","For January 2024, Table 1A ranks operating carriers by on-time arrivals. Table 6A ranks cancellations against the scheduled flights. Tables 3 and 4 separate gate arrivals from departures by airport and hour.","FlightLens groups flights by origin and scheduled departure hour. Its late outcome uses arrival delay at the destination. Two marks per airport bring the completed and scheduled denominators onto one scale."),
      ("BTS on-time statistics [1, 2, 12]","BTS uses a 15-minute arrival threshold. Its delay-cause categories include carrier, extreme weather, national aviation system, security and late-arriving aircraft.","The extract keeps the cancellation code but omits delay-cause minutes. FlightLens can count weather-coded cancellations. Identifying the incident behind a late arrival takes additional evidence."),
      ("Mosaic and its Flight Delays example [3]","Mosaic links queries across views. The UW example cross-filters BTS delay, time and distance distributions.","FlightLens also links filters. It brings the schedule denominator back into view when examining a histogram of completed flights."),
      ("Perception [4] and interaction [5]","Cleveland and McGill studied elementary perceptual judgments. Shneiderman described overview, filtering and details-on-demand tasks.","Paired marks use position on the same quantitative scale. Date selection keeps the full-year timeline visible so a spike retains context."),
      ("NIST histogram guidance [6]","Relative frequencies support comparisons of distributions with unequal sample sizes. The chosen bins influence apparent shape.","FlightLens fixes the bins across cohorts and labels their sample sizes. Exact median and P90 values supplement the binned display."),
      ("U.S. delay propagation model [7]","Fleurquin and colleagues modeled how disruption can propagate through aircraft and connections across the network.","An inbound restriction can affect outbound flights indirectly. An event card therefore states the scope of the source beside local counts."),
    ],size=9.2,pad=6)
    y=sub(s,y+18,"Why the denominator matters","A table of on-time arrivals can answer a traveler who expects to reach the gate. Keeping cancellations in view also answers a traveler deciding whether to book the flight.",10.7)
    s.finish()

    y=s.page("03   /   Data and preprocessing","One row per reported scheduled flight")
    y=s.p(48,y,516,f"The 12 BTS reporting-carrier files for 2024 contain {F(A['national'])} U.S. flight records. Filtering the origin to John F. Kennedy International (JFK), LaGuardia (LGA) and Newark Liberty International (EWR) leaves {F(T['n'])} departures over {A['service_days']} dates, covering {A['carriers']} reporting carriers and {A['destinations']} destinations [1].",11.5,17.5)+17
    y=sub(s,y,"Processing and validation","Each monthly ZIP supplies a flight-level CSV. The preparation script retains the local flight date, origin, destination, reporting carrier, scheduled departure hour, signed arrival delay, outcome and cancellation code. It keeps the reported local schedule for a cancelled flight. Using the published signed arrival delay preserves early arrivals and avoids subtracting clock times across time zones.",10.7)
    y=s.table(48,y,[133,71,312],[
     ("Outcome","2024 flights","Assignment rule, in precedence order"),
     ("Cancelled",F(T['cancel']),"Cancellation flag is set. Retain the reported cancellation reason."),
     ("Diverted",F(T['divert']),"Diversion flag is set after excluding cancellations."),
     ("Late completion",F(T['late']),"Valid arrival delay of 15 minutes or longer, after excluding both flags."),
     ("Other completion",F(T['ontime']),"Valid arrival delay below 15 minutes, including early arrivals."),
     ("Unknown",F(T['unknown']),"Remaining scheduled record without a classified outcome."),
    ],size=9.7,pad=5)
    y=sub(s,y+18,"Two rates with different denominators",f"<b>Completed late</b> = {F(T['late'])} late arrivals ÷ {F(T['k'])} eligible completions = {R(T['cr'])}. <b>Recorded disruption</b> = {F(T['recorded'])} cancellations, diversions or late arrivals ÷ {F(T['n'])} scheduled departures = {R(T['dr'])}. The categories are mutually exclusive. Unknowns stay in the scheduled denominator, making the second rate a lower bound if outcomes are missing.",10.7)
    s.finish()

    y=s.page("04   /   Visual design","Four views for four judgments")
    y=s.p(48,y,516,"The paired marks and the daily timeline answer the first two questions directly. A heatmap helps readers find recurring patterns before they inspect the spread of delays in detail.",11,17)+11
    y=s.image(MEDIA/"ranking-january.png",48,y,516,145,crop=(0.015,0.32,0.99,0.70))
    y=s.p(48,y+7,516,"Figure 1. January airports sorted by the late-arrival share. Newark has the leftmost circle and the rightmost diamond. The values at right make its narrow disruption lead over JFK visible.",9,13,MUTED)+14
    y=s.table(48,y,[110,406],[
      ("View","Encoding, interaction and alternative considered"),
      ("Paired ranks","A circle and diamond share one axis. The three rows retain the study’s NYC origins. Their values show a small gap a rank alone would hide. Selecting an airport preserves the other rows as context."),
      ("Timeline","Position encodes day and rate or difference in percentage points. A label identifies the peak within the selected dates. Brushing retains the full year as context. Date fields offer the same selection by keyboard."),
      ("Month × hour","Month and hour form the axes. Sequential lightness reveals patterns. Out-of-scope cells are gray. Hatching marks hours inside the selection with no scheduled flights. Cell details give exact counts."),
      ("Delay distribution","Aligned A/B rows share signed-minute bins and a frequency scale. Separated end bins retain extreme delays. The median and P90 have different line styles and direct labels. A single mean would hide the tail."),
    ],size=9.1,pad=5)
    y=sub(s,y+16,"Reading without color","The two ranking measures have distinct shapes, values and outcome counts. The timeline’s zero line marks the airport reference. A persistent readout gives each selected day’s numerator, denominator and signed difference. Every view exposes a data table. Native filters provide keyboard alternatives to clicking marks or brushing.",10.5)
    s.finish()

    y=s.page("05   /   Implementation and verification","A local, reproducible system")
    y=s.p(48,y,516,"The submission includes the reduced flight records, so the dashboard starts without fetching national archives or requesting a key. Python handles data preparation and local serving. The browser computes the selected groups from the bundled records.",11.3,17.5)+18
    y=s.table(48,y,[120,396],[
      ("Layer","Implementation and purpose"),
      ("Prepare","scripts/prepare_data.py processes the twelve BTS archives. The manifest records each source URL, SHA-256 fingerprint, national row count and retained row count."),
      ("Distribute","data/flights.csv.gz contains one compact row per retained flight. assets/events.json carries event windows, source links, affected airports and carrier scope."),
      ("Interact","app.py serves the project over local HTTP. The browser reads the compressed CSV, filters the records and updates the four views. Pinned cohorts retain their own settings."),
      ("Audit","communications/findings.py recomputes printed results from the bundled rows. The automated tests check event, data and numerical behavior. Each chart includes its underlying tabular values."),
    ],size=9.5,pad=7)
    y=sub(s,y+18,"Airport normalization","Each airport’s reference equals its full-year disruptions divided by its full-year scheduled flights under the chosen carrier, destination and hour. For a pooled day, FlightLens weights these airport-specific rates by that day’s selected airport flight counts. The normalized value is the observed daily rate minus this reference, in percentage points. Selecting a shorter date interval preserves the full-year reference.",10.6)
    y=sub(s,y,"Verification","An independent check matched all eight retained fields against the original monthly archives. Nine Chromium workflows covered the January reversal, date brushing, airport baselines, pinned ORD cohorts, empty results, chart expansion and tooltip behavior. Independent SQL checked the displayed counts and rates.",10.3)
    y=sub(s,y,"Reproduce the analysis","Extract the submission ZIP, open its root directory in a terminal, and run <b>python app.py</b>. Open <b>http://127.0.0.1:8050</b> in a modern browser. Run <b>python -m unittest discover -s tests</b> for the Python test suite. The README documents data regeneration and additional checks.",10.6)
    s.finish()

    y=s.page("06   /   Results","Newark and JFK were close on disruptions")
    y=s.p(48,y,516,"Across the full year, LaGuardia had the lowest rate under both definitions, followed by JFK and Newark. Narrowing the dashboard to January changed that conclusion about Newark.",11.5,18)+16
    rows=[("Origin","2024 completed late","2024 disruption","Jan completed late","Jan disruption")]
    for a in AIRPORTS:
        yr,j=A["year"][a],A["jan"][a]
        rows.append((a,R(yr["cr"]),R(yr["dr"]),R(j["cr"]),R(j["dr"])))
    y=s.table(48,y,[66,119,110,119,102],rows,size=10.5,pad=8)
    j=A["jan"]["EWR"]
    y=sub(s,y+17,"What changed at Newark",f"Choose January 1–31, all carriers and all destinations. Newark had {F(j['late'])} late arrivals among {F(j['k'])} valid completions, the smallest late share of the three airports. Adding {F(j['cancel'])} cancellations and {F(j['divert'])} diversions put its disruption rate at {R(j['dr'])}, the highest of the three. These 734 departures enter both the disruption numerator and its denominator.",10.8)
    sensitivity=A["jan_excluding_16"]
    rival_gap=j["dr"]-A["jan"]["JFK"]["dr"]
    y=sub(s,y,"Does one storm day explain the reversal?",f"Newark’s January disruption share led JFK by only {rival_gap:.2f} percentage points. Omitting January 16, the region’s most disrupted day, still puts Newark lowest for completed-flight lateness ({R(sensitivity['EWR']['cr'])}) and highest for disruption ({R(sensitivity['EWR']['dr'])}, versus {R(sensitivity['JFK']['dr'])} at JFK and {R(sensitivity['LGA']['dr'])} at LaGuardia).",10.3)
    y=sub(s,y,"How uncertain is the EWR–JFK gap?",f"The observed difference was +{J['gap_pp']:.2f} pp. Across 20,000 resamples of matched three-day blocks, the 95% percentile interval was {JAN_RANGE}. One- and seven-day blocks also gave intervals spanning zero. This estimates sensitivity to daily variation in a January-like period. The observed January totals are known. See research/january_comparison.py.",10.3)
    y=sub(s,y-5,"Time of day and delay tails","Across the year, 11.39% of 06:00 departures were disrupted (3,173/27,849), compared with 33.24% at 19:00 (8,655/26,041). Carrier, route and season mix can differ by hour. For Chicago O’Hare (ORD), Newark and LaGuardia medians were 5 and 11 minutes early. Their arrival P90s were 64 and 52 minutes late, based on 5,942 and 10,697 eligible flights.",10.3)
    s.finish()

    y=s.page("07   /   Results and event attribution","What can explain a spike?")
    base=A["year"]["EWR"];aug=A["aug3"]["EWR"]
    y=s.p(48,y,516,f"On August 3, {aug['recorded']} of {aug['n']} Newark departures recorded a disruption ({R(aug['dr'])}). Newark’s full-year rate was {R(base['dr'])}. Selecting the normalized timeline puts the same day <b>{aug['dr']-base['dr']:.2f} percentage points above</b> its own reference. The FAA documented traffic-management programs at all three airports that day [10].",11.4,17.4)+13
    y=s.image(MEDIA/"timeline-normalized.png",48,y,516,158,crop=(0.014,0.26,0.991,0.80))
    y=s.p(48,y+4,516,"Figure 2. Zero marks the airport baseline. Circles anchor single-day evidence to observed values, and shaded windows mark multi-day events.",8.6,12.5,MUTED)+15
    y=sub(s,y,"January 16  /  A large spike with weather evidence",f"January 16 had the highest regionwide disruption share of the year, {F(A['jan16']['recorded'])}/{F(A['jan16']['n'])} ({R(A['jan16']['dr'])}). Of {A['jan16']['cancel']} cancellations across the three origins, {A['jan16_weather_cancellations']} were weather-coded. The FAA named snow and ice in its restrictions on arrivals at EWR and LGA [8]. Those two airports accounted for 760 disruptions among 799 departures, including 179 weather-coded cancellations. The cancellation field supports an outcome-level weather classification. The advisory identifies the event and its direction.",10.4)
    de=A["dl_event"]
    y=sub(s,y,"July 19–23  /  A documented carrier outage",f"Across the three airports, {de['recorded']} of {de['n']} Delta-reported departures were disrupted ({R(de['dr'])}), including {de['cancel']} cancellations, {de['late']} late completions and {de['divert']} diversions. Delta attributed about 7,000 cancellations across its network to the July 19 outage [9]. Each of the 289 local cancellations carries the broad carrier code. The filing does not identify which NYC flight records correspond to that outage.",10.4)
    s.finish()

    y=s.page("08   /   Limitations and conclusion","What the evidence supports")
    y=sub(s,y,"Population and comparison","BTS reporting coverage limits the population to scheduled domestic legs from three origins during 2024. International flights and passenger outcomes fall outside this dataset. Comparisons by route still mix schedules, carriers and aircraft.",10.9)
    y=sub(s,y,"Reading an airport baseline","The annual baseline includes the day under study and may hide seasonality. Future comparisons could use seasonal or leave-one-week-out references. Testing runway capacity would require configuration, weather and arrival traffic data.",10.9)
    y=sub(s,y,"Evidence and uncertainty","Five examples from FAA advisories and Delta’s SEC filing provide context for selected spikes. Estimating how an inbound restriction affected outbound flights requires aircraft rotations and the timing of the restrictions.",10.9)
    y=sub(s,y,"Formative evaluation","Two course reviewers assessed the earlier demo. One found the views intuitive and asked how events were found. The other flagged the small January gap, dense layout and weak heatmap contrast. The revision gives event sources, a paired-day-block interval, larger chart views and details on demand. A first-time user study remains future work.",10.6)
    first,_,last=BENCH
    y=sub(s,y,"Performance","Chromium displayed the dashboard in 0.51 seconds locally. Nine airport changes took a median 50 ms, and automated desktop and mobile axe checks reported zero violations in the tested states. The aggregation kernel took "+f"{first['median_ms']:.1f} ms median ({first['p95_ms']:.1f} ms p95) at {F(first['flights'])} rows and {last['median_ms']:.1f} ms ({last['p95_ms']:.1f} ms p95) at {F(last['flights'])} repeated rows. The stress test excludes loading and rendering.",10.6)
    y=sub(s,y,"Conclusion","Newark changed rank when the January measure included cancellations and diversions. Its gap with JFK remained uncertain. On the Chicago route, both Newark and LaGuardia had early medians, and Newark had the longer upper delay tail.",10.9)
    s.finish()

    y=s.page("09   /   References","Sources and reproducibility")
    for i,desc,l,u in SOURCES:
        s.label(48,y+2,f"[{i}]",9,TEAL)
        y=s.p(77,y,487,desc+"  "+link(l,u)+".",9.1,13.4)+7
    s.line(48,y+3,564,y+3)
    y=s.p(48,y+14,516,"The UW "+link("Flight Delays demonstration","https://idl.uw.edu/mosaic-framework-example/flight-delays")+" illustrates Mosaic’s coordinated views. BTS provides the "+link("monthly source archives","https://www.transtats.bts.gov/PREZIP/")+". The submission ZIP includes the reduced data, implementation, source manifest, complete event catalogue and reproduction instructions. "+link("Versioned GitHub repository",REPO)+"  /  "+link("Live dashboard",LIVE)+"  /  "+link("Evaluation",REPO+"/blob/main/docs/evaluation.md")+".",9.6,14.4)
    s.finish()
    s.save()


def big(s,x,y,value,label,w=400,color=TEAL):
    bottom=s.p(x,y,w,value,45,54,color,"Serif")
    return s.p(x,bottom+4,w,label,18,26,INK)

def slides():
    s=Sheet(OUT/"FlightLens_Presentation.pdf",(960,540),"FlightLens | Final presentation")
    s.n=1
    s.rect(0,0,960,13,TEAL)
    s.label(48,63,"NYU TANDON  /  FINAL PROJECT",15,TEAL)
    s.p(45,130,865,"FlightLens",76,90,INK,"Serif")
    s.p(50,235,840,"Comparing the reliability of domestic flights departing NYC-area airports",30,41,INK)
    s.label(50,372,"Tilak Bhansali",22,TEAL)
    s.label(50,417,COURSE,16,MUTED,"Body")
    s.label(50,449,"Raz Saremi, Ph.D.    /    Fall 2026    /    "+DUE_DATE,15,MUTED,"Body")
    s.slidefinish()
    y=s.slide("A cancelled flight has no arrival delay","01   /   The traveler’s question")
    big(s,48,162,R(T["cr"]),f"late arrivals among {F(T['k'])} valid completions",color=LATE_BLUE)
    big(s,512,162,R(T["dr"]),f"recorded disruptions among {F(T['n'])} scheduled departures",color=DISRUPTION_RUST)
    s.p(48,365,825,"A traveler booking a seat faces both possibilities. Including cancelled and diverted flights can change which airport appears most reliable.",23,32,INK,"Serif")
    s.slidefinish()
    y=s.slide("The 2024 flight records","02   /   Data and method")
    big(s,48,153,F(T["n"]),"reported scheduled departures from JFK, LGA and EWR",440)
    s.p(525,155,386,"12 monthly BTS files<br/>366 service dates<br/>14 reporting carriers<br/>119 destinations",23,38,INK)
    s.line(48,337,912,337)
    s.p(48,362,843,"Each flight contributes one outcome. A late arrival is at least 15 minutes behind schedule. Only completed, non-diverted flights with signed delay values enter the delay distribution.",19,28,MUTED)
    s.slidefinish()
    y=s.slide("The FlightLens dashboard","03   /   Live demonstration")
    s.image(MEDIA/"overview.png",48,127,557,350)
    s.p(635,166,263,"Start with the full year. Select “Explore January” to investigate what happens to Newark when cancellations count.",21,31,INK)
    s.p(635,331,264,"Select an airport row to filter the other views. The two other airports stay visible for comparison.",16.5,24,MUTED)
    s.slidefinish()
    y=s.slide("Newark’s January rank depended on the measure","04   /   Definition sensitivity")
    s.image(MEDIA/"ranking-january.png",48,143,541,324)
    s.p(618,144,290,"20.38%",35,47,LATE_BLUE,"Serif")
    s.p(618,197,290,"late among completed flights, the smallest airport share.",17.3,25,INK)
    s.p(618,278,290,"26.12%",35,47,DISRUPTION_RUST,"Serif")
    s.p(618,329,290,"disrupted among scheduled flights. JFK was close at 25.72%.",17.3,25,INK)
    s.p(618,402,287,f"95% date-block interval for EWR minus JFK<br/>{JAN_RANGE}",15,20,MUTED)
    s.slidefinish()
    y=s.slide("Newark’s August 3 disruption spike","05   /   Within-airport comparison")
    s.image(MEDIA/"timeline-normalized.png",48,161,551,310)
    s.p(630,151,276,"60.00%",35,47,DISRUPTION_RUST,"Serif")
    s.p(630,201,273,"183 disruptions in 305 scheduled departures.",17.3,25,INK)
    s.p(630,281,283,"+35.53 pp",35,47,BASELINE_INK,"Serif")
    s.p(630,334,279,"above Newark’s 24.47% full-year reference.",17.3,25,INK)
    s.slidefinish()
    y=s.slide("What the event evidence can establish","06   /   Attributing spikes")
    s.label(48,150,"JANUARY 16  /  WEATHER",15,TEAL)
    s.p(48,190,397,"179 of 223",33,43,INK,"Serif")
    s.p(48,252,397,"Newark and LaGuardia cancellations were weather-coded. The FAA documented snow and ice restrictions on arrivals into both airports.",19,29,INK)
    s.label(517,150,"JULY 19–23  /  DELTA",15,TEAL)
    s.p(517,190,385,f"{A['dl_window_carrier_cancellations']} of {A['dl_event']['cancel']}",33,43,INK,"Serif")
    s.p(517,252,390,"Delta-reported NYC cancellations carried the broad air-carrier code. Delta confirmed the outage across its network. Individual BTS records do not identify the incident.",19,29,INK)
    s.p(48,434,850,link("BTS cancellation codes","https://www.bts.gov/topics/airlines-and-airports/number-14-time-reporting")+"  /  "+link("FAA advisory 032",E[0]["sourceUrl"])+"  /  "+link("Delta Form 8-K",E[1]["sourceUrl"]),14,20,MUTED)
    s.slidefinish()
    y=s.slide("Chicago arrivals had different delay tails","07   /   Matched destination")
    s.image(MEDIA/"distribution-ord.png",48,133,529,342)
    s.p(605,140,305,"+64 min",35,47,TEAL,"Serif")
    s.p(605,192,305,"Newark’s 90th percentile, with a median of 5 minutes early.",17.4,25,INK)
    s.p(605,287,305,"+52 min",35,47,TEAL,"Serif")
    s.p(605,339,305,"LaGuardia’s 90th percentile, with a median of 11 minutes early.",17.4,25,INK)
    s.slidefinish()
    y=s.slide("Evening flights saw more disruption","08   /   Timing")
    s.image(MEDIA/"heatmap.png",48,145,529,325)
    s.p(610,151,297,R(A['six']['dr']),35,46,TEAL,"Serif")
    s.p(610,201,299,"of 27,849 departures scheduled for 06:00–06:59 were disrupted.",17,25,INK)
    s.p(610,291,297,R(A['seven_pm']['dr']),35,46,TEAL,"Serif")
    s.p(610,341,299,"of 26,041 departures scheduled for 19:00–19:59 were disrupted.",17,25,INK)
    s.slidefinish()
    y=s.slide("What FlightLens adds","09   /   Conclusion")
    s.p(48,143,845,"Counting cancellations and diversions moved Newark from the lowest late share to the highest disruption share in the January records. The EWR–JFK gap was 0.40 percentage points and its interval crossed zero.",29,41,INK,"Serif")
    s.line(48,298,912,298)
    s.p(48,326,849,"On the same route to Chicago, Newark’s 90th-percentile arrival delay exceeded LaGuardia’s by 12 minutes even though both medians were early.",20,30,INK)
    s.p(48,424,865,f"Reviewer feedback shaped the redesign. Aggregation took {BENCH[0]['median_ms']:.1f} ms median at 415K rows and {BENCH[-1]['median_ms']:.1f} ms at 1.66M rows (repeated data).",15,21,MUTED)
    s.p(48,470,850,link("Open the live dashboard",LIVE)+"  /  Run locally with python app.py",14,20,MUTED)
    s.slidefinish();s.save()

if __name__=="__main__":
    report()
    slides()
