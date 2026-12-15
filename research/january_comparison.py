"""Estimate the EWR–JFK January disruption gap by resampling matched date blocks."""
from collections import defaultdict
from csv import DictReader
from datetime import date, timedelta
from gzip import open as open_gzip
import json
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
AIRPORTS = ("EWR", "JFK")
DAYS = 31
REPLICATES = 20000
SEED = 202401
DISRUPTED = {"late", "cancelled", "diverted"}


def daily_counts():
    counts = defaultdict(lambda: [0, 0, 0, 0])
    days = [date(2024, 1, 1) + timedelta(days=i) for i in range(DAYS)]
    offsets = {airport: 2 * i for i, airport in enumerate(AIRPORTS)}
    with open_gzip(ROOT / "data/flights.csv.gz", "rt", newline="") as stream:
        for row in DictReader(stream):
            day, airport = row["date"], row["origin"]
            if not day.startswith("2024-01-") or airport not in offsets:
                continue
            offset = offsets[airport]
            counts[day][offset] += int(row["outcome"] in DISRUPTED)
            counts[day][offset + 1] += 1
    result = [tuple(counts[day.isoformat()]) for day in days]
    if any(not ewr_n or not jfk_n for _, ewr_n, _, jfk_n in result):
        raise ValueError("January must contain a matched service day for both airports.")
    return result


def gap(rows):
    ewr_disrupted, ewr_n, jfk_disrupted, jfk_n = map(sum, zip(*rows))
    return 100 * (ewr_disrupted / ewr_n - jfk_disrupted / jfk_n)


def interval(rows, block_days):
    rng = Random(SEED)
    draws = []
    for _ in range(REPLICATES):
        sample = []
        while len(sample) < len(rows):
            start = rng.randrange(len(rows))
            take = min(block_days, len(rows) - len(sample))
            sample.extend(rows[(start + step) % len(rows)] for step in range(take))
        draws.append(gap(sample))
    draws.sort()
    return [round(draws[int(q * (len(draws) - 1))], 4) for q in (0.025, 0.975)]


def comparison():
    counts = daily_counts()
    return {
        "period": "2024-01",
        "comparison": "EWR minus JFK scheduled-flight disruption",
        "gap_pp": round(gap(counts), 4),
        "interval_pp": interval(counts, 3),
        "block_days": 3,
        "replicates": REPLICATES,
        "confidence_level": 0.95,
        "sensitivity_interval_pp": {str(days): interval(counts, days) for days in (1, 7)},
    }


if __name__ == "__main__":
    print(json.dumps(comparison(), indent=2))
