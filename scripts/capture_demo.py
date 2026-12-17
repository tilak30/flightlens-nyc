"""Capture the real dashboard and audit browser interactions.

Start the app, install Playwright and Chromium, then run this file.
Use --axe with a local axe-core distribution to include automated a11y checks.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from playwright.sync_api import Page, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
TOTAL = "414,759"
DEFAULT = "http://127.0.0.1:8050"


def ready(page: Page, url: str) -> float:
    start = perf_counter()
    page.goto(url)
    page.locator("#workspace").wait_for(state="visible", timeout=60_000)
    expect_total(page, TOTAL)
    page.evaluate("document.fonts.ready")
    return (perf_counter() - start) * 1000


def expect_total(page: Page, total: str) -> None:
    page.wait_for_function(
        "expected => document.querySelector('#total').textContent.trim() === expected",
        arg=total,
    )


def settle(page: Page) -> None:
    """Wait for rendering and any Chart ResizeObserver callbacks."""
    page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")


def open_filters(page: Page) -> None:
    panel = page.locator("#filter-panel")
    if panel.get_attribute("open") is None:
        panel.locator("summary").click()


def select(page: Page, control: str, value: str) -> None:
    if control in {"airport", "carrier", "dest", "hour"}:
        open_filters(page)
    page.locator(f"#{control}").select_option(value)
    settle(page)


def date_value(page: Page, control: str, value: str) -> None:
    open_filters(page)
    page.locator(f"#{control}").fill(value)
    page.locator(f"#{control}").dispatch_event("change")
    settle(page)


def reset(page: Page) -> None:
    page.locator("#reset").click()
    expect_total(page, TOTAL)
    settle(page)


def save_card(page: Page, selector: str, path: Path) -> None:
    page.mouse.move(1, 1)
    page.locator(selector).screenshot(path=path, animations="disabled")


def audit_accessibility(page: Page, axe: Path) -> dict:
    page.add_script_tag(path=str(axe))
    results = page.evaluate("""async () => {
      const result = await axe.run(document, {
        runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},
        resultTypes:['violations','passes','incomplete']
      });
      return {
        version: axe.version,
        passedRules: result.passes.length,
        manualReviewRules: result.incomplete.map(item => item.id),
        violations: result.violations.map(rule => ({
          id: rule.id, severity: rule.impact,
          targets: rule.nodes.slice(0,8).map(node => node.target),
          description: rule.nodes[0]?.failureSummary
        }))
      };
    }""")
    return results


def view_width(page: Page) -> dict:
    return page.evaluate("""() => ({
      viewport: window.innerWidth,
      document: document.documentElement.scrollWidth,
      first_rank_mark_top: Math.round(document.querySelector('#rank-chart svg circle').getBoundingClientRect().top),
      january_action_top: Math.round(document.querySelector('#january').getBoundingClientRect().top),
      cards: [...document.querySelectorAll('.card')].map(card => ({
        id: card.id, width: Math.round(card.getBoundingClientRect().width)
      }))
    })""")


def screenshot_workflow(page: Page, output: Path) -> None:
    page.evaluate("window.scrollTo(0, 0)")
    page.screenshot(path=output / "overview.png")
    save_card(page, "#timing", output / "heatmap.png")
    save_card(page, "#heat-chart svg", output / "heatmap-plot.png")

    date_value(page, "end", "2024-01-31")
    expect_total(page, "32,347")
    save_card(page, "#ranking", output / "ranking-january.png")
    save_card(page, "#rank-chart svg", output / "ranking-plot.png")

    reset(page)
    select(page, "airport", "EWR")
    select(page, "mode", "relative")
    date_value(page, "start", "2024-08-03")
    date_value(page, "end", "2024-08-03")
    expect_total(page, "305")
    card = page.locator("#timeline")
    card.scroll_into_view_if_needed()
    plot = page.locator('#time-chart svg rect[style*="crosshair"]').bounding_box()
    day_offset = (date(2024, 8, 3) - date(2024, 1, 1)).days
    page.mouse.move(plot["x"] + plot["width"] * day_offset / 365,
                    plot["y"] + plot["height"] * 0.34)
    tip = page.locator("#tooltip")
    tip.wait_for(state="visible")
    tooltip_lines = tip.inner_text().splitlines()
    assert tooltip_lines[1:] == [
        "Observed disruption 60.0%",
        "Full-year reference 24.5%",
        "Difference +35.5 pp",
    ], tooltip_lines
    assert "+35.5 pp" in page.locator("#timeline-readout").inner_text()
    page.mouse.move(1, 1)
    tip.wait_for(state="hidden")
    card.screenshot(path=output / "timeline-normalized.png", animations="disabled")
    save_card(page, "#time-chart svg", output / "timeline-plot.png")

    reset(page)
    select(page, "carrier", "DL")
    select(page, "event", "delta-outage-jul19")
    expect_total(page, "886")
    save_card(page, "#events", output / "event-evidence.png")

    reset(page)
    select(page, "airport", "EWR")
    page.locator("#pinA").click()
    select(page, "airport", "LGA")
    page.locator("#pinB").click()
    settle(page)
    save_card(page, "#tails", output / "distribution-comparison.png")

    reset(page)
    select(page, "dest", "ORD")
    select(page, "airport", "EWR")
    page.locator("#pinA").click()
    select(page, "airport", "LGA")
    page.locator("#pinB").click()
    settle(page)
    save_card(page, "#tails", output / "distribution-ord.png")
    save_card(page, "#hist-chart svg", output / "distribution-plot.png")


def inspect_browser(browser, url: str, output: Path, axe: Path | None) -> dict:
    report = {"browser": browser.version, "viewports": {}}
    errors = []
    context = browser.new_context(
        viewport={"width": 1440, "height": 1000}, device_scale_factor=1.4,
        reduced_motion="reduce", locale="en-US",
    )
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    report["initial_load_ms"] = round(ready(page, url))
    report["viewports"]["desktop"] = view_width(page)
    if axe:
        report["desktop_axe"] = audit_accessibility(page, axe)

    page.keyboard.press("Tab")
    assert page.locator(".skip").evaluate("node => node === document.activeElement")
    assert page.locator(".skip").bounding_box()["y"] >= 0
    page.keyboard.press("Enter")
    page.locator("#filter-panel > summary").press("Enter")
    page.locator("#airport").focus()
    page.keyboard.press("e")
    expect_total(page, "128,979")
    assert page.locator("#airport").input_value() == "EWR"
    page.locator("#rank-table > summary").focus()
    page.keyboard.press("Enter")
    assert page.locator("#rank-table").get_attribute("open") is not None
    page.locator("#rank-table table").wait_for(state="visible")
    page.keyboard.press("Enter")

    start = perf_counter()
    reset(page)
    report["reset_ms"] = round((perf_counter() - start) * 1000)
    transition_ms = []
    for airport, flights in [("JFK", "123,348"), ("EWR", "128,979"), ("LGA", "162,432")] * 3:
        start = perf_counter()
        select(page, "airport", airport)
        expect_total(page, flights)
        transition_ms.append(round((perf_counter() - start) * 1000))
    report["airport_changes_ms"] = {
        "n": len(transition_ms), "median": median(transition_ms),
        "minimum": min(transition_ms), "maximum": max(transition_ms)
    }
    reset(page)
    screenshot_workflow(page, output)
    context.close()

    for width in (390, 320):
        context = browser.new_context(
            viewport={"width": width, "height": 844}, device_scale_factor=1,
            is_mobile=True, has_touch=True, reduced_motion="reduce", locale="en-US",
        )
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        ready(page, url)
        key = f"mobile{width}"
        report["viewports"][key] = view_width(page)
        assert report["viewports"][key]["document"] == width, report["viewports"][key]
        if width == 390 and axe:
            report["mobile_axe"] = audit_accessibility(page, axe)
        filter_panel = page.locator("#filter-panel")
        assert not filter_panel.evaluate("element => element.open")
        legend = page.locator("#heat-chart svg")
        for label in ("0–<10%", "10–<20%", "20–<30%", "30–<40%", "40–<60%", "60–100%"):
            item = legend.get_by_text(label, exact=True)
            assert item.count() == 1
            box = item.bounding_box()
            assert box and 0 <= box["x"] and box["x"] + box["width"] <= width
        filter_panel.locator("summary").tap()
        select(page, "airport", "LGA")
        expect_total(page, "162,432")
        page.locator("#rank-table > summary").tap()
        page.locator("#rank-table table").wait_for(state="visible")
        context.close()

    report["page_errors"] = errors
    assert not errors, errors
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT)
    parser.add_argument("--browser", help="Optional system Chromium executable")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "media")
    parser.add_argument("--axe", type=Path, help="Optional path to axe.min.js")
    parser.add_argument("--report", type=Path, help="Optional raw audit JSON output")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser)
        try:
            report = inspect_browser(browser, args.url, args.out, args.axe)
        finally:
            browser.close()
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if any(value.get("violations") for key, value in report.items() if key.endswith("_axe")):
        raise SystemExit("The browser audit found accessibility violations.")


if __name__ == "__main__":
    main()
