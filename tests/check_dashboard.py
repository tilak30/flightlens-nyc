"""Independent browser regression check for the release dashboard.

Requires Python Playwright and Chromium; see docs/review.md. The reference values
come from the packaged CSV and standard-library SQL, independently of UI code.
"""

import csv
import gzip
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def quantile(values, fraction):
    if not values:
        return None
    position = (len(values) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    return values[lower] + (position - lower) * (values[upper] - values[lower])


def reference_db():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE flights (date, origin, carrier, dest, hour INTEGER,"
                       " delay INTEGER, outcome, cancel_code)")
    with gzip.open(ROOT / "data/flights.csv.gz", "rt", encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        connection.executemany("INSERT INTO flights VALUES (?,?,?,?,?,?,?,?)",
                               ((*r[:5], int(r[5]) if r[5] else None, *r[6:]) for r in rows))
    return connection


def measures(connection, predicate="1", params=()):
    statement = """SELECT COUNT(*), COUNT(delay), COUNT(CASE WHEN outcome='late' THEN 1 END),
        COUNT(CASE WHEN outcome IN ('late','cancelled','diverted') THEN 1 END)
        FROM flights WHERE """
    n, completed, late, disrupted = connection.execute(statement + predicate, params).fetchone()
    delays = [r[0] for r in connection.execute(
        "SELECT delay FROM flights WHERE delay IS NOT NULL AND " + predicate + " ORDER BY delay", params)]
    return {"total": n, "eligible": completed, "late": 100 * late / completed if completed else None,
            "disruption": 100 * disrupted / n if n else None, "p90": quantile(delays, .9)}


def read_number(text):
    match = re.search(r"[-+]?\d[\d,]*\.?\d*", text.replace("−", "-"))
    if match is None:
        return None
    return float(match.group(0).replace(",", ""))


def close_enough(label, text, expected, precision=None):
    value = read_number(text)
    if value is None or expected is None:
        assert value is expected, (label, text, expected)
        return
    if precision is None:
        match = re.search(r"\d+\.(\d+)", text)
        precision = len(match.group(1)) if match else 0
    assert abs(value - expected) <= 0.500001 * 10 ** -precision, (label, text, expected)


def verify_summary(page, expected):
    page.wait_for_function("(n) => Number(document.querySelector('#total').textContent.replace(/,/g,'')) === n",
                           arg=expected["total"], timeout=15000)
    for key in ("total", "late", "disruption", "p90"):
        close_enough(key, page.locator("#" + key).inner_text(), expected[key])


def set_date(page, selector, value):
    page.locator(selector).fill(value)
    page.locator(selector).dispatch_event("change")


def table(page, panel):
    box = page.locator("#" + panel)
    if not box.evaluate("node => node.open"):
        box.locator("summary").click()
    rows = box.locator("tbody tr")
    rows.first.wait_for(state="attached")
    return rows


def cells(row):
    return row.locator("td").all_text_contents()


def check(page, database):
    page.locator("#workspace").wait_for(state="visible", timeout=45000)
    verify_summary(page, measures(database))
    assert not page.locator("#filter-panel").evaluate("node => node.open")
    assert "Full-year overview" in page.locator("#filter-context").inner_text()
    methods = page.locator("#methods")
    assert not methods.evaluate("node => node.open")
    page.get_by_role("link", name="Methods", exact=True).press("Enter")
    assert methods.evaluate("node => node.open")
    methods.locator("summary").press("Enter")
    assert not methods.evaluate("node => node.open")
    snow = page.locator("#time-chart [data-event-id='snow-ice-jan16']")
    marker_y = snow.locator("circle").first.get_attribute("cy")
    snow.hover()
    assert "Snow and ice" in page.locator("#tooltip").inner_text()
    snow.click()
    assert page.locator("#event").input_value() == "snow-ice-jan16"
    page.select_option("#mode", "relative")
    assert snow.locator("circle").first.get_attribute("cy") != marker_y
    page.click("#reset")
    assert page.locator("#time-chart rect[data-window='delta-outage-jul19']").count() == 1
    window_label = page.locator("#time-chart [data-event-id='delta-outage-jul19']")
    assert "Jul 19–Jul 23" in window_label.text_content()
    window_label.click()
    assert page.locator("#carrier").input_value() == "DL"
    page.click("#reset")
    page.locator("#filter-panel > summary").press("Enter")
    assert page.locator("#filter-panel").evaluate("node => node.open")
    print("PASS  All three airports agree with independent SQL counts, both rates and P90.")
    page.select_option("#airport", "EWR")
    page.select_option("#dest", "ORD")
    ewr = measures(database, "origin='EWR' AND dest='ORD'")
    verify_summary(page, ewr)
    page.click("#pinA")
    page.select_option("#airport", "LGA")
    lga = measures(database, "origin='LGA' AND dest='ORD'")
    verify_summary(page, lga)
    page.click("#pinB")
    assert page.locator("#filter-context.active-filters").inner_text().startswith("Active filters")
    assert "9 in 10 eligible flights" in page.locator("#cohorts").inner_text()
    assert "5,942 eligible completions" in page.locator("#cohorts").inner_text()
    assert "10,697 eligible completions" in page.locator("#cohorts").inner_text()
    pins = page.locator("#cohorts").inner_text()
    for airport, expected in (("EWR", ewr), ("LGA", lga)):
        info = next(p for p in pins.splitlines() if airport in p)
        assert f'{expected["eligible"]:,}' in info, info
        close_enough(airport + " P90", info.split("P90")[-1], expected["p90"])
    rows = table(page, "hist-table").all()
    counts = [cells(row) for row in rows]
    for index, expected in ((1, ewr), (3, lga)):
        observed = sum(int(row[index].replace(",", "")) for row in counts)
        assert observed == expected["eligible"], (observed, expected["eligible"], counts)
    print("PASS  Two ORD cohort P90s, eligible counts and sums of all histogram bins match.")
    # The example must restore its advertised airport, date and destination scope
    # even after the reader has focused a route and pinned both distributions.
    page.click("#january")
    assert "Full-year overview" not in page.locator("#filter-context").inner_text()
    assert page.locator("#ranking").evaluate("node => document.activeElement === node")
    assert page.locator("#dest").input_value() == ""
    assert page.locator("#airport").input_value() == ""
    assert page.locator("#clear-pins").is_disabled()
    assert "EWR moves from rank 1 to 3" in page.locator("#rank-insight").inner_text()
    january_intervals = page.locator(".rank-interval").inner_text()
    assert "Completed late: −2.96 pp (−6.29 to +0.22 pp)" in january_intervals
    assert "Disrupted: +0.40 pp (−2.94 to +3.80 pp)" in january_intervals
    assert "Both intervals include zero" in january_intervals
    verify_summary(page, measures(database, "date <= '2024-01-31'"))
    page.select_option("#group", "carrier")
    assert page.locator(".rank-interval").count() == 0
    page.select_option("#group", "origin")
    page.select_option("#sort", "disruption")
    ranking = table(page, "rank-table").all()
    assert [cells(row)[0] for row in ranking] == ["LGA", "JFK", "EWR"]
    for row in ranking:
        values = cells(row)
        expected = measures(database, "origin=? AND date <= '2024-01-31'", (values[0],))
        close_enough("rank N", values[1], expected["total"])
        close_enough("rank K", values[2], expected["eligible"])
        close_enough("rank late", values[-2], expected["late"])
        close_enough("rank disrupted", values[-1], expected["disruption"])
    newark = page.locator("#rank-chart rect.svg-hit[data-tooltip^='EWR ·']")
    newark.click()
    verify_summary(page, measures(database, "origin='EWR' AND date <= '2024-01-31'"))
    peers = table(page, "rank-table").all()
    assert [cells(row)[0] for row in peers] == ["LGA", "JFK", "EWR"]
    assert "Selected group" in newark.get_attribute("data-tooltip")
    close_enough("peer (LGA) scheduled", cells(peers[0])[1],
                 measures(database, "origin='LGA' AND date <= '2024-01-31'")["total"])
    january_midnight = page.locator("#heat-chart rect[data-tooltip^='Jan · 00:00']")
    february_midnight = page.locator("#heat-chart rect[data-tooltip^='Feb · 00:00']")
    assert "No scheduled flights" in january_midnight.get_attribute("data-tooltip")
    assert "Outside" in february_midnight.get_attribute("data-tooltip")
    assert january_midnight.get_attribute("fill") == "url(#no-service)"
    assert february_midnight.get_attribute("fill") != january_midnight.get_attribute("fill")
    heat_rows = table(page, "heat-table").all()
    assert cells(heat_rows[0])[-2:] == ["—", "Within selection"]
    assert cells(heat_rows[24])[-2:] == ["—", "Outside selection"]
    page.click("#all-groups")
    assert page.locator("#airport").input_value() == ""
    verify_summary(page, measures(database, "date <= '2024-01-31'"))
    page.select_option("#airport", "EWR")
    set_date(page, "#start", "2024-01-16")
    set_date(page, "#end", "2024-01-16")
    verify_summary(page, measures(database, "origin='EWR' AND date='2024-01-16'"))
    page.select_option("#mode", "relative")
    daily = table(page, "time-table")
    assert daily.count() == 366
    date_row = cells(daily.filter(has_text="2024-01-16"))
    baseline = measures(database, "origin='EWR'")["disruption"]
    rate = measures(database, "origin='EWR' AND date='2024-01-16'")["disruption"]
    close_enough("EWR reference rate", date_row[4], baseline)
    close_enough("EWR percentage-point difference", date_row[5], rate - baseline)
    print("PASS  January airport ranking and full-year normalization survive narrowing to one day.")
    page.select_option("#event", "delta-outage-jul19")
    assert page.locator("#carrier").input_value() == "DL"
    assert page.locator("#start").input_value() == "2024-07-19"
    assert page.locator("#end").input_value() == "2024-07-23"
    assert "sec.gov" in page.locator("#event-evidence a").get_attribute("href")
    verify_summary(page, measures(database, "carrier='DL' AND date BETWEEN '2024-07-19' AND '2024-07-23'"))
    page.select_option("#event", "snow-ice-jan16")
    verify_summary(page, measures(database, "origin IN ('EWR','LGA') AND date='2024-01-16'"))
    assert "179 weather" in page.locator("#spike").inner_text()
    totals = {a: measures(database, "origin=?", (a,)) for a in ("EWR", "LGA")}
    dates = {a: measures(database, "origin=? AND date='2024-01-16'", (a,)) for a in totals}
    reference = sum(totals[a]["disruption"] * dates[a]["total"] for a in totals) / sum(
        d["total"] for d in dates.values())
    pooled = cells(table(page, "time-table").filter(has_text="2024-01-16"))
    close_enough("pooled reference", pooled[4], reference)
    page.click("#reset")
    july_evening = page.locator("#heat-chart rect.svg-hit[data-tooltip^='Jul · 18:00']")
    july_evening.hover()
    tooltip = page.locator("#tooltip")
    assert tooltip.is_visible()
    assert tooltip.inner_text() == july_evening.get_attribute("data-tooltip")
    assert "(1,121/2,086)" in tooltip.inner_text()
    assert page.locator(".graphic svg title, .graphic svg [title]").count() == 0
    page.locator("#timing h2").hover()
    assert not tooltip.is_visible()
    print("PASS  The July 18:00 heatmap cell uses one tooltip and clears it on pointer exit.")
    page.locator("#heat-chart rect.svg-hit[data-tooltip^='Jan · 07:00']").click()
    assert page.locator("#end").input_value() == "2024-01-31"
    verify_summary(page, measures(database, "hour=7 AND date <= '2024-01-31'"))
    print("PASS  Event selection scopes dates and carrier. Heatmap click filters dates and local hour.")
    page.click("#reset")
    brush = page.locator('#time-chart rect[style*="crosshair"]')
    brush.scroll_into_view_if_needed()
    b = brush.bounding_box()
    y = b["y"] + b["height"] * .5
    page.mouse.move(b["x"] + b["width"] * .22, y)
    page.mouse.down()
    page.mouse.move(b["x"] + b["width"] * .34, y, steps=10)
    page.mouse.up()
    start, end = [page.locator("#" + key).input_value() for key in ("start", "end")]
    assert "2024-01-01" < start < end < "2024-12-31", (start, end)
    verify_summary(page, measures(database, "date BETWEEN ? AND ?", (start, end)))
    print(f"PASS  Timeline pointer drag selects {start} to {end}; totals match independent SQL.")
    page.click("#reset")
    verify_summary(page, measures(database))
    page.locator("#filter-panel > summary").press("Enter")
    page.select_option("#airport", "LGA")
    page.select_option("#dest", "HNL")
    verify_summary(page, measures(database, "origin='LGA' AND dest='HNL'"))
    assert page.locator("#no-results").is_visible()
    page.click("#reset")
    verify_summary(page, measures(database))
    assert not page.locator("#no-results").is_visible()
    print("PASS  Empty-cohort rates and P90 are missing; Reset restores all records.")

    # The raw and reference-relative maxima differ in this actual filtered cohort.
    page.locator("#filter-panel > summary").press("Enter")
    page.select_option("#dest", "CLT")
    set_date(page, "#start", "2024-02-01")
    set_date(page, "#end", "2024-02-29")
    text = page.locator("#timeline-readout").inner_text()
    assert "Feb 17" in text and "17/28" in text, text
    page.select_option("#mode", "relative")
    text = page.locator("#timeline-readout").inner_text()
    assert "Feb 13" in text and "20/33" in text and "+38.2 pp" in text, text
    print("PASS  February Charlotte flights have different raw and baseline-relative peak days.")

    for title, selector in (("timeline", "#time-chart"), ("heatmap", "#heat-chart")):
        plot = page.locator(f"{selector} svg")
        compact = plot.bounding_box()
        button = page.get_by_role("button", name=f"Expand {title}")
        button.press("Enter")
        expanded_button = page.get_by_role("button", name=f"Collapse {title}")
        assert expanded_button.get_attribute("aria-expanded") == "true"
        expanded = plot.bounding_box()
        assert expanded["width"] > compact["width"] and expanded["height"] > compact["height"]
        peer = page.locator("#ranking" if title == "timeline" else "#tails")
        assert abs(peer.bounding_box()["width"] - page.locator(".charts").bounding_box()["width"]) <= 1
        assert page.locator("#dest").input_value() == "CLT"
        assert page.locator("#start").input_value() == "2024-02-01"
        assert page.locator("#mode").input_value() == "relative"
        assert page.locator("#timeline-readout").inner_text() == text
        expanded_button.press("Enter")
        assert button.get_attribute("aria-expanded") == "false"
        assert plot.bounding_box()["width"] == compact["width"]
    print("PASS  Chart expansion preserves date filters and fills wide rows in reading order.")

    page.get_by_role("button", name="Expand timeline").press("Enter")
    for selector in ("#rank-table", "#time-table", "#methods"):
        page.locator(selector + " > summary").press("Enter")
    assert page.locator("#workspace details[open]").count() >= 4
    page.click("#reset")
    assert page.locator("#workspace details[open], .chart-expanded").count() == 0
    assert page.get_by_role("button", name="Expand timeline").get_attribute("aria-expanded") == "false"
    assert page.locator("#mode").input_value() == "rate"
    verify_summary(page, measures(database))
    print("PASS  Reset closes disclosures, collapses charts, and restores full-year data.")



def main():
    from playwright.sync_api import sync_playwright

    database = reference_db()
    command = [sys.executable, str(ROOT / "app.py"), "--port", "0"]
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True) as server:
        try:
            url = server.stdout.readline().strip().split()[-1]
            with sync_playwright() as playwright:
                executable = os.environ.get("CHROMIUM_PATH")
                browser = playwright.chromium.launch(executable_path=executable)
                page = browser.new_page(viewport={"width": 1440, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(url, wait_until="domcontentloaded")
                check(page, database)
                assert not errors, errors
                browser.close()
        finally:
            server.terminate()
            database.close()


if __name__ == "__main__":
    main()
