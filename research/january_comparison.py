"""Reproduce January airport contrasts with matched calendar-day blocks."""
from csv import DictReader
from gzip import open as open_gzip
from itertools import combinations
import json
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
AIRPORTS = ("EWR", "JFK", "LGA")
PAIRS = tuple(combinations(range(len(AIRPORTS)), 2))
MEASURES = ("disruption", "completed_late")
DAYS = 31
REPLICATES = 20000
SEED = 202401
DISRUPTED = {"late", "cancelled", "diverted"}
COMPLETED = {"late", "ontime"}


def daily_counts():
    counts = [[0] * (4 * len(AIRPORTS)) for _ in range(DAYS)]
    offsets = {airport: 4 * i for i, airport in enumerate(AIRPORTS)}
    with open_gzip(ROOT / "data/flights.csv.gz", "rt", newline="") as stream:
        for row in DictReader(stream):
            day, airport = row["date"], row["origin"]
            if not day.startswith("2024-01-") or airport not in offsets:
                continue
            day_counts = counts[int(day[-2:]) - 1]
            outcome = row["outcome"]
            offset = offsets[airport]
            day_counts[offset] += outcome in DISRUPTED
            day_counts[offset + 1] += 1
            day_counts[offset + 2] += outcome == "late"
            day_counts[offset + 3] += outcome in COMPLETED
    if any(not row[i] for row in counts for i in range(1, len(counts[0]), 2)):
        raise ValueError("January contrasts require scheduled and completed flights at each airport each day.")
    return counts


def gaps(rows):
    totals = tuple(map(sum, zip(*rows)))
    return {
        (f"{AIRPORTS[a]}-{AIRPORTS[b]}", measure): 100 * (
            totals[4 * a + 2 * m] / totals[4 * a + 2 * m + 1]
            - totals[4 * b + 2 * m] / totals[4 * b + 2 * m + 1]
        )
        for a, b in PAIRS for m, measure in enumerate(MEASURES)
    }


def intervals(rows, block_days, *, circular=True):
    rng = Random(SEED)
    by_contrast = {key: [] for key in gaps(rows)}
    for _ in range(REPLICATES):
        sample = []
        while len(sample) < len(rows):
            start = rng.randrange(len(rows) if circular else len(rows) - block_days + 1)
            take = min(block_days, len(rows) - len(sample))
            sample.extend(rows[(start + step) % len(rows)] for step in range(take))
        for key, value in gaps(sample).items():
            by_contrast[key].append(value)
    for values in by_contrast.values():
        values.sort()
    return {
        key: [round(values[int(q * (len(values) - 1))], 4) for q in (0.025, 0.975)]
        for key, values in by_contrast.items()
    }


def comparison():
    counts = daily_counts()
    observed = gaps(counts)
    circular = intervals(counts, 3)
    moving = intervals(counts, 3, circular=False)
    focal = ("EWR-JFK", "disruption")
    pairs = {}
    for (pair, measure), value in observed.items():
        pairs.setdefault(pair, {})[measure] = {
            "gap_pp": round(value, 4),
            "interval_pp": circular[pair, measure],
            "noncircular_interval_pp": moving[pair, measure],
        }
    return {
        "period": "2024-01",
        "comparison": "EWR minus JFK scheduled-flight disruption",
        **pairs[focal[0]][focal[1]],
        "block_days": 3,
        "replicates": REPLICATES,
        "confidence_level": 0.95,
        "sensitivity_interval_pp": {str(days): intervals(counts, days)[focal] for days in (1, 7)},
        "pairwise": pairs,
    }


if __name__ == "__main__":
    print(json.dumps(comparison(), indent=2))
