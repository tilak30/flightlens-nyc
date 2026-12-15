"""Reproduce the numerical claims printed in the final report and talk."""
import csv
import gzip
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AIRPORTS = ("EWR", "JFK", "LGA")

def summarize(rows):
    counts = Counter(r["outcome"] for r in rows)
    n = sum(counts.values())
    k = counts["ontime"] + counts["late"]
    recorded = counts["late"] + counts["cancelled"] + counts["diverted"]
    delay = sorted(int(r["delay"]) for r in rows if r["outcome"] in ("late", "ontime"))
    def quantile(p):
        if not delay:
            return None
        index = (len(delay)-1)*p
        low = int(index)
        return delay[low]+(index-low)*(delay[min(low+1,len(delay)-1)]-delay[low])
    return dict(n=n,k=k,late=counts["late"],ontime=counts["ontime"],
                cancel=counts["cancelled"],divert=counts["diverted"],
                unknown=counts["unknown"],recorded=recorded,cr=100*counts["late"]/k if k else None,
                dr=100*recorded/n if n else None,median=quantile(.5),p90=quantile(.9))

def get_findings():
    with gzip.open(ROOT/"data/flights.csv.gz","rt",newline="") as handle:
        rows=list(csv.DictReader(handle))
    year={a:summarize([r for r in rows if r["origin"]==a]) for a in AIRPORTS}
    jan={a:summarize([r for r in rows if r["origin"]==a and r["date"].startswith("2024-01")]) for a in AIRPORTS}
    aug3={a:summarize([r for r in rows if r["origin"]==a and r["date"]=="2024-08-03"]) for a in AIRPORTS}
    def select(test):
        return summarize([r for r in rows if test(r)])
    data=dict(total=summarize(rows),year=year,jan=jan,aug3=aug3,
              dl_event=select(lambda r:r["carrier"]=="DL" and "2024-07-19"<=r["date"]<="2024-07-23"),
              dl_year=select(lambda r:r["carrier"]=="DL"),
              jan16=select(lambda r:r["date"]=="2024-01-16"),
              six=select(lambda r:r["hour"]=="6"),
              seven_pm=select(lambda r:r["hour"]=="19"),
              destinations=len({r["dest"] for r in rows}),carriers=len({r["carrier"] for r in rows}),
              service_days=len({r["date"] for r in rows}))
    data["jan_excluding_16"] = {
        airport: select(lambda r: r["origin"] == airport and r["date"].startswith("2024-01")
                        and r["date"] != "2024-01-16")
        for airport in AIRPORTS
    }
    data["dl_outside"] = select(
        lambda r: r["carrier"] == "DL" and not "2024-07-19" <= r["date"] <= "2024-07-23"
    )
    data["ord_ua"] = {
        a: select(lambda r: r["origin"] == a and r["dest"] == "ORD" and r["carrier"] == "UA")
        for a in ("EWR", "LGA")
    }
    data["ord"]={a:select(lambda r:r["origin"]==a and r["dest"]=="ORD") for a in ("EWR","LGA")}
    data["jan16_weather_cancellations"]=sum(r["date"]=="2024-01-16" and r["outcome"]=="cancelled" and r["cancel_code"]=="B" for r in rows)
    window=[r for r in rows if r["date"]=="2024-01-16" and r["origin"] in {"EWR","LGA"}]
    data["jan16_ewr_lga"]=summarize(window)
    data["jan16_ewr_lga_weather_cancellations"]=sum(r["outcome"]=="cancelled" and r["cancel_code"]=="B" for r in window)
    data["july19_carrier_cancellations"]=sum(r["date"]=="2024-07-19" and r["outcome"]=="cancelled" and r["cancel_code"]=="A" for r in rows)
    data["dl_window_carrier_cancellations"] = sum(
        r["carrier"] == "DL" and "2024-07-19" <= r["date"] <= "2024-07-23"
        and r["outcome"] == "cancelled" and r["cancel_code"] == "A" for r in rows
    )
    data["national"]=sum(m["national_rows"] for m in json.loads((ROOT/"data/manifest.json").read_text())["months"])
    return data

if __name__=="__main__":
    print(json.dumps(get_findings(),indent=2))
