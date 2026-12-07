"""Verify a Google Vids export and write its confirmed turns as mono PCM WAVs.

python3 scripts/vids_media.py RUN_DIRECTORY OUTPUT_DIRECTORY
"""

import argparse
import array
import hashlib
import json
import math
import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

RATE = 24000
ROLES = {"Fola": "Student", "Holt": "Tutor"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_run(run):
    job = read(run / "job.json")
    voice = job["voice"]
    role = ROLES[voice]
    items = job["items"]
    original = read(run / "original.json")
    timing = read(run / "timing.json")
    tracks = read(run / "tracks.json")
    if original.get("url") and timing.get("url"):
        require(
            original["url"].split("#")[0].split("?")[0] == timing["url"].split("#")[0].split("?")[0],
            "Baseline and timing belong to different projects",
        )
    expected_numbers = list(range(1, len(items) + 1))
    scenes = timing["scenes"]
    baseline = [(s["number"], s["id"]) for s in original["scenes"]]
    require(
        [n for n, _ in baseline] == expected_numbers
        and len({scene_id for _, scene_id in baseline}) == len(items),
        "Invalid original scenes",
    )
    require([(s["number"], s["id"]) for s in scenes] == baseline, "Scene IDs or order changed")
    confirmed, rejected = tracks["confirmed"], tracks["rejected"]
    require(
        all(type(n) is int for n in confirmed + rejected)
        and sorted(confirmed + rejected) == expected_numbers,
        "Unaccounted or duplicate scenes",
    )
    track_numbers = []
    for label in tracks["tracks"]:
        match = re.search(r" - " + re.escape(voice) + r" starting in scene (\d+) at ", label)
        require(match, f"Unexpected voice or track: {label}")
        track_numbers.append(int(match[1]))
    require(sorted(track_numbers) == sorted(confirmed), "Voice tracks and confirmed scenes differ")
    for item in items:
        key = hashlib.sha256((role + "\n" + item["spoken"]).encode()).hexdigest()
        require(key == item["digest"], "Script identity mismatch")
        approved = {item["spoken"]}
        if role == "Student":
            approved.add("[natural pace] " + item["spoken"])
        require(item["text"] in approved, "Vids text differs from requested speech")
    require(len({i["digest"] for i in items}) == len(items), "Duplicate turn in job")
    return items, scenes, set(confirmed)


def timed_audio(path, scenes):
    duration = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]
        )
    )
    require(math.isfinite(duration) and duration > 0 and scenes, "Empty media timeline")
    starts = [float(s["start"]) for s in scenes]
    lengths = [float(s["duration"]) for s in scenes]
    require(
        abs(starts[0]) < 0.06
        and all(math.isfinite(x) and x >= 0 for x in starts)
        and all(math.isfinite(x) and x > 0 for x in lengths),
        "Invalid timeline",
    )
    for start, end, length in zip(starts, starts[1:] + [duration], lengths):
        require(end > start and abs(end - start - length) < 0.30, "Scene boundaries differ from export")
    require(abs(sum(lengths) - duration) < max(0.45, 0.065 * len(scenes)), "Export length differs")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            "aresample=24000:async=1:first_pts=0",
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-f",
            "s16le",
            "-",
        ]
    )
    audio = array.array("h")
    audio.frombytes(raw)
    # An empty visual tail need not contain an encoded audio packet.
    if len(audio) < round(duration * RATE):
        audio.extend(array.array("h", [0]) * (round(duration * RATE) - len(audio)))
    bounds = [0]
    width = round(0.012 * RATE)
    for start in starts[1:]:
        center = round(start * RATE)
        lo = max(bounds[-1] + 1, center - round(0.09 * RATE))
        hi = min(len(audio) - width, center + round(0.09 * RATE))
        require(hi > lo, "Scene boundary falls outside decoded audio")
        windows = [(sum(x * x for x in audio[n : n + width : 4]), n + width // 2) for n in range(lo, hi, 48)]
        minimum = min(power for power, _ in windows)
        # Choose the nearest equally quiet frame when the inter-scene gap is silent.
        tolerance = (32768**2) * 0.000001 * (width // 4)
        bounds.append(
            min((n for power, n in windows if power <= minimum + tolerance), key=lambda n: abs(n - center))
        )
    bounds.append(min(len(audio), round(duration * RATE)))
    require(all(a < b for a, b in zip(bounds, bounds[1:])), "Invalid decoded boundaries")
    return audio, bounds


def extract(item, samples, dest):
    # Retain a short natural leading and ending pause; keep the original speech rate.
    front = next((j for j, x in enumerate(samples) if abs(x) > 131), None)
    require(front is not None, f"Silent scene {item['digest']}")
    back = next(j for j in range(len(samples) - 1, -1, -1) if abs(samples[j]) > 131)
    clip = samples[max(0, front - round(0.12 * RATE)) : back + round(0.17 * RATE) + 1]
    require(
        sum(abs(x) > 131 for x in clip[::8]) >= 0.08 * RATE / 8,
        f"Insufficient voiced audio for {item['digest']}",
    )
    words = len(item["spoken"].split())
    wpm = words * 60 * RATE / len(clip)
    require(words < 15 or 60 < wpm < 305, f"Implausible speech duration ({wpm:.0f} wpm): {item['spoken']}")
    with wave.open(str(dest), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(clip.tobytes())
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def export(run, output):
    items, scenes, confirmed = verify_run(run)
    output.mkdir(parents=True, exist_ok=True)
    verified = {}
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        stage = Path(temporary)
        if confirmed:
            audio, bounds = timed_audio(run / "mix.mp4", scenes)
            for number in sorted(confirmed):
                item = items[number - 1]
                key = item["digest"]
                wav = stage / (key + ".wav")
                verified[key] = extract(item, audio[bounds[number - 1] : bounds[number]], wav)
        for key in verified:
            os.replace(stage / (key + ".wav"), output / (key + ".wav"))
            (output / (key + ".kokoro")).unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=run, delete=False) as out:
        json.dump({"verified": verified}, out, sort_keys=True)
        out.write("\n")
    os.replace(out.name, run / "media.json")
    return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(f"Verified {len(export(args.run, args.output))} Vids voice scenes")


if __name__ == "__main__":
    main()
