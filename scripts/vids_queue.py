"""Pace, resume and verify Google Vids voiceover generation for an exam narration plan.

Examples:
  python3 scripts/vids_queue.py PLAN --dry-run
  python3 scripts/vids_queue.py PLAN --output ./voices --workshop ../google-vids-workshop
  python3 scripts/vids_queue.py --status

Use one private --work-dir per Google account for a shared rolling rate limit.
Each concurrent browser needs its own already signed-in --profile. The default uses
one worker, three scenes, 260 words, 60 seconds between submissions and 24 per rolling hour.
"""

import argparse
import concurrent.futures
import contextlib
import datetime
import fcntl
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from build_audio_scripts import scene_ssml
from pack_full_audio import read_scene

ROOT = Path(__file__).resolve().parent
DEFAULT_WORK = Path.home() / ".local/share/sem3-study/vids"
DEFAULT_PROFILE = Path.home() / ".local/share/vids-automation-chrome"
VOICES = {"Student": "Fola", "Tutor": "Holt"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS batches (
 id TEXT PRIMARY KEY, profile TEXT NOT NULL, status TEXT NOT NULL, created REAL NOT NULL,
 submitted REAL, finished REAL, error TEXT
);
CREATE TABLE IF NOT EXISTS dispatches (batch TEXT PRIMARY KEY, acked REAL);
CREATE TABLE IF NOT EXISTS members (
 batch TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(batch,digest)
);
CREATE TABLE IF NOT EXISTS verified (
 digest TEXT PRIMARY KEY, sha256 TEXT NOT NULL, batch TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS limits (id INTEGER PRIMARY KEY CHECK(id=1), minimum_gap REAL NOT NULL,
 hourly INTEGER NOT NULL, cooldown REAL NOT NULL DEFAULT 0, streak INTEGER NOT NULL DEFAULT 0);
"""


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
    os.replace(out.name, path)


def connect(work):
    con = sqlite3.connect(work / "ledger.sqlite3", timeout=30, isolation_level=None)
    con.row_factory = sqlite3.Row
    return con


def plan_items(path):
    turns = {}

    def visit(node, label):
        if not isinstance(node, dict):
            return
        if "parts" in node:
            for part in node["parts"]:
                for turn in part["turns"]:
                    role, spoken = turn["speaker"], turn["text"].strip()
                    if role not in VOICES or not spoken or spoken != turn["text"]:
                        raise ValueError("Invalid speaker or empty/untrimmed spoken text")
                    digest = hashlib.sha256((role + "\n" + spoken).encode()).hexdigest()
                    text = ("[natural pace] " if role == "Student" else "") + spoken
                    if len(text.encode("utf-16-le")) // 2 > 2500:
                        raise ValueError(f"Split the source turn to fit Vids: {label}, {digest}")
                    turns.setdefault(
                        digest,
                        {
                            "digest": digest,
                            "voice": VOICES[role],
                            "spoken": spoken,
                            "text": text,
                            "ssml": scene_ssml(spoken, 330).decode(),
                            "source": label,
                        },
                    )
            return
        for key, value in node.items():
            visit(value, (label + "/" + key).strip("/"))

    visit(read(path), "")
    if not turns:
        raise ValueError("Plan contains no parts with spoken turns")
    return turns


def request_history(con):
    modern = con.execute("SELECT 1 FROM sqlite_master WHERE name='dispatches'").fetchone()
    if modern:
        return (
            "SELECT COALESCE(d.acked,b.submitted) AS at FROM batches b LEFT JOIN dispatches d "
            "ON b.id=d.batch WHERE b.submitted IS NOT NULL"
        )
    return "SELECT submitted AS at FROM batches WHERE submitted IS NOT NULL"


def eligible_at(con, now, minimum_gap=None, hourly=None):
    limits = con.execute("SELECT * FROM limits WHERE id=1").fetchone()
    minimum_gap = limits["minimum_gap"] if minimum_gap is None else minimum_gap
    hourly = limits["hourly"] if hourly is None else hourly
    # Use the observed post-click time when available. An unacknowledged click owns the
    # dispatch lane until its project is reconciled, even with independent Chrome profiles.
    dispatch = con.execute("SELECT 1 FROM sqlite_master WHERE name='dispatches'").fetchone()
    if dispatch and con.execute("SELECT 1 FROM dispatches WHERE acked IS NULL LIMIT 1").fetchone():
        return float("inf")
    history = request_history(con) + " ORDER BY at DESC LIMIT ?"
    times = [r[0] for r in con.execute(history, (hourly,))]
    next_time = limits["cooldown"]
    if times:
        next_time = max(next_time, times[0] + minimum_gap)
    if len(times) == hourly:
        next_time = max(next_time, times[-1] + 3600)
    return max(now, next_time)


def check_dispatch(con):
    failed = con.execute(
        "SELECT id FROM batches JOIN dispatches ON batch=id WHERE acked IS NULL AND error IS NOT NULL LIMIT 1"
    ).fetchone()
    if failed:
        raise ValueError(f"Reconcile outstanding dispatch {failed[0]} before another submission")


def permit(work, batch):
    """The browser calls this immediately before its only generation click."""
    with contextlib.closing(connect(work)) as con:
        while True:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("SELECT submitted,status FROM batches WHERE id=?", (batch,)).fetchone()
            if not row or row["submitted"] is not None or row["status"] != "active":
                con.rollback()
                raise ValueError("Duplicated or unknown submission permit")
            check_dispatch(con)
            now = time.time()
            wait = eligible_at(con, now) - now
            if wait <= 0:
                con.execute("UPDATE batches SET submitted=? WHERE id=?", (now, batch))
                con.execute("INSERT INTO dispatches(batch) VALUES(?)", (batch,))
                con.commit()
                print(f"Submission permitted at {now:.3f} for {batch}", flush=True)
                return
            con.rollback()
            time.sleep(min(2 if not math.isfinite(wait) else 30, wait))


def acknowledge(work, batch):
    with contextlib.closing(connect(work)) as con:
        r = con.execute("SELECT submitted FROM batches WHERE id=?", (batch,)).fetchone()
        if not r or r[0] is None:
            raise ValueError("No prior submission permit to acknowledge")
        con.execute(
            "INSERT INTO dispatches(batch,acked) VALUES(?,?) ON CONFLICT(batch) "
            "DO UPDATE SET acked=COALESCE(dispatches.acked,excluded.acked)",
            (batch, time.time()),
        )


def candidates(con, turns, max_attempts):
    attempts, active, accepted = {}, set(), set()
    if con is not None:
        attempts = dict(
            con.execute(
                "SELECT digest,COUNT(*) FROM members JOIN batches ON batch=id "
                "WHERE submitted IS NOT NULL GROUP BY digest"
            )
        )
        active = {
            r[0]
            for r in con.execute("SELECT digest FROM members JOIN batches ON batch=id WHERE status='active'")
        }
        accepted = {r[0] for r in con.execute("SELECT digest FROM verified")}
    rows = [
        t
        for h, t in turns.items()
        if h not in accepted and h not in active and attempts.get(h, 0) < max_attempts
    ]
    return sorted(rows, key=lambda t: attempts.get(t["digest"], 0))


def next_group(items, max_scenes, max_words):
    group = []
    words = 0
    for item in items:
        n = len(item["spoken"].split())
        if n > max_words:
            raise ValueError(f"Turn {item['digest']} needs {n} words. Raise --max-words or split its source.")
        if group and (item["voice"] != group[0]["voice"] or words + n > max_words):
            continue
        group.append(item)
        words += n
        if len(group) >= max_scenes:
            break
    return group


def publish(work, output, entries):
    """Mirror provider-verified canonical files into the consumer cache atomically."""
    output.mkdir(parents=True, exist_ok=True)
    for digest, expected in entries:
        source = work / "wav" / (digest + ".wav")
        if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Canonical WAV missing or changed: {digest}")
        target = output / source.name
        if target.resolve() != source.resolve() and (
            not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest() != expected
        ):
            tmp = target.with_name("." + uuid.uuid4().hex + ".wav")
            try:
                shutil.copyfile(source, tmp)
                os.replace(tmp, target)
            finally:
                tmp.unlink(missing_ok=True)
        target.with_suffix(".kokoro").unlink(missing_ok=True)


def import_history(con, roots, profile, work):
    """Import create-once receipts from older workshop jobs. Repeated imports are idempotent."""
    count = 0
    for root in roots:
        files = (
            [root]
            if root.is_file()
            else sorted(list(root.rglob("request.json")) + list(root.rglob("generation-request.json")))
        )
        if not files:
            raise ValueError(f"No Google Vids generation request receipts found in {root}")
        for file in files:
            if (work / "runs").resolve() in file.resolve().parents:
                continue
            entry = read(file)
            url = entry["url"]
            if not re.fullmatch(r"https://docs\.google\.com/videos/d/[\w-]+/edit", url):
                raise ValueError(f"Unexpected project in {file}")
            parsed = datetime.datetime.fromisoformat(entry["at"].replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                raise ValueError(f"Missing receipt timezone in {file}")
            stamp = parsed.timestamp()
            if not math.isfinite(stamp) or stamp > time.time() + 5:
                raise ValueError(f"Invalid submission timestamp in {file}")
            key = "legacy-" + hashlib.sha256((url + "\n" + str(stamp)).encode()).hexdigest()
            added = con.execute(
                "INSERT OR IGNORE INTO batches(id,profile,status,created,submitted,finished) "
                "VALUES(?,?,'external',?,?,?)",
                (key, profile, stamp, stamp, stamp),
            )
            count += added.rowcount
    return count


def import_voices(con, receipt_file, source_dir, work):
    """Trust a legacy scene only after matching its Google track, file digest and PCM format."""
    index = read(receipt_file)
    count = 0
    for digest, row in index.items():
        expected = row["wavSha256"]
        if not all(re.fullmatch("[0-9a-f]{64}", val) for val in (digest, expected)):
            raise ValueError("Invalid digest in Google voice manifest")
        project = receipt_file.parent / row["project"]
        meta = read(project / "generated.json")
        proof = project / row["receipt"]
        if not proof.is_file():
            raise ValueError(f"Missing scene verification record: {proof}")
        voice, number = row["voice"], int(row["scene"])
        if (
            voice not in VOICES.values()
            or number < 1
            or sum(f" - {voice} starting in scene {number} at " in label for label in meta["tracks"]) != 1
        ):
            raise ValueError(f"Unverified voice or scene: {project}, {number}")
        # Current workshop receipts store the spoken text. Older archives name a verified
        # SSML document for each scene. Bind that source to the content-addressed key too.
        if row["receipt"].endswith(".trim.json"):
            spoken = read(proof)["original"]
        elif "items" in meta:
            spoken = meta["items"][number - 1]["spoken"]
        else:
            enhanced = read(project / "enhanced.json")["scenes"][number - 1]
            spoken = "".join(ET.parse(project / enhanced["ssml"]).getroot().itertext()).strip()
        role = next(role for role, name in VOICES.items() if name == voice)
        if hashlib.sha256((role + "\n" + spoken).encode()).hexdigest() != digest:
            raise ValueError(f"Source narration differs from the manifest: {digest}")
        source = source_dir / (digest + ".wav")
        if (
            source.with_suffix(".kokoro").exists()
            or hashlib.sha256(source.read_bytes()).hexdigest() != expected
        ):
            raise ValueError(f"Source WAV hash or provider marker differs: {digest}")
        read_scene(source)
        if work is not None:
            target = work / "wav" / source.name
            if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest() != expected:
                tmp = target.with_name("." + uuid.uuid4().hex + ".wav")
                try:
                    shutil.copyfile(source, tmp)
                    os.replace(tmp, target)
                finally:
                    tmp.unlink(missing_ok=True)
        con.execute(
            "INSERT OR REPLACE INTO verified VALUES(?,?,?)",
            (digest, expected, "legacy:" + str(proof.resolve())),
        )
        count += 1
    return count


def profile_guard(profiles):
    guards = contextlib.ExitStack()
    try:
        folder = Path.home() / ".local/share/sem3-study/vids-profile-locks"
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        for profile in sorted(set(profiles)):
            name = hashlib.sha256(profile.encode()).hexdigest() + ".lock"
            lock = guards.enter_context((folder / name).open("a"))
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as e:
                raise ValueError(f"Another Vids queue is using this Chrome profile: {profile}") from e
        return guards
    except BaseException:
        guards.close()
        raise


def complete(con, job, verified, tracks, backoff):
    expected = [x["digest"] for x in job["items"]]
    numbers = tracks["confirmed"]
    rejected = tracks["rejected"]
    if sorted(numbers + rejected) != list(range(1, len(expected) + 1)):
        raise ValueError("Confirmed and rejected scene numbers do not partition the request")
    if set(verified) != {expected[n - 1] for n in numbers}:
        raise ValueError("Media receipt does not match confirmed Google tracks")
    now = time.time()
    con.execute("BEGIN IMMEDIATE")
    try:
        for h, checksum in verified.items():
            con.execute("INSERT OR REPLACE INTO verified VALUES(?,?,?)", (h, checksum, job["id"]))
        con.execute("UPDATE dispatches SET acked=COALESCE(acked,?) WHERE batch=?", (now, job["id"]))
        con.execute("UPDATE batches SET status='finished',finished=?,error=NULL WHERE id=?", (now, job["id"]))
        streak = con.execute("SELECT streak FROM limits WHERE id=1").fetchone()[0]
        if rejected:
            delay = min(3600, backoff * (2 if not numbers else 1) * 2 ** min(streak, 5))
            con.execute(
                "UPDATE limits SET cooldown=MAX(cooldown,?),streak=? WHERE id=1", (now + delay, streak + 1)
            )
        else:
            con.execute("UPDATE limits SET streak=0 WHERE id=1")
        con.commit()
    except BaseException:
        con.rollback()
        raise


def generate(args, job):
    work = args.work_dir
    batch = work / "runs" / job["id"]
    with contextlib.closing(connect(work)) as con:
        state = con.execute("SELECT submitted FROM batches WHERE id=?", (job["id"],)).fetchone()
        mode = "reconcile" if state["submitted"] is not None else "prepare"
        con.execute("UPDATE batches SET error=NULL WHERE id=?", (job["id"],))
        try:
            if mode == "prepare":
                last_notice = ""
                while True:
                    now = time.time()
                    earliest = eligible_at(con, now)
                    delay = earliest - now
                    if delay <= 0:
                        break
                    check_dispatch(con)
                    clock = submission_clock(earliest, now)
                    notice = clock["earliestSubmissionLocal"] or "acknowledgement of the previous dispatch"
                    if notice != last_notice:
                        print(f"{job['id']} waiting for {notice}", flush=True)
                        last_notice = notice
                    time.sleep(min(2 if not math.isfinite(delay) else 30, delay))
            adapter = [
                "node",
                str(ROOT / "vids/batch.mjs"),
                str(batch),
                str(args.workshop),
                job["profile"],
                mode,
                sys.executable,
                str(work),
            ]
            try:
                subprocess.run(adapter, check=True)
            except subprocess.CalledProcessError:
                if not (batch / "tracks.json").is_file() or (batch / "mix.mp4").exists():
                    raise
                # The editor already confirmed generation. Only the export is retried.
                # Reconciliation never calls the generation button or consumes a permit.
                print(f"{job['id']} reopening its verified project for one export retry", flush=True)
                adapter[5] = "reconcile"
                subprocess.run(adapter, check=True)
            if con.execute("SELECT submitted FROM batches WHERE id=?", (job["id"],)).fetchone()[0] is None:
                raise ValueError("Adapter returned before obtaining its generation permit")
            tracks = read(batch / "tracks.json")
            verified = {}
            if tracks["confirmed"]:
                subprocess.run(
                    [sys.executable, str(ROOT / "vids_media.py"), str(batch), str(work / "wav")], check=True
                )
                verified = read(batch / "media.json")["verified"]
            publish(work, Path(job.get("output", args.output)), verified.items())
            complete(con, job, verified, tracks, args.backoff_seconds)
            print(f"{job['id']} verified {len(verified)}/{len(job['items'])} scenes", flush=True)
        except BaseException as exc:
            con.execute("UPDATE batches SET error=? WHERE id=?", (str(exc), job["id"]))
            raise


def submission_clock(earliest, now):
    moment = (
        datetime.datetime.fromtimestamp(earliest, datetime.timezone.utc) if math.isfinite(earliest) else None
    )
    return {
        "earliestSubmission": earliest if moment else None,
        "earliestSubmissionUTC": moment.isoformat() if moment else None,
        "earliestSubmissionLocal": moment.astimezone().isoformat(timespec="seconds") if moment else None,
        "secondsUntilSubmission": max(0, math.ceil(earliest - now)) if moment else None,
        "waitingForDispatchAcknowledgement": moment is None,
    }


def show_status(con):
    now = time.time()
    if con is None:
        print(
            json.dumps(
                {"submissionsLastHour": 0, **submission_clock(now, now), "verified": 0, "active": []},
                indent=2,
            )
        )
        return
    active = [
        dict(row) for row in con.execute("SELECT id,submitted,error FROM batches WHERE status='active'")
    ]
    count = con.execute(
        "SELECT COUNT(*) FROM (" + request_history(con) + ") WHERE at>?", (now - 3600,)
    ).fetchone()[0]
    earliest = eligible_at(con, now)
    print(
        json.dumps(
            {
                "submissionsLastHour": count,
                **submission_clock(earliest, now),
                "verified": con.execute("SELECT COUNT(*) FROM verified").fetchone()[0],
                "limits": dict(con.execute("SELECT * FROM limits WHERE id=1").fetchone()),
                "active": active,
            },
            indent=2,
        )
    )


def configure(con, gap, hourly):
    con.executescript(SCHEMA)
    con.execute(
        "INSERT INTO limits(id,minimum_gap,hourly) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET "
        "minimum_gap=excluded.minimum_gap,hourly=excluded.hourly",
        (gap, hourly),
    )


def run(args, turns, con):
    work = args.work_dir
    (work / "runs").mkdir(exist_ok=True)
    (work / "wav").mkdir(exist_ok=True)
    configure(con, args.interval_seconds, args.max_requests_per_hour)
    if args.import_requests:
        print(
            "Imported historical submissions:",
            import_history(con, args.import_requests, args.profile[0], work),
        )
    if args.import_voices:
        print(
            "Verified imported Google WAVs:", import_voices(con, args.import_voices, args.source_wavs, work)
        )
    if args.import_only:
        return 0
    verified = dict(con.execute("SELECT digest,sha256 FROM verified"))
    publish(work, args.output, [(h, verified[h]) for h in turns if h in verified])
    planned = 0
    budget = args.max_requests if args.max_requests is not None else math.inf
    with concurrent.futures.ThreadPoolExecutor(args.concurrency) as pool:
        active = {}
        while True:
            occupied = {job["profile"] for job in active.values()}
            running = {job["id"] for job in active.values()}
            pending = con.execute(
                "SELECT b.id,b.profile,b.submitted FROM batches b LEFT JOIN dispatches d ON d.batch=b.id "
                "WHERE b.status='active' ORDER BY CASE WHEN d.batch IS NOT NULL AND d.acked IS NULL "
                "THEN 0 WHEN b.submitted IS NOT NULL THEN 1 ELSE 2 END,b.created"
            ).fetchall()
            for record in pending:
                if len(active) >= (1 if args.once else args.concurrency):
                    break
                if record["profile"] in occupied or record["id"] in running:
                    continue
                if record["submitted"] is None:
                    if planned >= budget:
                        continue
                    planned += 1
                if record["profile"] not in args.profile:
                    raise ValueError(
                        "Resume outstanding batch with its original --profile: " + record["profile"]
                    )
                job = read(work / "runs" / record["id"] / "job.json")
                active[pool.submit(generate, args, job)] = job
                occupied.add(job["profile"])
            while (
                planned < budget
                and len(active) < args.concurrency
                and (not args.once or planned == 0 and not pending)
            ):
                group = next_group(candidates(con, turns, args.max_attempts), args.max_scenes, args.max_words)
                if not group:
                    break
                profile = next(p for p in args.profile if p not in occupied)
                batch_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:10]
                job = {
                    "id": batch_id,
                    "title": f"{args.plan.stem} · {group[0]['voice']} · {batch_id}",
                    "profile": profile,
                    "output": str(args.output),
                    "voice": group[0]["voice"],
                    "items": group,
                }
                directory = work / "runs" / batch_id
                directory.mkdir()
                save(directory / "job.json", job)
                con.execute("BEGIN IMMEDIATE")
                con.execute(
                    "INSERT INTO batches(id,profile,status,created) VALUES(?,?,'active',?)",
                    (batch_id, profile, time.time()),
                )
                con.executemany("INSERT INTO members VALUES(?,?)", [(batch_id, i["digest"]) for i in group])
                con.commit()
                active[pool.submit(generate, args, job)] = job
                occupied.add(profile)
                planned += 1
            if not active:
                break
            finished, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in finished:
                del active[future]
                future.result()
            if args.once:
                break
    verified = dict(con.execute("SELECT digest,sha256 FROM verified"))
    publish(work, args.output, [(h, verified[h]) for h in turns if h in verified])
    missing = sum(h not in verified for h in turns)
    print(f"Plan coverage {len(turns) - missing}/{len(turns)} unique turns")
    return int(bool(missing) and not args.once and planned < budget)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", nargs="?", type=Path)
    p.add_argument("--work-dir", type=Path, default=DEFAULT_WORK)
    p.add_argument(
        "--output", type=Path, help="Publish verified WAVs here, including replacements for local voices"
    )
    p.add_argument(
        "--import-requests",
        type=Path,
        action="append",
        default=[],
        metavar="RECEIPT_OR_DIR",
        help="Import past workshop submission timestamps into the rolling quota",
    )
    p.add_argument(
        "--import-voices",
        type=Path,
        metavar="VERIFIED_TURNS_JSON",
        help="Verify and reuse a legacy Google Vids scene manifest",
    )
    p.add_argument("--source-wavs", type=Path, help="Legacy source WAV directory for --import-voices")
    p.add_argument(
        "--import-only", action="store_true", help="Import receipts and exit before opening Chrome"
    )
    p.add_argument(
        "--workshop",
        type=Path,
        default=Path(os.environ.get("VIDS_WORKSHOP", ROOT.parent.parent.parent / "google-vids-workshop")),
    )
    p.add_argument(
        "--profile",
        action="append",
        help="Dedicated signed-in Chrome profile; repeat for independent workers",
    )
    p.add_argument("--max-scenes", type=int, default=3)
    p.add_argument("--max-words", type=int, default=260)
    p.add_argument(
        "--interval-seconds", type=float, help="Minimum seconds between observed dispatches; default 60"
    )
    p.add_argument("--max-requests-per-hour", type=int, help="Rolling 3600-second request cap; default 24")
    p.add_argument("--max-requests", type=int, help="Limit new generation requests for this invocation")
    p.add_argument(
        "--set-rate",
        action="store_true",
        help="Update interval/hourly cap on the running account queue and exit",
    )
    p.add_argument("--concurrency", type=int, default=1)
    p.add_argument(
        "--backoff-seconds",
        type=float,
        default=120,
        help="Partial retry cooldown; doubles on full rejection and repeated failures",
    )
    p.add_argument(
        "--max-attempts", type=int, default=2, help="Maximum submitted batches containing a digest"
    )
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--status", action="store_true")
    p.add_argument("--once", action="store_true", help="Finish one batch then exit")
    p.add_argument("--batch-id", help=argparse.SUPPRESS)
    a = p.parse_args()
    a.work_dir = a.work_dir.expanduser().resolve()
    if a.plan and str(a.plan) in ("_permit", "_ack"):
        command = permit if str(a.plan) == "_permit" else acknowledge
        command(a.work_dir, a.batch_id)
        return 0
    if a.set_rate and a.interval_seconds is None and a.max_requests_per_hour is None:
        p.error("--set-rate requires --interval-seconds or --max-requests-per-hour")
    previous = None
    database = a.work_dir / "ledger.sqlite3"
    if database.is_file():
        with contextlib.closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)) as existing:
            if existing.execute("SELECT 1 FROM sqlite_master WHERE name='limits'").fetchone():
                previous = existing.execute("SELECT minimum_gap,hourly FROM limits WHERE id=1").fetchone()
    if a.interval_seconds is None:
        a.interval_seconds = previous[0] if previous else 60
    if a.max_requests_per_hour is None:
        a.max_requests_per_hour = previous[1] if previous else 24
    if a.max_requests is not None and a.max_requests < 1:
        p.error("--max-requests must be positive")
    a.output = (a.output or a.work_dir / "wav").expanduser().resolve()
    a.workshop = a.workshop.expanduser().resolve()
    a.profile = [str(Path(s).expanduser().resolve()) for s in (a.profile or [DEFAULT_PROFILE])]
    if bool(a.import_voices) != bool(a.source_wavs):
        p.error("--import-voices and --source-wavs must be supplied together")
    if any(not math.isfinite(v) for v in (a.interval_seconds, a.backoff_seconds)):
        p.error("Pacing intervals must be finite")
    if (
        not 1 <= a.max_scenes <= 50
        or min(a.max_words, a.concurrency, a.max_requests_per_hour, a.max_attempts) < 1
        or min(a.interval_seconds, a.backoff_seconds) < 0
        or len(set(a.profile)) < a.concurrency
    ):
        p.error("Check positive limits, at most 50 scenes, and one distinct Chrome profile per worker")
    if not (a.status or a.import_only or a.set_rate) and not a.plan:
        p.error("Supply a narration plan or --status")
    turns = {} if a.status or a.import_only or a.set_rate else plan_items(a.plan)
    if a.status or a.dry_run:
        db = a.work_dir / "ledger.sqlite3"
        con = sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True) if db.exists() else None
        if con:
            con.row_factory = sqlite3.Row
        try:
            if a.status:
                show_status(con)
            else:
                # Clone the ledger in memory so previewed imports affect the projection
                # without publishing audio, changing limits or modifying an active queue.
                preview = sqlite3.connect(":memory:", isolation_level=None)
                preview.row_factory = sqlite3.Row
                if con:
                    con.backup(preview)
                    con.close()
                con = preview
                configure(con, a.interval_seconds, a.max_requests_per_hour)
                if a.import_requests:
                    import_history(con, a.import_requests, a.profile[0], a.work_dir)
                if a.import_voices:
                    import_voices(con, a.import_voices, a.source_wavs, None)
                verified_count = sum(r[0] in turns for r in con.execute("SELECT digest FROM verified"))
                unfinished = con.execute("SELECT COUNT(*) FROM batches WHERE status='active'").fetchone()[0]
                awaiting_first_submit = con.execute(
                    "SELECT COUNT(*) FROM batches WHERE status='active' AND submitted IS NULL"
                ).fetchone()[0]
                pending = candidates(con, turns, a.max_attempts)
                batches = []
                while pending:
                    group = next_group(pending, a.max_scenes, a.max_words)
                    batches.append(
                        {
                            "voice": group[0]["voice"],
                            "scenes": len(group),
                            "words": sum(len(x["spoken"].split()) for x in group),
                        }
                    )
                    taken = {t["digest"] for t in group}
                    pending = [t for t in pending if t["digest"] not in taken]
                earliest = (
                    eligible_at(con, time.time(), a.interval_seconds, a.max_requests_per_hour)
                    if con
                    else time.time()
                )
                budget = (
                    len(batches) if a.max_requests is None else max(0, a.max_requests - awaiting_first_submit)
                )
                if a.once:
                    budget = 0 if unfinished else min(1, budget)
                scheduled = batches[:budget]
                submissions = awaiting_first_submit + len(scheduled)
                if a.max_requests is not None:
                    submissions = min(a.max_requests, submissions)
                if a.once:
                    submissions = 0 if unfinished > awaiting_first_submit else min(1, submissions)
                print(
                    json.dumps(
                        {
                            "uniqueTurns": len(turns),
                            "verifiedPlanTurns": verified_count,
                            "outstandingBatches": unfinished,
                            "newRequestCount": len(batches),
                            "maxNewRequestsThisRun": submissions,
                            "plannedNewBatchesThisRun": len(scheduled),
                            "newBatches": scheduled,
                            **submission_clock(earliest, time.time()),
                            "intervalSeconds": a.interval_seconds,
                            "requestsPerHour": a.max_requests_per_hour,
                        },
                        indent=2,
                    )
                )
        finally:
            if con:
                con.close()
        return 0
    os.umask(0o077)
    a.work_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    if a.set_rate:
        with contextlib.closing(connect(a.work_dir)) as con:
            configure(con, a.interval_seconds, a.max_requests_per_hour)
            show_status(con)
        return 0
    with (a.work_dir / "worker.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another queue is active in this work directory")
        guard = contextlib.nullcontext() if a.import_only else profile_guard(a.profile)
        with guard, contextlib.closing(connect(a.work_dir)) as con:
            return run(a, turns, con)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, sqlite3.Error, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
