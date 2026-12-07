"""Check the five papers' full-answer audio against the written answer banks.

Run python3 scripts/validate_full_audio.py. Requires ffprobe and ffmpeg to
inspect and decode every distinct MP3. With --scenes, compare decoded speech
to each source WAV at its expected position. --scripts-only verifies the script packs
before the media is ready. --paper ID limits either check to one paper.
"""

import argparse
import array
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import wave
import xml.etree.ElementTree as ET
import zipfile

from build_full_audio import MAX_WORDS, ROOT, paper, read_json, spoken


def require(condition, context):
    if not condition:
        raise ValueError(context)


def normalized(text):
    return re.sub(r"[^\w]+", " ", text.casefold()).strip()


def check_source(meta, ordered):
    bank = read_json(ROOT / meta["answersFile"])
    subject = read_json(ROOT / meta["file"])
    cases = {item["id"]: item for item in subject["cases"]}
    sections = {item["id"]: item for item in subject["sections"]}
    entries = {q["id"]: q for q in bank["questions"]}
    entries.update((part + "-" + topic, answer)
                   for topic, bundle in bank["topicAnswers"].items() for part, answer in bundle.items())
    entries.update(("problem-" + key, answer) for key, answer in bank["problemAnswers"].items())
    require(entries.keys() == ordered.keys(), f'{meta["id"]}: question route IDs differ')
    for key, answer in entries.items():
        turns = [t for part in ordered[key]["parts"] for t in part["turns"]]
        all_text = normalized(" ".join(t["text"] for t in turns))
        require({t["speaker"] for t in turns} == {"Student", "Tutor"}, f"{key}: speakers")
        fields = [answer["prompt"]]
        for block in answer["blocks"]:
            if block.get("text"):
                fields.append(block["text"])
            for sid in block.get("sections", []):
                fields.extend(sections[sid][k] for k in ("act", "section", "title"))
            for cid in block.get("cases", []):
                names = ["title", "year", "court", "ratio"]
                if block.get("detail"):
                    names.extend(("facts", "judgment"))
                for field in names:
                    value = str(cases[cid][field])
                    if value == "United Kingdom (historical common-law authority)":
                        value = "a historical United Kingdom authority"
                    fields.append(value)
        for value in fields:
            require(normalized(spoken(value)) in all_text,
                    f'{meta["id"]}/{key}: missing written content: {value}')


def check_pack(path, entries):
    expected = {"README.txt"}
    with zipfile.ZipFile(path) as archive:
        for key, entry in entries.items():
            for i, part in enumerate(entry["parts"], 1):
                folder = f"{key}/part-{i:02d}"
                lines = [f'Part {i} of {len(entry["parts"])} · {part["title"]}']
                words = sum(len(t["text"].split()) for t in part["turns"])
                require(0 < words <= MAX_WORDS, f"{path.name}/{folder}: {words} words")
                for j, turn in enumerate(part["turns"], 1):
                    voice = {"Student": "Fola", "Tutor": "Holt"}[turn["speaker"]]
                    scene = f"{folder}/{j:02d}-{voice}.ssml"
                    expected.add(scene)
                    root = ET.fromstring(archive.read(scene))
                    require(root.tag == "{http://www.w3.org/2001/10/synthesis}speak",
                            f"{path.name}/{scene}: invalid SSML root")
                    require("".join(root.itertext()) == turn["text"],
                            f"{path.name}/{scene}: text differs from spoken answer")
                    cue = "[natural pace] " if turn["speaker"] == "Student" else ""
                    lines.extend(["", f'Scene {j} · {turn["speaker"]} · {voice}', cue + turn["text"]])
                script = f"{folder}/google-vids.txt"
                expected.add(script)
                require(archive.read(script).decode().splitlines() == lines,
                        f"{path.name}/{script}: Vids text, order, or voice differs")
        names = archive.namelist()
        require(set(names) == expected and len(names) == len(expected),
                f"{path.name}: unexpected or repeated ZIP entries")
        require(archive.read("README.txt").strip(), f"{path.name}: missing instructions")


def scene_digest(turn):
    return hashlib.sha256((turn["speaker"] + "\n" + turn["text"]).encode()).hexdigest()


def check_scene_audio(decoded, turns, scenes, rate, path):
    # The encoder preserves timing. Correlate samples inside each turn, so
    # swapped or omitted lines are detected even when durations are similar.
    position = 0
    for index, turn in enumerate(turns):
        digest = scene_digest(turn)
        with wave.open(str(scenes / (digest + ".wav")), "rb") as src:
            require((src.getnchannels(), src.getsampwidth(), src.getframerate()) == (1, 2, rate),
                    f"{digest}: source format differs")
            samples = array.array("h")
            samples.frombytes(src.readframes(src.getnframes()))
        source = samples[::89]
        rendered = decoded[position:position + len(samples):89]
        require(len(source) == len(rendered), f"{path}: truncated scene {index + 1}")
        energy = sum(x * x for x in source) * sum(y * y for y in rendered)
        dot = sum(x * y for x, y in zip(source, rendered))
        require(energy > 0 and dot / (energy ** 0.5) > 0.85, f"{path}: scene {index + 1} mismatch")
        position += len(samples) + round(rate * 0.33)


