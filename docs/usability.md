# Browser and accessibility review

The release was exercised in Chromium 140.0.7339.0 against a local Python HTTP server. This is a developer review. A separate [peer protocol](peer-test.md) is available for testing with participants.

| Check | Observed behavior |
|---|---|
| Responsive layout | At widths of 1440, 390 and 320 CSS pixels the document fit its viewport. The four views reflowed into one column on the two smaller screens. The 320-pixel emulator found an overflowing timeline control in the first build. Capping the control width and retesting removed the 22-pixel overflow. |
| Keyboard and touch | Tab exposed the skip link. Enter moved to the dashboard. Keyboard selection of EWR updated the cohort to 128,979 flights. Enter opened the exact-value table. Touch selection of LGA updated the cohort to 162,432 on both mobile viewports. The mobile summary control exposed the same table. |
| Chart reading | A hollow circle and filled diamond distinguish the rates in addition to hue. Direct percentage labels show each rate to one decimal place. The outcome table supplies numerator and denominator counts. Signed histogram markers use solid and dashed lines, with medians and P90s in text. Hatch marks distinguish hours without flights. |
| Interpretation | Newark's August 3 tooltip returned 60.0% disrupted against 24.5% expected, a +35.5 percentage-point difference. Delta's July 19–23 card separately labeled the full-window 691/886 and peak-day 174/185. |
| Accessibility scan | axe-core 4.10.3 evaluated the WCAG 2 A/AA and 2.1 A/AA rule tags on the initial desktop and 390-pixel views. Both runs recorded 26 rule passes and zero rule violations. Automated checks leave some SVG and color judgments to a reviewer. A screen-reader session with a user remains future work. |
| Runtime | Two local desktop loads took 571 and 633 ms from navigation through visible totals and fonts. Each run timed nine programmatic airport selections through two rendered frames. The respective medians were 50 and 52 ms. These timings include automation overhead and reflect this machine, browser, cache configuration and local serving conditions. No uncaught page errors were observed. |

The review led to a darker input boundary, extra spacing between ranking headers, exact fractional percent-axis labels, and more space for histogram series labels. A full-window subtotal now appears beside independently documented events. The controls, event card and three screen widths were retested after those changes.

## Contrast checks

Contrast ratios use sRGB relative luminance on the actual foreground and background colors. Body text on white measured 13.78:1 and secondary text 6.78:1. Blue and rust ranking marks against white measured 6.42:1 and 6.17:1. Enabled input borders measured 3.82:1 against white. The focus outline measured 4.18:1 on white and 3.43:1 on the dark navigation. The sequential heat grid uses six descending lightness levels, labeled thresholds and a separate empty-cell pattern. All four chart cards expose accessible data tables. Exact values remain available when a reader cannot distinguish adjacent tint levels.

## Reproduce the check

From the project directory, start `python app.py`. In another terminal run:

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/capture_demo.py
```

Provide `--axe /path/to/axe.min.js` to include the accessibility audit; the reviewed distribution was axe-core 4.10.3. Use `--report audit.json` for full measurement output. The script captures each chart using actual data in the running browser. Desktop images and the event drilldown are under [media](media).

## Reproduce the video

The walkthrough uses synthetic English narration and synchronized captions over a recording of the live interface. Install system FFmpeg with the `flite` and `subtitles` filters, then run the following commands while the local dashboard is running.

```sh
python -m playwright install chromium ffmpeg
python scripts/record_walkthrough.py
```

The output is `deliverables/FlightLens_Demo.mp4`. The workflow visits January's denominator-dependent ranking, Newark's airport-relative spike, the documented Delta event, the heatmap and the two pinned delay distributions.
