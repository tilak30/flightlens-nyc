"""Rebuild the 2024 FlightLens subset from 12 official BTS monthly ZIPs."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import shutil
import tempfile
import time
import urllib.request
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINS = {"EWR", "JFK", "LGA"}
SOURCE_PREFIX = "https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_"
SOURCE_FIELDS = (
    "FlightDate", "Origin", "Reporting_Airline", "Dest", "CRSDepTime", "ArrDelay",
    "Cancelled", "Diverted", "CancellationCode", "ArrDel15",
)
OUTPUT_FIELDS = ("date", "origin", "carrier", "dest", "hour", "delay", "outcome", "cancel_code")


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def get_archive(cache, month):
    path = cache / f"2024-{month:02d}.zip"
    url = f"{SOURCE_PREFIX}{month}.zip"
    if path.exists():
        if not zipfile.is_zipfile(path):
            raise ValueError(f"Invalid cached ZIP {path}. Remove it and rerun.")
        return path
    for attempt in range(3):
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=cache, delete=False) as target:
                temp = Path(target.name)
                with urllib.request.urlopen(url, timeout=90) as stream:
                    shutil.copyfileobj(stream, target)
            if not zipfile.is_zipfile(temp):
                raise ValueError(f"BTS returned an invalid ZIP for month {month}")
            temp.replace(path)
            return path
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)


def integer(raw):
    """BTS exports whole minutes/flags as decimal strings such as '-13.00'."""
    if not raw:
        return None
    whole, _, fraction = raw.partition(".")
    if fraction.strip("0"):
        raise ValueError(f"Expected a whole number, got {raw!r}")
    return int(whole)


def scheduled_hour(raw):
    time_value = integer(raw)
    if time_value == 2400:
        return 0
    if time_value is None or not 0 <= time_value <= 2359 or time_value % 100 >= 60:
        raise ValueError(f"Invalid scheduled departure time {raw!r}")
    return time_value // 100


def classify(cancelled, diverted, delay):
    if cancelled not in (None, 0, 1) or diverted not in (None, 0, 1):
        raise ValueError(f"Invalid flight outcome flags: {cancelled}, {diverted}")
    if cancelled == 1:
        return "cancelled"
    if cancelled == 0 and diverted == 1:
        return "diverted"
    if cancelled != 0 or diverted != 0 or delay is None:
        return "unknown"
    return "late" if delay >= 15 else "ontime"


def process_month(path, month, writer, totals):
    counts = Counter()
    origins = Counter()
    days = set()
    with zipfile.ZipFile(path) as archive:
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(csv_names) != 1:
            raise ValueError(f"Expected one source CSV in {path}")
        with archive.open(csv_names[0]) as binary, io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream)
            header = next(rows)
            positions = [header.index(name) for name in SOURCE_FIELDS]
            origin_col = positions[1]
            for row in rows:
                counts["national_rows"] += 1
                if row[origin_col] not in ORIGINS:
                    continue
                day, origin, carrier, dest, clock, raw_delay, c_flag, v_flag, code, late_flag = (row[i] for i in positions)
                if not day.startswith(f"2024-{month:02d}-") or not carrier or not dest:
                    raise ValueError(f"Incomplete record or date outside expected month: {day}, {carrier}, {dest}")
                if day not in days:
                    date.fromisoformat(day)
                    days.add(day)
                delay, cancelled, diverted = integer(raw_delay), integer(c_flag), integer(v_flag)
                outcome = classify(cancelled, diverted, delay)
                if outcome in ("late", "ontime"):
                    if late_flag and integer(late_flag) != int(outcome == "late"):
                        raise ValueError(f"ArrDel15 inconsistent with signed ArrDelay: {day} {origin}")
                if cancelled == 1 and diverted == 1:
                    counts["overlapping_cancel_divert_flags"] += 1
                if code and code not in ("A", "B", "C", "D"):
                    raise ValueError(f"Unexpected BTS cancellation code {code!r}")
                if cancelled == 1 and not code:
                    counts["missing_cancellation_code"] += 1
                if outcome not in ("late", "ontime"):
                    delay = None
                writer.writerow((day, origin, carrier, dest, scheduled_hour(clock), delay, outcome, code if cancelled == 1 else ""))
                totals[outcome] += 1
                origins[origin] += 1
    if set(origins) != ORIGINS or not days:
        raise ValueError(f"Missing expected airport or month from {path}")
    return {
        "month": month, "url": f"{SOURCE_PREFIX}{month}.zip",
        "archive_bytes": path.stat().st_size, "archive_sha256": digest(path),
        "national_rows": counts["national_rows"], "retained_rows": sum(origins.values()),
        "origins": dict(sorted(origins.items())), "dates": len(days),
        "overlapping_cancel_divert_flags": counts["overlapping_cancel_divert_flags"],
        "missing_cancellation_code": counts["missing_cancellation_code"],
    }


def rebuild(cache, output):
    cache.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    totals = Counter()
    months = []
    with tempfile.TemporaryDirectory(dir=output) as stage_dir:
        stage = Path(stage_dir)
        reduced = stage / "flights.csv.gz"
        with reduced.open("wb") as binary, gzip.GzipFile(fileobj=binary, filename="", mode="wb", compresslevel=6, mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(OUTPUT_FIELDS)
                for month in range(1, 13):
                    summary = process_month(get_archive(cache, month), month, writer, totals)
                    months.append(summary)
                    print(f"2024-{month:02d}  {summary['retained_rows']:,} NYC departures", flush=True)
        manifest = {
            "source": "Bureau of Transportation Statistics, Reporting Carrier On-Time Performance (1987-present)",
            "year": 2024, "origins": sorted(ORIGINS), "months": months,
            "national_rows": sum(m["national_rows"] for m in months), "retained_rows": sum(totals.values()),
            "outcomes": {k: totals[k] for k in ("ontime", "late", "cancelled", "diverted", "unknown")},
            "csv_gzip_bytes": reduced.stat().st_size, "csv_gzip_sha256": digest(reduced),
        }
        if sum(m["dates"] for m in months) != 366:
            raise ValueError("The NYC subset does not cover all 366 dates of 2024.")
        manifest_path = stage / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        reduced.replace(output / reduced.name)
        manifest_path.replace(output / manifest_path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache" / "flightlens" / "2024",
                        help="Directory for the 12 cached official BTS ZIP files named 2024-MM.zip")
    parser.add_argument("--output", type=Path, default=ROOT / "data", help="Destination for flights.csv.gz and manifest.json")
    args = parser.parse_args()
    rebuild(args.cache, args.output)
