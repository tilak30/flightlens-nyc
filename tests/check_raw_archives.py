"""Optional row-by-row reconciliation with all 12 independent BTS source archives."""
import argparse
import csv
import gzip
import io
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(cached_zips, extract):
    # Use BTS's own binary late flag here. The production pipeline uses signed minutes.
    fields = ("Origin", "FlightDate", "Reporting_Airline", "Dest", "CRSDepTime",
              "Cancelled", "Diverted", "ArrDel15", "ArrDelay", "CancellationCode")
    matched = 0
    with gzip.open(extract, "rt", encoding="utf-8") as source:
        actual = csv.DictReader(source)
        for month in range(1, 13):
            with zipfile.ZipFile(cached_zips / f"2024-{month:02d}.zip") as archive:
                member, = [f for f in archive.namelist() if f.lower().endswith(".csv")]
                with archive.open(member) as binary, io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
                    rows = csv.reader(stream)
                    header = next(rows)
                    positions = [header.index(name) for name in fields]
                    for row in rows:
                        if row[positions[0]] not in ("EWR", "JFK", "LGA"):
                            continue
                        origin, day, carrier, dest, clock, cancelled, diverted, late, minutes, reason = (row[i] for i in positions)
                        if cancelled == "1.00":
                            state = "cancelled"
                        elif diverted == "1.00" and cancelled == "0.00":
                            state = "diverted"
                        elif cancelled == diverted == "0.00" and minutes != "" and late in ("0.00", "1.00"):
                            state = "late" if late == "1.00" else "ontime"
                        else:
                            state = "unknown"
                        expected = {
                            "date": day, "origin": origin, "carrier": carrier, "dest": dest,
                            "hour": str(int(clock) // 100 % 24),
                            "delay": str(int(float(minutes))) if state in ("late", "ontime") else "",
                            "outcome": state, "cancel_code": reason if state == "cancelled" else "",
                        }
                        shipped = next(actual, None)
                        if expected != shipped:
                            raise ValueError(f"Mismatch in month {month}, retained row {matched + 1}: {expected} / {shipped}")
                        matched += 1
        if next(actual, None) is not None:
            raise ValueError("The extract contains more records than the matching source rows.")
    return matched


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="Directory of original 2024-MM.zip archives.")
    parser.add_argument("--extract", type=Path, default=ROOT / "data/flights.csv.gz")
    args = parser.parse_args()
    print(f"Reconciled {verify(args.cache, args.extract):,} matching records, in source order, across all eight fields.")
