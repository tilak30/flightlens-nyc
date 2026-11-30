"""Record a captioned, narrated walkthrough of the live FlightLens interface.

Requires Playwright (Chromium and ffmpeg), and system ffmpeg with flite/libass.
Run the dashboard, then run: python scripts/record_walkthrough.py --url URL
The speech is synthetic narration of the script below. All UI actions run in Chromium.
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import textwrap
import wave
from datetime import date
from pathlib import Path
from time import perf_counter

from playwright.sync_api import Page, sync_playwright

from capture_demo import DEFAULT, ROOT, date_value, expect_total, ready, reset, select


# Each caption is spoken while the corresponding action is visible.
STORY = [
    ("home", "FlightLens compares reliability across the three New York area airports. In 2024, the federal reporting dataset recorded 414,759 scheduled domestic departures from these airports."),
    ("home", "What happens to the ranking if a traveler counts a cancellation alongside a late arrival? The first rate uses completed flights. The second uses all reported scheduled departures."),
    ("january", "Start with January. Compare the blue circles, which show the late share among completed flights. Newark had the lowest share, about 20.4 percent."),
    ("january_disruption", "Switch the ordering to disruption. Newark moves to the highest share, about 26.1 percent. The outcome table gives the reason: 706 Newark departures were canceled and 28 were diverted."),
    ("relative", "Next, compare Newark with its own annual reference. The normalized timeline subtracts the full-year disruption rate for the same airport and filter settings. The unit is percentage points."),
    ("august", "On August third, Newark recorded 183 disruptions among 305 scheduled departures. Sixty percent disrupted, against an annual Newark reference of 24.5 percent. That is a difference of 35.5 percentage points."),
    ("delta", "Can a particular event explain a spike? Select the five days of Delta's July technology outage. The linked filing documents cancellations across the Delta network."),
    ("delta", "Here, 691 of 886 scheduled Delta departures from the three airports were disrupted. The carrier filing establishes the network event. It does not assign a cause to every New York flight."),
    ("heat", "Reset to the full year. Read the heatmap from morning to evening, comparing the same hour across months. The labeled legend and exact counts help distinguish a recurring pattern from a few departures."),
    ("pin", "Finally, pin Newark and LaGuardia with the same full-year settings. The median completed flight from each airport arrived early. The median arrival was nine minutes early from Newark and twelve minutes early from LaGuardia."),
    ("pin", "The tails tell a different part of that story. The ninetieth percentile was 54 minutes late from Newark and 43 minutes late from LaGuardia, an eleven minute difference among completed flights."),
    ("finish", "Open the definitions and counts to reproduce a comparison. The project shows how the denominator, the airport baseline, and the part of the distribution you inspect affect what you learn about reliability."),
]


def run(*command: str, cwd: Path | None = None) -> None:
    subprocess.run(command, check=True, cwd=cwd)


def position(page: Page, selector: str, offset: int = 24) -> None:
    page.locator(selector).evaluate("(node, margin) => window.scrollTo({top: window.scrollY + node.getBoundingClientRect().top - margin, behavior:'instant'})", offset)


def act(page: Page, scene: str) -> None:
    if scene == "home":
        page.evaluate("window.scrollTo({top:0, behavior:'instant'})")
    elif scene == "january":
        page.locator("#january").click()
        expect_total(page, "32,347")
        position(page, "#ranking")
    elif scene == "january_disruption":
        select(page, "sort", "disruption")
        page.locator("#rank-table > summary").click()
        position(page, "#ranking")
    elif scene == "relative":
        reset(page)
        select(page, "airport", "EWR")
        select(page, "mode", "relative")
        position(page, "#timeline")
    elif scene == "august":
        date_value(page, "start", "2024-08-03")
        date_value(page, "end", "2024-08-03")
        expect_total(page, "305")
        position(page, ".stats")
        plot = page.locator('#time-chart svg rect[style*="crosshair"]').bounding_box()
        day = (date(2024, 8, 3) - date(2024, 1, 1)).days
        page.mouse.move(plot["x"] + plot["width"] * day / 365,
                        plot["y"] + plot["height"] * 0.34)
        assert "+35.5 pp" in page.locator("#tooltip").inner_text()
    elif scene == "delta":
        reset(page)
        select(page, "carrier", "DL")
        select(page, "event", "delta-outage-jul19")
        expect_total(page, "886")
        position(page, "#events")
    elif scene == "heat":
        reset(page)
        position(page, "#timing")
    elif scene == "pin":
        select(page, "airport", "EWR")
        page.locator("#pinA").click()
        select(page, "airport", "LGA")
        page.locator("#pinB").click()
        position(page, "#tails")
    elif scene == "finish":
        position(page, "#methods")
    if scene != "august":
        page.mouse.move(4, 4)


def srt_time(seconds: float) -> str:
    milliseconds = int(round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3600000)
    mins, milliseconds = divmod(milliseconds, 60000)
    secs, ms = divmod(milliseconds, 1000)
    return f"{hours:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def compose_audio(directory: Path) -> list[float]:
    """Render each sentence separately so captions stay aligned with the speech."""
    durations, captions, audio = [], [], []
    total = 0.0
    for idx, (_, script) in enumerate(STORY):
        start = total
        for n, line in enumerate(script.split(". ")):
            line = line if line.endswith((".", "?")) else line + "."
            spoken = line.replace("FlightLens", "Flight Lens").replace("414,759","four hundred fourteen thousand seven hundred fifty nine")
            for digit, word in {"20.4":"twenty point four", "26.1":"twenty six point one", "24.5":"twenty four point five", "35.5":"thirty five point five"}.items():
                spoken = spoken.replace(digit, word)
            name = f"n{idx}-{n}"
            (directory / f"{name}.txt").write_text(spoken, encoding="utf-8")
            run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=textfile={name}.txt:voice=slt",
                "-af", "atempo=1.07,apad=pad_dur=0.22", f"{name}.wav", cwd=directory)
            with wave.open(str(directory / f"{name}.wav"),"rb") as wav:
                length=wav.getnframes()/wav.getframerate()
            audio.append(f"file '{name}.wav'")
            lines = textwrap.wrap(line, width=72)
            blocks = ["\n".join(lines[i:i+2]) for i in range(0, len(lines), 2)]
            chars = sum(len(b) for b in blocks)
            available_start = total
            for block in blocks:
                available_end = available_start + length * len(block) / chars
                captions.extend([str(1 + len(captions)//4), f"{srt_time(available_start)} --> {srt_time(available_end)}", block,""])
                available_start = available_end
            total += length
        durations.append(total-start)
    (directory/"audio.txt").write_text("\n".join(audio)+"\n",encoding="utf-8")
    (directory/"captions.srt").write_text("\n".join(captions)+"\n",encoding="utf-8")
    run("ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","audio.txt","-c:a","pcm_s16le","narration.wav",cwd=directory)
    return durations


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url",default=DEFAULT)
    parser.add_argument("--browser")
    parser.add_argument("--out",type=Path,default=ROOT/"deliverables"/"FlightLens_Demo.mp4")
    args=parser.parse_args()
    output=args.out.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="flightlens-demo-") as temp:
        directory = Path(temp)
        durations=compose_audio(directory)
        print(f"Narration length {sum(durations):.1f} seconds",flush=True)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=args.browser)
            context=browser.new_context(viewport={"width":1280,"height":800},
              record_video_dir=str(directory),record_video_size={"width":1280,"height":800},
              locale="en-US",reduced_motion="reduce")
            begin=perf_counter()
            page=context.new_page()
            ready(page,args.url)
            page.wait_for_timeout(400)
            offset=perf_counter()-begin
            previous=None
            for (scene,_), duration in zip(STORY,durations):
                start=perf_counter()
                if previous != scene: act(page,scene)
                previous=scene
                remaining=duration-(perf_counter()-start)
                if remaining>0: page.wait_for_timeout(remaining*1000)
            context.close()
            path=page.video.path()
            browser.close()
        subs="subtitles=captions.srt:force_style='FontName=DejaVu Sans,FontSize=9,PrimaryColour=&H00FFFFFF,Outline=0,Shadow=0,Alignment=2,MarginV=5'"
        run("ffmpeg","-y","-loglevel","error","-ss",str(offset),"-i",str(path),"-i","narration.wav",
            "-vf",f"pad=1280:896:0:0:color=0x172D3D,{subs},tpad=stop_mode=clone:stop_duration=1",
            "-map","0:v:0","-map","1:a:0","-c:v","libx264","-threads","2","-tune","stillimage","-preset","veryfast",
            "-crf","23","-pix_fmt","yuv420p","-c:a","aac","-b:a","72k","-shortest","-movflags","+faststart",str(output),cwd=directory)
    print(output)


if __name__=="__main__":
    main()
