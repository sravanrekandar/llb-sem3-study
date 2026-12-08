"""Render missing dialogue turns with the study guide's local Kokoro voices.

Use a Python environment containing kokoro-onnx, onnxruntime and soundfile:
  python scripts/render_kokoro_scenes.py PLAN.json SCENES --model MODEL.onnx --voices VOICES.bin --previous-years

SCENES may contain verified Google Vids or Kokoro turns. The packer reads the
sibling .kokoro markers when crediting each turn in the published transcript.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import tempfile

from pack_full_audio import RATE, scene_key


def load_voice_model(model_path, voices_path):
    global model
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(model_path), sess_options=options,
                                   providers=["CPUExecutionProvider"])
    model = Kokoro.from_session(session, str(voices_path))


def render(job):
    import numpy as np
    import soundfile as sf

    path, turn = job
    if path.is_file():
        return
    voice, lang = {"Student": ("af_heart", "en-us"), "Tutor": ("bm_george", "en-gb")}[turn["speaker"]]
    audio, rate = model.create(turn["text"], voice=voice, lang=lang, speed=1)
    active = np.flatnonzero(np.abs(audio) > 0.004)
    if rate != RATE or len(active) < RATE // 12:
        raise ValueError(f"Invalid speech for {path.stem}")
    audio = audio[max(0, active[0] - RATE // 10):active[-1] + int(0.17 * RATE)]
    words = len(turn["text"].split())
    if words >= 15 and not 45 < words * 60 * RATE / len(audio) < 360:
        raise ValueError(f"Unexpected speech duration for {path.stem}")
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".wav", delete=False) as file:
        temp = Path(file.name)
    try:
        sf.write(temp, audio, RATE, format="WAV", subtype="PCM_16")
        if path.is_file():
            return
        path.with_suffix(".kokoro").touch()
        try:
            os.link(temp, path)
        except FileExistsError:
            pass  # Another renderer published a complete scene first.
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("scenes", type=Path)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--voices", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--paper", action="append", help="Render a specific paper (repeatable)")
    parser.add_argument("--previous-years", action="store_true", help="Only render previous-year additions")
    args = parser.parse_args()
    args.scenes.mkdir(parents=True, exist_ok=True)
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    jobs = {}
    for sid in args.paper or plan:
        for key, entry in plan[sid].items():
            if args.previous_years and not key.startswith(("pyq-", "problem-pyq-")):
                continue
            for part in entry["parts"]:
                for turn in part["turns"]:
                    path = args.scenes / (scene_key(turn) + ".wav")
                    if not path.is_file():
                        jobs[path] = turn
    print(f"{len(jobs)} new scenes", flush=True)
    if jobs:
        with ProcessPoolExecutor(max_workers=args.workers, initializer=load_voice_model,
                                 initargs=(args.model, args.voices)) as pool:
            for index, _ in enumerate(pool.map(render, jobs.items()), 1):
                if index % 25 == 0 or index == len(jobs):
                    print(f"{index}/{len(jobs)} scenes ready", flush=True)


if __name__ == "__main__":
    main()
