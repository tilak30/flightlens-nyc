"""Rebuild the published event cohorts from the bundled flight records."""

from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    events = json.loads((ROOT / "assets" / "events.json").read_text())
    by_event = {event["id"]: Counter() for event in events}
    with gzip.open(ROOT / "data" / "flights.csv.gz", "rt", newline="") as source:
        for record in csv.DictReader(source):
            for event in events:
                if not (event["start"] <= record["date"] <= event["end"]):
                    continue
                if record["origin"] not in event["airports"]:
                    continue
                if event["carriers"] and record["carrier"] not in event["carriers"]:
                    continue
                counts = by_event[event["id"]]
                counts["scheduled"] += 1
                counts[record["outcome"]] += 1
                if record["outcome"] == "cancelled":
                    counts[record["cancel_code"] or "uncoded"] += 1

    columns = ("scheduled", "late", "diverted", "cancelled", "A", "B", "C", "D", "uncoded")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["event", *columns])
    for event_id, counts in by_event.items():
        writer.writerow([event_id, *(counts[col] for col in columns)])


if __name__ == "__main__":
    main()