def packets(jobs, path, scenes=None):
    """ffprobe inspects the compressed stream, FFmpeg fully decodes independently."""
    seconds = jobs[path][0]
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                     "format=size,duration:stream=codec_name,channels,sample_rate",
                                     "-of", "json", str(path)])
    info = json.loads(probe)
    streams = info["streams"]
    require(len(streams) == 1 and streams[0]["codec_name"] == "mp3", f"{path}: expected MP3")
    require(streams[0]["channels"] == 1, f"{path}: expected mono")
    metadata = info["format"]
    require(int(metadata["size"]) == path.stat().st_size > 0, f"{path}: invalid bytes")
    # Some encoders include the encoder delay and terminal padding in container duration.
    require(abs(float(metadata["duration"]) - seconds) <= 0.15, f"{path}: container duration")
    rate = int(streams[0]["sample_rate"]) if scenes else 8000
    decoded = subprocess.check_output([
        "ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-err_detect", "explode",
        "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"
    ])
    require(abs(len(decoded) / (rate * 2) - seconds) <= 0.06, f"{path}: decoded duration")
    # Check the high byte of a 16-bit sample every 10 ms, allowing signed PCM.
    require(any(2 <= v <= 253 for v in decoded[1::rate // 50]), f"{path}: silent recording")
    if scenes:
        samples = array.array("h")
        samples.frombytes(decoded)
        check_scene_audio(samples, jobs[path][1], scenes, rate, path)


def check_manifest(meta, expected, workers, scenes):
    sid = meta["id"]
    actual = read_json(ROOT / meta["fullAudioFile"])
    require(actual.keys() == expected.keys(), f"{sid}: manifest route IDs differ")
    jobs = {}
    folder = ROOT / "assets/audio" / sid / "full"
    for key, entry in expected.items():
        parts = actual[key]["parts"]
        require(len(parts) == len(entry["parts"]), f"{sid}/{key}: part count differs")
        for i, (part, plan) in enumerate(zip(parts, entry["parts"]), 1):
            label = f"{sid}/{key}/{i}"
            require(part["title"] == plan["title"] and part["turns"] == plan["turns"],
                    f"{label}: title, speakers, order or transcript differs")
            local = part.get("localTurns", [])
            require(isinstance(local, list) and
                    all(type(n) is int and 1 <= n <= len(part["turns"]) for n in local) and
                    local == sorted(set(local)), f"{label}: invalid local voice indexes")
            if scenes:
                expected_local = [j for j, t in enumerate(part["turns"], 1)
                                  if (scenes / (scene_digest(t) + ".kokoro")).is_file()]
                require(local == expected_local, f"{label}: voice source indexes differ")
            media = (ROOT / part["src"]).resolve()
            require(media.parent == folder and media.suffix == ".mp3", f"{label}: media path {media}")
            require(media.is_file() and part["seconds"] > 0, f"{label}: missing media or duration")
            if "revision" in part:
                revision = hashlib.sha256(media.read_bytes()).hexdigest()[:12]
                require(part["revision"] == revision, f"{label}: MP3 revision digest differs")
            identity = (part["seconds"], part["turns"])
            if media in jobs:
                require(identity == jobs[media], f"{label}: file reused for a different script")
            jobs[media] = identity
    require(set(folder.glob("*.mp3")) == jobs.keys(), f"{sid}: orphan or missing MP3")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda path: packets(jobs, path, scenes), jobs))
    return len(jobs), sum(v[0] for v in jobs.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", action="append", help="Limit verification to this paper (repeatable)")
    parser.add_argument("--scenes", type=Path, help="Compare each turn to its original WAV")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent MP3 decoders")
    parser.add_argument("--scripts-only", action="store_true")
    args = parser.parse_args()
    catalog = read_json(ROOT / "data/catalog.json")
    metadata = {s["id"]: s for s in catalog["subjects"]}
    require(len(metadata) == len(catalog["subjects"]), "Duplicate subject ID")
    require(any(m["route"] == "#/audio" for m in catalog["menus"]), "Missing global audio navigation")
    for sid in args.paper or metadata:
        meta = metadata[sid]
        require(meta["fullAudioFile"] == f"data/audio/{sid}-full.json", f"{sid}: manifest URL")
        _, expected = paper(meta)
        check_source(meta, expected)
        check_pack(ROOT / "data/audio" / f"{sid}-full-scripts.zip", expected)
        count = sum(len(q["parts"]) for q in expected.values())
        media = ""
        if not args.scripts_only:
            files, seconds = check_manifest(meta, expected, args.workers, args.scenes)
            media = f", {files} fully decoded MP3 files ({seconds / 3600:.2f} hours)"
        print(f"{sid}: {len(expected)} answer routes, {count} numbered parts{media}", flush=True)


if __name__ == "__main__":
    main()
