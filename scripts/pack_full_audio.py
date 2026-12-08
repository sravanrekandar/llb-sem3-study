"""Join verified scene WAVs at their original tempo and package each paper's full answers.

Input plan from build_full_audio.py: {paper: {question: {parts: [{title, turns}]}}}.
Provide one mono PCM16/24 kHz WAV per unique speaker and text at
SCENES/<sha256(UTF-8 speaker + newline + text)>.wav. Identical scenes may be reused.
For local Kokoro narration in a Google Vids script, add a sibling .kokoro marker.
"""

import argparse
import array
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import wave
import zipfile

from build_audio_scripts import scene_ssml, write_entry

ROOT = Path(__file__).resolve().parents[1]
RATE = 24000
PAUSE_MS = 330
ENCODING = 'mono-mp3-48k-24khz-v1'


def scene_key(turn):
    return hashlib.sha256((turn['speaker'] + '\n' + turn['text']).encode()).hexdigest()


def save_json(path, value):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False, encoding='utf-8') as out:
        json.dump(value, out, ensure_ascii=False, separators=(',', ':'))
        out.write('\n')
    os.chmod(out.name, 0o644)
    os.replace(out.name, path)


def read_scene(path):
    with wave.open(str(path), 'rb') as stream:
        if (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) != (1, 2, RATE):
            raise ValueError(f'Expected 24 kHz mono PCM16: {path}')
        frames = stream.getnframes()
        data = stream.readframes(frames)
        if frames < RATE // 4 or len(data) != frames * 2:
            raise ValueError(f'Incomplete scene: {path}')
        samples = array.array('h')
        samples.frombytes(data)
        if sys.byteorder != 'little':
            samples.byteswap()
        if max(samples[::16], default=0) < 80:
            raise ValueError(f'Silent scene: {path}')
        return data


def make_part(job):
    scenes, target = job
    pause = bytes(2 * RATE * PAUSE_MS // 1000)
    audio = pause.join(read_scene(file) for file in scenes)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.mp3', delete=False) as out:
        tmp = Path(out.name)
    try:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 's16le',
                        '-ar', str(RATE), '-ac', '1', '-i', 'pipe:0',
                        '-c:a', 'libmp3lame', '-b:a', '48k', str(tmp)], input=audio, check=True)
        tmp.chmod(0o644)
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    return target, round(len(audio) / (2 * RATE), 2)


