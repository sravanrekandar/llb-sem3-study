"""Offline regression checks. Run python3 scripts/test_vids_queue.py."""

import contextlib
import datetime
import multiprocessing
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import vids_queue as queue


def exercise_interrupted_workers(directory):
    """Bounded by a parent process so a pool-shutdown regression cannot hang CI."""
    work = Path(directory)
    plan = work / "plan.json"
    queue.save(
        plan,
        {
            "paper": {
                "question": {
                    "parts": [
                        {
                            "turns": [
                                {"speaker": "Student", "text": "What is a lease?"},
                                {"speaker": "Tutor", "text": "Define the interest transferred."},
                            ]
                        }
                    ]
                }
            }
        },
    )
    turns = queue.plan_items(plan)
    args = SimpleNamespace(
        work_dir=work,
        plan=plan,
        workshop=work,
        output=work / "out",
        profile=["profile1", "profile2"],
        concurrency=2,
        once=False,
        interval_seconds=0,
        max_requests_per_hour=10,
        backoff_seconds=0,
        max_requests=None,
        max_attempts=1,
        max_scenes=1,
        max_words=50,
        import_requests=[],
        import_voices=None,
        import_only=False,
    )
    first_permit = threading.Event()

    def broken_adapter(cmd, **kwargs):
        assert cmd[0] == "node" and cmd[5] == "prepare"
        job = queue.read(Path(cmd[2]) / "job.json")
        if job["profile"] == "profile1":
            queue.permit(work, job["id"])
            first_permit.set()
            time.sleep(0.10)
            raise ValueError("Interrupted after permit, before acknowledgement")
        assert first_permit.wait(3)
        queue.permit(work, job["id"])
        raise AssertionError("Second worker received an overlapping permit")

    with contextlib.closing(queue.connect(work)) as db:
        with patch.object(queue.subprocess, "run", side_effect=broken_adapter):
            try:
                queue.run(args, turns, db)
            except ValueError:
                pass
            else:
                raise AssertionError("Uncertain dispatch unexpectedly succeeded")
        assert db.execute("SELECT COUNT(*) FROM batches WHERE submitted IS NOT NULL").fetchone()[0] == 1
        # Make the unsubmitted job older, forcing the scheduler to prioritise
        # the unacknowledged permit by dispatch state rather than creation order.
        db.execute("UPDATE batches SET created=0 WHERE submitted IS NULL")
        resumed = []

        def reconcile(cmd, **kwargs):
            assert cmd[0] == "node" and cmd[5] == "reconcile"
            run = Path(cmd[2])
            job = queue.read(run / "job.json")
            queue.acknowledge(work, job["id"])
            queue.save(run / "tracks.json", {"confirmed": [], "rejected": [1]})
            resumed.append(job["id"])

        args.once = True
        with patch.object(queue.subprocess, "run", side_effect=reconcile):
            queue.run(args, turns, db)
        assert len(resumed) == 1
        assert db.execute("SELECT COUNT(*) FROM batches WHERE status='active'").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM batches WHERE submitted IS NOT NULL").fetchone()[0] == 1


class PacingTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enter_temp()
        self.work = Path(tmp)
        self.db = queue.connect(self.work)
        self.addCleanup(self.db.close)
        self.db.executescript(queue.SCHEMA)
        self.db.execute("INSERT INTO limits(id,minimum_gap,hourly) VALUES(1,60,2)")

    def enter_temp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return tmp.name

    def add_job(self, key, digests):
        self.db.execute(
            "INSERT INTO batches(id,profile,status,created) VALUES(?,'profile','active',0)", (key,)
        )
        self.db.executemany("INSERT INTO members(batch,digest) VALUES(?,?)", [(key, h) for h in digests])
        return {"id": key, "items": [{"digest": h} for h in digests]}

    def test_one_grant_and_interval_from_observed_ack(self):
        self.add_job("first", ["a"])
        with patch.object(queue.time, "time", return_value=1000):
            queue.permit(self.work, "first")
            with self.assertRaises(ValueError):
                queue.permit(self.work, "first")
            self.assertEqual(queue.eligible_at(self.db, 1001), float("inf"))
        with patch.object(queue.time, "time", return_value=1015):
            queue.acknowledge(self.work, "first")
        with patch.object(queue.time, "time", return_value=1045):
            queue.acknowledge(self.work, "first")
        self.assertEqual(queue.eligible_at(self.db, 1020), 1075)

    def test_imports_share_rolling_cap_and_are_idempotent(self):
        receipts = self.work / "old"
        for n, stamp in enumerate([5000, 5100]):
            directory = receipts / str(n)
            directory.mkdir(parents=True)
            when = datetime.datetime.fromtimestamp(stamp, datetime.timezone.utc).isoformat()
            queue.save(
                directory / "request.json", {"url": f"https://docs.google.com/videos/d/{n}/edit", "at": when}
            )
        self.assertEqual(queue.import_history(self.db, [receipts], "profile", self.work), 2)
        self.assertEqual(queue.import_history(self.db, [receipts], "profile", self.work), 0)
        self.assertEqual(queue.eligible_at(self.db, 5500), 8600)

    def test_partial_rejections_retry_only_unverified_and_back_off(self):
        turns = {h: {"digest": h} for h in ["a", "b", "c"]}
        first = self.add_job("first", ["a", "b", "c"])
        self.db.execute("UPDATE batches SET submitted=900 WHERE id='first'")
        with patch.object(queue.time, "time", return_value=1000):
            queue.complete(self.db, first, {"a": "receipt"}, {"confirmed": [1], "rejected": [2, 3]}, 60)
        self.assertEqual([x["digest"] for x in queue.candidates(self.db, turns, 2)], ["b", "c"])
        self.assertEqual(self.db.execute("SELECT cooldown FROM limits").fetchone()[0], 1060)
        second = self.add_job("second", ["b", "c"])
        self.db.execute("UPDATE batches SET submitted=1061 WHERE id='second'")
        with patch.object(queue.time, "time", return_value=1100):
            queue.complete(self.db, second, {"b": "receipt"}, {"confirmed": [1], "rejected": [2]}, 60)
        self.assertEqual(self.db.execute("SELECT cooldown FROM limits").fetchone()[0], 1220)
        self.assertEqual(queue.candidates(self.db, turns, 2), [])

    def test_profile_guards_span_account_work_directories(self):
        with patch.object(Path, "home", return_value=self.work), queue.profile_guard(["same"]):
            with self.assertRaises(ValueError), queue.profile_guard(["same"]):
                pass
            with queue.profile_guard(["another"]):
                pass

    def test_uncertain_dispatch_releases_threads_and_reconciles_once(self):
        directory = self.enter_temp()
        child = multiprocessing.get_context("spawn").Process(
            target=exercise_interrupted_workers, args=(directory,)
        )
        child.start()
        child.join(12)
        if child.is_alive():
            child.terminate()
            child.join()
            self.fail("A blocked worker prevented shutdown or reconciliation")
        self.assertEqual(child.exitcode, 0)


if __name__ == "__main__":
    unittest.main()
