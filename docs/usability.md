# Browser and accessibility review

The release was exercised in Chromium 140.0.7339.0 against a local Python HTTP server. This is a developer review. A separate [peer protocol](peer-test.md) is available for testing with participants.

| Check | Observed behavior |
|---|---|
| Responsive layout | The page fit 1,440, 390 and 320 CSS pixels without horizontal scrolling. On the two phone sizes the four charts stacked vertically and shared filters opened on demand. All six heatmap legend labels were present and stayed inside both phone viewports. The 320-pixel review found the two rates legible by shape and label, time ticks readable at two-month intervals, and the open histogram ends labeled. |
| Keyboard and touch | Tab exposed the skip link. Enter moved to the dashboard. Keyboard selection of EWR updated the cohort to 128,979 flights. Enter opened the exact-value table. Touch selection of LGA updated the cohort to 162,432 on both mobile viewports. The mobile summary control exposed the same table. |
| Chart reading | A hollow circle and filled diamond distinguish the rates in addition to hue. Direct percentage labels show each rate to one decimal place. The outcome table supplies numerator and denominator counts. Signed histogram markers use solid and dashed lines, with medians and P90s in text. Hatch marks distinguish in-scope hours with no scheduled flights from cells outside the filter. The raw timeline uses the same rust as the scheduled-disruption ranking. The relative timeline switches to neutral ink with a labeled percentage-point axis and a zero reference. A labeled event tick opens the source evidence. |
| Interpretation | Newark's August 3 tooltip returned 60.0% disrupted against 24.5% expected, a +35.5 percentage-point difference. Delta's July 19–23 card separately labeled the full-window 691/886 and peak-day 174/185. |
| Accessibility scan | axe-core 4.10.3 evaluated the WCAG 2 A/AA and 2.1 A/AA rule tags on the initial desktop and 390-pixel views. Desktop and phone runs each recorded 26 rule passes. Both returned zero violations. The scanner marked color contrast and prohibited ARIA attributes for manual review. A screen-reader session with a user remains future work. |
| Runtime | The final local desktop build took 421 ms from navigation through visible totals and fonts. Nine programmatic airport selections measured through two rendered frames took a median of 50 ms (49–52 ms). Reset took 106 ms. These timings include automation overhead and reflect this machine, browser, cache configuration and local serving conditions. No uncaught page errors were observed. |

## First screen before and after revision

Measurements use the top edge of the first plotted rate marker and the January example button, in CSS pixels from the viewport top at the default scroll position. Both versions used the same Chromium instance configuration, fonts, dataset and viewport sizes. Measurements were taken after the totals and fonts loaded and two rendering frames completed.

| Viewport | First rate marker, before → after | January example button, before → after |
|---|---:|---:|
| Desktop, 1,440 × 900 | 635 → 561 | 748 → 88 |
| Phone, 390 × 844 | 892 → 690 | 1,028 → 175 |
| Phone, 320 × 844 | 1,003 → 782 | 1,157 → 211 |

On the 390-pixel phone, the earlier page required a scroll to reveal its first rate marker. All three airport rows are visible on the revised first screen. The compact introduction now pairs the January finding with the action that reproduces it. The filtering controls remain one disclosure away on phones. These measurements document what fits on screen. Genuine participant observations are still needed to assess whether new readers interpret the views accurately.

## Contrast checks

Contrast ratios use sRGB relative luminance on the actual foreground and background colors. Body text on white measured 13.78:1 and secondary text 6.78:1. Blue and rust ranking marks against white measured 6.42:1 and 6.17:1. Enabled input borders measured 3.82:1 against white. The focus outline measured 4.18:1 on white and 3.43:1 on the dark navigation. The sequential heat grid uses six descending lightness levels, labeled thresholds and separate hatch and dot patterns for empty and excluded cells. All four chart cards expose accessible data tables. Exact values remain available when a reader cannot distinguish adjacent tint levels.

## Reproduce the check

From the project directory, start `python app.py`. In another terminal run:

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/capture_demo.py
```

Provide `--axe /path/to/axe.min.js` to include the accessibility audit; the reviewed distribution was axe-core 4.10.3. Use `--report audit.json` for full measurement output. The script captures each chart using actual data in the running browser. Desktop images and the event drilldown are under [media](media).