def write_pack(paper, entries, path=None):
    path = path or ROOT / 'data/audio' / f'{paper}-full-scripts.zip'
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
    try:
        with zipfile.ZipFile(tmp, 'w') as archive:
            write_entry(archive, 'README.txt', (
                'Each question has one numbered folder per audio part. In Google Vids, use one scene '
                'per numbered turn, choose the listed voice, and paste the line underneath. Each XML '
                'file contains the same spoken text for an SSML-capable renderer. The recordings '
                'use original tempo. Playback speed is adjustable in the study guide.\n'))
            for key, entry in entries.items():
                for index, part in enumerate(entry['parts'], 1):
                    prefix = f'{key}/part-{index:02d}'
                    lines = [f'Part {index} of {len(entry["parts"])} · {part["title"]}']
                    for n, turn in enumerate(part['turns'], 1):
                        role = turn['speaker']
                        voice = {'Student': 'Fola', 'Tutor': 'Holt'}[role]
                        cue = '[natural pace] ' if role == 'Student' else ''
                        lines.extend(['', f'Scene {n} · {role} · {voice}', cue + turn['text']])
                        write_entry(archive, f'{prefix}/{n:02d}-{voice}.ssml',
                                    scene_ssml(turn['text'], PAUSE_MS))
                    write_entry(archive, f'{prefix}/google-vids.txt', '\n'.join(lines) + '\n')
        tmp.chmod(0o644)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def published_entries(path, planned):
    """Validate retained recordings before adding new questions to a paper."""
    if not path.exists():
        return {}
    existing = json.loads(path.read_text(encoding='utf-8'))
    for key, entry in existing.items():
        if key not in planned or [
                {'title': part['title'], 'turns': part['turns']} for part in entry['parts']
        ] != planned[key]['parts']:
            raise ValueError(f'{path.name}/{key}: published dialogue changed; rebuild the paper')
        for part in entry['parts']:
            media = ROOT / part['src']
            if not media.is_file():
                raise ValueError(f'Missing published recording: {media}')
            if part.get('revision') and hashlib.sha256(media.read_bytes()).hexdigest()[:12] != part['revision']:
                raise ValueError(f'Published audio revision differs: {media}')
    return existing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('scenes', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--paper', action='append', help='Package just this paper (repeatable)')
    parser.add_argument('--scripts-only', action='store_true')
    parser.add_argument('--append', action='store_true',
                        help='Retain verified existing recordings and package only new questions')
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    standalone = None
    script_path = None
    if isinstance(plan.get('parts'), list):
        # A catalogued expanded essay retains its written sections and separate MP3 URLs.
        catalog = json.loads((ROOT / 'data/catalog.json').read_text())
        matches = [s for s in catalog['subjects'] if s.get('expandedEssay')
                   and (ROOT / s['expandedEssay']['file']).resolve() == args.plan.resolve()]
        if len(matches) != 1:
            parser.error('Choose an expanded essay manifest registered in data/catalog.json')
        subject = matches[0]
        if args.paper and args.paper != [subject['id']]:
            parser.error('The selected paper differs from the expanded essay')
        standalone = plan
        if args.append:
            parser.error('--append is for adding questions to a full paper')
        script_path = ROOT / standalone['scriptFile']
        plan = {subject['id']: {subject['expandedEssay']['key']: standalone}}
    for paper in args.paper or plan:
        entries = plan[paper]
        if args.scripts_only:
            write_pack(paper, entries, script_path)
            continue
        jobs = {}
        manifest = ROOT / 'data/audio' / f'{paper}-full.json'
        result = published_entries(manifest, entries) if args.append else {}
        additions = [key for key in entries if key not in result]
        for key in additions:
            entry = entries[key]
            parts = []
            for i, part in enumerate(entry['parts'], 1):
                ids = tuple(scene_key(turn) for turn in part['turns'])
                if ids not in jobs:
                    version = hashlib.sha256((ENCODING + ''.join(ids)).encode()).hexdigest()[:10]
                    target = ROOT / 'assets/audio' / paper / 'full' / f'{key}-{i:02d}-{version}.mp3'
                    if standalone:
                        target = ROOT / part['src']
                    jobs[ids] = ([args.scenes / (digest + '.wav') for digest in ids], target)
                record = dict(part, src=jobs[ids][1].relative_to(ROOT).as_posix())
                local = [n for n, digest in enumerate(ids, 1)
                         if (args.scenes / (digest + '.kokoro')).is_file()]
                if local or standalone:
                    record['localTurns'] = local
                parts.append(record)
            result[key] = {'parts': parts}
        missing = {file for files, _ in jobs.values() for file in files if not file.is_file()}
        if missing:
            raise SystemExit(f'{paper}: awaiting {len(missing)} unique scenes')
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            durations = dict(pool.map(make_part, jobs.values()))
        revisions = {path: hashlib.sha256(path.read_bytes()).hexdigest()[:12] for path in durations}
        for key in additions:
            for part in result[key]['parts']:
                path = ROOT / part['src']
                part['seconds'] = durations[path]
                part['revision'] = revisions[path]
        write_pack(paper, entries, script_path)
        if standalone:
            entry = next(iter(result.values()))
            save_json(args.plan, dict(standalone, parts=entry['parts']))
        else:
            save_json(manifest, result)
        label = 'question' if len(result) == 1 else 'questions'
        print(f'{paper}: {len(result)} {label}, {len(durations)} MP3 files encoded', flush=True)


if __name__ == '__main__':
    main()
